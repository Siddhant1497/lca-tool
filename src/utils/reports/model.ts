/**
 * Client report content, independent of the file format. Builders turn workspace data into headed sections of
 * bullets and tables; reports/docx.ts renders them to Word in the house style. Every paragraph is a bullet
 * (house style), numbering is used only for headings.
 */
import type { HubState } from '../../types/hub';
import { S3_CATEGORIES } from '../../types/hub';
import { total, s12, s2, intensities, disclosures, fmt, s3Rows, hasS3Cats, atRisk, onTrack } from '../hub';
import { scopeGaps, phaseOf } from '../strategy';
import { evalPackage, sensitivity, presetScenarios, scenarioState, fmtYears, type CbaState } from '../cba';
import { CBA_SOURCES, TARIFF_PRESETS, USE_LABEL } from '../../data/cba';
import { edgeLevel, edgeProgress } from '../edge';
import { scoreStudy } from '../daylight';
import type { DocSummary } from '../docsProgress';

export type Block =
  | { kind: 'bullets'; items: string[] }
  | { kind: 'table'; head: string[]; rows: (string | number)[][]; align?: ('l' | 'r')[]; note?: string };
export interface Section { title: string; level: 1 | 2 | 3; blocks: Block[] }
export interface ReportDoc { id: string; title: string; subtitle: string; client: string; sections: Section[] }

const n0 = (v: number) => fmt(Math.round(v));
const rs = (v: number) => { const a = Math.abs(v), s = v < 0 ? '−' : ''; return a >= 1e7 ? `${s}₹${(a / 1e7).toFixed(2)} crore` : a >= 1e5 ? `${s}₹${(a / 1e5).toFixed(2)} lakh` : `${s}₹${Math.round(a).toLocaleString('en-IN')}`; };
const lakh = (v: number) => (v / 1e5).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const yrs = (y: number) => (y === 0 ? '0' : Number.isFinite(y) ? y.toFixed(1) : '> period');
const pct = (v: number) => `${v >= 0 ? '' : '−'}${Math.abs(v).toFixed(1)}%`;
const B = (...items: (string | false | null | undefined)[]): Block => ({ kind: 'bullets', items: items.filter(Boolean) as string[] });
const sec = (title: string, level: 1 | 2 | 3, ...blocks: Block[]): Section => ({ title, level, blocks });

