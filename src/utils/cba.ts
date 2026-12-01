import { CBA_MEASURES, DEFAULT_BASIS, DEP_RATE, type CbaBasis, type CbaMeasure, type MeasureEffect, type CbaCategory, type DepClass } from '../data/cba';

/** Saved per client workspace. */
export interface CbaRow { on: boolean; v: Record<string, number>; capex?: number; kwh?: number; kva?: number; life?: number }
export interface CbaCustom { id: string; name: string; cat: CbaCategory; capex: number; kwh: number; kl: number; om: number; life: number; on: boolean; note?: string; kva?: number; dep?: DepClass }
/** Energy-model runs imported from DesignBuilder / EnergyPlus; each run feeds one measure ('custom' = its own measure). */
export interface CbaModel { baseline?: import('./energyModel').ModelRun; runs: (import('./energyModel').ModelRun & { target: string })[] }
export interface CbaState { basis: CbaBasis; rows: Record<string, CbaRow>; custom: CbaCustom[]; model?: CbaModel; scenarios?: CbaScenario[] }

export const defaultCba = (): CbaState => ({
  basis: { ...DEFAULT_BASIS },
  rows: Object.fromEntries(CBA_MEASURES.map((m) => [m.id, { on: !!m.defaultOn, v: {} }])),
  custom: [],
});

export interface MeasureResult {
  id: string; name: string; cat: CbaCategory; custom?: boolean;
  qty: number | null; qtyUnit: string; capex: number; life: number;
  kwh: number;            // electricity saved, kWh/yr (stand-alone, year 1)
  kva: number; kl: number; om: number; embodiedT: number;
  yr1: number;            // net year-1 saving, ₹
  simple: number;         // simple payback, years (Infinity = never, 0 = immediate)
  discounted: number;     // discounted payback, years (Infinity = not within the period)
  npv: number; irr: number | null; sir: number;
  co2Yr: number;          // tCO2e/yr year 1 (operational)
  co2Life: number;        // tCO2e over the analysis period incl. one-time embodied saving
  costPerT: number | null;// ₹/tCO2e (−NPV ÷ lifetime tCO2e); negative = saves money
  flows: number[];        // net cash flow, year 0..N (₹)
  steps: string[]; effect: MeasureEffect; overridden: boolean;
  dep?: DepClass;          // tax depreciation block
}

const val = (m: CbaMeasure, row: CbaRow | undefined, b: CbaBasis) =>
  Object.fromEntries(m.inputs.map((i) => [i.key, row?.v?.[i.key] ?? i.def(b)]));

export const unitCost = (m: CbaMeasure, b: CbaBasis) => m.cost[b.capexCase];

export function measureCapex(m: CbaMeasure, row: CbaRow | undefined, b: CbaBasis) {
  const k = b.capexMult ?? 1;
  if (row?.capex != null) return { capex: row.capex * k, qty: null as number | null };
  const v = val(m, row, b);
  const qty = m.cost.qty ? (m.cost.qty === 'gfa' ? b.gfa : v[m.cost.qty]) : null;
  return { capex: unitCost(m, b) * (qty ?? 1) * k, qty };
}

/** Year-t (1-based) monetary saving for a set of yearly physical savings. */
function yearSaving(b: CbaBasis, t: number, e: { kwh: number; kva: number; kl: number; om: number; degrade?: number }) {
  const esc = (1 + b.escalation / 100) ** (t - 1), wes = (1 + b.waterEsc / 100) ** (t - 1), inf = (1 + b.cpi / 100) ** (t - 1);
  const deg = (1 - (e.degrade ?? 0) / 100) ** (t - 1);
  const ef = b.gridEF * (1 - b.gridDecline / 100) ** (t - 1);           // tCO2/MWh
  const sm = b.saveMult ?? 1;                                            // sensitivity on physical savings
  const kwh = e.kwh * deg * sm;
  const energy = kwh * b.energyRate * (1 + b.dutyPct / 100) * esc;
  const demand = e.kva * sm * b.demandRate * 12 * esc;
  const water = e.kl * sm * b.waterRate * wes;
  const co2 = kwh * ef / 1000;
  const carbon = co2 * b.carbonPrice * inf;
  return { money: energy + demand + water + carbon - e.om * inf, co2 };
}

