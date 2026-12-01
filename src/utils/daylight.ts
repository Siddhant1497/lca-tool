/**
 * Daylight results check. Imports the per-zone results table (DesignBuilder Radiance, Ladybug/Honeybee, IES VE or any
 * spreadsheet) or a point-grid file, then scores the area-weighted result against a rating system's criterion.
 *
 * Thresholds and their sources:
 *  - ECSBC 2024 §5.2.3 and Table 5.1 (BEE, read from the official PDF): above-grade floor area meeting UDI
 *    (100–2,000 lux at 0.8 m, 8 h/day 07:00–17:00 IST; schools 7 h 07:00–15:00) for 90% of potential daylit time.
 *    Business/Educational 40/50/60%, hotels and healthcare 30/40/50%, resort 45/55/65%, shopping 10/15/20%
 *    for ECSBC / ECSBC+ / Super ECSBC; assembly exempt.
 *  - LEED v4 BD+C EQ Daylight: widely reported figures (LEEDuser/BuildingGreen); the USGBC credit page could not be
 *    read here, so the presets are flagged "verify" and every tier is editable per study.
 *  - IGBC Green New Buildings v3: 110–2,200 lux, clear sky, 21 September 12:00 (IGBC Abridged Reference Guide);
 *    thresholds from project practice, flagged "verify".
 */

export type DlTier = 'official' | 'reported' | 'verify';
export interface DlLevel { min: number; label: string; points?: number }
export interface DlCriterion {
  id: string; system: string; name: string; metric: string; band: string; tier: DlTier; source: string;
  levels: DlLevel[];
  /** Second metric that must stay at or below a cap (LEED ASE). */
  cap?: { metric: string; max: number };
  categories?: Record<string, DlLevel[]>;
}

export const ECSBC_TABLE_5_1: Record<string, [number, number, number] | null> = {
  'Business / Educational': [40, 50, 60],
  'Hotel (no star / star) / Healthcare': [30, 40, 50],
  Resort: [45, 55, 65],
  'Shopping complex': [10, 15, 20],
  Assembly: null,
};

const ecsbcLevels = (v: [number, number, number] | null): DlLevel[] => (v ? [
  { min: v[0], label: 'ECSBC' }, { min: v[1], label: 'ECSBC+' }, { min: v[2], label: 'Super ECSBC' }] : []);

export const DL_CRITERIA: DlCriterion[] = [
  { id: 'ecsbc-udi', system: 'ECSBC 2024', name: '§5.2.3 Daylighting, UDI simulation path', metric: '% of above-grade floor area meeting UDI for 90% of potential daylit time',
    band: '100–2,000 lux at 0.8 m; 8 h/day 07:00–17:00 IST (schools 7 h, 07:00–15:00)', tier: 'official',
    source: 'BEE, Energy Conservation and Sustainable Building Code 2024, §5.2.3 and Table 5.1',
    levels: ecsbcLevels(ECSBC_TABLE_5_1['Business / Educational']),
    categories: Object.fromEntries(Object.entries(ECSBC_TABLE_5_1).map(([k, v]) => [k, ecsbcLevels(v)])) },
  { id: 'leed-v4-sda', system: 'LEED v4 BD+C', name: 'EQ Daylight, Option 1 (sDA and ASE simulation)', metric: 'sDA300/50% (% of regularly occupied floor area)',
    band: 'sDA300/50% per IES LM-83-12; ASE1000,250 ≤ 10%', tier: 'verify',
    source: 'LEED v4 BD+C EQ credit Daylight as reported by LEEDuser / BuildingGreen; confirm in the LEED v4 reference guide',
    levels: [{ min: 55, label: '2 points', points: 2 }, { min: 75, label: '3 points', points: 3 }], cap: { metric: 'ASE1000,250', max: 10 } },
  { id: 'leed-v4-ill', system: 'LEED v4 BD+C', name: 'EQ Daylight, Option 2 (illuminance calculation)', metric: '% of regularly occupied floor area within band at both times',
    band: '300–3,000 lux at 9:00 and 15:00, clear-sky equinox', tier: 'verify',
    source: 'LEED v4 BD+C EQ credit Daylight as reported by LEEDuser / BuildingGreen; confirm in the LEED v4 reference guide',
    levels: [{ min: 75, label: '1 point', points: 1 }, { min: 90, label: '2 points', points: 2 }] },
  { id: 'igbc-nb', system: 'IGBC Green New Buildings v3', name: 'Daylighting', metric: '% of regularly occupied area within band',
    band: '110–2,200 lux, clear sky, 21 September 12:00', tier: 'verify',
    source: 'Lux band per IGBC Abridged Reference Guide; area thresholds from project practice. Confirm credit numbers and points in the current IGBC NB v3 rating system',
    levels: [{ min: 50, label: '50% band (Sustainable Architecture & Design credit)' }, { min: 75, label: '75% band (IEQ Daylighting credit)' }] },
  { id: 'custom', system: 'Custom', name: 'Your own criterion', metric: '% of area meeting your criterion', band: 'As set by you', tier: 'verify',
    source: 'Entered by the consultant', levels: [{ min: 50, label: 'Target' }] },
];
export const criterion = (id: string) => DL_CRITERIA.find((c) => c.id === id) ?? DL_CRITERIA[DL_CRITERIA.length - 1];