/* ───────────── GHG inventory and disclosures ───────────── */
export function ghgReport(hub: HubState, client: string): ReportDoc | null {
  if (!hub.ghg.length) return null;
  const S = hub.settings, m = S.s2Method, g = hub.ghg, L = g[g.length - 1], P = g.length > 1 ? g[g.length - 2] : null, base = g[0];
  const t = total(L, m), ints = intensities(g, S), it = ints[ints.length - 1];
  const yoy = P ? ((t - total(P, m)) / total(P, m)) * 100 : null;
  const vsBase = ((s12(L, m) - s12(base, m)) / s12(base, m)) * 100;
  const method = m === 'market' ? 'market-based' : 'location-based';
  const sections: Section[] = [
    sec('Summary', 1, B(
      `Total emissions in ${L.year} were ${n0(t)} tCO₂e (Scope 2 ${method}).`,
      yoy != null && `That is ${yoy <= 0 ? 'a fall' : 'a rise'} of ${Math.abs(yoy).toFixed(1)}% on ${P!.year}.`,
      `Scope 1 was ${n0(L.scope1)} tCO₂e, Scope 2 ${n0(s2(L, m))} tCO₂e and Scope 3 ${n0(L.scope3)} tCO₂e (${((L.scope3 / t) * 100).toFixed(0)}% of the total).`,
      base.year !== L.year && `Scope 1 and 2 together are ${pct(vsBase)} against the ${base.year} base year.`,
      it.perM2 != null && `Scope 1 and 2 intensity was ${it.perM2.toFixed(1)} kgCO₂e per m² of floor area.`,
      it.perFte != null && `Per employee it was ${it.perFte.toFixed(2)} tCO₂e.`,
    )),
    sec('Inventory', 1,
      { kind: 'table', head: ['Year', 'Scope 1', 'Scope 2 (location)', 'Scope 2 (market)', 'Scope 3', `Total (${method})`], align: ['l', 'r', 'r', 'r', 'r', 'r'],
        rows: g.map((y) => [y.year, n0(y.scope1), n0(y.scope2), y.scope2m != null ? n0(y.scope2m) : '—', n0(y.scope3), n0(total(y, m))]), note: 'All figures in tCO₂e.' }),
  ];
  if (hasS3Cats(L)) sections.push(sec(`Scope 3 by category, ${L.year}`, 2,
    { kind: 'table', head: ['Category', 'tCO₂e', 'Share of Scope 3'], align: ['l', 'r', 'r'],
      rows: s3Rows(L).sort((a, b) => b.value - a.value).map((c) => [`${c.n}. ${S3_CATEGORIES.find((x) => x.n === c.n)!.name}`, n0(c.value), `${((c.value / L.scope3) * 100).toFixed(1)}%`]) }));
  if (ints.some((x) => x.perM2 != null || x.perFte != null)) sections.push(sec('Intensity', 2,
    { kind: 'table', head: ['Year', 'kgCO₂e per m²', 'tCO₂e per FTE', `tCO₂e per ${S.revenueUnit}`], align: ['l', 'r', 'r', 'r'],
      rows: ints.map((x, i) => [g[i].year, x.perM2 != null ? x.perM2.toFixed(1) : '—', x.perFte != null ? x.perFte.toFixed(2) : '—', x.perRev != null ? x.perRev.toFixed(2) : '—']), note: 'Scope 1 and 2 only.' }));
  sections.push(sec('Method', 1, B(
    'The inventory follows the GHG Protocol Corporate Standard and the Scope 3 Standard.',
    `Scope 2 is reported both location-based and, where contractual instruments exist, market-based; totals here use the ${method} figure.`,
    `The base year is ${base.year}, the earliest year in the inventory.`,
    hub.factors.length ? `${hub.factors.length} emission factors were used; each is listed below with its source and edition.` : 'Emission factors and their sources should be listed in an annex.',
  )));
  if (hub.factors.length) sections.push(sec('Emission factors', 2,
    { kind: 'table', head: ['Factor', 'Scope', 'kgCO₂e per unit', 'Unit', 'Source'], align: ['l', 'l', 'r', 'l', 'l'],
      rows: hub.factors.map((f) => [f.name, `Scope ${f.scope}`, f.kgPerUnit < 0.01 ? f.kgPerUnit.toExponential(3) : f.kgPerUnit.toFixed(4), f.unit, [f.pack, f.ref].filter(Boolean).join(', ') || f.source]) }));
  const frameworks = disclosures(g, S, L.year);
  if (frameworks.length) {
    sections.push(sec('Disclosure tables', 1, B(`Values for ${L.year}, with ${P ? P.year : 'no'} comparatives. Status shows whether each line can be reported as is.`)));
    for (const f of frameworks) sections.push(sec(f.name, 2,
      { kind: 'table', head: ['Reference', 'Disclosure', String(L.year), P ? String(P.year) : 'Previous', 'Unit', 'Status'], align: ['l', 'l', 'r', 'r', 'l', 'l'],
        rows: f.lines.map((l) => [l.ref, l.item, l.value, l.prev ?? '—', l.unit, l.status === 'ok' ? 'Available' : l.status === 'partial' ? 'Partial' : 'Missing']) }));
  }
  return { id: 'ghg', title: 'GHG inventory and disclosures', subtitle: `Reporting year ${L.year}`, client, sections };
}

