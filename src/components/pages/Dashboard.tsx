import React, { useMemo, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, CartesianGrid } from 'recharts';
import { useLCA } from '../../context/LCAContext';
import { formatGWP, percentDiff } from '../../utils/lcaCalculator';
import { IMPACT_META, PHASE_COLORS, BUILDING_TYPE_LABELS, PHASE_LABEL, type AppPage, type ImpactValues } from '../../types/lca';
import { EMBODIED_CARBON_BENCHMARKS } from '../../data/standards';
import { sampleProject, sampleEntries, sampleBaseline, sampleResilience } from '../../data/lcaSample';
import Kpi from '../ui/Kpi';
import CountUp from '../ui/CountUp';
import ChartTip from '../ui/ChartTip';
import EmptyState from '../ui/EmptyState';
import Ring from '../ui/Ring';
import Icon from '../ui/Icon';

const t = (kg: number) => kg / 1000;
type View = 'material' | 'component';
interface Insight { tone: 'err' | 'warn' | 'info' | 'acc'; text: string; page?: AppPage; cta?: string }

const Dashboard: React.FC = () => {
  const { state, dispatch, results, baselineResults, complianceResults, resilience } = useLCA();
  const { project, materialEntries } = state;
  const [view, setView] = useState<View>('material');
  const go = (page: AppPage) => dispatch({ type: 'SET_PAGE', page });
  const loadSample = () => dispatch({ type: 'LOAD', project: sampleProject(), materialEntries: sampleEntries(), baselineEntries: sampleBaseline(), resilience: sampleResilience() });

  const bm = project ? (EMBODIED_CARBON_BENCHMARKS[project.buildingType] ?? EMBODIED_CARBON_BENCHMARKS.other) : null;
  const total = results?.total.GWP ?? 0;
  const embodiedM2 = results && project?.grossFloorArea ? results.embodiedCarbon / project.grossFloorArea : 0;
  const vsMedian = bm && embodiedM2 > 0 ? ((embodiedM2 - bm.median) / bm.median) * 100 : null;
  const opShare = results && total > 0 ? (results.operationalCarbon / total) * 100 : 0;
  const met = complianceResults.filter((r) => r.compliant).length;

  // Phase chart shows the embodied phases; operational energy (B6) is ~always the largest bar and would flatten the rest,
  // so it has its own card below.
  const phaseData = useMemo(() => {
    if (!results) return [];
    const b6 = results.byStage.B6?.GWP ?? 0;
    return Object.entries(results.byPhase).map(([ph, v]) => {
      const kg = ph === 'use' ? v.GWP - b6 : v.GWP;
      const label = ph === 'use' ? 'Use (B1–B5, B7)' : (PHASE_LABEL[ph] ?? ph);
      return { name: label, short: label.replace(/ \(.*\)/, ''), gwp: Math.round(t(kg)), fill: PHASE_COLORS[ph] ?? '#94A3B8' };
    });
  }, [results]);

  const barData = useMemo(() => {
    if (!results) return [];
    if (view === 'component') {
      return Object.entries(results.byComponent).map(([name, v]) => ({ name, gwp: Math.round(t(v.GWP)) }))
        .sort((a, b) => b.gwp - a.gwp).slice(0, 8);
    }
    const byName = new Map<string, number>();
    for (const b of results.byMaterial) { const n = b.name.replace(/\s*\(.*?\)/g, '').trim(); byName.set(n, (byName.get(n) ?? 0) + b.impacts.GWP); }
    return [...byName].map(([name, kg]) => ({ name, gwp: Math.round(t(kg)) })).sort((a, b) => b.gwp - a.gwp).slice(0, 8);
  }, [results, view]);
  const barTotal = barData.reduce((a, d) => a + Math.max(d.gwp, 0), 0);

  const deltas = useMemo(() => {
    if (!results || !baselineResults) return null;
    const d = percentDiff(baselineResults.total, results.total);
    return (Object.keys(IMPACT_META) as (keyof ImpactValues)[]).map((k) => ({ k, pct: (d[k] ?? 0) * 100 }));
  }, [results, baselineResults]);
  const reduced10 = deltas ? deltas.filter((x) => x.pct <= -10).length : 0;

  const insights = useMemo<Insight[]>(() => {
    if (!results || !project) return [];
    const out: Insight[] = [];
    const top = results.byMaterial[0];
    if (top && top.percentOfTotal >= 20) out.push({ tone: 'warn', text: `${top.name} (${top.component}) is ${top.percentOfTotal.toFixed(0)}% of whole-life GWP. A lower-carbon specification here moves the total most.`, page: 'materials', cta: 'Edit materials' });
    const comp = Object.entries(results.byComponent).sort((a, b) => b[1].GWP - a[1].GWP)[0];
    if (comp && total > 0 && comp[1].GWP / total >= 0.3) out.push({ tone: 'info', text: `${comp[0]} carries ${((comp[1].GWP / total) * 100).toFixed(0)}% of the carbon. Compare design options for this component first.`, page: 'results', cta: 'See breakdown' });
    if (vsMedian != null && vsMedian > 0) out.push({ tone: 'warn', text: `Embodied carbon is ${vsMedian.toFixed(0)}% above the typical median for this building type (${bm!.median} kg CO₂e/m²).` });
    if (vsMedian != null && vsMedian <= 0) out.push({ tone: 'acc', text: `Embodied carbon is ${Math.abs(vsMedian).toFixed(0)}% below the typical median for this building type.` });
    const b4 = results.byStage.B4?.GWP ?? 0;
    if (total > 0 && b4 / total >= 0.08) out.push({ tone: 'info', text: `Replacements (B4) are ${((b4 / total) * 100).toFixed(0)}% of whole-life carbon. Longer-life products cut carbon and maintenance.` });
    if (results.operationalCarbon === 0) out.push({ tone: 'warn', text: 'No operational energy (B6) in the total. Add energy intensity and a grid factor to report whole-life carbon.', page: 'project', cta: 'Project setup' });
    if (!results.byStage.A4 || !results.byStage.A5) out.push({ tone: 'warn', text: 'Transport (A4) or construction (A5) data is missing for some materials. LEED v4.1 and EN 15978 expect A1–A5.' });
    if (!baselineResults) out.push({ tone: 'info', text: 'Add a baseline building to test the LEED (10% in 3 of 6 categories) and BREEAM reduction thresholds.', page: 'materials', cta: 'Add baseline' });
    if (resilience.overall == null) out.push({ tone: 'info', text: 'Resilience has not been assessed. Rate climate hazards to get a score and a repair-carbon stress test.', page: 'resilience', cta: 'Assess resilience' });
    return out.slice(0, 6);
  }, [results, project, total, vsMedian, bm, baselineResults, resilience.overall]);

  const bmMax = bm ? bm.high * 1.3 : 1;
  const pos = (v: number) => `${Math.min(100, (v / bmMax) * 100)}%`;
  const topHaz = [...resilience.hazards].filter((h) => h.rated).sort((a, b) => b.residual - a.residual).slice(0, 3);

  return (
    <div>
      <div className="ph">
        <div>
          <div className="ph-eyebrow">Building LCA</div>
          <div className="ph-title">LCA Overview</div>
          <div className="ph-sub">
            <span>{project?.name}</span><span>·</span><span>{project ? BUILDING_TYPE_LABELS[project.buildingType] : ''}</span><span>·</span>
            <span>{project?.grossFloorArea?.toLocaleString()} m²</span><span>·</span><span>{project?.lifespan}-year study period</span><span>·</span>
            <span>{materialEntries.length} material entries</span>
          </div>
        </div>
        <div className="ph-actions">
          <button className="btn btn-pri" onClick={() => go('materials')}><Icon name="plus" size={15} /> Add materials</button>
          {results && <button className="btn btn-out" onClick={() => go('results')}><Icon name="chart" size={15} /> Results</button>}
          <button className="btn btn-out" onClick={() => go('resilience')}><Icon name="shield" size={15} /> Resilience</button>
        </div>
      </div>

      {!results ? (
        <div className="card">
          <EmptyState icon={<Icon name="layers" size={26} />} title="No materials added yet"
            body="Add the building's materials to see whole-life carbon, hotspots, compliance and resilience. Or load a sample office to explore every page with data.">
            <button className="btn btn-pri" onClick={() => go('materials')}><Icon name="plus" size={15} /> Add first material</button>
            <button className="btn btn-out" onClick={loadSample}>Load sample project</button>
          </EmptyState>
        </div>
      ) : (
        <>
          <div className="kpi-grid six">
            <Kpi i={0} icon="flame" tone="err" label="Whole-life GWP (A–C)" value={<CountUp value={t(total)} decimals={0} />} unit="t CO₂e"
              foot={results.moduleD.GWP ? `Module D reported separately: ${formatGWP(results.moduleD.GWP)}` : 'Global warming potential'} />
            <Kpi i={1} icon="building" tone={vsMedian == null ? 'pri' : vsMedian > 0 ? 'warn' : 'acc'} label="Embodied carbon" value={<CountUp value={embodiedM2} decimals={0} />} unit="kg CO₂e/m²"
              foot={vsMedian == null ? 'Per m² GFA' : `${vsMedian > 0 ? '+' : ''}${vsMedian.toFixed(0)}% vs typical median`} />
            <Kpi i={2} icon="trendDown" tone="acc" label="Annual intensity" value={<CountUp value={results.perM2PerYear.GWP} decimals={2} />} unit="kg/m²/yr" foot={`Whole life over ${project?.lifespan} years`} />
            <Kpi i={3} icon="zap" tone="s2" label="Operational share (B6)" value={results.operationalCarbon > 0 ? <CountUp value={opShare} decimals={0} /> : '—'} unit={results.operationalCarbon > 0 ? '%' : undefined}
              foot={results.operationalCarbon > 0 ? `${100 - Math.round(opShare)}% embodied` : 'Add energy data in Project setup'} />
            <Kpi i={4} icon="check" tone={met === complianceResults.length && met > 0 ? 'acc' : met > 0 ? 'warn' : 'err'} label="Standards met" value={`${met}`} unit={`/ ${complianceResults.length}`}
              foot={(() => { const l = complianceResults.find((r) => r.standard === 'LEED_v4_MRc1'); return l ? `LEED v4 MRc1: ${l.creditPoints ?? 0}/3 pts` : 'No data'; })()} />
            <Kpi i={5} icon="shield" tone={resilience.tone} label="Resilience score" value={resilience.overall == null ? '—' : <CountUp value={resilience.overall} />} unit={resilience.overall == null ? undefined : '/ 100'} foot={resilience.label} />
          </div>

          <div className="dash-grid">
            <div className="card dc-5">
              <div className="card-title">Embodied carbon by phase <span className="muted" style={{ fontWeight: 400, fontSize: '.78rem' }}>t CO₂e, excl. operational energy</span></div>
              <div className="chart">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={phaseData} margin={{ top: 8, right: 6, left: 0, bottom: 0 }}>
                    <CartesianGrid vertical={false} stroke="var(--border)" />
                    <XAxis dataKey="short" tick={{ fontSize: 11, fill: 'var(--muted)' }} axisLine={false} tickLine={false} />
                    <YAxis tick={{ fontSize: 10, fill: 'var(--muted)' }} width={48} axisLine={false} tickLine={false} tickFormatter={(v) => (Math.abs(v) >= 1000 ? `${(v / 1000).toFixed(0)}k` : v)} />
                    <Tooltip cursor={{ fill: 'var(--hover)' }} content={<ChartTip unit="t CO₂e" />} />
                    <Bar dataKey="gwp" name="GWP" radius={[5, 5, 0, 0]} maxBarSize={46}>{phaseData.map((d, i) => <Cell key={i} fill={d.fill} />)}</Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card dc-7">
              <div className="card-hd" style={{ marginBottom: 8 }}>
                <div><div className="t">Where the carbon sits</div><div className="s">Top 8 by whole-life GWP, t CO₂e</div></div>
                <div className="r seg" role="group" aria-label="Group by">
                  <button className={view === 'material' ? 'on' : ''} onClick={() => setView('material')}>Materials</button>
                  <button className={view === 'component' ? 'on' : ''} onClick={() => setView('component')}>Components</button>
                </div>
              </div>
              <div className="chart">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={barData} layout="vertical" margin={{ top: 0, right: 56, left: 4, bottom: 0 }}>
                    <XAxis type="number" hide />
                    <YAxis type="category" dataKey="name" width={160} tick={{ fontSize: 11, fill: 'var(--text)' }} axisLine={false} tickLine={false}
                      tickFormatter={(v: string) => (v.length > 26 ? `${v.slice(0, 24)}…` : v)} />
                    <Tooltip cursor={{ fill: 'var(--hover)' }} content={<ChartTip unit="t CO₂e" />} />
                    <Bar dataKey="gwp" name="GWP" radius={[0, 5, 5, 0]} fill="var(--pri)" maxBarSize={22}
                      label={{ position: 'right', fontSize: 11, fill: 'var(--muted)', formatter: (v: number) => (barTotal > 0 ? `${((v / barTotal) * 100).toFixed(0)}%` : '') }} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {bm && (
              <div className="card dc-6">
                <div className="card-title">Embodied carbon vs typical range</div>
                <div className="row" style={{ marginBottom: 14, alignItems: 'baseline' }}>
                  <span className="big">{embodiedM2.toFixed(0)}</span><span className="muted">kg CO₂e/m² GFA</span>
                  {vsMedian != null && <span className={`badge ${vsMedian > 25 ? 'b-fail' : vsMedian > 0 ? 'b-warn' : 'b-pass'}`}>{vsMedian > 0 ? '+' : ''}{vsMedian.toFixed(0)}% vs median</span>}
                </div>
                <div className="bm">
                  <div className="bm-zone" style={{ left: 0, width: pos(bm.median), background: 'var(--acc-lt)' }} />
                  <div className="bm-zone" style={{ left: pos(bm.median), width: `calc(${pos(bm.high)} - ${pos(bm.median)})`, background: 'var(--warn-lt)' }} />
                  <div className="bm-zone" style={{ left: pos(bm.high), right: 0, background: 'var(--err-lt)' }} />
                  <div className="bm-mark" style={{ left: pos(embodiedM2) }}><span>{embodiedM2.toFixed(0)}</span></div>
                </div>
                <div className="bm-scale"><span style={{ left: pos(bm.low) }}>Low {bm.low}</span><span style={{ left: pos(bm.median) }}>Median {bm.median}</span><span style={{ left: pos(bm.high) }}>High {bm.high}</span></div>
                <div className="hint" style={{ marginTop: 22 }}>Embodied carbon (A–C, excluding operational energy). Indicative ranges for {project ? BUILDING_TYPE_LABELS[project.buildingType].toLowerCase() : 'this building type'}; use a project-specific benchmark for submissions.</div>
              </div>
            )}

            <div className="card dc-6">
              <div className="card-hd" style={{ marginBottom: 10 }}>
                <div><div className="t">Compliance snapshot</div><div className="s">{met} of {complianceResults.length} standards met</div></div>
                <div className="r"><button className="btn btn-sm btn-out" onClick={() => go('compliance')}>Details</button></div>
              </div>
              <div className="comp-list">
                {complianceResults.map((r) => {
                  const frac = r.maxScore ? Math.min(1, (r.creditPoints ?? r.score ?? 0) / r.maxScore) : r.compliant ? 1 : 0;
                  return (
                    <button className="comp-row" key={r.standard} onClick={() => go('compliance')}>
                      <span className="comp-n">{r.label}</span>
                      <span className="prog"><span className="prog-fill" style={{ width: `${frac * 100}%`, background: r.compliant ? 'var(--acc)' : frac > 0 ? 'var(--warn)' : 'var(--err)' }} /></span>
                      <span className={`badge ${r.compliant ? 'b-pass' : 'b-fail'}`}>{r.compliant ? 'Met' : 'Action'}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="card dc-5">
              <div className="card-hd" style={{ marginBottom: 10 }}>
                <div><div className="t">Proposed vs baseline</div><div className="s">Change by impact category</div></div>
                {deltas && <div className="r"><span className={`badge ${reduced10 >= 3 ? 'b-pass' : 'b-warn'}`}>{reduced10} of 6 ≥10% lower</span></div>}
              </div>
              {deltas ? (
                <div className="delta-grid">
                  {deltas.map(({ k, pct }) => (
                    <div className="delta" key={k}>
                      <span className="delta-k"><span className="dot" style={{ background: IMPACT_META[k].color }} />{k === 'ADP_fossil' ? 'ADP fossil' : k}</span>
                      <b style={{ color: pct <= -10 ? 'var(--acc)' : pct < 0 ? 'var(--warn)' : 'var(--err)' }}>{pct > 0 ? '+' : ''}{pct.toFixed(1)}%</b>
                    </div>
                  ))}
                </div>
              ) : <EmptyState compact icon={<Icon name="trendDown" size={22} />} title="No baseline yet" body="Add a baseline building in Materials to see LEED and BREEAM reductions.">
                <button className="btn btn-sm btn-out" onClick={() => go('materials')}>Add baseline</button></EmptyState>}
            </div>

            <div className="card dc-4">
              <div className="card-hd" style={{ marginBottom: 6 }}>
                <div><div className="t">Resilience</div><div className="s">{resilience.label}</div></div>
                <div className="r"><button className="btn btn-sm btn-out" onClick={() => go('resilience')}>Open</button></div>
              </div>
              <div className="row" style={{ gap: 16, flexWrap: 'nowrap' }}>
                <Ring value={resilience.overall} tone={resilience.tone} size={104} stroke={9} />
                <div style={{ flex: 1, minWidth: 0 }}>
                  {topHaz.length ? topHaz.map((h) => (
                    <div className="haz-row" key={h.id}><span>{h.label}</span><span className={`badge ${h.residualBand === 'Low' ? 'b-pass' : h.residualBand === 'Moderate' ? 'b-warn' : 'b-fail'}`}>{h.residualBand}</span></div>
                  )) : <div className="hint">No hazards rated yet. Rate them to see your highest residual risks here.</div>}
                </div>
              </div>
            </div>

            <div className="card dc-3">
              <div className="card-title">Embodied vs operational</div>
              {results.operationalCarbon > 0 ? (<>
                <div className="split"><span style={{ width: `${100 - opShare}%`, background: 'var(--pri)' }} /><span style={{ width: `${opShare}%`, background: 'var(--s2)' }} /></div>
                <div className="split-leg"><span><span className="sw" style={{ background: 'var(--pri)' }} />Embodied</span><b>{formatGWP(results.embodiedCarbon)}</b></div>
                <div className="split-leg"><span><span className="sw" style={{ background: 'var(--s2)' }} />Operational</span><b>{formatGWP(results.operationalCarbon)}</b></div>
              </>) : <p className="muted" style={{ fontSize: '.84rem' }}>Add energy intensity and a grid factor in Project setup to include B6.</p>}
            </div>

            <div className="card dc-12">
              <div className="card-title">What to look at next</div>
              {insights.length === 0 ? <p className="muted">No flags. The inventory looks complete for a first-pass assessment.</p> : (
                <div className="insights">
                  {insights.map((x, i) => (
                    <div className={`insight tone-${x.tone}`} key={i}>
                      <span className="insight-ic"><Icon name={x.tone === 'acc' ? 'check' : x.tone === 'info' ? 'info' : 'alert'} size={15} /></span>
                      <span className="insight-t">{x.text}</span>
                      {x.page && <button className="btn btn-sm btn-out" onClick={() => go(x.page!)}>{x.cta}</button>}
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="card dc-12">
              <div className="card-title">All impact categories</div>
              <div className="tbl-wrap">
                <table>
                  <thead><tr><th>Impact category</th><th>Unit</th><th>Total (A–C + B6)</th><th>Per m²</th><th>Per m²/yr</th></tr></thead>
                  <tbody>
                    {(Object.keys(IMPACT_META) as (keyof ImpactValues)[]).map((k) => (
                      <tr key={k}>
                        <td><span className="row" style={{ gap: 6 }}><span className="dot" style={{ background: IMPACT_META[k].color }} />{IMPACT_META[k].label}</span></td>
                        <td className="mono muted">{IMPACT_META[k].unit}</td>
                        <td className="mono">{k === 'ODP' ? results.total[k].toExponential(2) : results.total[k].toLocaleString('en-IN', { maximumFractionDigits: 1 })}</td>
                        <td className="mono muted">{k === 'ODP' ? results.perM2[k].toExponential(2) : results.perM2[k].toFixed(3)}</td>
                        <td className="mono muted">{k === 'ODP' ? results.perM2PerYear[k].toExponential(2) : results.perM2PerYear[k].toFixed(4)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
};
export default Dashboard;
