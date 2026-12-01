/**
 * Read annual results from DesignBuilder / EnergyPlus so cost–benefit savings come from the model.
 *
 * Supported:
 *  - EnergyPlus tabular HTML report (eplustbl.htm / DesignBuilder "tabular" output): the "End Uses" table of the
 *    Annual Building Utility Performance Summary, "Building Area" and "Demand End Use Components Summary".
 *  - CSV exports (DesignBuilder results grid or EnergyPlus meter CSV): every column whose header carries an energy
 *    unit is summed over the rows (annual or monthly data).
 * Units handled: kWh, MWh, Wh, J, kJ, MJ, GJ, kBtu.
 */

export type EndUse = 'Heating' | 'Cooling' | 'Interior Lighting' | 'Exterior Lighting' | 'Interior Equipment' | 'Exterior Equipment'
  | 'Fans' | 'Pumps' | 'Heat Rejection' | 'Humidification' | 'Heat Recovery' | 'Water Systems' | 'Refrigeration' | 'Generators' | 'Other';
export const END_USES: EndUse[] = ['Heating', 'Cooling', 'Interior Lighting', 'Exterior Lighting', 'Interior Equipment', 'Exterior Equipment',
  'Fans', 'Pumps', 'Heat Rejection', 'Humidification', 'Heat Recovery', 'Water Systems', 'Refrigeration', 'Generators', 'Other'];

export interface ModelRun {
  id: string; name: string; file: string; format: 'EnergyPlus HTML' | 'CSV';
  electricity: Partial<Record<EndUse, number>>;   // kWh/yr by end use
  totalKwh: number;                               // electricity, kWh/yr
  otherFuelsKwh: number;                          // non-electric fuels and district energy, kWh/yr
  peakKw?: number; areaM2?: number;
  notes: string[];
}

const TO_KWH: Record<string, number> = { kwh: 1, mwh: 1000, wh: 0.001, j: 1 / 3.6e6, kj: 1 / 3600, mj: 1 / 3.6, gj: 1000 / 3.6, kbtu: 0.29307107, mmbtu: 293.07107 };
const unitOf = (h: string) => { const m = h.match(/[[(]\s*(kWh|MWh|Wh|J|kJ|MJ|GJ|kBtu|MMBtu)\s*[\])]/i); return m ? m[1].toLowerCase() : null; };
const num = (s: string) => { const v = Number(String(s).replace(/,/g, '').trim()); return Number.isFinite(v) ? v : 0; };
const strip = (s: string) => s.replace(/<[^>]*>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/\s+/g, ' ').trim();

/** Rows of the first <table> after a heading that matches `title` (works without a DOM, so it runs in tests too). */
function tableAfter(html: string, title: RegExp, from = 0): string[][] | null {
  const rest = html.slice(from);
  const m = rest.match(title); if (!m || m.index == null) return null;
  const start = rest.indexOf('<table', m.index); if (start < 0) return null;
  const end = rest.indexOf('</table>', start); if (end < 0) return null;
  const t = rest.slice(start, end);
  return [...t.matchAll(/<tr[^>]*>([\s\S]*?)<\/tr>/gi)].map((r) => [...r[1].matchAll(/<t[dh][^>]*>([\s\S]*?)<\/t[dh]>/gi)].map((c) => strip(c[1])));
}

const canon = (label: string): EndUse => {
  const l = label.toLowerCase();
  if (/exterior light/.test(l)) return 'Exterior Lighting';
  if (/light/.test(l)) return 'Interior Lighting';
  if (/exterior equip/.test(l)) return 'Exterior Equipment';
  if (/interior equip|room electricity|equipment|plug|receptacle/.test(l)) return 'Interior Equipment';
  if (/heat rejection|cooling tower|tower/.test(l)) return 'Heat Rejection';
  if (/heat recovery/.test(l)) return 'Heat Recovery';
  if (/cool|chiller|dx/.test(l)) return 'Cooling';
  if (/heat/.test(l)) return 'Heating';
  if (/fan/.test(l)) return 'Fans';
  if (/pump/.test(l)) return 'Pumps';
  if (/humidif/.test(l)) return 'Humidification';
  if (/water system|dhw|hot water/.test(l)) return 'Water Systems';
  if (/refrig/.test(l)) return 'Refrigeration';
  if (/generator/.test(l)) return 'Generators';
  return 'Other';
};

