import { describe, it, expect, beforeEach } from 'vitest';
import { Cloud, isSynced, validConfig, normaliseUrl, seal, open, META_KEY, BACKUP_KEY, type KV, type Fetch } from '../cloud';

/** In-memory localStorage. */
class Mem implements KV {
  m = new Map<string, string>();
  getItem(k: string) { return this.m.has(k) ? this.m.get(k)! : null; }
  setItem(k: string, v: string) { this.m.set(k, String(v)); }
  removeItem(k: string) { this.m.delete(k); }
  key(i: number) { return [...this.m.keys()][i] ?? null; }
  get length() { return this.m.size; }
}

/** Minimal fake of Supabase auth + PostgREST for one table, with per-user row isolation like RLS. */
function fakeSupabase() {
  const users = new Map<string, { id: string; pw: string }>();
  const rows = new Map<string, { owner: string; key: string; value: string | null; updated_at: string }>();
  let clock = Date.parse('2026-01-01T00:00:00Z'), n = 0;
  const tick = () => new Date((clock += 1000)).toISOString();
  const tokenFor = (id: string) => ({ access_token: 'at-' + id + '-' + (++n), refresh_token: 'rt-' + id, expires_in: 3600, user: { id, email: [...users].find(([, u]) => u.id === id)![0] } });
  const uidOf = (h: Record<string, string>) => h.Authorization?.match(/^Bearer at-(u\d+)-/)?.[1];
  const keysOf = (url: URL) => { const m = url.searchParams.get('key')?.match(/^in\.\((.*)\)$/); return m ? m[1].split(',').map((s) => decodeURIComponent(s.replace(/^"|"$/g, ''))) : []; };
  const res = (status: number, body: unknown) => new Response(body == null ? null : JSON.stringify(body), { status });
  const f: Fetch = async (input, init) => {
    const url = new URL(String(input)); const h = (init?.headers ?? {}) as Record<string, string>; const body = init?.body ? JSON.parse(String(init.body)) : null;
    if (h.apikey !== 'anon-key-0123456789abcdefghij') return res(401, { message: 'Invalid API key' });
    const p = url.pathname;
    if (p === '/auth/v1/signup') { if (users.has(body.email)) return res(422, { msg: 'User already registered' }); const id = 'u' + (users.size + 1); users.set(body.email, { id, pw: body.password }); return res(200, tokenFor(id)); }
    if (p === '/auth/v1/token') {
      if (url.searchParams.get('grant_type') === 'password') { const u = users.get(body.email); return u && u.pw === body.password ? res(200, tokenFor(u.id)) : res(400, { error_description: 'Invalid login credentials' }); }
      return res(200, tokenFor(body.refresh_token.slice(3)));
    }
    if (p === '/auth/v1/logout') return res(204, null);
    const uid = uidOf(h); if (!uid) return res(401, { message: 'JWT required' });
    if (p !== '/rest/v1/sustainhub_kv') return res(404, { message: 'relation does not exist' });
    const mine = [...rows.values()].filter((r) => r.owner === uid);
    const method = init?.method ?? 'GET';
    if (method === 'GET') { const ks = keysOf(url); const sel = url.searchParams.get('select')!.split(','); return res(200, mine.filter((r) => !ks.length || ks.includes(r.key)).map((r) => Object.fromEntries(sel.map((c) => [c, (r as any)[c]])))); }
    if (method === 'POST') { const out = (body as any[]).map((r) => { if (r.owner !== uid) throw new Error('RLS'); const row = { owner: uid, key: r.key, value: r.value, updated_at: tick() }; rows.set(uid + '|' + r.key, row); return { key: row.key, updated_at: row.updated_at }; }); return res(201, out); }
    if (method === 'DELETE') { for (const k of keysOf(url)) rows.delete(uid + '|' + k); return res(204, null); }
    return res(405, null);
  };
  return { f, rows };
}

const CFG = { url: 'https://abcd.supabase.co/', key: 'anon-key-0123456789abcdefghij' };

