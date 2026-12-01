import React from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts';
import { useStore } from '../store';
import { sampleData } from '../data/sample';
import { Kpi, Ring, Matrix, Empty, Icon, Tip, Score, type Dot } from '../components/ui';
import { HAZARDS, BAND_BADGE } from '../data/hazards';
import { SCENARIOS } from '../types';

const Overview: React.FC = () => {
  const { data, summary: S, go, replace } = useStore();
  const horizon = data.site.horizon;
  const done = S.rows.filter((r) => r.assessed);
  const dots: Dot[] = done.map((r) => ({
    id: r.def.id, short: r.def.short, l: Math.max(1, Math.round(r.st.future * (1 - r.reduction))), c: r.st.impact, band: r.bandResidual,
    title: `${r.def.label}: residual ${r.residual.toFixed(1)}/25`,
  }));
  const chart = done.map((r) => ({ name: r.def.label.replace('Urban / surface-water flood', 'Urban flood').replace('Coastal flood / storm surge', 'Coastal flood').replace('Cyclone / storm wind', 'Cyclone').replace(' / drought', ''), Today: r.inherentNow, [`${horizon}`]: r.inherentFuture, Residual: Math.round(r.residual * 10) / 10 }));
  const readiness = S.overallReadiness;

  if (S.assessed === 0) {
    return (
      <div>
        <div className="ph"><div><div className="ph-eyebrow">Assessment</div><div className="ph-title">Overview</div><div className="ph-sub">{data.site.name}</div></div></div>
        <div className="card"><Empty title="Start with a climate risk assessment" body="Set your site and scenario, rate each hazard, record what external studies such as ThinkHazard say, choose adaptation measures, then track the rating systems you are targeting. Or load a sample to see every page filled in.">
          <button className="btn btn-pri" onClick={() => go('site')}>Set up the site</button>
          <button className="btn btn-out" onClick={() => go('risk')}>Rate hazards</button>
          <button className="btn btn-out" onClick={() => replace(sampleData())}>Load sample</button></Empty></div>
      </div>
    );
  }
  return (
    <div>
      <div className="ph"><div><div className="ph-eyebrow">Assessment</div><div className="ph-title">Overview</div>
        <div className="ph-sub">{data.site.name} · {SCENARIOS[data.site.scenario]} · horizon {horizon}</div></div>
        <div className="ph-actions"><button className="btn btn-out" onClick={() => go('report')}><Icon name="file" size={15} /> Report</button><button className="btn btn-pri" onClick={() => go('risk')}>Edit risks</button></div></div>

      <div className="kpis">
        <Kpi icon="alert" tone={S.highFuture ? 'err' : 'acc'} label={`High / extreme risks at ${horizon}`} value={S.highFuture} unit={`of ${S.assessed}`} sub="Before adaptation measures" />
        <Kpi icon="shield" tone={S.highResidual ? 'warn' : 'acc'} label="High / extreme after measures" value={S.highResidual} unit={`of ${S.assessed}`} sub={`${S.gaps.length} with no measure yet`} />
        <Kpi icon="book" tone="info" label="Backed by external evidence" value={S.evidenceCovered} unit={`of ${S.assessed}`} sub={`${data.studies.length} studies recorded`} />
        <Kpi icon="check" tone={readiness == null ? 'pri' : readiness >= 70 ? 'acc' : readiness >= 40 ? 'warn' : 'err'} label="Rating-system readiness" value={readiness == null ? '—' : `${readiness}%`} sub="Average across systems you track" />
      </div>

      <div className="grid">
        <div className="card c5"><div className="card-title">Residual risk matrix <span className="muted" style={{ fontWeight: 400, fontSize: '.78rem' }}>at {horizon}, after measures</span></div>
          <Matrix dots={dots} /><div className="hint" style={{ marginTop: 6 }}>Likelihood is plotted after measures have reduced it.</div></div>
        <div className="card c7"><div className="card-title">Risk score by hazard <span className="muted" style={{ fontWeight: 400, fontSize: '.78rem' }}>likelihood × impact, out of 25</span></div>
          <div className="chart"><ResponsiveContainer width="100%" height="100%">
            <BarChart data={chart} margin={{ top: 6, right: 6, left: -12, bottom: 28 }}>
              <CartesianGrid vertical={false} stroke="var(--border)" />
              <XAxis dataKey="name" tick={{ fontSize: 10, fill: 'var(--muted)' }} interval={0} angle={-30} textAnchor="end" height={50} axisLine={false} tickLine={false} />
              <YAxis domain={[0, 25]} tick={{ fontSize: 10, fill: 'var(--muted)' }} axisLine={false} tickLine={false} />
              <Tooltip cursor={{ fill: 'var(--hover)' }} content={<Tip />} /><Legend wrapperStyle={{ fontSize: 12 }} />
              <Bar dataKey="Today" fill="var(--info)" radius={[3, 3, 0, 0]} maxBarSize={14} />
              <Bar dataKey={`${horizon}`} fill="var(--warn)" radius={[3, 3, 0, 0]} maxBarSize={14} />
              <Bar dataKey="Residual" fill="var(--acc)" radius={[3, 3, 0, 0]} maxBarSize={14} />
            </BarChart></ResponsiveContainer></div></div>

        <div className="card c6"><div className="card-title">Priorities</div>
          <div className="tbl-wrap"><table><thead><tr><th>Hazard</th><th>Future</th><th>Residual</th><th>Measures</th></tr></thead><tbody>
            {S.priorities.slice(0, 6).map((r) => (
              <tr key={r.def.id}><td className="cell-main">{r.def.label}</td>
                <td><Score score={r.inherentFuture} band={r.bandFuture} /></td><td><Score score={r.residual} band={r.bandResidual} /></td>
                <td>{r.measuresChosen ? <span className="badge b-pass">{r.measuresChosen} selected</span> : <span className="badge b-fail">None</span>}</td></tr>))}
          </tbody></table></div></div>

        <div className="card c3"><div className="card-title">Rating systems</div>
          <div className="row" style={{ justifyContent: 'center' }}><Ring value={readiness} tone={readiness == null ? 'pri' : readiness >= 70 ? 'acc' : readiness >= 40 ? 'warn' : 'err'} sub="ready" /></div>
          <div style={{ marginTop: 12 }}>{S.systems.filter((s) => s.pct != null).slice(0, 4).map((s) => (
            <div key={s.id} style={{ marginBottom: 8, fontSize: '.78rem' }}><div className="row" style={{ justifyContent: 'space-between' }}><span>{s.label.split(' – ')[0]}</span><b>{s.pct}%</b></div>
              <div className="prog"><div className="prog-fill" style={{ width: `${s.pct}%` }} /></div></div>))}</div></div>

        <div className="card c3"><div className="card-title">Resilience indices</div>
          {S.indices.length === 0 ? <p className="hint">No index study recorded. Add BRIC or another resilience index under External studies.</p> :
            S.indices.map((s) => <div key={s.id} style={{ marginBottom: 12 }}><div style={{ fontSize: '.8rem', fontWeight: 600 }}>{s.title}</div>
              <div className="big" style={{ fontSize: '1.4rem', fontWeight: 700 }}>{s.value ?? '—'}<span className="muted" style={{ fontSize: '.78rem', fontWeight: 500 }}> / {s.max}</span></div>
              <div className="prog"><div className="prog-fill" style={{ width: `${s.value != null ? Math.min(100, (s.value / s.max) * 100) : 0}%`, background: 'var(--info)' }} /></div></div>)}</div>

        <div className="card c12"><div className="card-title">Needs attention</div>
          {S.discrepancies.length === 0 && S.gaps.length === 0 && S.assessed === HAZARDS.length ? <p className="muted">No flags.</p> : <>
            {S.assessed < HAZARDS.length && <div className="alert-row"><span>{HAZARDS.length - S.assessed} hazards are not assessed yet. Hazards not assessed are treated as not relevant, so say why in your report.</span><button className="btn btn-sm btn-out" onClick={() => go('risk')}>Assess</button></div>}
            {S.gaps.map((g) => <div className="alert-row" key={g.def.id}><span><span className={`badge ${BAND_BADGE[g.bandFuture]}`}>{g.bandFuture}</span> {g.def.label} has no adaptation measure.</span><button className="btn btn-sm btn-out" onClick={() => go('adaptation')}>Add measures</button></div>)}
            {S.discrepancies.map((g) => <div className="alert-row" key={g.def.id}><span>{g.def.label}: you rated {g.st.future}, external studies say {g.maxEvidence}. {g.gap! > 0 ? 'Review whether you are under-rating the hazard.' : 'Check the basis for your higher rating.'}</span><button className="btn btn-sm btn-out" onClick={() => go('risk')}>Review</button></div>)}</>}
        </div>
      </div>
    </div>
  );
};
export default Overview;