/**
 * Net cash flows year 0..N: capex in year 0, like-for-like replacement at end of life, straight-line residual value.
 * After-tax mode (company): savings are taxed at the corporate rate and each outlay earns a written-down-value
 * depreciation tax shield at its block rate (Income-tax Act 2025 s.34), starting the year after it is spent.
 */
function cashFlows(b: CbaBasis, capex: number, life: number, phys: { kwh: number; kva: number; kl: number; om: number; degrade?: number }, depRate = 0) {
  const N = Math.max(1, Math.round(b.years)), L = Math.max(1, Math.round(life));
  const T = b.afterTax ? (b.taxRate ?? 0) / 100 : 0;
  const outlays: { t: number; amt: number }[] = [{ t: 0, amt: capex }];
  const flows = [-capex]; let co2 = 0;
  for (let t = 1; t <= N; t++) {
    const y = yearSaving(b, t, phys);
    let f = y.money * (1 - T); co2 += y.co2;
    if (T && depRate) for (const o of outlays) if (o.amt > 0 && t > o.t) f += T * o.amt * (1 - depRate) ** (t - o.t - 1) * depRate;
    if (t % L === 0 && t < N) { const amt = capex * (1 + b.cpi / 100) ** t; f -= amt; outlays.push({ t, amt }); }   // replacement
    if (t === N) { const used = N % L; if (used) f += capex * (1 + b.cpi / 100) ** (N - used) * (1 - used / L); }   // residual value
    flows.push(f);
  }
  return { flows, co2 };
}

export const npv = (rate: number, flows: number[]) => flows.reduce((a, f, t) => a + f / (1 + rate) ** t, 0);

/** IRR by bisection; null when the flows never change sign, Infinity when it is above 1,000%/yr. */
export function irr(flows: number[]): number | null {
  if (!flows.some((f) => f < 0) || !flows.some((f) => f > 0)) return null;
  let lo = -0.99, hi = 10; const f = (r: number) => npv(r, flows);
  if (f(hi) > 0 && flows[0] < 0) return Infinity;
  if (f(lo) * f(hi) > 0) return null;
  for (let i = 0; i < 200; i++) { const mid = (lo + hi) / 2; if (f(lo) * f(mid) <= 0) hi = mid; else lo = mid; }
  return (lo + hi) / 2;
}

/** Years until cumulative (discounted) cash flow turns positive, interpolated within the year. */
export function payback(flows: number[], rate = 0): number {
  if (flows[0] >= 0) return 0;
  let cum = flows[0];
  for (let t = 1; t < flows.length; t++) {
    const d = flows[t] / (1 + rate) ** t;
    if (cum + d >= 0) return t - 1 + (d > 0 ? -cum / d : 0);
    cum += d;
  }
  return Infinity;
}

function finish(b: CbaBasis, base: Omit<MeasureResult, 'yr1' | 'simple' | 'discounted' | 'npv' | 'irr' | 'sir' | 'co2Yr' | 'co2Life' | 'costPerT' | 'flows'>, degrade?: number): MeasureResult {
  const phys = { kwh: base.kwh, kva: base.kva, kl: base.kl, om: base.om, degrade };
  const { flows, co2 } = cashFlows(b, base.capex, base.life, phys, b.afterTax ? DEP_RATE[base.dep ?? 'plant'] / 100 : 0);
  const r = b.discount / 100;
  const y1 = yearSaving(b, 1, phys);
  const N = npv(r, flows);
  const pvSave = npv(r, [0, ...flows.slice(1)]);
  const co2Life = co2 + base.embodiedT;
  return {
    ...base, flows, yr1: y1.money,
    simple: base.capex <= 0 ? 0 : (b.afterTax ? flows[1] : y1.money) > 0 ? base.capex / (b.afterTax ? flows[1] : y1.money) : Infinity,
    discounted: payback(flows, r), npv: N, irr: irr(flows),
    sir: base.capex > 0 ? pvSave / base.capex : Infinity,
    co2Yr: y1.co2, co2Life, costPerT: co2Life > 0 ? -N / co2Life : null,
  };
}