/* ───────────── decarbonisation strategy ───────────── */
export function strategyReport(hub: HubState, client: string): ReportDoc | null {
  if (!hub.ghg.length) return null;
  const S = hub.settings, L = hub.ghg[hub.ghg.length - 1], gaps = scopeGaps(hub.ghg, hub.levers, S);
  const open = hub.levers.filter((l) => l.status !== 'Implemented');
  return { id: 'strategy', title: 'Decarbonisation strategy', subtitle: `Targets to ${S.targetYear} and net zero by ${S.netZeroYear}`, client, sections: [
    sec('Targets', 1, B(
      `Near-term target for ${S.targetYear}: cut Scope 1 and 2 by ${S.annualPct}% a year and Scope 3 by ${S.s3Pct}% a year, both linear from the base year.`,
      `Long-term target: a ${S.nzPct}% reduction across all scopes by ${S.netZeroYear}, with residual emissions neutralised by permanent removals.`,
      'These rates follow the SBTi criteria for 1.5 °C (Scope 1 and 2) and well-below 2 °C (Scope 3); check them against the criteria version in force when the targets are submitted.',
    )),
    sec('Gap to target', 1, { kind: 'table', head: ['Scope', 'Base', 'Latest', `Target ${S.targetYear}`, 'Still to cut', 'Covered by planned levers'], align: ['l', 'r', 'r', 'r', 'r', 'r'],
      rows: gaps.map((x) => [x.label, n0(x.base), n0(x.latest), n0(x.target), n0(x.cut), `${Math.round(x.coverage)}%`]), note: 'All figures in tCO₂e.' }),
    sec('Roadmap', 1, open.length
      ? { kind: 'table', head: ['Phase', 'Lever', 'Scope', 'tCO₂e/yr', 'Delivery', '₹/tCO₂e', 'Status'], align: ['l', 'l', 'l', 'r', 'r', 'r', 'l'],
          rows: open.sort((a, b) => (a.year ?? 9999) - (b.year ?? 9999)).map((l) => [phaseOf(l, L.year), l.name, `Scope ${l.scope}`, n0(l.abatement), l.year ? String(l.year) : 'Not set', l.costPerT != null ? n0(l.costPerT) : '—', l.status]),
          note: 'Negative cost per tonne means the lever saves money over its life.' }
      : B('No open levers yet. Add measures from the strategy or cost–benefit pages.')),
  ] };
}

