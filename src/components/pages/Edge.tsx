import React, { useEffect, useMemo, useState } from 'react';
import { useHub } from '../../context/HubContext';
import { EDGE_MEASURES, EDGE_META, EDGE_STATUSES, EDGE_TYPOLOGIES, edgeLevel, edgeProgress, newEdgeProject,
  type EdgeCat, type EdgeProject, type EdgeMeasureState, type EdgeStatus } from '../../utils/edge';
import { uid } from '../../utils/hub';
import { ask } from '../../utils/platform';
import Icon from '../ui/Icon';
import EmptyState from '../ui/EmptyState';
import Kpi from '../ui/Kpi';
import { useToast } from '../ui/Toast';

const STATUS_TONE: Record<EdgeStatus, string> = { 'Not started': 'b-na', Collecting: 'b-warn', Ready: 'b-pri', Submitted: 'b-info', 'Auditor query': 'b-fail', Accepted: 'b-pass' };
const LEVEL_TONE = { 'Not yet': 'err', 'EDGE Certified': 's2', 'EDGE Advanced': 'acc', 'EDGE Zero Carbon': 's1' } as const;
const CATS: EdgeCat[] = ['Energy', 'Water', 'Materials'];

const NumBox: React.FC<{ value: number | null; onChange: (v: number | null) => void; label: string; suffix?: string; max?: number }> = ({ value, onChange, label, suffix = '%', max = 100 }) => {
  const [d, setD] = useState(value == null ? '' : String(value));
  useEffect(() => { if ((d === '' ? null : Number(d)) !== value) setD(value == null ? '' : String(value)); }, [value]);   // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <div className="row" style={{ gap: 6, alignItems: 'center' }}>
      <input type="number" inputMode="decimal" aria-label={label} value={d} min={0} max={max} step={0.1} style={{ maxWidth: 110 }}
        onChange={(e) => { setD(e.target.value); const v = e.target.value.trim() === '' ? null : Number(e.target.value); if (v === null || Number.isFinite(v)) onChange(v); }} />
      <span className="muted">{suffix}</span>
    </div>
  );
};

const Bar: React.FC<{ v: number | null; marks: number[]; label: string }> = ({ v, marks, label }) => {
  const pct = Math.max(0, Math.min(100, v ?? 0));
  const ok = v != null && v >= marks[0];
  return (
    <div style={{ marginBottom: 12 }}>
      <div className="row" style={{ justifyContent: 'space-between', fontSize: '.84rem', fontWeight: 600, marginBottom: 4 }}>
        <span>{label}</span><span style={{ color: v == null ? 'var(--muted)' : ok ? 'var(--acc)' : 'var(--err)' }}>{v == null ? 'not entered' : `${v}%`}</span>
      </div>
      <div style={{ position: 'relative', height: 10, borderRadius: 6, background: 'var(--surf-2)', border: '1px solid var(--border)' }}>
        <div style={{ width: `${pct}%`, height: '100%', borderRadius: 6, background: ok ? 'var(--acc)' : 'var(--warn)' }} />
        {marks.map((m) => <span key={m} title={`${m}%`} style={{ position: 'absolute', left: `${m}%`, top: -3, bottom: -3, width: 2, background: 'var(--text)', opacity: 0.6 }} />)}
      </div>
      <div className="row" style={{ justifyContent: 'space-between', fontSize: '.7rem', color: 'var(--muted)', marginTop: 2 }}>
        <span>0</span>{marks.map((m) => <span key={m}>{m}% {m === 20 ? 'Certified' : 'Advanced'}</span>)}<span>100</span>
      </div>
    </div>
  );
};