export function parseEnergyPlusHtml(html: string, name: string, file: string, id: string): ModelRun {
  const notes: string[] = [];
  const abups = html.search(/Annual Building Utility Performance Summary/i);
  const rows = tableAfter(html, /<b>\s*End Uses\s*<\/b>/i, Math.max(0, abups));
  if (!rows || rows.length < 3) throw new Error('No "End Uses" table found. Export the EnergyPlus tabular report (HTML) from DesignBuilder.');
  const head = rows[0];
  const eCol = head.findIndex((h) => /^electricity/i.test(h));
  if (eCol < 0) throw new Error('The End Uses table has no Electricity column.');
  const eMul = TO_KWH[unitOf(head[eCol]) ?? 'gj'];
  if (!unitOf(head[eCol])) notes.push('Electricity unit not stated; assumed GJ (EnergyPlus default).');
  const fuelCols = head.map((h, i) => ({ h, i })).filter(({ h, i }) => i > 0 && i !== eCol && unitOf(h) && !/water/i.test(h));
  const electricity: Partial<Record<EndUse, number>> = {};
  let total = 0, other = 0;
  for (const r of rows.slice(1)) {
    const label = r[0] ?? '';
    if (!label) continue;
    if (/^total end uses/i.test(label)) { total = num(r[eCol]) * eMul; other = fuelCols.reduce((a, f) => a + num(r[f.i]) * TO_KWH[unitOf(f.h)!], 0); continue; }
    const v = num(r[eCol]) * eMul;
    if (v) { const k = canon(label); electricity[k] = (electricity[k] ?? 0) + v; }
  }
  if (!total) total = Object.values(electricity).reduce((a, b) => a + (b ?? 0), 0);

  let areaM2: number | undefined;
  const area = tableAfter(html, /<b>\s*Building Area\s*<\/b>/i, Math.max(0, abups));
  const ab = area?.find((r) => /total building area/i.test(r[0] ?? ''));
  if (ab) { const isFt = /ft2|ft²/i.test(area![0].join(' ')); areaM2 = num(ab[1]) * (isFt ? 0.092903 : 1); }

  let peakKw: number | undefined;
  const dIdx = html.search(/Demand End Use Components Summary/i);
  if (dIdx >= 0) {
    const d = tableAfter(html, /<b>\s*End Uses\s*<\/b>/i, dIdx);
    if (d && d.length > 2) {
      const c = d[0].findIndex((h) => /^electricity/i.test(h));
      const tr = d.find((r) => /^total end uses/i.test(r[0] ?? ''));
      if (c >= 0 && tr) { const u = d[0][c]; peakKw = num(tr[c]) * (/\[\s*kW\s*\]/i.test(u) ? 1 : /\[\s*W\s*\]/i.test(u) ? 0.001 : /kBtuh/i.test(u) ? 0.29307107 : 0.001); }
    }
  }
  return { id, name, file, format: 'EnergyPlus HTML', electricity, totalKwh: total, otherFuelsKwh: other, peakKw, areaM2, notes };
}

/** Minimal CSV splitter that honours quoted fields. */
export function splitCsv(text: string): string[][] {
  const out: string[][] = []; let row: string[] = [], cell = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (q) { if (ch === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += ch; continue; }
    if (ch === '"') q = true; else if (ch === ',') { row.push(cell); cell = ''; } else if (ch === '\n' || ch === '\r') { if (ch === '\r' && text[i + 1] === '\n') i++; row.push(cell); out.push(row); row = []; cell = ''; } else cell += ch;
  }
  if (cell || row.length) { row.push(cell); out.push(row); }
  return out.filter((r) => r.some((c) => c.trim() !== ''));
}

export function parseResultsCsv(text: string, name: string, file: string, id: string): ModelRun {
  const rows = splitCsv(text);
  const hi = rows.findIndex((r) => r.some((c) => unitOf(c)));
  if (hi < 0) throw new Error('No energy columns found. Columns need a unit in the header, e.g. "Lighting (kWh)".');
  const head = rows[hi], data = rows.slice(hi + 1);
  const cols = head.map((h, i) => ({ h: h.trim(), i, u: unitOf(h) })).filter((c) => c.u);
  const sums = cols.map((c) => ({ ...c, kwh: data.reduce((a, r) => a + num(r[c.i] ?? '') * TO_KWH[c.u!], 0) }));
  const isTotal = (h: string) => /^(total\s+)?electricity(\s*:?\s*facility)?\s*[[(]|electricity:facility|^total electricity/i.test(h);
  const isElec = (h: string) => /electric|lighting|fans?\b|pumps?\b|heat rejection|chiller|room electricity|equipment/i.test(h) && !/gas|fuel|oil|coal|district|diesel|lpg|propane/i.test(h);
  const notes: string[] = [];
  const electricity: Partial<Record<EndUse, number>> = {};
  let other = 0;
  const totalCol = sums.find((c) => isTotal(c.h));
  for (const c of sums) {
    if (c === totalCol) continue;
    if (isElec(c.h)) { const k = canon(c.h); electricity[k] = (electricity[k] ?? 0) + c.kwh; }
    else if (/gas|fuel|oil|coal|district|diesel|lpg|propane/i.test(c.h)) other += c.kwh;
    else notes.push(`Ignored column "${c.h}" (not identified as electricity or fuel).`);
  }
  const sumEnd = Object.values(electricity).reduce((a, b) => a + (b ?? 0), 0);
  const totalKwh = totalCol ? totalCol.kwh : sumEnd;
  if (totalCol && sumEnd && Math.abs(sumEnd - totalCol.kwh) / totalCol.kwh > 0.02) notes.push(`End uses add up to ${Math.round(sumEnd).toLocaleString('en-IN')} kWh but the total column says ${Math.round(totalCol.kwh).toLocaleString('en-IN')} kWh; the total column is used.`);
  notes.push(`${data.length} data row${data.length === 1 ? '' : 's'} summed.`);
  return { id, name, file, format: 'CSV', electricity, totalKwh, otherFuelsKwh: other, notes };
}

export function parseModelFile(text: string, file: string, name: string, id: string): ModelRun {
  return /<html|<table/i.test(text.slice(0, 5000)) || /\.html?$/i.test(file) ? parseEnergyPlusHtml(text, name, file, id) : parseResultsCsv(text, name, file, id);
}

/** Saving of a run against the baseline, by end use and in total (positive = saves energy). */
export function compareRuns(base: ModelRun, run: ModelRun) {
  const byUse = END_USES.map((u) => ({ use: u, base: base.electricity[u] ?? 0, run: run.electricity[u] ?? 0 }))
    .filter((r) => r.base || r.run).map((r) => ({ ...r, saving: r.base - r.run }));
  return { byUse, kwh: base.totalKwh - run.totalKwh, pct: base.totalKwh ? (base.totalKwh - run.totalKwh) / base.totalKwh : 0,
    peakKw: base.peakKw != null && run.peakKw != null ? base.peakKw - run.peakKw : undefined };
}
