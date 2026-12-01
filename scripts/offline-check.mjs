// Installs the service worker, goes offline, reloads and opens every page: the app must work without a network.
import { chromium } from 'playwright';
const URL_ = process.env.SMOKE_URL || 'http://localhost:4173/';
const b = await chromium.launch(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {});
const ctx = await b.newContext(); const p = await ctx.newPage(); const errs = [];
p.on('pageerror', (e) => errs.push(e.message));
await p.goto(URL_);
await p.getByRole('button', { name: /Explore sample data/ }).click();
await p.evaluate(async () => { const r = await navigator.serviceWorker.ready; return !!r.active; });
await p.waitForFunction(async () => (await caches.keys()).some((k) => k.startsWith('sustainhub-') && k !== 'sustainhub-fonts'));
const manifest = await p.evaluate(async () => (await fetch(document.querySelector('link[rel=manifest]').href)).json());
if (!manifest.icons?.length || manifest.display !== 'standalone') throw new Error('bad manifest');
await ctx.setOffline(true);
await p.reload();
await p.locator('aside button.nav-item').first().waitFor({ timeout: 15000 }).catch(async () => { console.log('BODY:', (await p.innerText('body')).slice(0, 300)); });
const pages = await p.locator('aside button.nav-item[aria-label]').evaluateAll((bs) => bs.map((b) => b.getAttribute('aria-label')));
let ok = 0;
for (const label of pages) {
  await p.locator(`aside button[aria-label="${label}"]`).click(); await p.waitForTimeout(250);
  const text = await p.locator('main').innerText();
  if (text.trim().length < 40) throw new Error(`Offline page empty: ${label}`);
  ok++;
}
if (errs.length) throw new Error('Page errors offline: ' + errs.join(' | '));
if (ok < 10) throw new Error('Too few pages checked offline: ' + ok);
console.log(`Offline check passed: ${ok} pages work with no network.`);
await b.close();
