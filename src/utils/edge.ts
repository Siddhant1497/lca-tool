/**
 * EDGE (IFC) certification tracker. Savings come from the EDGE App; this module checks the level, the gap to the
 * next level and the audit evidence per measure. Rules from EDGE Part 1 – Building Certification Guidance (Rev 1):
 *  - EDGE Certified: ≥ 20% savings vs base case in energy, water AND embodied carbon/energy of materials.
 *  - EDGE Advanced: ≥ 40% energy savings, with water and materials still ≥ 20%.
 *  - EDGE Zero Carbon: EDGE Advanced (or equivalent) + remaining operational emissions covered 100% by on-site
 *    renewables, retired RECs for off-site renewables and/or carbon offsets, over a 12-month reporting period;
 *    commercial buildings ≥ 75% occupied over the period. Certificate lasts 4 years if met fully on-site, 2 years otherwise.
 */
import EDGE from '../data/edge.json';

export type EdgeCat = 'Energy' | 'Water' | 'Materials';
export interface EdgeMeasure { id: string; cat: EdgeCat; name: string; intent: string; design: string[]; post: string[] }
export const EDGE_MEASURES = EDGE.measures as EdgeMeasure[];
export const EDGE_META = EDGE.meta;

export type EdgeStage = 'Preliminary' | 'Post-construction';
export type EdgeStatus = 'Not started' | 'Collecting' | 'Ready' | 'Submitted' | 'Auditor query' | 'Accepted';
export const EDGE_STATUSES: EdgeStatus[] = ['Not started', 'Collecting', 'Ready', 'Submitted', 'Auditor query', 'Accepted'];
export const EDGE_TYPOLOGIES = ['Homes', 'Apartments', 'Hospitality', 'Retail', 'Offices', 'Hospitals', 'Education', 'Industrial', 'Mixed use'] as const;

export interface EdgeMeasureState { claimed: boolean; status?: EdgeStatus; design?: boolean[]; post?: boolean[]; owner?: string; note?: string; value?: string }
export interface EdgeProject {
  id: string; name: string; typology: string; stage: EdgeStage; updatedAt: string;
  results: { energy: number | null; water: number | null; materials: number | null };
  zc: { onsitePct: number; offsitePct: number; offsetPct: number; occupancyPct: number; months: number };
  measures: Record<string, EdgeMeasureState>;
}

export type EdgeLevel = 'Not yet' | 'EDGE Certified' | 'EDGE Advanced' | 'EDGE Zero Carbon';

export function edgeLevel(p: EdgeProject): { level: EdgeLevel; gaps: string[]; zc: { ok: boolean; checks: { label: string; ok: boolean }[]; expiry?: string } } {
  const { energy: e, water: w, materials: m } = p.results;
  const gaps: string[] = [];
  const have = e != null && w != null && m != null;
  if (!have) gaps.push('Enter the energy, water and materials savings from the EDGE App.');
  const certified = have && e! >= 20 && w! >= 20 && m! >= 20;
  if (have) for (const [k, v] of [['Energy', e], ['Water', w], ['Materials', m]] as const) if (v! < 20) gaps.push(`${k}: ${(20 - v!).toFixed(1)} percentage points short of 20%.`);
  const advanced = certified && e! >= 40;
  if (certified && !advanced) gaps.push(`Energy: ${(40 - e!).toFixed(1)} percentage points short of 40% for EDGE Advanced.`);
  const cover = p.zc.onsitePct + p.zc.offsitePct + p.zc.offsetPct;
  const commercial = !['Homes', 'Apartments'].includes(p.typology);
  const checks = [
    { label: 'EDGE Advanced (≥ 40% energy, ≥ 20% water and materials)', ok: advanced },
    { label: `Remaining operational emissions covered 100% (now ${Math.round(cover)}%: on-site ${p.zc.onsitePct}%, off-site RECs ${p.zc.offsitePct}%, offsets ${p.zc.offsetPct}%)`, ok: cover >= 100 },
    { label: `12 consecutive months of operational data (now ${p.zc.months})`, ok: p.zc.months >= 12 },
    ...(commercial ? [{ label: `Commercial occupancy ≥ 75% over the period (now ${p.zc.occupancyPct}%)`, ok: p.zc.occupancyPct >= 75 }] : []),
  ];
  const zcOk = checks.every((c) => c.ok);
  return {
    level: zcOk ? 'EDGE Zero Carbon' : advanced ? 'EDGE Advanced' : certified ? 'EDGE Certified' : 'Not yet', gaps,
    zc: { ok: zcOk, checks, expiry: zcOk ? (p.zc.onsitePct >= 100 ? '4 years (met fully on-site)' : '2 years (uses off-site renewables or offsets)') : undefined },
  };
}

/** Evidence progress for the claimed measures at the project's current stage. */
export function edgeProgress(p: EdgeProject) {
  const key = p.stage === 'Preliminary' ? 'design' : 'post';
  const claimed = EDGE_MEASURES.filter((m) => p.measures[m.id]?.claimed);
  let docs = 0, done = 0;
  for (const m of claimed) { const list = m[key]; docs += list.length; const got = p.measures[m.id]?.[key] ?? []; done += list.filter((_, i) => got[i]).length; }
  const byStatus = Object.fromEntries(EDGE_STATUSES.map((s) => [s, claimed.filter((m) => (p.measures[m.id]?.status ?? 'Not started') === s).length])) as Record<EdgeStatus, number>;
  return { claimed: claimed.length, docs, done, pct: docs ? Math.round((done / docs) * 100) : 0, byStatus,
    ready: claimed.filter((m) => { const got = p.measures[m.id]?.[key] ?? []; return m[key].every((_, i) => got[i]); }).length };
}

export const newEdgeProject = (id: string, name: string): EdgeProject => ({
  id, name, typology: 'Offices', stage: 'Preliminary', updatedAt: new Date().toISOString(),
  results: { energy: null, water: null, materials: null },
  zc: { onsitePct: 0, offsitePct: 0, offsetPct: 0, occupancyPct: 0, months: 0 },
  measures: {},
});
