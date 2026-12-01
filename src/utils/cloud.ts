/**
 * Cloud sync over Supabase (plain REST: GoTrue for sign-in, PostgREST for data). No SDK, no server code.
 *
 * Every SustainHub record in localStorage (client workspaces, LCA project, branding, share settings) is mirrored
 * as one row of `sustainhub_kv` (owner, key, value, updated_at). Row-level security limits each user to their rows.
 * The engine works key by key:
 *  - a key changed here since the last sync is pushed; a key changed in the cloud is pulled;
 *  - changed on both sides → the cloud copy wins and this device's copy is kept in a local backup (restorable);
 *  - a key deleted here (e.g. a removed client) is deleted in the cloud, and the other way round.
 * Optional end-to-end encryption (AES-GCM, key from a passphrase via PBKDF2) keeps values unreadable in the cloud.
 */

export interface CloudConfig { url: string; key: string; passphrase?: string }
export interface CloudUser { id: string; email: string }
export interface CloudSession { access: string; refresh: string; expiresAt: number; user: CloudUser }
interface Meta { hashes: Record<string, string>; at: Record<string, string>; lastSync?: string }
export interface KV { getItem(k: string): string | null; setItem(k: string, v: string): void; removeItem(k: string): void; key(i: number): string | null; readonly length: number }
export type Fetch = typeof fetch;

export const CFG_KEY = 'sustainhub.cloud', SESSION_KEY = 'sustainhub.cloud.session', META_KEY = 'sustainhub.cloud.meta', BACKUP_KEY = 'sustainhub.cloud.backup';
export const TABLE = 'sustainhub_kv';

/** Which local keys are synced. UI preferences (theme, sidebar) and the sync's own state stay on the device. */
export const isSynced = (k: string) => k === 'hub_clients' || k === 'hub_v1' || k.startsWith('hub_v1:') || k === 'lca_tool_v1'
  || k === 'sustainhub.branding' || k.startsWith('share_cfg:') || k === 'share_preparedBy';

export const SETUP_SQL = `-- SustainHub cloud sync: run once in Supabase → SQL Editor → New query
create table if not exists public.${TABLE} (
  owner uuid not null default auth.uid() references auth.users on delete cascade,
  key text not null,
  value text,
  updated_at timestamptz not null default now(),
  device text,
  primary key (owner, key)
);
alter table public.${TABLE} enable row level security;
drop policy if exists "own rows" on public.${TABLE};
create policy "own rows" on public.${TABLE} for all to authenticated
  using ((select auth.uid()) = owner) with check ((select auth.uid()) = owner);`;

/** FNV-1a: cheap change detection, not security. */
export const hash = (s: string) => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); } return (h >>> 0).toString(36) + ':' + s.length; };

export const normaliseUrl = (u: string) => u.trim().replace(/\/+$/, '').replace(/\/(rest|auth)\/v1.*$/, '');
export const validConfig = (c?: Partial<CloudConfig> | null): c is CloudConfig => !!c?.url && /^https:\/\/[a-z0-9-]+(\.[a-z0-9-]+)+$/i.test(normaliseUrl(c.url)) && !!c.key && c.key.trim().length > 20;

export class CloudError extends Error { constructor(msg: string, public status = 0) { super(msg); } }

/* ── encryption ── */
const b64 = (a: ArrayBuffer | Uint8Array) => { const u = a instanceof Uint8Array ? a : new Uint8Array(a); let s = ''; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode(...u.subarray(i, i + 0x8000)); return btoa(s); };
const unb64 = (s: string) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const keyCache = new Map<string, Promise<CryptoKey>>();
function deriveKey(pass: string, salt: string) {
  const id = salt + '\u0000' + pass;
  if (!keyCache.has(id)) keyCache.set(id, (async () => {
    const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(pass), 'PBKDF2', false, ['deriveKey']);
    return crypto.subtle.deriveKey({ name: 'PBKDF2', salt: new TextEncoder().encode('sustainhub:' + salt), iterations: 210_000, hash: 'SHA-256' }, base, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
  })());
  return keyCache.get(id)!;
}
export async function seal(text: string, pass: string | undefined, salt: string) {
  if (!pass) return text;
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const ct = await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, await deriveKey(pass, salt), new TextEncoder().encode(text));
  return `enc:v1:${b64(iv)}:${b64(ct)}`;
}
export async function open(text: string, pass: string | undefined, salt: string) {
  if (!text.startsWith('enc:v1:')) return text;
  if (!pass) throw new CloudError('Your cloud data is encrypted. Enter the encryption passphrase on this device.');
  const [, , iv, ct] = text.split(':');
  try { return new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: unb64(iv) }, await deriveKey(pass, salt), unb64(ct))); }
  catch { throw new CloudError('The encryption passphrase does not match the one used on your other device.'); }
}

