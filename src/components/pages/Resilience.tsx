import React, { useState } from 'react';
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer } from 'recharts';
import { useLCA } from '../../context/LCAContext';
import { defaultResilience, type ResilienceState } from '../../types/lca';
import {
  HAZARDS, LIKELIHOOD, CONSEQUENCE, BAND_COLOR, bandOf, DIMENSIONS, DIMENSION_LABEL,
  CHECKLIST, CHECK_GROUPS, CHECKLIST_DISCLAIMER, type Band,
} from '../../data/resilience';
import { sampleProject, sampleEntries, sampleBaseline, sampleResilience } from '../../data/lcaSample';
import { formatGWP } from '../../utils/lcaCalculator';
import Kpi from '../ui/Kpi';
import Ring from '../ui/Ring';
import EmptyState from '../ui/EmptyState';
import Icon from '../ui/Icon';

type Tab = 'overview' | 'hazards' | 'materials' | 'stress' | 'checklist';
const TABS: { id: Tab; label: string }[] = [
  { id: 'overview', label: 'Overview' }, { id: 'hazards', label: 'Hazard risk' }, { id: 'materials', label: 'Materials & durability' },
  { id: 'stress', label: 'Stress test' }, { id: 'checklist', label: 'Credit checklist' },
];
const scoreTone = (v: number): 'acc' | 'warn' | 'err' => (v >= 75 ? 'acc' : v >= 55 ? 'warn' : 'err');
const scoreColor = (v: number) => `var(--${scoreTone(v)})`;
const bandBadge = (b: Band) => (b === 'Low' ? 'b-pass' : b === 'Moderate' ? 'b-warn' : 'b-fail');
const CARBON_BADGE = { low: ['b-pass', 'Low carbon cost'], medium: ['b-warn', 'Some added carbon'], high: ['b-fail', 'High added carbon'] } as const;