export interface DlZone { name: string; area: number; pct: number; cap?: number | null; occupied: boolean; avgLux?: number | null }
export interface DaylightStudy {
  id: string; name: string; criterionId: string; category?: string; levels?: DlLevel[]; zones: DlZone[];
  file?: string; vlt?: string; notes?: string; updatedAt: string;
}

/** Area-weighted result over regularly occupied zones. */
export function scoreStudy(s: DaylightStudy) {
  const c = criterion(s.criterionId);
  const levels: DlLevel[] = (s.levels ?? (s.category ? c.categories?.[s.category] : undefined) ?? c.levels).slice().sort((a, b) => a.min - b.min);
  const occ = s.zones.filter((z) => z.occupied && z.area > 0);
  const area = occ.reduce((a, z) => a + z.area, 0);
  const pct = area ? occ.reduce((a, z) => a + z.area * Math.max(0, Math.min(100, z.pct)), 0) / area : 0;
  const capVals = occ.filter((z) => z.cap != null);
  const capPct = c.cap && capVals.length ? capVals.reduce((a, z) => a + z.area * (z.cap as number), 0) / capVals.reduce((a, z) => a + z.area, 0) : null;
  const capOk = !c.cap || capPct == null || capPct <= c.cap.max;
  const met = capOk ? levels.filter((l) => pct >= l.min - 1e-9) : [];
  const best = met[met.length - 1] ?? null;
  const next = levels.find((l) => pct < l.min - 1e-9) ?? null;
  const exempt = c.id === 'ecsbc-udi' && s.category && c.categories?.[s.category]?.length === 0;
  return {
    criterion: c, levels, area, pct, capPct, capOk, best, exempt: !!exempt,
    points: best?.points ?? 0,
    gapPct: next ? next.min - pct : 0, next,
    /** Extra compliant area needed for the next level, m². */
    gapArea: next ? ((next.min - pct) / 100) * area : 0,
    /** Zones dragging the result down most: largest non-compliant area first. */
    worst: occ.map((z) => ({ ...z, short: z.area * (1 - Math.max(0, Math.min(100, z.pct)) / 100) })).sort((a, b) => b.short - a.short).slice(0, 5),
  };
}

/* ── file import ── */
const num = (s: unknown) => { if (typeof s === 'number') return s; const t = String(s ?? '').replace(/,/g, '').replace(/%$/, '').trim(); return t === '' ? NaN : Number(t); };
export function splitRows(text: string): string[][] {
  const lines = text.replace(/\r/g, '').split('\n').filter((l) => l.trim());
  const sep = lines.some((l) => l.includes('\t')) ? '\t' : lines.filter((l) => l.includes(';')).length > lines.filter((l) => l.includes(',')).length ? ';' : ',';
  return lines.map((l) => { const out: string[] = []; let cur = '', q = false; for (const ch of l) { if (ch === '"') q = !q; else if (ch === sep && !q) { out.push(cur.trim()); cur = ''; } else cur += ch; } out.push(cur.trim()); return out; });
}

export type ColRole = 'zone' | 'area' | 'compliantArea' | 'pct' | 'cap' | 'occupied' | 'avgLux' | 'ignore';
export const ROLE_LABEL: Record<ColRole, string> = { zone: 'Zone / space name', area: 'Floor area (m²)', compliantArea: 'Compliant area (m²)', pct: '% area compliant (sDA, UDI, in band)', cap: 'ASE (%)', occupied: 'Regularly occupied (Y/N)', avgLux: 'Average illuminance (lux)', ignore: 'Ignore' };

