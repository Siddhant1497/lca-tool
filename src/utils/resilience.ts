import type { LCAResults, MaterialEntry, Project, ResilienceState } from '../types/lca';
import { getMaterialById } from '../data/materials';
import {
  HAZARDS, DIMENSIONS, MATERIAL_RESILIENCE, CHECKLIST, bandOf,
  type Band, type Dimension,
} from '../data/resilience';

export interface HazardResult {
  id: string; label: string; short: string; rated: boolean;
  likelihood: number; consequence: number;
  inherent: number; residual: number; reduction: number;
  inherentBand: Band; residualBand: Band; measureCount: number;
}
export interface MaterialRow {
  entryId: string; name: string; component: string; category: string;
  weight: number; scores: Record<Dimension, number>; overall: number;
}
export interface ScenarioRow { label: string; ratio: number; kg: number; perM2: number; pctOfWholeLife: number }

export interface ResilienceSummary {
  hazards: HazardResult[]; ratedCount: number;
  riskScore: number | null;
  materialRows: MaterialRow[]; materialScore: number | null;
  dimensionScores: Record<Dimension, number> | null;
  weakest: MaterialRow[];
  checklistDone: number; checklistTotal: number; checklistScore: number;
  overall: number | null;
  label: 'Strong' | 'Moderate' | 'Needs attention' | 'Not assessed';
  tone: 'acc' | 'warn' | 'err' | 'pri';
  b4Share: number;
  embodiedA1A5: number;
  scenarios: ScenarioRow[];
  actions: string[];
}

const clamp = (v: number, lo = 0, hi = 100) => Math.min(hi, Math.max(lo, v));

/** Residual risk = inherent (likelihood × consequence) reduced by the chosen measures, which combine multiplicatively (cap 75 %). */
export const hazardResults = (r: ResilienceState): HazardResult[] =>
  HAZARDS.map((h) => {
    const inp = r.hazards[h.id];
    const likelihood = inp?.likelihood ?? 0, consequence = inp?.consequence ?? 0;
    const rated = likelihood > 0 && consequence > 0;
    const inherent = rated ? likelihood * consequence : 0;
    const chosen = h.measures.filter((m) => inp?.measures?.includes(m.id));
    const reduction = Math.min(0.75, 1 - chosen.reduce((p, m) => p * (1 - m.effect), 1));
    const residual = inherent * (1 - reduction);
    return {
      id: h.id, label: h.label, short: h.short, rated, likelihood, consequence,
      inherent, residual, reduction,
      inherentBand: bandOf(inherent), residualBand: bandOf(Math.round(residual)), measureCount: chosen.length,
    };
  });

