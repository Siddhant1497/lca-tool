// Measures every on-screen label in the playlist episodes with the real fonts and
// reports any that would run into the episode tabs or past the frame edge.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');  // usage: node video/paper/fitcheck.cjs
const EP = path.join(__dirname, 'episodes');
const FONTS = path.join(__dirname, 'fonts');
const files = fs.readdirSync(EP).filter(f => /^p[1-6]_\d+\.json$/.test(f)).sort();
const jobs = [];
for (const f of files) {
  const d = JSON.parse(fs.readFileSync(path.join(EP, f), 'utf8'));
  (d.spec.scenes || []).forEach((sc, si) => (sc.items || []).forEach(it => {
    const st = it.style || 'serif', size = it.size || (st === 'caps' ? 28 : 36);
    if (it.type === 'tag') jobs.push({ f, si, kind: 'tag', text: it.text, y: it.y, x: it.x ?? 92, ax: it.ax || 0, pad: 48 + (it.chip ? 30 : 0),
      font: st === 'serif' ? `italic 700 ${size + 4}px Fraunces` : `800 ${size}px Inter`, ls: st === 'caps' ? 3 : 0 });
    if (it.type === 'check') (it.rows || []).forEach((r, j) => jobs.push({ f, si, kind: 'check', text: r.text, y: (it.y ?? 700) + j * (it.gap ?? 100), x: (it.x ?? 92) + 86, ax: 0, pad: 48,
      font: `${it.serif === false ? '' : 'italic '}700 ${(it.size || 34) + (it.serif === false ? 0 : 4)}px ${it.serif === false ? 'Inter' : 'Fraunces'}`, ls: 0 }));
    if (it.type === 'note') jobs.push({ f, si, kind: 'note', text: it.text, y: it.y, x: it.x ?? 92, ax: it.align === 'center' ? .5 : it.align === 'right' ? 1 : 0, pad: 24, font: `700 ${it.size || 56}px Caveat`, ls: 0 });
    if (it.type === 'lottie') { const sz = it.size || 220, ly = it.y ?? 760, lx = (ly > 560 && ly < 1420) ? Math.min(it.x ?? 860, 1080 - 26 - 150 - sz * .45) : (it.x ?? 860);
      jobs.push({ f, si, kind: 'emoji', text: it.code, emoji: [lx - sz * .4, ly - sz * .4, lx + sz * .4, ly + sz * .4], y: ly, x: lx, ax: 0, pad: 0, font: '10px Inter', ls: 0 }); }
    if (it.type === 'bars') (it.rows || []).forEach((r, j) => jobs.push({ f, si, kind: 'bar', text: r.text, y: (it.y ?? 700) + j * (it.gap ?? 150), x: (it.x ?? 92) + (it.w ?? 760) * r.value / it.max + 22, ax: 0, pad: 0, font: '900 52px Fraunces', ls: 0 }));
  }));
}
(async () => {
  const b = await chromium.launch(Object.assign({ args: ['--allow-file-access-from-files'] }, fs.existsSync('/opt/pw-browsers/chromium') ? { executablePath: '/opt/pw-browsers/chromium' } : {})); const p = await b.newPage();
  const faces = ['900-normal', '900-italic', '700-normal', '700-italic', '600-normal'].map(k => { const [w, s] = k.split('-');
    return `@font-face{font-family:Fraunces;font-weight:${w};font-style:${s};src:url(file://${FONTS}/fraunces-latin-${w}-${s}.woff2)}`; }).join('') +
    `@font-face{font-family:Caveat;font-weight:700;src:url(file://${FONTS}/caveat-latin-700-normal.woff2)}`;
  const html = path.join(require('os').tmpdir(), 'paper-fit.html'); fs.writeFileSync(html, `<style>${faces}</style><canvas id=c></canvas>`); await p.goto('file://' + html);
  const out = await p.evaluate(async jobs => {
    await Promise.all(['900 50px Fraunces', 'italic 900 50px Fraunces', '700 50px Fraunces', 'italic 700 50px Fraunces', '700 50px Caveat', '800 30px Inter'].map(f => document.fonts.load(f)));
    const g = document.getElementById('c').getContext('2d');
    return jobs.map(j => { g.font = j.font; g.letterSpacing = j.ls + 'px'; const w = g.measureText(j.text).width + j.pad; const l = j.x - w * j.ax; return Object.assign(j, { left: Math.round(l), right: Math.round(l + w) }); });
  }, jobs);
  await b.close();
  let bad = 0;
  for (const j of out) {
    const tabZone = j.y > 600 && j.y < 1320, limit = tabZone ? 950 : 1040;
    if (j.right > limit || j.left < 40) { bad++; console.log(`${j.f} scene ${j.si} ${j.kind} y=${j.y} [${j.left}..${j.right}] limit ${limit}: "${j.text}"`); }
  }
  let ov = 0;
  for (const e of out.filter(j => j.kind === 'emoji')) for (const j of out.filter(j => j.kind !== 'emoji' && j.f === e.f && j.si === e.si)) {
    const h = j.kind === 'note' ? 70 : 60, r = [j.left, j.y - h / 2, j.right, j.y + h / 2], [a0, b0, a1, b1] = e.emoji;
    if (r[0] < a1 && r[2] > a0 && r[1] < b1 && r[3] > b0) { ov++; console.log(`${e.f} scene ${e.si} emoji ${e.text} at (${Math.round(e.x)},${e.y}) overlaps ${j.kind} "${j.text}" [${j.left}..${j.right}] y=${j.y}`); }
  }
  console.log(`${out.filter(j => j.kind !== 'emoji').length} labels checked, ${bad} too wide, ${ov} emoji overlaps`);
})();
