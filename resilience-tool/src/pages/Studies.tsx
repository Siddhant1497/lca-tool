import React, { useState } from 'react';
import { useStore, uid } from '../store';
import { STUDY_KINDS, SCALE_LEVELS, kindById } from '../data/studies';
import { HAZARDS } from '../data/hazards';
import { Empty, Icon } from '../components/ui';
import type { Study } from '../types';

const Studies: React.FC = () => {
  const { data, update } = useStore();
  const [kind, setKind] = useState('thinkhazard');
  const add = () => {
    const k = kindById(kind)!;
    update((d) => ({ ...d, studies: [...d.studies, { id: uid(), kind, title: k.label.replace(/ \(.*\)/, ''), date: new Date().toISOString().slice(0, 10), source: '', notes: '', levels: {}, value: null, max: 100 }] }));
  };
  const patch = (id: string, p: Partial<Study>) => update((d) => ({ ...d, studies: d.studies.map((s) => (s.id === id ? { ...s, ...p } : s)) }));
  const k0 = kindById(kind)!;
  return (
    <div>
      <div className="ph"><div><div className="ph-eyebrow">Evidence & standards</div><div className="ph-title">External studies</div>
        <div className="ph-sub">Record what ThinkHazard, resilience indices and other studies say, and compare it with your own ratings.</div></div></div>
      <div className="card note" style={{ marginBottom: 14 }}><Icon name="info" size={16} /><div>This tool does not fetch data from these services. Look the site up on the service, then copy the result into a study record. Hazard studies feed the evidence chips on the Risk assessment page; index studies (such as BRIC) are shown on the Overview.</div></div>
      <div className="card" style={{ marginBottom: 14 }}>
        <div className="card-title">Add a study</div>
        <div className="row"><select className="inp" style={{ maxWidth: 420 }} value={kind} onChange={(e) => setKind(e.target.value)} aria-label="Study type">{STUDY_KINDS.map((k) => <option key={k.id} value={k.id}>{k.label}</option>)}</select>
          <button className="btn btn-pri" onClick={add}><Icon name="plus" size={15} /> Add</button>
          {k0.url && <a className="btn btn-out" href={k0.url} target="_blank" rel="noreferrer"><Icon name="link" size={15} /> Open {new URL(k0.url).hostname}</a>}</div>
        <p className="hint" style={{ marginTop: 10 }}>{k0.how}</p>
      </div>
      {data.studies.length === 0 ? <div className="card"><Empty title="No studies recorded" body="Add a ThinkHazard lookup first: it covers heat, floods, cyclone, earthquake, landslide, tsunami, wildfire and water scarcity for most locations." /></div> : (
        <div className="stack">{data.studies.map((s) => {
          const k = kindById(s.kind)!;
          const hazards = HAZARDS.filter((h) => !k.hazards || k.hazards.includes(h.id));
          return (
            <div className="card" key={s.id}>
              <div className="card-hd"><div><div className="t">{k.label}</div><div className="s">{k.scale === 'index' ? 'Resilience index' : k.scale === 'think4' ? 'ThinkHazard levels' : '5-level hazard ratings'}</div></div>
                <div className="r"><button className="btn btn-sm btn-del" onClick={() => update((d) => ({ ...d, studies: d.studies.filter((x) => x.id !== s.id) }))}>Delete</button></div></div>
              <div className="form-grid" style={{ marginBottom: 14 }}>
                <div className="field"><label>Title</label><input value={s.title} onChange={(e) => patch(s.id, { title: e.target.value })} /></div>
                <div className="field"><label>Date of lookup</label><input type="date" value={s.date} onChange={(e) => patch(s.id, { date: e.target.value })} /></div>
                <div className="field"><label>Source / link / report reference</label><input value={s.source} onChange={(e) => patch(s.id, { source: e.target.value })} /></div>
                {k.scale === 'index' && <>
                  <div className="field"><label>Score</label><input type="number" value={s.value ?? ''} onChange={(e) => patch(s.id, { value: e.target.value === '' ? null : Number(e.target.value) })} /></div>
                  <div className="field"><label>Scale maximum</label><input type="number" min={1} value={s.max} onChange={(e) => patch(s.id, { max: Number(e.target.value) || 100 })} /></div></>}
                <div className="field full"><label>Notes / findings</label><textarea rows={2} value={s.notes} onChange={(e) => patch(s.id, { notes: e.target.value })} /></div>
              </div>
              {k.scale !== 'index' && <div className="lvl">{hazards.map((h) => (
                <div key={h.id}><span>{h.label}</span>
                  <select value={s.levels[h.id] ?? 0} aria-label={`${h.label} level`} onChange={(e) => patch(s.id, { levels: { ...s.levels, [h.id]: Number(e.target.value) } })}>
                    <option value={0}>Not covered</option>{SCALE_LEVELS[k.scale as 'think4' | 'five'].map((l) => <option key={l.v} value={l.v}>{l.label}</option>)}</select></div>))}</div>}
            </div>);
        })}</div>)}
    </div>
  );
};
export default Studies;