/* ───────────── cost–benefit ───────────── */
export function cbaReport(cba: CbaState | undefined, client: string): ReportDoc | null {
  if (!cba) return null;
  const { rows, pkg } = evalPackage(cba); if (!pkg) return null;
  const b = cba.basis, sel = rows.filter((r) => (cba.rows[r.id]?.on ?? cba.custom.find((c) => c.id === r.id)?.on));
  const tariff = TARIFF_PRESETS.find((t) => t.id === b.tariffPreset);
  const tor = sensitivity(cba);
  const scen = presetScenarios(cba).map((sc) => ({ sc, p: evalPackage(scenarioState(cba, sc)).pkg })).filter((x) => x.p);
  const usedSrc = new Set<string>(['merc', 'beecool', 'cea', 'ecbc', ...(tariff ? [tariff.source] : [])]);
  const best = [...sel].filter((r) => r.capex > 0 && Number.isFinite(r.simple)).sort((a, c) => a.simple - c.simple).slice(0, 3);
  return { id: 'cba', title: 'Cost–benefit analysis', subtitle: b.name, client, sections: [
    sec('Summary', 1, B(
      `The ${pkg.count} selected measures cost ${rs(pkg.capex)} and save ${rs(pkg.yr1)} in the first year (${n0(pkg.kwh)} kWh of electricity${pkg.kl ? ` and ${n0(pkg.kl)} kL of water` : ''}).`,
      `Simple payback is ${fmtYears(pkg.simple)}; discounted at ${b.discount}%, it is ${fmtYears(pkg.discounted)}.`,
      `Over ${b.years} years the package has a net present value of ${rs(pkg.npv)}${pkg.irr != null && Number.isFinite(pkg.irr) ? ` and an internal rate of return of ${(pkg.irr * 100).toFixed(1)}%` : ''}.`,
      `It avoids ${n0(pkg.co2Yr)} tCO₂e in the first year and ${n0(pkg.co2Life)} tCO₂e over the period${pkg.embodiedT ? `, including ${n0(pkg.embodiedT)} tCO₂e of embodied carbon` : ''}.`,
      best.length > 0 && `The quickest paybacks are ${best.map((r) => `${r.name} (${fmtYears(r.simple)})`).join(', ')}.`,
      pkg.interactionKwh < -1 && `Savings are not simply added: the cooling plant serves a smaller load once envelope and lighting measures are in, which removes ${n0(-pkg.interactionKwh)} kWh a year of double counting.`,
      b.afterTax && `Cash flows are after tax at ${b.taxRate}%, with depreciation by block under the Income-tax Act 2025.`,
    )),
    sec('Assumptions', 1, { kind: 'table', head: ['Item', 'Value'], rows: [
      ['Building', `${n0(b.gfa)} m², ${USE_LABEL[b.use].split(' (')[0].toLowerCase()}`],
      ['Baseline electricity', `${n0(b.annualKwh)} kWh a year (${(b.annualKwh / b.gfa).toFixed(0)} kWh/m²)`],
      ['Cooling', `${n0(b.coolingTR)} TR, ${n0(b.eflh)} full-load hours, ${b.baseKwhTRh} kWh/TRh baseline system`],
      ['Tariff', `${tariff?.label ?? 'Custom'}: ₹${b.energyRate.toFixed(2)}/kWh and ₹${n0(b.demandRate)}/kVA a month, rising ${b.escalation}% a year`],
      ['Water', `₹${n0(b.waterRate)}/kL, rising ${b.waterEsc}% a year`],
      ['Finance', `${b.discount}% discount rate, ${b.cpi}% O&M inflation, ${b.years}-year period, ${b.capexCase} capex case`],
      ['Grid emission factor', `${b.gridEF} tCO₂/MWh (CEA), falling ${b.gridDecline}% a year`],
      ...(b.incentiveUpfront || b.incentiveAnnual ? [['Incentives', `${rs(b.incentiveUpfront)} upfront, ${rs(b.incentiveAnnual)} a year for ${b.incentiveYears} years`]] : []),
    ] }),
    sec('Measures', 1, { kind: 'table', head: ['Measure', 'Capex (₹\u00A0lakh)', 'Saving yr\u00A01 (₹\u00A0lakh)', 'MWh/yr', 'Payback (years)', 'NPV (₹\u00A0lakh)', 'tCO₂e/yr'], align: ['l', 'r', 'r', 'r', 'r', 'r', 'r'],
      rows: [...sel.map((r) => [r.name, lakh(r.capex), lakh(r.yr1), (r.kwh / 1000).toFixed(1), yrs(r.simple), lakh(r.npv), r.co2Yr.toFixed(1)]),
        ['Package, with interactions', lakh(pkg.capex), lakh(pkg.yr1), (pkg.kwh / 1000).toFixed(1), yrs(pkg.simple), lakh(pkg.npv), pkg.co2Yr.toFixed(1)]] }),
    ...(scen.length ? [sec('Scenarios', 2, { kind: 'table', head: ['Scenario', 'Capex (₹\u00A0lakh)', 'MWh/yr', 'Payback (years)', 'NPV (₹\u00A0lakh)'], align: ['l', 'r', 'r', 'r', 'r'] as ('l' | 'r')[],
      rows: scen.map(({ sc, p }) => [sc.name, lakh(p!.capex), (p!.kwh / 1000).toFixed(1), yrs(p!.simple), lakh(p!.npv)]) })] : []),
    ...(tor ? [sec('Sensitivity', 2, B(`The widest swing in NPV comes from ${tor.bars[0].label.toLowerCase()}: between ${rs(tor.bars[0].low)} and ${rs(tor.bars[0].high)}.`),
      { kind: 'table', head: ['Assumption', 'Worse case', 'NPV (₹\u00A0lakh)', 'Better case', 'NPV (₹\u00A0lakh)'], align: ['l', 'l', 'r', 'l', 'r'] as ('l' | 'r')[],
        rows: tor.bars.map((x) => { const lowFirst = x.low <= x.high; return [x.label, lowFirst ? x.lowLabel : x.highLabel, lakh(Math.min(x.low, x.high)), lowFirst ? x.highLabel : x.lowLabel, lakh(Math.max(x.low, x.high))]; }) })] : []),
    sec('Sources', 1, B(...CBA_SOURCES.filter((s) => usedSrc.has(s.id)).map((s) => `${s.publisher}, ${s.title} (${s.date}).`),
      'Equipment and material costs are indicative Indian market ranges; replace them with project quotes before investment decisions.')),
  ] };
}

