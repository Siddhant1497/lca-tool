// Browser smoke test: opens every page (desktop, dark, phone) with sample data and fails on
// page errors, console errors, broken values (NaN/undefined/[object Object]) or sideways scrolling.
// Usage: npm run build && npx vite preview --port 4173 & node scripts/smoke.mjs   (SMOKE_URL to override)
import { chromium } from 'playwright';

const URL = process.env.SMOKE_URL ?? 'http://localhost:4173/';
const VIEWS = [
  { name: 'desktop', viewport: { width: 1440, height: 900 }, colorScheme: 'light' },
  { name: 'dark', viewport: { width: 1440, height: 900 }, colorScheme: 'dark' },
  { name: 'phone', viewport: { width: 390, height: 844 }, colorScheme: 'light' },
];
const problems = [];
const browser = await chromium.launch(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {});

for (const v of VIEWS) {
  const ctx = await browser.newContext({ viewport: v.viewport, colorScheme: v.colorScheme });
  const page = await ctx.newPage();
  const errs = [];
  page.on('pageerror', (e) => errs.push(`page error: ${e.message}`));
  page.on('console', (m) => { if (m.type() === 'error') errs.push(`console: ${m.text().slice(0, 200)}`); });
  await page.goto(URL);
  await page.getByRole('button', { name: /Explore sample data/ }).click();
  await page.waitForTimeout(600);
  const pages = (await page.locator('aside button.nav-item[aria-label]').evaluateAll((bs) => bs.map((b) => b.getAttribute('aria-label'))))
    .filter((l) => l && !/sidebar/i.test(l));
  if (pages.length < 10) problems.push(`${v.name}: only ${pages.length} pages in the sidebar`);
  for (const label of pages) {
    const before = errs.length;
    await page.locator(`aside button[aria-label="${label}"]`).click();
    await page.waitForTimeout(900);
    await page.mouse.move(0, 0);   // no chart tooltip open while measuring width
    const main = page.locator('main');
    const text = await main.innerText();
    const bad = [...new Set(text.match(/\bNaN\b|\bundefined\b|\[object Object\]/g) ?? [])];
    const wide = await page.evaluate(() => { const m = document.querySelector('main'); return Math.max(m.scrollWidth - m.clientWidth, document.documentElement.scrollWidth - innerWidth); });
    if (bad.length) problems.push(`${v.name} · ${label}: shows ${bad.join(', ')}`);
    if (wide > 2) problems.push(`${v.name} · ${label}: scrolls sideways by ${wide}px`);
    if (text.trim().length < 40) problems.push(`${v.name} · ${label}: page looks empty`);
    for (const e of errs.slice(before)) problems.push(`${v.name} · ${label}: ${e}`);
  }
  console.log(`${v.name}: ${pages.length} pages checked`);
  await ctx.close();
}
await browser.close();

if (problems.length) { console.error(`\n${problems.length} problem(s):\n- ${problems.join('\n- ')}`); process.exit(1); }
console.log('Smoke test passed.');