/** Guess the role of each column from its header. */
export function guessRoles(head: string[]): ColRole[] {
  const used = new Set<ColRole>();
  const pick = (h: string): ColRole => {
    const x = h.toLowerCase();
    const r: ColRole =
      /\base\b|sunlight exposure/.test(x) ? 'cap'
      : /occupied|regular/.test(x) ? 'occupied'
      : /(area).*(meet|compl|pass|in range|within|daylit|achiev)|(meet|compl|pass|daylit).*area/.test(x) && !/%|percent|fraction/.test(x) ? 'compliantArea'
      : /sda|udi|%|percent|fraction|compl|pass|in range|within/.test(x) ? 'pct'
      : /avg|average|mean/.test(x) && /lux|illum/.test(x) ? 'avgLux'
      : /area/.test(x) ? 'area'
      : /zone|space|room/.test(x) ? 'zone' : 'ignore';
    if (r !== 'ignore' && used.has(r)) return 'ignore';
    used.add(r); return r;
  };
  const roles = head.map(pick);
  // No zone/space/room column: fall back to a name-like one (Name, Block, Level).
  if (!roles.includes('zone')) { const i = head.findIndex((h, j) => roles[j] === 'ignore' && /name|block|level|floor/i.test(h) && !/area/i.test(h)); if (i >= 0) roles[i] = 'zone'; }
  return roles;
}

export function zonesFromTable(rows: string[][], roles: ColRole[]): { zones: DlZone[]; warnings: string[] } {
  const col = (r: ColRole) => roles.indexOf(r);
  const warnings: string[] = [];
  if (col('area') < 0) warnings.push('Choose the floor-area column.');
  if (col('pct') < 0 && col('compliantArea') < 0) warnings.push('Choose the % compliant or the compliant-area column.');
  if (warnings.length) return { zones: [], warnings };
  const zones: DlZone[] = [];
  let skipped = 0;
  for (const r of rows) {
    const name = col('zone') >= 0 ? r[col('zone')] : `Zone ${zones.length + 1}`;
    const area = num(r[col('area')]);
    if (!name || /^total|^sum|^building/i.test(name) || !(area > 0)) { skipped++; continue; }
    let pct = col('pct') >= 0 ? num(r[col('pct')]) : NaN;
    if (!Number.isFinite(pct) && col('compliantArea') >= 0) pct = (num(r[col('compliantArea')]) / area) * 100;
    if (Number.isFinite(pct) && pct > 0 && pct <= 1 && col('pct') >= 0 && rows.every((x) => !(num(x[col('pct')]) > 1))) pct *= 100;   // fractions 0–1
    if (!Number.isFinite(pct)) { skipped++; continue; }
    const occ = col('occupied') >= 0 ? !/^(n|no|false|0|non)/i.test(r[col('occupied')] ?? '') : true;
    const cap = col('cap') >= 0 ? num(r[col('cap')]) : NaN;
    const lux = col('avgLux') >= 0 ? num(r[col('avgLux')]) : NaN;
    zones.push({ name, area, pct: Math.max(0, Math.min(100, pct)), occupied: occ, cap: Number.isFinite(cap) ? (cap <= 1 && cap > 0 && rows.every((x) => !(num(x[col('cap')]) > 1)) ? cap * 100 : cap) : null, avgLux: Number.isFinite(lux) ? lux : null });
  }
  if (skipped) warnings.push(`${skipped} row(s) skipped (totals, blank or non-numeric).`);
  return { zones, warnings };
}

/**
 * Point-grid file (one row per sensor point: x, y[, z], then one or more lux columns, e.g. 9:00 and 15:00).
 * A point passes when every lux column is inside the band. Returns one zone named after the file.
 */
export function zoneFromGrid(rows: string[][], lo: number, hi: number, name: string, cellArea = 1): { zone: DlZone | null; points: number; warnings: string[] } {
  const data = rows.filter((r) => r.length >= 3 && r.every((c) => Number.isFinite(num(c))));
  if (data.length < 4) return { zone: null, points: 0, warnings: ['No point grid found: expected rows of x, y, (z,) lux values.'] };
  const w = data[0].length;
  const luxCols = w >= 4 ? [...Array(w - 3).keys()].map((i) => i + 3) : [2];
  const pass = data.filter((r) => luxCols.every((c) => num(r[c]) >= lo && num(r[c]) <= hi)).length;
  return { zone: { name, area: data.length * cellArea, pct: (pass / data.length) * 100, occupied: true, avgLux: data.reduce((a, r) => a + num(r[luxCols[0]]), 0) / data.length }, points: data.length,
    warnings: [`${data.length} points read; ${luxCols.length} lux column(s) checked against ${lo}–${hi} lux. Floor area assumes ${cellArea} m² per point; edit it to the zone's real area.`] };
}

export const newStudy = (id: string, name: string, criterionId = 'ecsbc-udi'): DaylightStudy => ({ id, name, criterionId, category: criterionId === 'ecsbc-udi' ? 'Business / Educational' : undefined, zones: [], updatedAt: new Date().toISOString() });
