import React from 'react';
import { useStore } from '../store';
import { HAZARDS, LIKELIHOOD, IMPACT, BAND_BADGE } from '../data/hazards';
import { blankHazard } from '../utils/assess';
import { Icon } from '../components/ui';
import { SCENARIOS, type HazardState } from '../types';

const Risk: React.FC = () => {
  const { data, update, summary, go } = useStore();
  const set = (id: string, patch: Partial<HazardState>) => update((d) => ({ ...d, hazards: { ...d.hazards, [id]: { ...blankHazard(), ...d.hazards[id], ...patch } } }));
  const horizon = data.site.horizon;
  return (
    <div>
      <div className="ph"><div><div className="ph-eyebrow">Assessment</div><div className="ph-title">Risk assessment</div>
        <div className="ph-sub">{summary.assessed} of {HAZARDS.length} hazards assessed · {SCENARIOS[data.site.scenario]} · horizon {horizon}</div></div>
        <div className="ph-actions"><button className="btn btn-out" onClick={() => go('studies')}>Record an external study</button></div></div>
      <div className="card note" style={{ marginBottom: 14 }}><Icon name="info" size={16} /><div>
        For each hazard rate how likely it is <b>today</b> and at your <b>{horizon}</b> horizon under the chosen scenario, and how severe the <b>impact</b> would be for this asset (exposure and vulnerability combined).
        Evidence chips show what your recorded external studies say, so you can check your ratings against them. Choose adaptation measures on the next page.</div></div>
      <div className="stack">
        {summary.rows.map((r) => {
          const { def, st } = r;
          const ev = r.evidence;
          return (
            <div className="card" key={def.id}>
              <div className="card-hd">
                <div className="card-ic">{def.short}</div>
                <div><div className="t">{def.label}</div><div className="s">{def.group} · {def.type} · {def.blurb}</div></div>
                <div className="r">
                  {r.assessed ? <>
                    <span className={`badge ${BAND_BADGE[r.bandNow]}`}>Today {r.inherentNow}</span>
                    <span className={`badge ${BAND_BADGE[r.bandFuture]}`}>{horizon}: {r.inherentFuture} · {r.bandFuture}</span>
                    <span className={`badge ${BAND_BADGE[r.bandResidual]}`}>Residual {r.residual.toFixed(1)}</span>
                  </> : <span className="badge b-na">Not assessed</span>}
                </div>
              </div>
              <div className="form-grid">
                <div className="field"><label>Likelihood today</label>
                  <select value={st.now} onChange={(e) => set(def.id, { now: Number(e.target.value) })}>{LIKELIHOOD.map((l, i) => <option key={l} value={i}>{i ? `${i} – ${l}` : l}</option>)}</select></div>
                <div className="field"><label>Likelihood at {horizon}</label>
                  <select value={st.future} onChange={(e) => set(def.id, { future: Number(e.target.value) })}>{LIKELIHOOD.map((l, i) => <option key={l} value={i}>{i ? `${i} – ${l}` : l}</option>)}</select></div>
                <div className="field"><label>Impact on this asset</label>
                  <select value={st.impact} onChange={(e) => set(def.id, { impact: Number(e.target.value) })}>{IMPACT.map((l, i) => <option key={l} value={i}>{i ? `${i} – ${l}` : l}</option>)}</select></div>
                <div className="field"><label>Notes / basis for the rating</label><input value={st.notes} onChange={(e) => set(def.id, { notes: e.target.value })} placeholder="Source, assumption, site detail" /></div>
              </div>
              <div className="row" style={{ marginTop: 12, gap: 6 }}>
                <span className="hint">External evidence:</span>
                {ev.length === 0 ? <span className="hint">none recorded. Where to look: {def.sources}</span> : ev.map((e) => <span key={e.studyId} className="badge b-info" title={e.title}>{e.title.replace(/ \(.*\)/, '')}: {e.label}</span>)}
                {r.gap != null && r.gap >= 2 && <span className="badge b-warn">Studies rate higher than you. <button className="btn-link" style={{ background: 'none', border: 0, color: 'inherit', textDecoration: 'underline', cursor: 'pointer', font: 'inherit' }} onClick={() => set(def.id, { future: Math.min(5, r.maxEvidence) })}>Adopt {r.maxEvidence}</button></span>}
                {r.gap != null && r.gap <= -2 && <span className="badge b-warn">You rate higher than the studies. Check the basis.</span>}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
export default Risk;