/** Stand-alone result for one library measure (cooling savings priced at the baseline plant efficiency). */
export function evalMeasure(m: CbaMeasure, row: CbaRow | undefined, b: CbaBasis): MeasureResult {
  const v = val(m, row, b);
  const e = m.calc(b, v);
  const { capex, qty } = measureCapex(m, row, b);
  const trhBase = b.coolingTR * b.eflh;
  const plantKwh = e.plant != null ? trhBase * (b.baseKwhTRh - e.plant) : 0;
  const calcKwh = (e.kwh ?? 0) + (e.trh ?? 0) * b.baseKwhTRh + plantKwh;
  const overridden = row?.kwh != null;
  return finish(b, {
    id: m.id, name: m.name, cat: m.cat, qty, qtyUnit: m.cost.per, capex, life: row?.life ?? m.life, dep: m.dep,
    kwh: overridden ? row!.kwh! : calcKwh, kva: row?.kva ?? e.kva ?? 0, kl: e.kl ?? 0, om: e.om ?? 0, embodiedT: e.embodiedT ?? 0,
    steps: [...e.steps, ...(e.trh ? [`Cooling: ${Math.round(e.trh).toLocaleString('en-IN')} TRh × ${b.baseKwhTRh} kWh/TRh = ${Math.round(e.trh * b.baseKwhTRh).toLocaleString('en-IN')} kWh/yr at the baseline plant`] : []),
      ...(overridden ? [`Overridden with the simulated / measured saving: ${Math.round(row!.kwh!).toLocaleString('en-IN')} kWh/yr`] : [])],
    effect: e, overridden,
  }, e.degrade);
}

export function evalCustom(c: CbaCustom, b: CbaBasis): MeasureResult {
  return finish(b, { id: c.id, name: c.name, cat: c.cat, custom: true, qty: null, qtyUnit: 'lump sum', capex: c.capex * (b.capexMult ?? 1), life: c.life, dep: c.dep ?? 'plant',
    kwh: c.kwh, kva: c.kva ?? 0, kl: c.kl, om: c.om, embodiedT: 0, steps: [c.note || 'Custom measure: values entered by the team (e.g. from the energy model).'], effect: { steps: [] }, overridden: false });
}

export interface PackageResult extends MeasureResult { sumKwh: number; interactionKwh: number; count: number }

/**
 * The selected measures together. Cooling-load reductions are applied first; the best selected plant efficiency then
 * serves the remaining load, so a chiller upgrade is not credited for load already removed by envelope or lighting.
 */
