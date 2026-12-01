import React, { useState } from 'react';
import { useStore, uid } from '../store';
import { SYSTEMS } from '../data/frameworks';
import { Icon } from '../components/ui';
import type { ItemStatus } from '../types';

const ST: Record<ItemStatus, string> = { todo: 'Not started', progress: 'In progress', done: 'Done', na: 'Not applicable' };

const Frameworks: React.FC = () => {
  const { data, update, summary } = useStore();
  const [sys, setSys] = useState(''); const [txt, setTxt] = useState('');
  const setItem = (id: string, p: Partial<{ status: ItemStatus; evidence: string }>) =>
    update((d) => ({ ...d, items: { ...d.items, [id]: { ...{ status: 'todo' as ItemStatus, evidence: '' }, ...d.items[id], ...p } } }));
  const row = (id: string, text: string, ref?: string, del?: () => void) => {
    const it = data.items[id] ?? { status: 'todo' as ItemStatus, evidence: '' };
    return (
      <div className="chk" key={id}><div className="body"><div>{text}{ref && <span className="cell-sub"> · {ref}</span>}</div>
        <input className="inp ev" placeholder="Evidence: document, section or note" value={it.evidence} onChange={(e) => setItem(id, { evidence: e.target.value })} /></div>
        <select value={it.status} aria-label="Status" onChange={(e) => setItem(id, { status: e.target.value as ItemStatus })}>{(Object.keys(ST) as ItemStatus[]).map((k) => <option key={k} value={k}>{ST[k]}</option>)}</select>
        {del && <button className="btn btn-sm btn-del" onClick={del}>Remove</button>}</div>);
  };
  const progress = (id: string) => summary.systems.find((s) => s.id === id);
  const customNames = [...new Set(data.custom.map((c) => c.system))];
  return (
    <div>
      <div className="ph"><div><div className="ph-eyebrow">Evidence & standards</div><div className="ph-title">Rating systems</div>
        <div className="ph-sub">Track what each framework or rating system asks for. Add your own requirements for IGBC, GRIHA or a client's list.</div></div></div>
      <div className="stack">
        {SYSTEMS.map((s) => { const p = progress(s.id); return (
          <div className="card" key={s.id}>
            <div className="card-hd"><div><div className="t">{s.label}</div><div className="s">{s.blurb}</div></div>
              <div className="r">{s.verify && <span className="badge b-warn">Verify against current guide</span>}<span className="badge b-na">{p?.done}/{p?.applicable} done</span></div></div>
            <div className="prog" style={{ marginBottom: 8 }}><div className="prog-fill" style={{ width: `${p?.pct ?? 0}%`, background: 'var(--acc)' }} /></div>
            {s.items.map((i) => row(i.id, i.text, i.ref))}
          </div>); })}
        {customNames.map((name) => { const p = progress(`custom:${name}`); return (
          <div className="card" key={name}><div className="card-hd"><div><div className="t">{name}</div><div className="s">Your own requirements</div></div><div className="r"><span className="badge b-na">{p?.done}/{p?.applicable} done</span></div></div>
            <div className="prog" style={{ marginBottom: 8 }}><div className="prog-fill" style={{ width: `${p?.pct ?? 0}%`, background: 'var(--acc)' }} /></div>
            {data.custom.filter((c) => c.system === name).map((c) => row(c.id, c.text, undefined, () => update((d) => ({ ...d, custom: d.custom.filter((x) => x.id !== c.id) }))))}</div>); })}
        <div className="card"><div className="card-title">Add your own requirement</div>
          <div className="form-grid"><div className="field"><label>Rating system / list name</label><input value={sys} onChange={(e) => setSys(e.target.value)} placeholder="e.g. IGBC Green New Buildings" list="sys-list" />
            <datalist id="sys-list">{customNames.map((n) => <option key={n} value={n} />)}</datalist></div>
            <div className="field" style={{ gridColumn: 'span 2' }}><label>Requirement</label><input value={txt} onChange={(e) => setTxt(e.target.value)} placeholder="Paste or write the requirement as it appears in your guide" /></div></div>
          <button className="btn btn-pri" style={{ marginTop: 12 }} disabled={!sys.trim() || !txt.trim()} onClick={() => { update((d) => ({ ...d, custom: [...d.custom, { id: uid(), system: sys.trim(), text: txt.trim() }] })); setTxt(''); }}><Icon name="plus" size={15} /> Add</button></div>
      </div>
    </div>
  );
};
export default Frameworks;
