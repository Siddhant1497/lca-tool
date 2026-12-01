import React from 'react';
import { useStore } from '../store';
import { SCENARIOS, emptyData, type AppData } from '../types';
import { STATUS_LABEL } from '../data/hazards';
import { kindById } from '../data/studies';
import { Icon, Score } from '../components/ui';

const csvCell = (v: string | number) => `"${String(v).replace(/"/g, '""')}"`;
const save = (name: string, body: string, type: string) => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([body], { type })); a.download = name; a.click(); URL.revokeObjectURL(a.href); };

const Report: React.FC = () => {
  const { data, summary: S, replace } = useStore();
  const st = data.site; const horizon = st.horizon;
  const file = st.name.replace(/\W+/g, '_');
  const exportCsv = () => {
    const rows: (string | number)[][] = [['Hazard', 'Group', 'Type', `Likelihood today`, `Likelihood ${horizon}`, 'Impact', 'Risk today (/25)', `Risk ${horizon} (/25)`, 'Residual (/25)', 'Residual band', 'Measures (status)', 'External evidence', 'Notes']];
    for (const r of S.rows) rows.push([r.def.label, r.def.group, r.def.type, r.st.now || '', r.st.future || '', r.st.impact || '', r.inherentNow || '', r.inherentFuture || '', r.assessed ? r.residual.toFixed(1) : '', r.assessed ? r.bandResidual : 'Not assessed',
      r.def.measures.filter((m) => (r.st.measures[m.id] ?? 'none') !== 'none').map((m) => `${m.label} [${STATUS_LABEL[r.st.measures[m.id]]}]`).join('; '), r.evidence.map((e) => `${e.title}: ${e.label}`).join('; '), r.st.notes]);
    save(`Risk_register_${file}.csv`, rows.map((r) => r.map(csvCell).join(',')).join('\n'), 'text/csv;charset=utf-8');
  };
  const exportJson = () => save(`Resilience_${file}.json`, JSON.stringify(data, null, 2), 'application/json');
  const importJson = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]; if (!f) return;
    f.text().then((t) => { try { const p = JSON.parse(t) as Partial<AppData>; if (!p.site || !p.hazards) throw new Error(); const b = emptyData(); replace({ ...b, ...p, site: { ...b.site, ...p.site } } as AppData); } catch { alert('Not a valid resilience project file.'); } });
  };
  return (
    <div>
      <div className="ph"><div><div className="ph-eyebrow">Output</div><div className="ph-title">Report & export</div><div className="ph-sub">Print this page to PDF, download the risk register, or save the whole project.</div></div>
        <div className="ph-actions"><button className="btn btn-pri" onClick={() => window.print()}><Icon name="print" size={15} /> Print / save as PDF</button>
          <button className="btn btn-out" onClick={exportCsv}><Icon name="download" size={15} /> Risk register CSV</button>
          <button className="btn btn-out" onClick={exportJson}><Icon name="download" size={15} /> Save project</button>
          <label className="btn btn-out" style={{ cursor: 'pointer' }}><Icon name="upload" size={15} /> Load project<input type="file" accept=".json" hidden onChange={importJson} /></label></div></div>
      <div className="stack">
        <div className="card"><div className="card-title">Climate risk and adaptation assessment: {st.name}</div>
          <p style={{ fontSize: '.88rem' }}>{st.assetType}{st.location && `, ${st.location}`}{st.country && `, ${st.country}`}. Operating {st.commissioning}–{st.commissioning + st.designLife}. Scenario {SCENARIOS[st.scenario]}; horizon {horizon}.</p>
          <p style={{ fontSize: '.88rem', marginTop: 8 }}>{S.assessed} of {S.rows.length} hazards assessed. {S.highFuture} are high or extreme at {horizon} before adaptation; {S.highResidual} remain high or extreme after the measures selected. {S.evidenceCovered} of the assessed hazards are supported by external evidence ({data.studies.length} studies).</p>
          {S.assessed < S.rows.length && <p className="hint" style={{ marginTop: 8 }}>Not assessed: {S.rows.filter((r) => !r.assessed).map((r) => r.def.label).join(', ')}. State the reason for excluding each one.</p>}</div>
        <div className="card"><div className="card-title">Risk register</div><div className="tbl-wrap"><table>
          <thead><tr><th>Hazard</th><th>Today</th><th>{horizon}</th><th>Residual</th><th>Measures</th><th>Evidence</th></tr></thead><tbody>
            {S.rows.filter((r) => r.assessed).map((r) => (<tr key={r.def.id}><td className="cell-main">{r.def.label}<div className="cell-sub">{r.def.group}</div></td>
              <td><Score score={r.inherentNow} band={r.bandNow} /></td><td><Score score={r.inherentFuture} band={r.bandFuture} /></td><td><Score score={r.residual} band={r.bandResidual} /></td>
              <td className="cell-sub">{r.def.measures.filter((m) => (r.st.measures[m.id] ?? 'none') !== 'none').map((m) => `${m.label} (${STATUS_LABEL[r.st.measures[m.id]].toLowerCase()})`).join('; ') || 'None'}</td>
              <td className="cell-sub">{r.evidence.map((e) => `${e.title.replace(/ \(.*\)/, '')}: ${e.label}`).join('; ') || '—'}</td></tr>))}</tbody></table></div></div>
        <div className="card"><div className="card-title">External studies</div>{data.studies.length === 0 ? <p className="muted">None recorded.</p> : <ul style={{ paddingLeft: 18, fontSize: '.86rem', lineHeight: 1.8 }}>
          {data.studies.map((s) => <li key={s.id}><b>{s.title}</b> ({kindById(s.kind)?.label}), {s.date}{s.source && `, ${s.source}`}{s.value != null && `. Score ${s.value}/${s.max}`}{s.notes && `. ${s.notes}`}</li>)}</ul>}</div>
        <div className="card"><div className="card-title">Rating-system readiness</div>
          <table><thead><tr><th>System</th><th>Done</th><th>Applicable</th><th>Readiness</th></tr></thead><tbody>{S.systems.map((s) => <tr key={s.id}><td>{s.label}</td><td>{s.done}</td><td>{s.applicable}</td><td>{s.pct == null ? '—' : `${s.pct}%`}</td></tr>)}</tbody></table></div>
        <p className="hint">Screening tool. Likelihood and impact ratings are the assessor's judgement, measure effects are indicative, and framework items are paraphrases. Confirm requirements against the current text of each framework and use site-specific studies for decisions.</p>
      </div>
    </div>
  );
};
export default Report;
