import React from 'react';
import { useStore } from '../store';
import { STATUS_LABEL, BAND_BADGE } from '../data/hazards';
import type { MeasureStatus } from '../types';
import { blankHazard } from '../utils/assess';
import { Empty } from '../components/ui';

const COST = { low: ['b-pass', 'Low cost'], medium: ['b-warn', 'Medium cost'], high: ['b-fail', 'High cost'] } as const;

const Adaptation: React.FC = () => {
  const { update, summary, go } = useStore();
  const setM = (hid: string, mid: string, status: MeasureStatus) =>
    update((d) => { const h = { ...blankHazard(), ...d.hazards[hid] }; return { ...d, hazards: { ...d.hazards, [hid]: { ...h, measures: { ...h.measures, [mid]: status } } } }; });
  const rows = summary.rows.filter((r) => r.assessed).sort((a, b) => b.inherentFuture - a.inherentFuture);
  const t = summary.measureTotals;
  return (
    <div>
      <div className="ph"><div><div className="ph-eyebrow">Assessment</div><div className="ph-title">Adaptation plan</div>
        <div className="ph-sub">{t.implemented} implemented · {t.designed} in design · {t.planned} planned. Measures count by how far they are delivered.</div></div></div>
      {rows.length === 0 ? <div className="card"><Empty title="No hazards assessed yet" body="Rate likelihood and impact for the hazards first. Adaptation measures are then listed for each one, highest risk first.">
        <button className="btn btn-pri" onClick={() => go('risk')}>Go to risk assessment</button></Empty></div> : (
        <div className="stack">
          {summary.gaps.length > 0 && <div className="card" style={{ borderColor: 'var(--warn)' }}><b>{summary.gaps.length} high or extreme hazard{summary.gaps.length > 1 ? 's have' : ' has'} no measure selected:</b> {summary.gaps.map((g) => g.def.label).join(', ')}.</div>}
          {rows.map((r) => (
            <div className="card" key={r.def.id}>
              <div className="card-hd"><div className="card-ic">{r.def.short}</div><div><div className="t">{r.def.label}</div>
                <div className="s">Future risk {r.inherentFuture} → residual {r.residual.toFixed(1)} (measures remove {Math.round(r.reduction * 100)}%)</div></div>
                <div className="r"><span className={`badge ${BAND_BADGE[r.bandFuture]}`}>{r.bandFuture}</span><span>→</span><span className={`badge ${BAND_BADGE[r.bandResidual]}`}>{r.bandResidual}</span></div></div>
              <div className="stack" style={{ gap: 6 }}>
                {r.def.measures.map((m) => {
                  const s = r.st.measures[m.id] ?? 'none'; const [cc, ct] = COST[m.cost];
                  return (
                    <div key={m.id} className={`measure${s !== 'none' ? ' on' : ''}`}>
                      <span>{m.label}{m.nature && <span className="badge b-pass" style={{ marginLeft: 8 }}>Nature-based</span>}</span>
                      <span className="row" style={{ gap: 6 }}><span className="badge b-info">−{Math.round(m.effect * 100)}% risk</span><span className={`badge ${cc}`}>{ct}</span></span>
                      <select value={s} aria-label={`Status of ${m.label}`} onChange={(e) => setM(r.def.id, m.id, e.target.value as MeasureStatus)}>
                        {(Object.keys(STATUS_LABEL) as MeasureStatus[]).map((k) => <option key={k} value={k}>{STATUS_LABEL[k]}</option>)}
                      </select>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>)}
    </div>
  );
};
export default Adaptation;