const Edge: React.FC = () => {
  const { hub, dispatch } = useHub();
  const toast = useToast();
  const list = hub.edge ?? [];
  const [activeId, setActiveId] = useState<string | null>(list[0]?.id ?? null);
  const [cat, setCat] = useState<EdgeCat>('Energy');
  const [onlyClaimed, setOnlyClaimed] = useState(false);
  const [open, setOpen] = useState<string | null>(null);
  const p = list.find((x) => x.id === activeId) ?? list[0];
  const save = (next: EdgeProject) => dispatch({ type: 'UPSERT_EDGE', item: next });
  const create = () => { const x = newEdgeProject(uid(), `EDGE project ${list.length + 1}`); save(x); setActiveId(x.id); };

  const lvl = useMemo(() => (p ? edgeLevel(p) : null), [p]);
  const prog = useMemo(() => (p ? edgeProgress(p) : null), [p]);

  if (!p || !lvl || !prog) {
    return (
      <div>
        <div className="ph"><div><div className="ph-eyebrow">Certifications</div><div className="ph-title">EDGE</div>
          <div className="ph-sub">Track an EDGE project: level from the EDGE App results, the gap to Advanced and Zero Carbon, and the audit evidence for every measure.</div></div></div>
        <div className="card"><EmptyState icon={<Icon name="building" size={30} />} title="No EDGE projects yet"
          body={`All ${EDGE_MEASURES.length} EDGE v3 measures with the official evidence lists for the preliminary and post-construction audits.`}>
          <button className="btn btn-pri btn-lg" onClick={create}><Icon name="plus" size={16} />New EDGE project</button>
        </EmptyState></div>
      </div>
    );
  }

  const ms = (id: string): EdgeMeasureState => p.measures[id] ?? { claimed: false };
  const setM = (id: string, patch: Partial<EdgeMeasureState>) => save({ ...p, measures: { ...p.measures, [id]: { ...ms(id), ...patch } } });
  const stageKey = p.stage === 'Preliminary' ? 'design' : 'post';
  const shown = EDGE_MEASURES.filter((m) => m.cat === cat && (!onlyClaimed || ms(m.id).claimed));
  const exportXlsx = async () => {
    try { const { exportEdgeWorkbook } = await import('../../utils/edgeXlsx'); if (await exportEdgeWorkbook(p)) toast('Evidence tracker exported'); }
    catch (e) { toast(`Export failed: ${(e as Error).message}`, 'err'); }
  };

  return (
    <div>
      <div className="ph">
        <div>
          <div className="ph-eyebrow">Certifications · EDGE v3</div>
          <div className="ph-title">{p.name}</div>
          <div className="ph-sub">Savings come from the IFC EDGE App; this page checks the level and tracks the audit evidence for each claimed measure.</div>
        </div>
        <div className="ph-actions">
          {list.length > 1 && <select value={p.id} aria-label="EDGE project" onChange={(e) => setActiveId(e.target.value)}>{list.map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}</select>}
          <button className="btn btn-out" onClick={create}><Icon name="plus" size={16} />New project</button>
          <button className="btn btn-pri" onClick={exportXlsx}><Icon name="sheet" size={16} />Export evidence tracker</button>
        </div>
      </div>

      <div className="kpi-grid">
        <Kpi i={0} icon="check" tone={LEVEL_TONE[lvl.level]} label="Level" value={lvl.level} foot={lvl.gaps[0] ?? (lvl.level === 'EDGE Zero Carbon' ? `Certificate valid ${lvl.zc.expiry}` : 'All thresholds met')} />
        <Kpi i={1} icon="clipboard" tone="pri" label="Measures claimed" value={prog.claimed} foot={`${prog.ready} with all ${p.stage.toLowerCase()} evidence`} />
        <Kpi i={2} icon="file" tone="acc" label={`${p.stage} evidence`} value={`${prog.pct}%`} foot={`${prog.done} of ${prog.docs} documents in hand`} />
        <Kpi i={3} icon="alert" tone={prog.byStatus['Auditor query'] ? 'err' : 's2'} label="Auditor queries" value={prog.byStatus['Auditor query']} foot={`${prog.byStatus.Accepted} accepted · ${prog.byStatus.Submitted} submitted`} />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 420px), 1fr))', gap: 16, marginBottom: 16 }}>
        <section className="card rise">
          <div className="card-hd"><div><div className="t">Project and EDGE App results</div><div className="s">Enter the savings shown on the EDGE App results tab.</div></div></div>
          <div className="form-grid">
            <div className="field span2"><label>Project name</label><input value={p.name} onChange={(e) => save({ ...p, name: e.target.value })} /></div>
            <div className="field"><label>Typology</label><select value={p.typology} onChange={(e) => save({ ...p, typology: e.target.value })}>{EDGE_TYPOLOGIES.map((t) => <option key={t}>{t}</option>)}</select></div>
            <div className="field"><label>Audit stage</label><select value={p.stage} onChange={(e) => save({ ...p, stage: e.target.value as EdgeProject['stage'] })}><option>Preliminary</option><option>Post-construction</option></select></div>
            <div className="field"><label>Energy savings</label><NumBox label="Energy savings" value={p.results.energy} onChange={(v) => save({ ...p, results: { ...p.results, energy: v } })} /></div>
            <div className="field"><label>Water savings</label><NumBox label="Water savings" value={p.results.water} onChange={(v) => save({ ...p, results: { ...p.results, water: v } })} /></div>
            <div className="field"><label>Materials savings (embodied carbon)</label><NumBox label="Materials savings" value={p.results.materials} onChange={(v) => save({ ...p, results: { ...p.results, materials: v } })} /></div>
          </div>
          <div style={{ marginTop: 14 }}>
            <Bar label="Energy" v={p.results.energy} marks={[20, 40]} />
            <Bar label="Water" v={p.results.water} marks={[20]} />
            <Bar label="Materials" v={p.results.materials} marks={[20]} />
          </div>
          {lvl.gaps.length > 0 && <ul style={{ margin: '4px 0 0', paddingLeft: 18, fontSize: '.82rem', color: 'var(--muted)' }}>{lvl.gaps.map((g) => <li key={g}>{g}</li>)}</ul>}
        </section>

        <section className="card rise">
          <div className="card-hd"><div><div className="t">EDGE Zero Carbon readiness</div><div className="s">Operational stage: 12 months of data after EDGE Advanced.</div></div></div>
          <div className="form-grid">
            <div className="field"><label>On-site renewables</label><NumBox label="On-site renewables" value={p.zc.onsitePct} onChange={(v) => save({ ...p, zc: { ...p.zc, onsitePct: v ?? 0 } })} suffix="% of emissions" max={200} /></div>
            <div className="field"><label>Off-site renewables (RECs retired)</label><NumBox label="Off-site renewables" value={p.zc.offsitePct} onChange={(v) => save({ ...p, zc: { ...p.zc, offsitePct: v ?? 0 } })} suffix="%" max={200} /></div>
            <div className="field"><label>Carbon offsets</label><NumBox label="Carbon offsets" value={p.zc.offsetPct} onChange={(v) => save({ ...p, zc: { ...p.zc, offsetPct: v ?? 0 } })} suffix="%" max={200} /></div>
            <div className="field"><label>Months of data</label><NumBox label="Months of data" value={p.zc.months} onChange={(v) => save({ ...p, zc: { ...p.zc, months: v ?? 0 } })} suffix="months" max={60} /></div>
            {!['Homes', 'Apartments'].includes(p.typology) && <div className="field"><label>Average occupancy</label><NumBox label="Occupancy" value={p.zc.occupancyPct} onChange={(v) => save({ ...p, zc: { ...p.zc, occupancyPct: v ?? 0 } })} /></div>}
          </div>
          <ul style={{ listStyle: 'none', padding: 0, margin: '12px 0 0', display: 'grid', gap: 6 }}>
            {lvl.zc.checks.map((c) => <li key={c.label} className="row" style={{ gap: 8, alignItems: 'flex-start', fontSize: '.84rem' }}>
              <span className={`badge ${c.ok ? 'b-pass' : 'b-fail'}`}>{c.ok ? 'Met' : 'Not yet'}</span><span>{c.label}</span></li>)}
          </ul>
          <div className="hint" style={{ marginTop: 10 }}>Order of preference: efficiency, then on-site renewables, then off-site renewables, then offsets. Certificate valid 4 years if met fully on-site, 2 years with off-site renewables or offsets.</div>
        </section>
      </div>

      <section className="card rise">
        <div className="card-hd">
          <div><div className="t">Measures and audit evidence</div><div className="s">Tick the measures claimed in the EDGE App, then the documents in hand for the {p.stage.toLowerCase()} audit. Evidence lists are from the IFC EDGE v3 user guides.</div></div>
          <div className="r"><label className="row" style={{ gap: 6, fontSize: '.84rem' }}><input type="checkbox" checked={onlyClaimed} onChange={(e) => setOnlyClaimed(e.target.checked)} />Claimed only</label></div>
        </div>
        <div className="tabs" style={{ marginBottom: 8 }}>
          {CATS.map((c) => <button key={c} className={`tab${cat === c ? ' active' : ''}`} onClick={() => setCat(c)}>{c}<span className="count">{EDGE_MEASURES.filter((m) => m.cat === c && ms(m.id).claimed).length}/{EDGE_MEASURES.filter((m) => m.cat === c).length}</span></button>)}
        </div>
        <div className="tbl-wrap"><table>
          <thead><tr><th>Claimed</th><th>Measure</th><th>Evidence</th><th>Status</th><th>Owner</th></tr></thead>
          <tbody>
            {shown.map((m) => {
              const st = ms(m.id); const docs = m[stageKey]; const got = st[stageKey] ?? []; const n = docs.filter((_, i) => got[i]).length;
              const isOpen = open === m.id;
              return (
                <React.Fragment key={m.id}>
                  <tr style={{ opacity: st.claimed ? 1 : 0.6, cursor: 'pointer' }} onClick={() => setOpen(isOpen ? null : m.id)}>
                    <td onClick={(e) => e.stopPropagation()}><input type="checkbox" aria-label={`Claim ${m.id}`} checked={st.claimed} onChange={(e) => setM(m.id, { claimed: e.target.checked })} /></td>
                    <td><div className="cell-main"><span className="mono" style={{ marginRight: 8 }}>{m.id}</span>{m.name}</div>{st.value && <div className="cell-sub">Value in EDGE App: {st.value}</div>}</td>
                    <td><span className={`badge ${!st.claimed ? 'b-na' : n === docs.length ? 'b-pass' : n ? 'b-warn' : 'b-fail'}`}>{n}/{docs.length}</span></td>
                    <td onClick={(e) => e.stopPropagation()}>
                      <select value={st.status ?? 'Not started'} aria-label={`Status ${m.id}`} disabled={!st.claimed} onChange={(e) => setM(m.id, { status: e.target.value as EdgeStatus })} className={`badge ${STATUS_TONE[st.status ?? 'Not started']}`} style={{ border: 'none' }}>
                        {EDGE_STATUSES.map((s) => <option key={s}>{s}</option>)}
                      </select>
                    </td>
                    <td onClick={(e) => e.stopPropagation()}><input value={st.owner ?? ''} placeholder="e.g. MEP" aria-label={`Owner ${m.id}`} disabled={!st.claimed} style={{ maxWidth: 130 }} onChange={(e) => setM(m.id, { owner: e.target.value })} /></td>
                  </tr>
                  {isOpen && (
                    <tr><td colSpan={5} style={{ background: 'var(--surf-2)' }}>
                      <div style={{ padding: '6px 4px', display: 'grid', gap: 10 }}>
                        {m.intent && <div className="hint">{m.intent}</div>}
                        {(['design', 'post'] as const).map((k) => (
                          <div key={k}>
                            <div className="cell-main" style={{ marginBottom: 4 }}>{k === 'design' ? 'Preliminary (design) stage' : 'Post-construction stage'}{k === stageKey && <span className="badge b-pri" style={{ marginLeft: 6 }}>Current stage</span>}</div>
                            <div style={{ display: 'grid', gap: 4 }}>
                              {m[k].map((doc, i) => (
                                <label key={i} style={{ display: 'flex', gap: 8, alignItems: 'flex-start', fontSize: '.82rem', cursor: 'pointer' }}>
                                  <input style={{ flexShrink: 0, marginTop: 2 }} type="checkbox" checked={!!st[k]?.[i]} onChange={(e) => { const arr = [...(st[k] ?? [])]; arr[i] = e.target.checked; setM(m.id, { [k]: arr, claimed: true }); }} />
                                  <span style={{ flex: 1, minWidth: 0 }}>{doc}</span>
                                </label>
                              ))}
                            </div>
                          </div>
                        ))}
                        <div className="form-grid">
                          <div className="field"><label>Value entered in EDGE App</label><input value={st.value ?? ''} placeholder="e.g. WWR 28%, COP 6.1, 6 L/min" onChange={(e) => setM(m.id, { value: e.target.value })} /></div>
                          <div className="field span2"><label>Notes / auditor query</label><input value={st.note ?? ''} placeholder="e.g. Auditor asked for the glazing test certificate" onChange={(e) => setM(m.id, { note: e.target.value })} /></div>
                        </div>
                      </div>
                    </td></tr>
                  )}
                </React.Fragment>
              );
            })}
          </tbody>
        </table></div>
        <div className="hint" style={{ marginTop: 8 }}>
          Source: <a href={EDGE_META.urls.Energy} target="_blank" rel="noreferrer">Energy</a>, <a href={EDGE_META.urls.Water} target="_blank" rel="noreferrer">Water</a> and <a href={EDGE_META.urls.Materials} target="_blank" rel="noreferrer">Materials</a> user guides and <a href={EDGE_META.urls.Certification} target="_blank" rel="noreferrer">Certification Guidance</a> (IFC, EDGE v3, Rev 1). Long items are shortened; check the guide for the full wording.
        </div>
      </section>

      <div className="row" style={{ justifyContent: 'flex-end', marginTop: 12 }}>
        <button className="btn btn-danger-out btn-sm" onClick={async () => { if (await ask(`Delete EDGE project "${p.name}"?`)) { dispatch({ type: 'DELETE_EDGE', id: p.id }); setActiveId(null); } }}><Icon name="trash" size={14} />Delete this project</button>
      </div>
    </div>
  );
};

export default Edge;