/* ───────────── certification status ───────────── */
export function certReport(hub: HubState, client: string, docSummaries: DocSummary[] = []): ReportDoc | null {
  const edge = hub.edge ?? [], daylight = (hub.daylight ?? []).filter((d) => d.zones.length);
  if (!hub.projects.length && !docSummaries.length && !edge.length && !daylight.length) return null;
  const sections: Section[] = [];
  if (hub.projects.length) {
    const risk = hub.projects.filter(atRisk), done = hub.projects.filter((p) => p.stage === 'Certified');
    sections.push(sec('Portfolio', 1, B(
      `${hub.projects.length} projects are tracked: ${done.length} certified, ${hub.projects.length - done.length} in progress.`,
      risk.length ? `${risk.length} ${risk.length === 1 ? 'is' : 'are'} at risk of missing the target level: ${risk.map((p) => p.name).join(', ')}.` : 'No project is currently at risk of missing its target level.',
    ), { kind: 'table', head: ['Project', 'System', 'Target', 'Secured', 'Likely', 'Needed', 'Stage', 'Status'], align: ['l', 'l', 'l', 'r', 'r', 'r', 'l', 'l'],
      rows: hub.projects.map((p) => [p.name, `${p.system} ${p.version}`, p.targetLabel, p.secured, p.likely, p.needed, p.stage, onTrack(p) ? 'Target met' : atRisk(p) ? 'At risk' : 'On track']) }));
  }
  if (docSummaries.length) {
    sections.push(sec('Documentation', 1, B('Progress of the credit documentation for targeted credits.')));
    for (const d of docSummaries) sections.push(sec(`${d.name} (${d.system})`, 2,
      B(`${d.pctReady}% of targeted credits are ready to submit; ${d.pctFacts}% of the project facts are confirmed.`,
        ...Object.entries(d.byStatus).filter(([, v]) => v).map(([k, v]) => `${k}: ${v} credit${v === 1 ? '' : 's'}.`)),
      { kind: 'table', head: ['Credit', 'Name', 'Points', 'Status', 'Owner', 'Due'], rows: d.credits.map((c) => [c.id, c.name, c.pts || '—', c.status, c.owner ?? '—', c.due ?? '—']) }));
  }
  for (const e of edge) {
    const l = edgeLevel(e), g = edgeProgress(e);
    sections.push(sec(`EDGE: ${e.name}`, 1, B(
      `Level: ${l.level}. Savings from the EDGE App: energy ${e.results.energy ?? '—'}%, water ${e.results.water ?? '—'}%, materials ${e.results.materials ?? '—'}%.`,
      ...l.gaps,
      `${g.claimed} measures claimed; ${g.pct}% of the ${e.stage.toLowerCase()} evidence is in hand (${g.done} of ${g.docs} documents).`,
      g.byStatus['Auditor query'] > 0 && `${g.byStatus['Auditor query']} auditor ${g.byStatus['Auditor query'] === 1 ? 'query is' : 'queries are'} open.`,
    )));
  }
  for (const d of daylight) {
    const r = scoreStudy(d), c = r.criterion, nf = (v: number) => (Math.round(v * 10) / 10).toLocaleString('en-IN');
    sections.push(sec(`Daylight: ${d.name}`, 1, B(
      `Criterion: ${c.system}, ${c.name}${d.category ? ` (${d.category})` : ''}. Band: ${c.band}.`,
      `Area-weighted result: ${nf(r.pct)}% of ${Math.round(r.area).toLocaleString('en-IN')} m² of regularly occupied floor area.`,
      r.exempt ? 'This building category is exempt from the daylight requirement.' : r.best ? `Level reached: ${r.best.label}.` : `No level reached yet; the first threshold is ${r.levels[0]?.min ?? '—'}%.`,
      c.cap && r.capPct != null && `${c.cap.metric}: ${nf(r.capPct)}% against a limit of ${c.cap.max}%${r.capOk ? '' : '; above the limit, so this option earns no points'}.`,
      r.next && `Next level, ${r.next.label}, needs about ${nf(r.gapArea)} m² more compliant area.`,
      d.vlt && `Glazing VLT modelled: ${d.vlt}.`,
      `Thresholds: ${c.source}${d.levels ? '; adjusted for this project' : ''}.`,
    ), { kind: 'table', head: ['Zone', 'Area (m²)', 'Compliant (%)', ...(c.cap ? [`${c.cap.metric} (%)`] : []), 'Counted'], align: ['l', 'r', 'r', ...(c.cap ? ['r' as const] : []), 'l'],
      rows: d.zones.map((z) => [z.name, nf(z.area), nf(z.pct), ...(c.cap ? [z.cap == null ? '—' : nf(z.cap)] : []), z.occupied ? 'Yes' : 'No']) }));
  }
  return { id: 'cert', title: 'Certification status', subtitle: new Date().toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' }), client, sections };
}
