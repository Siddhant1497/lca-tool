// Renders the SustainHub leaf mark to PNG app icons (run once; output committed in public/icons).
import { chromium } from 'playwright';
const svg = (pad) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="${pad ? 0 : 7}" fill="#0F766E"/><g transform="translate(16 16) scale(${pad ? 0.62 : 0.8}) translate(-16 -16)"><path d="M9 23c0-9 5-14 14-14 0 9-5 14-13 14M9 23l7-7" stroke="white" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g></svg>`;
const b = await chromium.launch(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {});
for (const [name, size, pad] of [['icon-192.png', 192, false], ['icon-512.png', 512, false], ['maskable-512.png', 512, true], ['apple-touch-icon.png', 180, true]]) {
  const p = await b.newPage({ viewport: { width: size, height: size } });
  await p.setContent(`<style>html,body{margin:0;background:transparent}</style>${svg(pad).replace('<svg ', `<svg width="${size}" height="${size}" `)}`);
  await p.screenshot({ path: `public/icons/${name}`, omitBackground: true });
}
await b.close();