export function evalPackage(s: CbaState): { rows: MeasureResult[]; pkg: PackageResult | null } {
  const b = s.basis;
  const lib = CBA_MEASURES.map((m) => ({ m, r: evalMeasure(m, s.rows[m.id], b), on: !!s.rows[m.id]?.on }));
  const cus = s.custom.map((c) => ({ c, r: evalCustom(c, b), on: c.on }));
  const rows = [...lib.map((x) => x.r), ...cus.map((x) => x.r)];
  const selLib = lib.filter((x) => x.on), selCus = cus.filter((x) => x.on);
  if (!selLib.length && !selCus.length) return { rows, pkg: null };

  // HVAC interaction: load cuts first, then the best plant efficiency serves what is left.
  const trhBase = b.coolingTR * b.eflh;
  let trhCut = 0, plant = b.baseKwhTRh, hvacSum = 0;
  for (const { m, r } of selLib) {
    if (s.rows[m.id]?.kwh != null) continue;           // a simulated value already includes interactions
    const e = r.effect;
    trhCut += e.trh ?? 0;
    hvacSum += (e.trh ?? 0) * b.baseKwhTRh + (e.plant != null ? trhBase * (b.baseKwhTRh - e.plant) : 0);
    if (e.plant != null) plant = Math.min(plant, e.plant);
  }
  const hvacPkg = trhBase * b.baseKwhTRh - Math.max(0, trhBase - trhCut) * plant;
  const corr = hvacPkg - hvacSum;                      // ≤ 0 when measures overlap

  const sel = [...selLib.map((x) => x.r), ...selCus.map((x) => x.r)];
  const sum = (k: 'capex' | 'kwh' | 'kva' | 'kl' | 'om' | 'embodiedT') => sel.reduce((a, x) => a + x[k], 0);
  const N = Math.max(1, Math.round(b.years)), r = b.discount / 100;
  const flows = new Array(N + 1).fill(0) as number[];
  for (const x of sel) x.flows.forEach((f, t) => { flows[t] += f; });
  let co2Corr = 0;
  const T = b.afterTax ? (b.taxRate ?? 0) / 100 : 0;
  for (let t = 1; t <= N; t++) { const y = yearSaving(b, t, { kwh: corr, kva: 0, kl: 0, om: 0 }); flows[t] += y.money * (1 - T); co2Corr += y.co2; }
  // Package incentives (not taxed here; check their tax treatment with the client's adviser).
  flows[0] += b.incentiveUpfront ?? 0;
  for (let t = 1; t <= Math.min(N, b.incentiveYears ?? 0); t++) flows[t] += b.incentiveAnnual ?? 0;
  const capexSum = sum('capex'), kwh = sum('kwh') + corr;
  const capex = capexSum;
  const y1 = sel.reduce((a, x) => a + x.yr1, 0) + yearSaving(b, 1, { kwh: corr, kva: 0, kl: 0, om: 0 }).money + ((b.incentiveYears ?? 0) >= 1 ? b.incentiveAnnual ?? 0 : 0);
  const netCapex = capexSum - (b.incentiveUpfront ?? 0);
  const co2Yr = sel.reduce((a, x) => a + x.co2Yr, 0) + yearSaving(b, 1, { kwh: corr, kva: 0, kl: 0, om: 0 }).co2;
  const co2Life = sel.reduce((a, x) => a + x.co2Life, 0) + co2Corr;
  const N0 = npv(r, flows);
  const life = Math.round(sel.reduce((a, x) => a + x.life * Math.max(x.capex, 1), 0) / Math.max(1, sel.reduce((a, x) => a + Math.max(x.capex, 1), 0)));
  const pkg: PackageResult = {
    id: 'package', name: `Selected package (${sel.length} measures)`, cat: 'Design & process', qty: null, qtyUnit: '', capex, life,
    kwh, kva: sum('kva'), kl: sum('kl'), om: sum('om'), embodiedT: sum('embodiedT'), yr1: y1,
    simple: netCapex <= 0 ? 0 : (b.afterTax ? flows[1] : y1) > 0 ? netCapex / (b.afterTax ? flows[1] : y1) : Infinity, discounted: payback(flows, r), npv: N0, irr: irr(flows),
    sir: capex > 0 ? npv(r, [0, ...flows.slice(1)]) / capex : Infinity,
    co2Yr, co2Life, costPerT: co2Life > 0 ? -N0 / co2Life : null, flows, steps: [], effect: { steps: [] }, overridden: false,
    sumKwh: sum('kwh'), interactionKwh: corr, count: sel.length,
  };
  return { rows, pkg };
}

/* ───────────── scenarios and sensitivity ───────────── */

/** A saved package: which measures are on and their inputs, so options can be compared side by side. */
export interface CbaScenario { id: string; name: string; rows: Record<string, CbaRow>; customOn: Record<string, boolean>; note?: string }

export function scenarioState(s: CbaState, sc: CbaScenario): CbaState {
  return { ...s, rows: sc.rows, custom: s.custom.map((c) => ({ ...c, on: sc.customOn[c.id] ?? false })) };
}
export const snapshot = (s: CbaState, name: string, id: string, note?: string): CbaScenario =>
  ({ id, name, note, rows: JSON.parse(JSON.stringify(s.rows)), customOn: Object.fromEntries(s.custom.map((c) => [c.id, c.on])) });