export const computeResilience = (
  r: ResilienceState | undefined, entries: MaterialEntry[], project: Project | null, results: LCAResults | null,
): ResilienceSummary => {
  const state: ResilienceState = r ?? { hazards: {}, checklist: {}, scenarios: [5, 20, 50] };
  const hazards = hazardResults(state);
  const rated = hazards.filter((h) => h.rated);

  // 1 ─ hazard risk (blend of the mean and the worst residual, so one extreme hazard is not averaged away)
  let riskScore: number | null = null;
  if (rated.length) {
    const mean = rated.reduce((a, h) => a + h.residual, 0) / rated.length;
    const max = Math.max(...rated.map((h) => h.residual));
    riskScore = Math.round(clamp(100 * (1 - (0.5 * mean + 0.5 * max) / 25)));
  }

  // 2 ─ material resilience, weighted by each entry's share of whole-life carbon and by the hazards the user rated
  const dimWeight: Record<Dimension, number> = { flood: 0.5, fire: 0.5, heat: 0.5, impact: 0.5, durability: 1 };
  for (const h of rated) {
    const dim = HAZARDS.find((x) => x.id === h.id)?.dimension;
    if (dim) dimWeight[dim] += h.inherent / 25;
  }
  const wSum = DIMENSIONS.reduce((a, d) => a + dimWeight[d], 0);
  const life = project?.lifespan || 60;
  const sig = results ? results.byMaterial.reduce((a, b) => a + Math.abs(b.impacts.GWP), 0) : 0;
  const rows: MaterialRow[] = [];
  if (results && sig > 0) {
    for (const b of results.byMaterial) {
      const entry = entries.find((e) => e.id === b.entryId);
      const mat = entry ? getMaterialById(entry.materialId) : undefined;
      if (!mat) continue;
      const base = MATERIAL_RESILIENCE[mat.category] ?? MATERIAL_RESILIENCE.other;
      const lifeScore = clamp((mat.serviceLife / life) * 100);
      const scores = { ...base, durability: Math.round(0.5 * base.durability + 0.5 * lifeScore) };
      const overall = Math.round(DIMENSIONS.reduce((a, d) => a + dimWeight[d] * scores[d], 0) / wSum);
      rows.push({ entryId: b.entryId, name: b.name, component: b.component, category: mat.category,
        weight: Math.abs(b.impacts.GWP) / sig, scores, overall });
    }
  }
  const materialScore = rows.length ? Math.round(rows.reduce((a, x) => a + x.weight * x.overall, 0)) : null;
  const dimensionScores = rows.length
    ? (Object.fromEntries(DIMENSIONS.map((d) => [d, Math.round(rows.reduce((a, x) => a + x.weight * x.scores[d], 0))])) as Record<Dimension, number>)
    : null;
  const weakest = [...rows].sort((a, b) => (100 - b.overall) * b.weight - (100 - a.overall) * a.weight).slice(0, 5);

  // 3 ─ preparedness checklist
  const checklistTotal = CHECKLIST.length;
  const checklistDone = CHECKLIST.filter((c) => state.checklist[c.id]).length;
  const checklistScore = Math.round((checklistDone / checklistTotal) * 100);

  // overall: 40 % hazard risk, 30 % materials, 30 % preparedness (only the parts that have been filled in)
  const parts: [number, number][] = [];
  if (riskScore != null) parts.push([riskScore, 0.4]);
  if (materialScore != null) parts.push([materialScore, 0.3]);
  if (checklistDone > 0) parts.push([checklistScore, 0.3]);
  const wTot = parts.reduce((a, p) => a + p[1], 0);
  const overall = wTot ? Math.round(parts.reduce((a, p) => a + p[0] * p[1], 0) / wTot) : null;
  const label = overall == null ? 'Not assessed' : overall >= 75 ? 'Strong' : overall >= 55 ? 'Moderate' : 'Needs attention';
  const tone = overall == null ? 'pri' : overall >= 75 ? 'acc' : overall >= 55 ? 'warn' : 'err';

  // stress test: repair carbon if a share of the A1–A5 embodied carbon has to be replaced after an event
  const g = (s: 'A1-A3' | 'A4' | 'A5') => results?.byStage[s]?.GWP ?? 0;
  const embodiedA1A5 = g('A1-A3') + g('A4') + g('A5');
  const whole = results?.total.GWP ?? 0;
  const area = project?.grossFloorArea || 1;
  const names = ['Minor event', 'Moderate event', 'Major event'];
  const scenarios: ScenarioRow[] = state.scenarios.map((ratio, i) => {
    const kg = (embodiedA1A5 * ratio) / 100;
    return { label: names[i], ratio, kg, perM2: kg / area, pctOfWholeLife: whole > 0 ? (kg / whole) * 100 : 0 };
  });
  const b4Share = whole > 0 ? ((results?.byStage.B4?.GWP ?? 0) / whole) * 100 : 0;

  // plain-language next steps
  const actions: string[] = [];
  const unrated = hazards.length - rated.length;
  if (unrated > 0) actions.push(`${unrated} of ${hazards.length} hazards are not rated yet. Rate each one in the Hazard risk tab (site data sources are listed under every hazard).`);
  for (const h of rated.filter((x) => (x.residualBand === 'High' || x.residualBand === 'Extreme'))) {
    actions.push(`${h.label} is still ${h.residualBand.toLowerCase()} risk after measures (score ${h.residual.toFixed(0)}/25). ${h.measureCount === 0 ? 'No measures selected yet.' : 'Add further measures or accept the residual risk explicitly.'}`);
  }
  if (weakest[0] && weakest[0].overall < 60) actions.push(`${weakest[0].name} (${weakest[0].component}) is the weakest high-carbon element (score ${weakest[0].overall}/100). Consider a more robust alternative or protection for that element.`);
  if (b4Share >= 10) actions.push(`Replacements (B4) are ${b4Share.toFixed(0)}% of whole-life carbon. Longer-life products cut both carbon and the number of repair disruptions.`);
  const open = CHECKLIST.filter((c) => !state.checklist[c.id]);
  if (open.length) actions.push(`${open.length} preparedness items are open, for example: "${open[0].text}".`);
  if (!results) actions.push('Add materials to the inventory to get a material-resilience score and the repair-carbon stress test.');

  return { hazards, ratedCount: rated.length, riskScore, materialRows: rows, materialScore, dimensionScores, weakest,
    checklistDone, checklistTotal, checklistScore, overall, label, tone, b4Share, embodiedA1A5, scenarios, actions };
};