/* ── client ── */
export class Cloud {
  constructor(public cfg: CloudConfig, private store: KV, private f: Fetch = (...a) => fetch(...a), public device = 'web') {}
  get base() { return normaliseUrl(this.cfg.url); }
  get session(): CloudSession | null { try { return JSON.parse(this.store.getItem(SESSION_KEY) ?? 'null'); } catch { return null; } }
  private set session(s: CloudSession | null) { if (s) this.store.setItem(SESSION_KEY, JSON.stringify(s)); else this.store.removeItem(SESSION_KEY); }

  private async call(path: string, init: RequestInit & { auth?: boolean } = {}) {
    const headers: Record<string, string> = { apikey: this.cfg.key.trim(), 'Content-Type': 'application/json', ...(init.headers as Record<string, string>) };
    if (init.auth !== false) headers.Authorization = `Bearer ${await this.token()}`;
    let r: Response;
    try { r = await this.f(this.base + path, { ...init, headers }); } catch { throw new CloudError('Cannot reach the cloud. Check your internet connection.'); }
    const text = await r.text();
    let body: any = null; try { body = text ? JSON.parse(text) : null; } catch { body = text; }
    if (!r.ok) {
      const msg = body?.msg || body?.error_description || body?.message || body?.error || `HTTP ${r.status}`;
      if (r.status === 404 && /relation|does not exist|schema cache/i.test(String(msg))) throw new CloudError('The sync table is missing. Run the setup SQL in your Supabase project first.', 404);
      if (/invalid api key|no api key/i.test(String(msg))) throw new CloudError('Supabase did not accept the project key. Copy the anon / publishable key again.', r.status);
      throw new CloudError(String(msg), r.status);
    }
    return body;
  }
  private take(b: any): CloudSession {
    if (!b?.access_token) throw new CloudError('Sign-in did not return a session.');
    const s = { access: b.access_token, refresh: b.refresh_token, expiresAt: Date.now() + (b.expires_in ?? 3600) * 1000, user: { id: b.user?.id, email: b.user?.email } };
    this.session = s; return s;
  }
  async token() {
    const s = this.session; if (!s) throw new CloudError('Signed out. Sign in to sync.', 401);
    if (Date.now() < s.expiresAt - 60_000) return s.access;
    try { return this.take(await this.call('/auth/v1/token?grant_type=refresh_token', { method: 'POST', auth: false, body: JSON.stringify({ refresh_token: s.refresh }) })).access; }
    catch (e) { if ((e as CloudError).status === 400 || (e as CloudError).status === 401) this.session = null; throw new CloudError('Your sign-in expired. Sign in again.', 401); }
  }
  async signIn(email: string, password: string) { return this.take(await this.call('/auth/v1/token?grant_type=password', { method: 'POST', auth: false, body: JSON.stringify({ email: email.trim(), password }) })).user; }
  /** Returns the user when the project signs people in straight away, or null when Supabase sent a confirmation email. */
  async signUp(email: string, password: string) {
    const b = await this.call('/auth/v1/signup', { method: 'POST', auth: false, body: JSON.stringify({ email: email.trim(), password }) });
    return b?.access_token ? this.take(b).user : null;
  }
  async resetPassword(email: string) { await this.call('/auth/v1/recover', { method: 'POST', auth: false, body: JSON.stringify({ email: email.trim() }) }); }
  async signOut() { try { await this.call('/auth/v1/logout', { method: 'POST' }); } catch { /* signed out locally anyway */ } this.session = null; }