/** Ready-made packages relative to an ECSBC 2024 baseline. */
export function presetScenarios(s: CbaState): CbaScenario[] {
  const on = (ids: string[], v: Record<string, Record<string, number>> = {}): Record<string, CbaRow> =>
    Object.fromEntries(CBA_MEASURES.map((m) => [m.id, { ...(s.rows[m.id] ?? { v: {} }), on: ids.includes(m.id), v: { ...(s.rows[m.id]?.v ?? {}), ...(v[m.id] ?? {}) } }]));
  const off = Object.fromEntries(s.custom.map((c) => [c.id, false]));
  return [
    { id: 'p-plus', name: 'ECSBC+ package', customOn: off, note: 'LPD 7.6 W/m², roof U 0.20, 5-star chiller plant, VFDs, lighting controls, DGU glazing',
      rows: on(['led', 'ctrl', 'chiller', 'vfd', 'roofins', 'glazing', 'cx'], { led: { lpd: 7.6 }, ctrl: { lpd: 7.6 }, roofins: { u1: 0.20 } }) },
    { id: 'p-super', name: 'Super ECSBC package', customOn: off, note: 'LPD 5.0 W/m², roof U 0.20, 5-star plant, VFDs, heat recovery, BMS, cool roof, DGU, rooftop PV',
      rows: on(['led', 'ctrl', 'chiller', 'vfd', 'hrw', 'bms', 'roofins', 'coolroof', 'glazing', 'pv', 'cx', 'model'], { led: { lpd: 5.0 }, ctrl: { lpd: 5.0 }, roofins: { u1: 0.20 } }) },
    { id: 'p-quick', name: 'Quick wins (payback < 3 years)', customOn: off, note: 'Measures with a stand-alone simple payback under 3 years at current inputs',
      rows: on(evalPackage(s).rows.filter((r) => !r.custom && r.capex > 0 && r.simple < 3).map((r) => r.id)) },
  ];
}

export interface TornadoBar { label: string; low: number; high: number; lowLabel: string; highLabel: string }
/** NPV of the selected package when one assumption moves while the others stay put, widest swing first. */
export function sensitivity(s: CbaState): { base: number; bars: TornadoBar[] } | null {
  const pk = (b: Partial<CbaBasis>) => evalPackage({ ...s, basis: { ...s.basis, ...b } }).pkg?.npv;
  const base = pk({}); if (base == null) return null;
  const B = s.basis;
  const cases: [string, Partial<CbaBasis>, Partial<CbaBasis>, string, string][] = [
    ['Capex', { capexMult: 1.2 }, { capexMult: 0.8 }, '+20%', '−20%'],
    ['Energy and water savings', { saveMult: 0.8 }, { saveMult: 1.2 }, '−20%', '+20%'],
    ['Electricity tariff', { energyRate: B.energyRate * 0.8, demandRate: B.demandRate * 0.8 }, { energyRate: B.energyRate * 1.2, demandRate: B.demandRate * 1.2 }, '−20%', '+20%'],
    ['Tariff escalation', { escalation: B.escalation - 2 }, { escalation: B.escalation + 2 }, `${B.escalation - 2}%/yr`, `${B.escalation + 2}%/yr`],
    ['Discount rate', { discount: B.discount + 2 }, { discount: Math.max(0, B.discount - 2) }, `${B.discount + 2}%`, `${Math.max(0, B.discount - 2)}%`],
    ['Analysis period', { years: Math.max(5, B.years - 5) }, { years: B.years + 5 }, `${Math.max(5, B.years - 5)} yr`, `${B.years + 5} yr`],
  ];
  const bars = cases.map(([label, lo, hi, lowLabel, highLabel]) => ({ label, low: pk(lo) ?? base, high: pk(hi) ?? base, lowLabel, highLabel }))
    .sort((a, b) => Math.abs(b.high - b.low) - Math.abs(a.high - a.low));
  return { base, bars };
}

export const fmtYears = (y: number) => (y === 0 ? 'Immediate' : Number.isFinite(y) ? `${y.toFixed(1)} yr` : '> period');
export const inr = (n: number) => {
  const a = Math.abs(n), s = n < 0 ? '−' : '';
  if (a >= 1e7) return `${s}₹${(a / 1e7).toFixed(2)} cr`;
  if (a >= 1e5) return `${s}₹${(a / 1e5).toFixed(2)} L`;
  return `${s}₹${Math.round(a).toLocaleString('en-IN')}`;
};