const Resilience: React.FC = () => {
  const { state, dispatch, results, resilience: S } = useLCA();
  const R: ResilienceState = state.resilience ?? defaultResilience();
  const [tab, setTab] = useState<Tab>('overview');
  const save = (next: ResilienceState) => dispatch({ type: 'SET_RESILIENCE', resilience: next });
  const project = state.project;

  const setHazard = (id: string, patch: Partial<{ likelihood: number; consequence: number; measures: string[] }>) => {
    const cur = R.hazards[id] ?? { likelihood: 0, consequence: 0, measures: [] };
    save({ ...R, hazards: { ...R.hazards, [id]: { ...cur, ...patch } } });
  };
  const toggleMeasure = (hid: string, mid: string) => {
    const cur = R.hazards[hid]?.measures ?? [];
    setHazard(hid, { measures: cur.includes(mid) ? cur.filter((m) => m !== mid) : [...cur, mid] });
  };
  const loadSample = () => dispatch({ type: 'LOAD', project: sampleProject(), materialEntries: sampleEntries(), baselineEntries: sampleBaseline(), resilience: sampleResilience() });

  const radar = S.dimensionScores ? DIMENSIONS.map((d) => ({ dim: DIMENSION_LABEL[d], score: S.dimensionScores![d] })) : [];

  return (
    <div>
      <div className="ph">
        <div>
          <div className="ph-eyebrow">Building LCA</div>
          <div className="ph-title">Resilience</div>
          <div className="ph-sub">{project?.name} · hazard risk, material durability, repair carbon and credit readiness</div>
        </div>
        <div className="ph-actions">
          <button className="btn btn-out" onClick={loadSample} title="Replace the current project with a sample office">Load sample project</button>
          <button className="btn btn-pri" onClick={() => setTab('hazards')}><Icon name="shield" size={15} /> Rate hazards</button>
        </div>
      </div>

      <div className="kpi-grid four">
        <Kpi i={0} icon="shield" tone={S.tone} label="Resilience score" value={S.overall == null ? '—' : `${S.overall}`} unit={S.overall == null ? undefined : '/ 100'} foot={S.label} />
        <Kpi i={1} icon="alert" tone={S.riskScore == null ? 'pri' : scoreTone(S.riskScore)} label="Hazard risk" value={S.riskScore == null ? '—' : `${S.riskScore}`} unit={S.riskScore == null ? undefined : '/ 100'} foot={`${S.ratedCount} of ${HAZARDS.length} hazards rated`} />
        <Kpi i={2} icon="layers" tone={S.materialScore == null ? 'pri' : scoreTone(S.materialScore)} label="Material resilience" value={S.materialScore == null ? '—' : `${S.materialScore}`} unit={S.materialScore == null ? undefined : '/ 100'} foot={S.materialScore == null ? 'Add materials to score' : 'Weighted by carbon share'} />
        <Kpi i={3} icon="check" tone={S.checklistScore >= 70 ? 'acc' : S.checklistScore >= 40 ? 'warn' : 'err'} label="Preparedness" value={`${S.checklistScore}`} unit="%" foot={`${S.checklistDone} of ${S.checklistTotal} items done`} />
      </div>

      <div className="tabs" role="tablist">
        {TABS.map((t) => <button key={t.id} role="tab" aria-selected={tab === t.id} className={`tab${tab === t.id ? ' active' : ''}`} onClick={() => setTab(t.id)}>{t.label}</button>)}
      </div>

      {tab === 'overview' && (
        <div className="dash-grid">
          <div className="card dc-5">
            <div className="card-title">Risk matrix <span className="muted" style={{ fontWeight: 400, fontSize: '.78rem' }}>residual risk after measures</span></div>
            <div className="rmx" role="img" aria-label="Risk matrix of likelihood against consequence">
              {[5, 4, 3, 2, 1].map((c) => (
                <React.Fragment key={c}>
                  <div className="rmx-ax">{c}</div>
                  {[1, 2, 3, 4, 5].map((l) => {
                    const band = bandOf(l * c);
                    const here = S.hazards.filter((h) => h.rated && Math.round(h.residual) > 0 && Math.max(1, Math.round(h.likelihood * (1 - h.reduction))) === l && h.consequence === c);
                    return (
                      <div key={l} className="rmx-cell" style={{ background: `color-mix(in srgb, ${BAND_COLOR[band]} 16%, var(--surf))` }} title={`Likelihood ${l} × consequence ${c}`}>
                        {here.map((h) => <span key={h.id} className="rmx-dot" title={`${h.label}: residual ${h.residual.toFixed(1)}/25`} style={{ background: BAND_COLOR[h.residualBand] }}>{h.short}</span>)}
                      </div>
                    );
                  })}
                </React.Fragment>
              ))}
              <div />{[1, 2, 3, 4, 5].map((l) => <div key={l} className="rmx-ax">{l}</div>)}
            </div>
            <div className="rmx-cap"><span>↑ Consequence</span><span>Likelihood →</span></div>
            <div className="hint" style={{ marginTop: 6 }}>Each hazard is plotted after its measures have reduced the likelihood.</div>
          </div>

          <div className="dc-7 stack">
            <div className="card">
              <div className="row" style={{ gap: 24, flexWrap: 'nowrap', alignItems: 'center' }}>
                <Ring value={S.overall} tone={S.tone} sub={S.label} size={140} />
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div className="card-title" style={{ marginBottom: 10 }}>How the score is built</div>
                  {([['Hazard risk', S.riskScore, '40%'], ['Material resilience', S.materialScore, '30%'], ['Preparedness', S.checklistDone > 0 ? S.checklistScore : null, '30%']] as [string, number | null, string][]).map(([l, v, w]) => (
                    <div className="dim" key={l} style={{ marginBottom: 9 }}>
                      <div className="dim-l">{l} <span className="muted" style={{ fontWeight: 400 }}>weight {w}</span><b style={{ color: v == null ? 'var(--muted)' : scoreColor(v) }}>{v == null ? 'not yet' : v}</b></div>
                      <div className="prog"><div className="prog-fill" style={{ width: `${v ?? 0}%`, background: v == null ? 'var(--border)' : scoreColor(v) }} /></div>
                    </div>
                  ))}
                  <div className="hint">Only the parts you have filled in count towards the score.</div>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="card-title">Material strengths by hazard type</div>
              {radar.length ? (
                <div className="chart" style={{ height: 230 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <RadarChart data={radar} outerRadius="70%">
                      <PolarGrid stroke="var(--border)" />
                      <PolarAngleAxis dataKey="dim" tick={{ fontSize: 11, fill: 'var(--muted)' }} />
                      <PolarRadiusAxis domain={[0, 100]} tick={false} axisLine={false} />
                      <Radar dataKey="score" stroke="var(--pri)" fill="var(--pri)" fillOpacity={0.28} />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>
              ) : <EmptyState compact icon={<Icon name="layers" size={22} />} title="No materials yet" body="Add materials, or load the sample project, to see how the inventory holds up against each hazard." />}
            </div>
          </div>

          <div className="card dc-12">
            <div className="card-title">Recommended next steps</div>
            {S.actions.length === 0 ? <p className="muted">Nothing outstanding. Review the assessment on a fixed cycle.</p> : (
              <ol className="actions">{S.actions.map((a, i) => <li key={i}>{a}</li>)}</ol>
            )}
          </div>
        </div>
      )}

      {tab === 'hazards' && (
        <div className="stack">
          <div className="card info-card">
            <Icon name="info" size={16} />
            <div>Rate how <b>likely</b> each hazard is over the building's life and how <b>severe</b> the consequence would be, then tick the measures you are designing in. Use site data, not guesses: the source list under each hazard is a good start.
              Measures reduce the risk score; the carbon badge flags measures that add embodied carbon, so you can weigh resilience against your LCA.</div>
          </div>
          {HAZARDS.map((h) => {
            const inp = R.hazards[h.id] ?? { likelihood: 0, consequence: 0, measures: [] };
            const res = S.hazards.find((x) => x.id === h.id)!;
            return (
              <div className="card" key={h.id}>
                <div className="card-hd">
                  <div className="card-ic">{h.short}</div>
                  <div><div className="t">{h.label}</div><div className="s">{h.blurb}</div></div>
                  <div className="r">
                    {res.rated ? (<>
                      <span className={`badge ${bandBadge(res.inherentBand)}`}>Inherent {res.inherent} · {res.inherentBand}</span>
                      <Icon name="arrowR" size={14} />
                      <span className={`badge ${bandBadge(res.residualBand)}`}>Residual {res.residual.toFixed(1)} · {res.residualBand}</span>
                    </>) : <span className="badge b-na">Not rated</span>}
                  </div>
                </div>
                <div className="form-grid" style={{ marginBottom: 12 }}>
                  <div className="field"><label>Likelihood over the building's life</label>
                    <select value={inp.likelihood} onChange={(e) => setHazard(h.id, { likelihood: Number(e.target.value) })}>
                      {LIKELIHOOD.map((l, i) => <option key={l} value={i}>{i === 0 ? l : `${i} – ${l}`}</option>)}
                    </select></div>
                  <div className="field"><label>Consequence if it happens</label>
                    <select value={inp.consequence} onChange={(e) => setHazard(h.id, { consequence: Number(e.target.value) })}>
                      {CONSEQUENCE.map((l, i) => <option key={l} value={i}>{i === 0 ? l : `${i} – ${l}`}</option>)}
                    </select></div>
                </div>
                <div className="measures">
                  {h.measures.map((m) => {
                    const on = inp.measures.includes(m.id); const [cls, txt] = CARBON_BADGE[m.carbon];
                    return (
                      <label key={m.id} className={`rmeasure${on ? ' on' : ''}`}>
                        <input type="checkbox" checked={on} onChange={() => toggleMeasure(h.id, m.id)} />
                        <span className="m-t">{m.label}</span>
                        <span className="m-b"><span className="badge b-info">−{Math.round(m.effect * 100)}% risk</span><span className={`badge ${cls}`}>{txt}</span></span>
                      </label>
                    );
                  })}
                </div>
                <div className="hint" style={{ marginTop: 10 }}>Where to find data: {h.source}</div>
              </div>
            );
          })}
        </div>
      )}

      {tab === 'materials' && (
        !S.materialRows.length ? (
          <div className="card"><EmptyState icon={<Icon name="layers" size={26} />} title="No materials to assess"
            body="Material resilience is scored from your inventory: each material's category, reference service life and carbon share.">
            <button className="btn btn-pri" onClick={() => dispatch({ type: 'SET_PAGE', page: 'materials' })}>Add materials</button>
            <button className="btn btn-out" onClick={loadSample}>Load sample project</button>
          </EmptyState></div>
        ) : (
          <div className="stack">
            <div className="card">
              <div className="card-title">Score by hazard type</div>
              <div className="dim-grid">
                {DIMENSIONS.map((d) => { const v = S.dimensionScores![d]; return (
                  <div key={d} className="dim"><div className="dim-l">{DIMENSION_LABEL[d]}<b style={{ color: scoreColor(v) }}>{v}</b></div>
                    <div className="prog"><div className="prog-fill" style={{ width: `${v}%`, background: scoreColor(v) }} /></div></div>
                ); })}
              </div>
              <div className="hint" style={{ marginTop: 10 }}>Each material is rated by category (indicative screening values), blended with its reference service life against the {project?.lifespan}-year study period, and weighted by its share of whole-life carbon.
                Hazards you rate higher count for more. Replacements (B4) make up <b>{S.b4Share.toFixed(1)}%</b> of whole-life carbon.</div>
            </div>
            <div className="card">
              <div className="card-title">Weakest high-carbon elements</div>
              <div className="tbl-wrap"><table>
                <thead><tr><th>Material</th><th>Component</th><th>Carbon share</th>{DIMENSIONS.map((d) => <th key={d}>{DIMENSION_LABEL[d]}</th>)}<th>Overall</th></tr></thead>
                <tbody>
                  {[...S.materialRows].sort((a, b) => b.weight - a.weight).map((r) => (
                    <tr key={r.entryId}>
                      <td className="cell-main">{r.name}</td><td className="cell-sub">{r.component}</td>
                      <td className="mono">{(r.weight * 100).toFixed(1)}%</td>
                      {DIMENSIONS.map((d) => <td key={d}><span className="score-pill" style={{ background: `color-mix(in srgb, ${scoreColor(r.scores[d])} 18%, transparent)`, color: scoreColor(r.scores[d]) }}>{r.scores[d]}</span></td>)}
                      <td><b style={{ color: scoreColor(r.overall) }}>{r.overall}</b></td>
                    </tr>
                  ))}
                </tbody>
              </table></div>
            </div>
          </div>
        )
      )}

      {tab === 'stress' && (
        <div className="stack">
          <div className="card info-card"><Icon name="info" size={16} />
            <div>If an event damages part of the building, the damaged elements are replaced and their production, transport and installation carbon (A1–A5) is emitted again.
              This stress test applies a damage ratio to your A1–A5 embodied carbon ({results ? formatGWP(S.embodiedA1A5) : 'no data yet'}). It is a screening estimate: change the ratios to match the scenarios you want to test.</div></div>
          <div className="card">
            <div className="card-title">Repair carbon after an event</div>
            <div className="tbl-wrap"><table>
              <thead><tr><th>Scenario</th><th>Share of building damaged</th><th>Repair carbon</th><th>Per m² GFA</th><th>Share of whole-life carbon</th></tr></thead>
              <tbody>
                {S.scenarios.map((s, i) => (
                  <tr key={s.label}>
                    <td className="cell-main">{s.label}</td>
                    <td><span className="row" style={{ gap: 4 }}><input className="inp" style={{ width: 84 }} type="number" min={0} max={100} value={R.scenarios[i]}
                      aria-label={`${s.label} damage percentage`}
                      onChange={(e) => { const v = Math.min(100, Math.max(0, Number(e.target.value) || 0)); const sc = [...R.scenarios] as [number, number, number]; sc[i] = v; save({ ...R, scenarios: sc }); }} />%</span></td>
                    <td className="mono">{results ? formatGWP(s.kg) : '—'}</td>
                    <td className="mono">{results ? `${s.perM2.toFixed(1)} kg/m²` : '—'}</td>
                    <td className="mono">{results ? `${s.pctOfWholeLife.toFixed(1)}%` : '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table></div>
            {!results && <p className="muted" style={{ marginTop: 10 }}>Add materials to calculate repair carbon.</p>}
          </div>
        </div>
      )}

      {tab === 'checklist' && (
        <div className="stack">
          <div className="card info-card"><Icon name="info" size={16} /><div>{CHECKLIST_DISCLAIMER}</div></div>
          {CHECK_GROUPS.map((g) => {
            const items = CHECKLIST.filter((c) => c.group === g); const done = items.filter((c) => R.checklist[c.id]).length;
            return (
              <div className="card" key={g}>
                <div className="card-hd"><div className="t">{g}</div><div className="r"><span className="badge b-na">{done} / {items.length}</span></div></div>
                <div className="prog" style={{ marginBottom: 12 }}><div className="prog-fill" style={{ width: `${(done / items.length) * 100}%`, background: 'var(--acc)' }} /></div>
                {items.map((c) => (
                  <label key={c.id} className="check-row">
                    <input type="checkbox" checked={!!R.checklist[c.id]} onChange={() => save({ ...R, checklist: { ...R.checklist, [c.id]: !R.checklist[c.id] } })} />
                    <span><span className="m-t">{c.text}</span>{c.ref && <span className="cell-sub"> · {c.ref}</span>}</span>
                  </label>
                ))}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
export default Resilience;