  /* rows */
  async list(): Promise<{ key: string; updated_at: string }[]> { return this.call(`/rest/v1/${TABLE}?select=key,updated_at`); }
  async get(keys: string[]): Promise<{ key: string; value: string | null; updated_at: string }[]> {
    if (!keys.length) return [];
    const out: { key: string; value: string | null; updated_at: string }[] = [];
    for (let i = 0; i < keys.length; i += 40) out.push(...await this.call(`/rest/v1/${TABLE}?select=key,value,updated_at&key=in.(${keys.slice(i, i + 40).map((k) => `"${encodeURIComponent(k.replace(/"/g, '\\"'))}"`).join(',')})`));
    return out;
  }
  async put(rows: { key: string; value: string }[]): Promise<{ key: string; updated_at: string }[]> {
    if (!rows.length) return [];
    const owner = this.session!.user.id, now = new Date().toISOString();
    return this.call(`/rest/v1/${TABLE}?on_conflict=owner,key&select=key,updated_at`, { method: 'POST', headers: { Prefer: 'resolution=merge-duplicates,return=representation' },
      body: JSON.stringify(rows.map((r) => ({ owner, key: r.key, value: r.value, updated_at: now, device: this.device }))) });
  }
  async remove(keys: string[]) {
    for (let i = 0; i < keys.length; i += 40) await this.call(`/rest/v1/${TABLE}?key=in.(${keys.slice(i, i + 40).map((k) => `"${encodeURIComponent(k)}"`).join(',')})`, { method: 'DELETE' });
  }

  /* sync */
  private meta(): Meta { try { return { hashes: {}, at: {}, ...JSON.parse(this.store.getItem(META_KEY) ?? '{}') }; } catch { return { hashes: {}, at: {} }; } }
  private saveMeta(m: Meta) { this.store.setItem(META_KEY, JSON.stringify(m)); }
  localKeys() { const out: string[] = []; for (let i = 0; i < this.store.length; i++) { const k = this.store.key(i); if (k && isSynced(k)) out.push(k); } return out; }
  /** True when something here has not reached the cloud yet. */
  dirty() { const m = this.meta(); const local = this.localKeys(); return local.some((k) => m.hashes[k] !== hash(this.store.getItem(k) ?? '')) || Object.keys(m.hashes).some((k) => !local.includes(k)); }

  async sync(): Promise<{ pushed: string[]; pulled: string[]; deletedHere: string[]; deletedThere: string[]; conflicts: string[] }> {
    const uid = this.session?.user.id; if (!uid) throw new CloudError('Signed out. Sign in to sync.', 401);
    const m = this.meta(), pass = this.cfg.passphrase || undefined;
    const remote = new Map((await this.list()).map((r) => [r.key, r.updated_at]));
    const local = new Set(this.localKeys());
    const res = { pushed: [] as string[], pulled: [] as string[], deletedHere: [] as string[], deletedThere: [] as string[], conflicts: [] as string[] };
    const toPull: string[] = [], toPush: string[] = [], toDelete: string[] = [];
    for (const k of new Set([...local, ...remote.keys(), ...Object.keys(m.hashes)])) {
      const here = local.has(k), there = remote.has(k), known = k in m.hashes;
      const changedHere = here && m.hashes[k] !== hash(this.store.getItem(k) ?? '');
      const changedThere = there && m.at[k] !== remote.get(k);
      if (here && there) {
        if (changedHere && changedThere) {
          // Both sides moved. The cloud copy is newer by definition of a later sync from another device unless this
          // device wrote after that; we keep the cloud copy and back up ours, so nothing is lost either way.
          res.conflicts.push(k); toPull.push(k);
        } else if (changedThere) toPull.push(k);
        else if (changedHere) toPush.push(k);
      } else if (here && !there) {
        if (known && !changedHere) { toDelete.push(k); } // deleted on another device
        else toPush.push(k);
      } else if (!here && there) {
        if (known && !changedThere) toDelete.push('cloud:' + k); // deleted here
        else toPull.push(k);
      } else { delete m.hashes[k]; delete m.at[k]; }
    }
    // pull
    const backups: Record<string, string> = {};
    for (const row of await this.get(toPull)) {
      const value = row.value == null ? null : await open(row.value, pass, uid);
      const mine = this.store.getItem(row.key);
      if (res.conflicts.includes(row.key) && mine != null) backups[row.key] = mine;
      if (value == null) this.store.removeItem(row.key); else this.store.setItem(row.key, value);
      m.hashes[row.key] = hash(value ?? ''); m.at[row.key] = row.updated_at; res.pulled.push(row.key);
    }
    if (Object.keys(backups).length) this.store.setItem(BACKUP_KEY, JSON.stringify({ at: new Date().toISOString(), values: backups }));
    // deletions
    const cloudDel = toDelete.filter((k) => k.startsWith('cloud:')).map((k) => k.slice(6));
    for (const k of toDelete.filter((k) => !k.startsWith('cloud:'))) { this.store.removeItem(k); delete m.hashes[k]; delete m.at[k]; res.deletedHere.push(k); }
    if (cloudDel.length) { await this.remove(cloudDel); for (const k of cloudDel) { delete m.hashes[k]; delete m.at[k]; res.deletedThere.push(k); } }
    // push
    const rows = await Promise.all(toPush.map(async (k) => { const v = this.store.getItem(k) ?? ''; return { key: k, value: await seal(v, pass, uid), plain: v }; }));
    const back = await this.put(rows.map(({ key, value }) => ({ key, value })));
    const when = new Map(back.map((r) => [r.key, r.updated_at]));
    for (const r of rows) { m.hashes[r.key] = hash(r.plain); m.at[r.key] = when.get(r.key) ?? new Date().toISOString(); res.pushed.push(r.key); }
    m.lastSync = new Date().toISOString();
    this.saveMeta(m);
    return res;
  }
  /** Forget what was synced (used when signing in as someone else, so nothing is deleted by mistake). */
  resetMeta() { this.store.removeItem(META_KEY); }
  /** Re-upload everything on the next sync (after the passphrase changes), without treating anything as a conflict. */
  markAllDirty() { const m = this.meta(); for (const k of Object.keys(m.hashes)) m.hashes[k] = 'reupload'; this.saveMeta(m); }
  lastSync() { return this.meta().lastSync; }
}

export const loadConfig = (s: KV): CloudConfig | null => { try { const c = JSON.parse(s.getItem(CFG_KEY) ?? 'null'); return validConfig(c) ? c : null; } catch { return null; } };
export const saveConfig = (s: KV, c: CloudConfig | null) => { if (c) s.setItem(CFG_KEY, JSON.stringify({ ...c, url: normaliseUrl(c.url), key: c.key.trim() })); else s.removeItem(CFG_KEY); };
