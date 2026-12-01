// Two browsers ("laptop" and "phone") sync through a fake Supabase served by Playwright route interception.
// Run: npm run build && npx vite preview --port 4173 & node scripts/cloud-e2e.mjs
import { chromium } from 'playwright';
const URL_ = process.env.SMOKE_URL || 'http://localhost:4173/';
const SB = 'https://fake-project.supabase.co', KEY = 'sb_publishable_TESTKEY_0123456789abcdef';
const users = new Map(), rows = new Map(); let clock = Date.now(), n = 0;
const tok = (id, email) => ({ access_token: `at-${id}-${++n}`, refresh_token: `rt-${id}`, expires_in: 3600, user: { id, email } });
async function handle(route) {
  const req = route.request(), u = new URL(req.url()), h = req.headers(), body = req.postData() ? JSON.parse(req.postData()) : null;
  const json = (status, b) => route.fulfill({ status, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: b == null ? '' : JSON.stringify(b) });
  if (req.method() === 'OPTIONS') return route.fulfill({ status: 204, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*' } });
  if (h.apikey !== KEY) return json(401, { message: 'Invalid API key' });
  if (u.pathname === '/auth/v1/signup') { const id = 'u' + (users.size + 1); users.set(body.email, { id, pw: body.password }); return json(200, tok(id, body.email)); }
  if (u.pathname === '/auth/v1/token') { const x = users.get(body.email); return x && x.pw === body.password ? json(200, tok(x.id, body.email)) : json(400, { error_description: 'Invalid login credentials' }); }
  const uid = h.authorization?.match(/Bearer at-(u\d+)-/)?.[1]; if (!uid) return json(401, { message: 'JWT' });
  const keys = u.searchParams.get('key')?.match(/^in\.\((.*)\)$/)?.[1].split(',').map((s) => decodeURIComponent(s.replace(/^"|"$/g, ''))) ?? [];
  const mine = [...rows.values()].filter((r) => r.owner === uid);
  if (req.method() === 'GET') { const sel = u.searchParams.get('select').split(','); return json(200, mine.filter((r) => !keys.length || keys.includes(r.key)).map((r) => Object.fromEntries(sel.map((c) => [c, r[c]])))); }
  if (req.method() === 'POST') return json(201, body.map((r) => { const row = { owner: uid, key: r.key, value: r.value, updated_at: new Date(clock += 1000).toISOString() }; rows.set(uid + '|' + r.key, row); return { key: r.key, updated_at: row.updated_at }; }));
  if (req.method() === 'DELETE') { keys.forEach((k) => rows.delete(uid + '|' + k)); return json(204, null); }
}
const b = await chromium.launch(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {});
const device = async (name) => {
  const ctx = await b.newContext(); await ctx.route(SB + '/**', handle);
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(URL_); p.errs = errs; p.dname = name; return p;
};
const openCloud = async (p) => { await p.getByRole('button', { name: /Cloud sync/ }).first().click(); await p.getByRole('tab', { name: /Cloud sync/ }).waitFor(); };
const connect = async (p) => { await p.getByPlaceholder('https://xxxx.supabase.co').fill(SB); await p.getByPlaceholder(/sb_publishable/).fill(KEY); await p.getByRole('button', { name: 'Connect project' }).click(); };
const fail = (m) => { console.error('FAIL:', m); process.exit(1); };

// laptop: has data, creates account, uploads
const A = await device('laptop');
await A.evaluate(() => { localStorage.setItem('hub_clients', JSON.stringify({ active: 'default', list: [{ id: 'default', name: 'Laptop Client Pvt Ltd', createdAt: '' }] })); });
await A.reload(); await openCloud(A); await connect(A);
await A.getByRole('button', { name: /Create an account/ }).click();
await A.getByLabel('Email').fill('me@example.com'); await A.getByLabel('Password').fill('long-password-1');
await A.getByRole('button', { name: 'Create account' }).click();
await A.getByText('Signed in as me@example.com').waitFor({ timeout: 10000 });
await A.waitForFunction(() => !!JSON.parse(localStorage.getItem('sustainhub.cloud.meta') || '{}').lastSync, null, { timeout: 10000 });
if (![...rows.values()].some((r) => r.key === 'hub_clients' && r.value.includes('Laptop Client'))) fail('laptop data not uploaded');
if ([...rows.values()].some((r) => r.key.startsWith('ui_'))) fail('ui prefs uploaded');
console.log('laptop uploaded', [...rows.values()].map((r) => r.key).join(', '));

// phone: fresh, signs in, gets laptop data after automatic reload
const B = await device('phone');
await openCloud(B); await connect(B);
await B.getByLabel('Email').fill('me@example.com'); await B.getByLabel('Password').fill('long-password-1');
await Promise.all([B.waitForEvent('load', { timeout: 15000 }), B.getByRole('button', { name: 'Sign in' }).click()]);
await B.getByText('Laptop Client Pvt Ltd').first().waitFor({ timeout: 10000 });
console.log('phone received laptop data after reload');

// phone renames the client; laptop picks it up on focus
await B.evaluate(() => { const r = JSON.parse(localStorage.getItem('hub_clients')); r.list[0].name = 'Renamed On Phone'; localStorage.setItem('hub_clients', JSON.stringify(r)); });
await openCloud(B); await B.getByRole('button', { name: 'Sync now' }).click();
await B.waitForTimeout(800);
if (![...rows.values()].some((r) => r.value?.includes('Renamed On Phone'))) fail('phone edit not uploaded');
await Promise.all([A.waitForEvent('load', { timeout: 15000 }), A.evaluate(() => window.dispatchEvent(new Event('focus')))]);
await A.getByText('Renamed On Phone').first().waitFor({ timeout: 10000 });
console.log('laptop received phone edit');
await A.screenshot({ path: process.env.SHOT || '/tmp/cloud-laptop.png' });
for (const p of [A, B]) if (p.errs.length) fail(p.dname + ' page errors: ' + p.errs.join(' | '));
console.log('Cloud sync e2e passed.');
await b.close();
