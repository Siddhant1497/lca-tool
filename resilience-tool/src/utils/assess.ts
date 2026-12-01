import type { AppData, HazardState, Study } from '../types';
import { HAZARDS, bandOf, STATUS_CREDIT, type Band, type HazardDef } from '../data/hazards';
import { SYSTEMS } from '../data/frameworks';
import { kindById, levelLabel } from '../data/studies';

export const blankHazard = (): HazardState => ({ now: 0, future: 0, impact: 0, measures: {}, notes: '' });

export interface Evidence { studyId: string; title: string; kind: string; level: number; label: string }
export interface HazardRow {
  def: HazardDef; st: HazardState; assessed: boolean;
  inherentNow: number; inherentFuture: number; reduction: number; residual: number;
  bandNow: Band; bandFuture: Band; bandResidual: Band;
  evidence: Evidence[]; maxEvidence: number;
  /** study level minus your future likelihood; null if either is missing */
  gap: number | null; measuresChosen: number;
}
export interface SystemProgress { id: string; label: string; done: number; applicable: number; total: number; pct: number | null }

export interface Summary {
  rows: HazardRow[]; assessed: number;
  highFuture: number; highResidual: number;
  evidenceCovered: number;
  priorities: HazardRow[];            // highest residual first
  gaps: HazardRow[];                  // High/Extreme future risk with no measure selected
  discrepancies: HazardRow[];         // your rating differs from the studies by 2 or more levels
  systems: SystemProgress[]; overallReadiness: number | null;
  indices: Study[];
  measureTotals: Record<'planned' | 'designed' | 'implemented', number>;
}

export const evidenceFor = (studies: Study[], hazardId: string): Evidence[] =>
  studies.flatMap((s) => {
    const kind = kindById(s.kind); const level = s.levels[hazardId] ?? 0;
    if (!kind || kind.scale === 'index' || !level) return [];
    return [{ studyId: s.id, title: s.title, kind: s.kind, level, label: levelLabel(kind.scale, level) }];
  });

/** Residual risk = future inherent score reduced by the measures; each measure counts by how far it has been delivered. */
export const hazardRow = (def: HazardDef, st: HazardState, studies: Study[]): HazardRow => {
  const assessed = st.now > 0 && st.future > 0 && st.impact > 0;
  const inherentNow = assessed ? st.now * st.impact : 0;
  const inherentFuture = assessed ? st.future * st.impact : 0;
  const reduction = Math.min(0.75, 1 - def.measures.reduce((p, m) => p * (1 - m.effect * STATUS_CREDIT[st.measures[m.id] ?? 'none']), 1));
  const residual = inherentFuture * (1 - reduction);
  const evidence = evidenceFor(studies, def.id);
  const maxEvidence = evidence.reduce((a, e) => Math.max(a, e.level), 0);
  return {
    def, st, assessed, inherentNow, inherentFuture, reduction, residual,
    bandNow: bandOf(inherentNow), bandFuture: bandOf(inherentFuture), bandResidual: bandOf(Math.round(residual)),
    evidence, maxEvidence, gap: assessed && maxEvidence ? maxEvidence - st.future : null,
    measuresChosen: def.measures.filter((m) => (st.measures[m.id] ?? 'none') !== 'none').length,
  };
};

export const assess = (d: AppData): Summary => {
  const rows = HAZARDS.map((h) => hazardRow(h, d.hazards[h.id] ?? blankHazard(), d.studies));
  const done = rows.filter((r) => r.assessed);
  const high = (b: Band) => b === 'High' || b === 'Extreme';

  const systems: SystemProgress[] = SYSTEMS.map((s) => {
    const sts = s.items.map((i) => d.items[i.id]?.status ?? 'todo');
    const applicable = sts.filter((x) => x !== 'na').length;
    const done = sts.filter((x) => x === 'done').length;
    return { id: s.id, label: s.label, done, applicable, total: sts.length, pct: applicable ? Math.round((done / applicable) * 100) : null };
  });
  const customSystems = [...new Set(d.custom.map((c) => c.system))].map((name) => {
    const sts = d.custom.filter((c) => c.system === name).map((c) => d.items[c.id]?.status ?? 'todo');
    const applicable = sts.filter((x) => x !== 'na').length; const done = sts.filter((x) => x === 'done').length;
    return { id: `custom:${name}`, label: name, done, applicable, total: sts.length, pct: applicable ? Math.round((done / applicable) * 100) : null };
  });
  const allSys = [...systems, ...customSystems];
  const pcts = allSys.filter((s) => s.pct != null).map((s) => s.pct as number);

  const totals = { planned: 0, designed: 0, implemented: 0 };
  for (const r of rows) for (const m of r.def.measures) { const s = r.st.measures[m.id] ?? 'none'; if (s !== 'none') totals[s]++; }

  return {
    rows, assessed: done.length,
    highFuture: done.filter((r) => high(r.bandFuture)).length,
    highResidual: done.filter((r) => high(r.bandResidual)).length,
    evidenceCovered: done.filter((r) => r.evidence.length > 0).length,
    priorities: [...done].sort((a, b) => b.residual - a.residual),
    gaps: done.filter((r) => high(r.bandFuture) && r.measuresChosen === 0),
    discrepancies: done.filter((r) => r.gap != null && Math.abs(r.gap) >= 2),
    systems: allSys, overallReadiness: pcts.length ? Math.round(pcts.reduce((a, b) => a + b, 0) / pcts.length) : null,
    indices: d.studies.filter((s) => kindById(s.kind)?.scale === 'index'),
    measureTotals: totals,
  };
};