describe('cloud sync', () => {
  let sb: ReturnType<typeof fakeSupabase>, a: Mem, b: Mem, A: Cloud, B: Cloud;
  beforeEach(async () => {
    sb = fakeSupabase(); a = new Mem(); b = new Mem();
    A = new Cloud(CFG, a, sb.f, 'laptop'); B = new Cloud(CFG, b, sb.f, 'phone');
    await A.signUp('me@example.com', 'secret-pass'); await B.signIn('me@example.com', 'secret-pass');
  });

  it('only syncs SustainHub records, not UI preferences or its own state', () => {
    expect(['hub_clients', 'hub_v1', 'hub_v1:abc', 'lca_tool_v1', 'sustainhub.branding', 'share_cfg:x'].every(isSynced)).toBe(true);
    expect(['ui_theme', 'ui_sidebar', 'sustainhub.cloud', 'sustainhub.cloud.session', META_KEY, 'other'].some(isSynced)).toBe(false);
  });

  it('validates and normalises the project address', () => {
    expect(normaliseUrl('https://abcd.supabase.co/rest/v1/')).toBe('https://abcd.supabase.co');
    expect(validConfig(CFG)).toBe(true);
    expect(validConfig({ url: 'http://abcd.supabase.co', key: CFG.key })).toBe(false);
    expect(validConfig({ url: CFG.url, key: 'short' })).toBe(false);
  });

  it('moves data from one device to another, then back', async () => {
    a.setItem('hub_clients', '{"list":[1]}'); a.setItem('hub_v1', '{"v":1}'); a.setItem('ui_theme', 'dark');
    expect(A.dirty()).toBe(true);
    const r1 = await A.sync();
    expect(r1.pushed.sort()).toEqual(['hub_clients', 'hub_v1']);
    expect(A.dirty()).toBe(false);
    const r2 = await B.sync();
    expect(r2.pulled.sort()).toEqual(['hub_clients', 'hub_v1']);
    expect(b.getItem('hub_v1')).toBe('{"v":1}');
    expect(b.getItem('ui_theme')).toBeNull();
    b.setItem('hub_v1', '{"v":2}');
    expect((await B.sync()).pushed).toEqual(['hub_v1']);
    expect((await A.sync()).pulled).toEqual(['hub_v1']);
    expect(a.getItem('hub_v1')).toBe('{"v":2}');
    expect(await A.sync()).toMatchObject({ pushed: [], pulled: [] });
  });

  it('propagates deletions both ways without resurrecting them', async () => {
    a.setItem('hub_v1:c1', 'x'); a.setItem('hub_v1:c2', 'y'); await A.sync(); await B.sync();
    a.removeItem('hub_v1:c1');
    expect((await A.sync()).deletedThere).toEqual(['hub_v1:c1']);
    expect((await B.sync()).deletedHere).toEqual(['hub_v1:c1']);
    expect(b.getItem('hub_v1:c1')).toBeNull();
    b.removeItem('hub_v1:c2'); await B.sync(); await A.sync();
    expect(a.getItem('hub_v1:c2')).toBeNull();
    expect([...sb.rows.values()].length).toBe(0);
  });

  it('on a conflict keeps the cloud copy and backs up this device', async () => {
    a.setItem('hub_v1', 'base'); await A.sync(); await B.sync();
    a.setItem('hub_v1', 'laptop edit'); b.setItem('hub_v1', 'phone edit');
    await B.sync();
    const r = await A.sync();
    expect(r.conflicts).toEqual(['hub_v1']);
    expect(a.getItem('hub_v1')).toBe('phone edit');
    expect(JSON.parse(a.getItem(BACKUP_KEY)!).values.hub_v1).toBe('laptop edit');
  });

  it('a first sign-in on a fresh device takes the cloud data', async () => {
    a.setItem('hub_v1', 'real work'); await A.sync();
    b.setItem('hub_v1', 'empty starter');
    await B.sync();
    expect(b.getItem('hub_v1')).toBe('real work');
  });

  it('keeps users apart', async () => {
    a.setItem('hub_v1', 'mine'); await A.sync();
    const c = new Mem(), C = new Cloud(CFG, c, sb.f); await C.signUp('other@example.com', 'pw-other-1');
    await C.sync();
    expect(c.getItem('hub_v1')).toBeNull();
  });

  it('encrypts values end to end when a passphrase is set', async () => {
    const E = new Cloud({ ...CFG, passphrase: 'correct horse' }, a, sb.f);
    a.setItem('hub_v1', '{"secret":"client figures"}'); await E.sync();
    const stored = [...sb.rows.values()][0].value!;
    expect(stored.startsWith('enc:v1:')).toBe(true);
    expect(stored).not.toContain('client figures');
    const F = new Cloud({ ...CFG, passphrase: 'correct horse' }, b, sb.f); await F.sync();
    expect(b.getItem('hub_v1')).toBe('{"secret":"client figures"}');
    const G = new Cloud({ ...CFG, passphrase: 'wrong' }, new Mem(), sb.f); await G.signIn('me@example.com', 'secret-pass');
    await expect(G.sync()).rejects.toThrow(/passphrase does not match/);
  });

  it('seal/open round-trips and leaves plain text alone without a passphrase', async () => {
    expect(await seal('abc', undefined, 'u')).toBe('abc');
    expect(await open(await seal('ünïcode ₹', 'p', 'u'), 'p', 'u')).toBe('ünïcode ₹');
  });

  it('gives clear errors', async () => {
    await expect(new Cloud(CFG, new Mem(), sb.f).signIn('me@example.com', 'nope')).rejects.toThrow(/Invalid login/);
    await expect(new Cloud({ ...CFG, key: 'x'.repeat(30) }, new Mem(), sb.f).signIn('me@example.com', 'secret-pass')).rejects.toThrow(/project key/);
    await expect(new Cloud(CFG, new Mem(), sb.f).sync()).rejects.toThrow(/Signed out/);
  });
});
