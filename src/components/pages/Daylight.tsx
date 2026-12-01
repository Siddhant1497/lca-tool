import React, { useMemo, useState } from 'react';
import { useHub } from '../../context/HubContext';
import { DL_CRITERIA, ROLE_LABEL, criterion, guessRoles, newStudy, scoreStudy, splitRows, zoneFromGrid, zonesFromTable,
  type ColRole, type DaylightStudy, type DlLevel, type DlZone } from '../../utils/daylight';
import { uid } from '../../utils/hub';
import { ask } from '../../utils/platform';
import Icon from '../ui/Icon';
import EmptyState from '../ui/EmptyState';
import Kpi from '../ui/Kpi';
import { useToast } from '../ui/Toast';

const TIER = { official: { label: 'Official text', cls: 'b-pass' }, reported: { label: 'Reported', cls: 'b-info' }, verify: { label: 'Verify thresholds', cls: 'b-warn' } } as const;
const ROLES = Object.keys(ROLE_LABEL) as ColRole[];
const f1 = (v: number) => (Math.round(v * 10) / 10).toLocaleString('en-IN');
type Pending = { kind: 'table'; file: string; head: string[]; rows: string[][]; roles: ColRole[] } | { kind: 'grid'; file: string; rows: string[][]; lo: number; hi: number; cell: number };

const bandFor = (id: string): [number, number] => (id === 'igbc-nb' ? [110, 2200] : id === 'ecsbc-udi' ? [100, 2000] : [300, 3000]);

const Daylight: React.FC = () => {
  const { hub, dispatch } = useHub();
  const toast = useToast();
  const list = hub.daylight ?? [];
  const [activeId, setActiveId] = useState<string | null>(list[0]?.id ?? null);
  const [pending, setPending] = useState<Pending | null>(null);
  const [editLevels, setEditLevels] = useState(false);
  const s = list.find((x) => x.id === activeId) ?? list[0];
  const save = (next: DaylightStudy) => dispatch({ type: 'UPSERT_DAYLIGHT', item: next });
  const create = () => { const x = newStudy(uid(), `Daylight study ${list.length + 1}`); save(x); setActiveId(x.id); };
  const r = useMemo(() => (s ? scoreStudy(s) : null), [s]);

  if (!s || !r) {
    return (
      <div>
        <div className="ph"><div><div className="ph-eyebrow">Certifications</div><div className="ph-title">Daylight</div>
          <div className="ph-sub">Check daylight simulation results from DesignBuilder, Ladybug, IES VE or any spreadsheet against ECSBC 2024, LEED or IGBC.</div></div></div>
        <div className="card"><EmptyState icon={<Icon name="sun" size={30} />} title="No daylight studies yet"
          body="Import the per-zone results table (or a sensor point grid), mark the regularly occupied zones and see the area-weighted result, the level reached and the extra compliant area needed for the next one.">
          <button className="btn btn-pri btn-lg" onClick={create}><Icon name="plus" size={16} />New daylight study</button>
        </EmptyState></div>
      </div>
    );
  }

  const c = r.criterion;
  const setZone = (i: number, patch: Partial<DlZone>) => save({ ...s, zones: s.zones.map((z, j) => (j === i ? { ...z, ...patch } : z)) });

  const onFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]; e.target.value = ''; if (!f) return;
    try {
      let rows: string[][];
      if (/\.xlsx$/i.test(f.name)) {
        const { default: read } = await import('read-excel-file/browser');
        const sheets = (await read(f)) as unknown as { sheet: string; data: unknown[][] }[];
        const best = sheets.reduce((a, b) => (b.data.length > a.data.length ? b : a));
        rows = best.data.map((row) => row.map((v) => (v == null ? '' : String(v))));
      } else if (/\.(csv|txt|tsv|pts|dat)$/i.test(f.name)) rows = splitRows(await f.text());
      else throw new Error('Use a .csv, .txt or .xlsx file.');
      const numericRows = rows.filter((x) => x.length >= 3 && x.every((v) => v !== '' && Number.isFinite(Number(v.replace(/,/g, '')))));
      if (numericRows.length > rows.length * 0.8 && numericRows.length >= 4) {
        const [lo, hi] = bandFor(s.criterionId);
        setPending({ kind: 'grid', file: f.name, rows: numericRows, lo, hi, cell: 1 });
        return;
      }
      const hi = rows.findIndex((x) => x.filter((v) => v && !Number.isFinite(Number(v))).length >= 2);
      if (hi < 0) throw new Error('No header row found.');
      const head = rows[hi], body = rows.slice(hi + 1).filter((x) => x.some((v) => v));
      setPending({ kind: 'table', file: f.name, head, rows: body, roles: guessRoles(head) });
    } catch (err) { toast(`Import failed: ${(err as Error).message}`, 'err'); }
  };
  const applyPending = (replace: boolean) => {
    if (!pending) return;
    if (pending.kind === 'table') {
      const { zones, warnings } = zonesFromTable(pending.rows, pending.roles);
      if (!zones.length) { toast(warnings[0] ?? 'No zones found', 'err'); return; }
      save({ ...s, file: pending.file, zones: replace ? zones : [...s.zones, ...zones] });
      toast(`${zones.length} zone(s) imported${warnings.length ? ` · ${warnings.join(' ')}` : ''}`, warnings.length ? 'info' : 'ok');
    } else {
      const { zone, warnings } = zoneFromGrid(pending.rows, pending.lo, pending.hi, pending.file.replace(/\.[^.]+$/, ''), pending.cell);
      if (!zone) { toast(warnings[0], 'err'); return; }
      save({ ...s, file: pending.file, zones: replace ? [zone] : [...s.zones, zone] });
      toast(warnings.join(' '), 'info');
    }
    setPending(null);
  };

  const levels: DlLevel[] = s.levels ?? r.levels;
  const tier = TIER[c.tier];

  return (
    <div>
      <div className="ph">
        <div>
          <div className="ph-eyebrow">Certifications · Daylight</div>
          <div className="ph-title">{s.name}</div>
          <div className="ph-sub">{c.system}: {c.name}. {c.band}.</div>
        </div>
        <div className="ph-actions">
          {list.length > 1 && <select value={s.id} aria-label="Daylight study" onChange={(e) => setActiveId(e.target.value)}>{list.map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}</select>}
          <button className="btn btn-out" onClick={create}><Icon name="plus" size={16} />New study</button>
          <label className="btn btn-pri"><Icon name="upload" size={16} />Import results<input type="file" accept=".csv,.txt,.tsv,.xlsx,.pts,.dat" hidden onChange={onFile} /></label>
        </div>
      </div>

      <div className="kpi-grid">
        <Kpi i={0} icon="sun" tone={r.best ? 'acc' : 'err'} label="Area-weighted result" value={`${f1(r.pct)}%`} foot={c.metric} />
        <Kpi i={1} icon="check" tone={r.best ? 's1' : 'err'} label="Level reached" value={r.exempt ? 'Exempt' : r.best?.label ?? 'Not yet'} foot={!r.capOk ? `${c.cap!.metric} ${f1(r.capPct!)}% is above ${c.cap!.max}%: no points under this option` : r.next ? `Next: ${r.next.label} at ${r.next.min}%` : 'Highest level met'} />
        <Kpi i={2} icon="target" tone="pri" label="Gap to next level" value={r.next ? `${f1(r.gapPct)}%` : '—'} foot={r.next ? `${f1(r.gapArea)} m² more compliant area` : 'Nothing further to gain'} />
        <Kpi i={3} icon="ruler" tone="s2" label={c.id === 'ecsbc-udi' ? 'Above-grade area counted' : 'Regularly occupied area'} value={`${Math.round(r.area).toLocaleString('en-IN')} m²`} foot={`${s.zones.filter((z) => z.occupied).length} of ${s.zones.length} zones counted`} />
      </div>

      {pending && (
        <section className="card rise" style={{ marginBottom: 16 }}>
          <div className="card-hd"><div><div className="t">Import {pending.file}</div><div className="s">{pending.kind === 'table' ? 'Check what each column means, then import.' : 'Point grid detected: each row is a sensor point. A point passes when every lux column is inside the band.'}</div></div></div>
          {pending.kind === 'table' ? (
            <div className="tbl-wrap"><table>
              <thead><tr>{pending.head.map((h, i) => <th key={i}><div>{h || `Column ${i + 1}`}</div>
                <select aria-label={`Meaning of ${h}`} value={pending.roles[i]} onChange={(e) => setPending({ ...pending, roles: pending.roles.map((x, j) => (j === i ? e.target.value as ColRole : x)) })}>
                  {ROLES.map((ro) => <option key={ro} value={ro}>{ROLE_LABEL[ro]}</option>)}</select></th>)}</tr></thead>
              <tbody>{pending.rows.slice(0, 6).map((row, i) => <tr key={i}>{pending.head.map((_, j) => <td key={j}>{row[j]}</td>)}</tr>)}</tbody>
            </table></div>
          ) : (
            <div className="form-grid">
              <div className="field"><label>Lower limit (lux)</label><input type="number" value={pending.lo} onChange={(e) => setPending({ ...pending, lo: Number(e.target.value) })} /></div>
              <div className="field"><label>Upper limit (lux)</label><input type="number" value={pending.hi} onChange={(e) => setPending({ ...pending, hi: Number(e.target.value) })} /></div>
              <div className="field"><label>Floor area per point (m²)</label><input type="number" step={0.01} value={pending.cell} onChange={(e) => setPending({ ...pending, cell: Number(e.target.value) || 1 })} /></div>
              <div className="field"><label>Points read</label><input readOnly value={pending.rows.length} /></div>
            </div>
          )}
          <div className="row" style={{ gap: 8, marginTop: 12, flexWrap: 'wrap' }}>
            <button className="btn btn-pri" onClick={() => applyPending(true)}>Replace zones</button>
            {s.zones.length > 0 && <button className="btn btn-out" onClick={() => applyPending(false)}>Add to existing zones</button>}
            <button className="btn btn-out" onClick={() => setPending(null)}>Cancel</button>
          </div>
        </section>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 420px), 1fr))', gap: 16, marginBottom: 16 }}>
        <section className="card rise">
          <div className="card-hd"><div><div className="t">Criterion</div><div className="s">Pick the rating system and option the simulation was run for.</div></div><span className={`badge ${tier.cls}`}>{tier.label}</span></div>
          <div className="form-grid">
            <div className="field span2"><label>Study name</label><input value={s.name} onChange={(e) => save({ ...s, name: e.target.value })} /></div>
            <div className="field span2"><label>Rating system and option</label>
              <select value={s.criterionId} onChange={(e) => save({ ...s, criterionId: e.target.value, levels: undefined, category: e.target.value === 'ecsbc-udi' ? 'Business / Educational' : undefined })}>
                {DL_CRITERIA.map((x) => <option key={x.id} value={x.id}>{x.system}: {x.name}</option>)}</select></div>
            {c.categories && <div className="field"><label>Building category (Table 5.1)</label>
              <select value={s.category} onChange={(e) => save({ ...s, category: e.target.value, levels: undefined })}>{Object.keys(c.categories).map((k) => <option key={k}>{k}</option>)}</select></div>}
            <div className="field"><label>Glazing VLT modelled</label><input value={s.vlt ?? ''} placeholder="e.g. 0.42 (match the energy model)" onChange={(e) => save({ ...s, vlt: e.target.value })} /></div>
          </div>
          <div style={{ marginTop: 14 }}>
            <div style={{ position: 'relative', height: 12, borderRadius: 6, background: 'var(--surf-2)', border: '1px solid var(--border)' }}>
              <div style={{ width: `${Math.min(100, r.pct)}%`, height: '100%', borderRadius: 6, background: r.best ? 'var(--acc)' : 'var(--warn)' }} />
              {levels.map((l) => <span key={l.label + l.min} title={`${l.label}: ${l.min}%`} style={{ position: 'absolute', left: `${l.min}%`, top: -3, bottom: -3, width: 2, background: 'var(--text)', opacity: 0.6 }} />)}
            </div>
            <div className="row" style={{ justifyContent: 'space-between', fontSize: '.72rem', color: 'var(--muted)', marginTop: 4, flexWrap: 'wrap', gap: 6 }}>
              {levels.map((l) => <span key={l.label + l.min}>{l.min}% {l.label}</span>)}
            </div>
          </div>
          <div className="row" style={{ gap: 8, marginTop: 12, alignItems: 'center', flexWrap: 'wrap' }}>
            <button className="btn btn-out btn-sm" onClick={() => setEditLevels(!editLevels)}><Icon name="edit" size={14} />{editLevels ? 'Done' : 'Edit thresholds'}</button>
            {s.levels && <button className="btn-link" onClick={() => save({ ...s, levels: undefined })}>Reset to preset</button>}
          </div>
          {editLevels && (
            <div style={{ display: 'grid', gap: 6, marginTop: 10 }}>
              {levels.map((l, i) => (
                <div key={i} className="row" style={{ gap: 6, alignItems: 'center', flexWrap: 'wrap' }}>
                  <input type="number" aria-label="Threshold %" value={l.min} style={{ maxWidth: 90 }} onChange={(e) => save({ ...s, levels: levels.map((x, j) => (j === i ? { ...x, min: Number(e.target.value) } : x)) })} /><span className="muted">%</span>
                  <input aria-label="Level label" value={l.label} style={{ flex: '1 1 160px' }} onChange={(e) => save({ ...s, levels: levels.map((x, j) => (j === i ? { ...x, label: e.target.value } : x)) })} />
                  <input type="number" aria-label="Points" placeholder="pts" value={l.points ?? ''} style={{ maxWidth: 70 }} onChange={(e) => save({ ...s, levels: levels.map((x, j) => (j === i ? { ...x, points: e.target.value === '' ? undefined : Number(e.target.value) } : x)) })} />
                  <button className="icon-btn" aria-label="Remove level" onClick={() => save({ ...s, levels: levels.filter((_, j) => j !== i) })}><Icon name="x" size={14} /></button>
                </div>))}
              <button className="btn btn-out btn-sm" style={{ justifySelf: 'start' }} onClick={() => save({ ...s, levels: [...levels, { min: 90, label: 'New level' }] })}><Icon name="plus" size={14} />Add level</button>
            </div>
          )}
          <div className="hint" style={{ marginTop: 10 }}>Source: {c.source}.{c.tier === 'verify' && ' Check the thresholds against the current rating-system text for your project’s version and typology, and edit them here if they differ.'}</div>
        </section>

        <section className="card rise">
          <div className="card-hd"><div><div className="t">Where the area is lost</div><div className="s">Regularly occupied zones with the most non-compliant floor area.</div></div></div>
          {r.worst.length ? (
            <ul style={{ listStyle: 'none', padding: 0, margin: 0, display: 'grid', gap: 8 }}>
              {r.worst.map((z) => <li key={z.name} style={{ fontSize: '.85rem' }}>
                <div className="row" style={{ justifyContent: 'space-between', gap: 8 }}><b>{z.name}</b><span className="mono">{f1(z.short)} m² short</span></div>
                <div style={{ height: 6, borderRadius: 4, background: 'var(--surf-2)', marginTop: 3 }}><div style={{ width: `${z.pct}%`, height: '100%', borderRadius: 4, background: 'var(--acc)' }} /></div>
                <div className="muted" style={{ fontSize: '.75rem' }}>{f1(z.pct)}% of {f1(z.area)} m² compliant{z.cap != null ? ` · ASE ${f1(z.cap)}%` : ''}</div></li>)}
            </ul>
          ) : <p className="muted">Import results to see the zones that limit the score.</p>}
          {r.next && r.gapArea > 0 && <div className="notice info" style={{ marginTop: 12 }}><Icon name="info" size={16} /><span>To reach <b>{r.next.label}</b>, about <b>{f1(r.gapArea)} m²</b> more must comply. Options: higher-VLT glazing, light shelves, lighter interior finishes{c.id === 'ecsbc-udi' ? ', or larger or taller windows in deep plates (ECSBC counts all above-grade floor area)' : ', or reclassifying deep spaces as not regularly occupied where the rating system allows'}.</span></div>}
        </section>
      </div>

      <section className="card rise">
        <div className="card-hd"><div><div className="t">Zones</div><div className="s">{s.file ? `From ${s.file}. ` : ''}Untick zones that are not regularly occupied (stores, toilets, circulation).</div></div>
          <div className="r"><button className="btn btn-out btn-sm" onClick={() => save({ ...s, zones: [...s.zones, { name: `Zone ${s.zones.length + 1}`, area: 0, pct: 0, occupied: true }] })}><Icon name="plus" size={14} />Add zone</button>
            <button className="btn btn-out btn-sm" onClick={async () => { if (await ask(`Delete the study "${s.name}"?`)) { dispatch({ type: 'DELETE_DAYLIGHT', id: s.id }); setActiveId(null); } }}><Icon name="trash" size={14} />Delete study</button></div></div>
        {s.zones.length ? (
          <div className="tbl-wrap"><table>
            <thead><tr><th>Counted</th><th>Zone</th><th className="num">Area (m²)</th><th className="num">% compliant</th>{c.cap && <th className="num">{c.cap.metric} (%)</th>}<th className="num">Compliant (m²)</th><th /></tr></thead>
            <tbody>{s.zones.map((z, i) => <tr key={i} style={{ opacity: z.occupied ? 1 : 0.55 }}>
              <td><input type="checkbox" aria-label={`Count ${z.name}`} checked={z.occupied} onChange={(e) => setZone(i, { occupied: e.target.checked })} /></td>
              <td><input aria-label="Zone name" value={z.name} onChange={(e) => setZone(i, { name: e.target.value })} style={{ minWidth: 140 }} /></td>
              <td className="num"><input type="number" aria-label="Area" value={z.area} onChange={(e) => setZone(i, { area: Number(e.target.value) || 0 })} style={{ maxWidth: 100 }} /></td>
              <td className="num"><input type="number" aria-label="% compliant" value={Math.round(z.pct * 10) / 10} min={0} max={100} onChange={(e) => setZone(i, { pct: Number(e.target.value) || 0 })} style={{ maxWidth: 90 }} /></td>
              {c.cap && <td className="num"><input type="number" aria-label="ASE" value={z.cap ?? ''} onChange={(e) => setZone(i, { cap: e.target.value === '' ? null : Number(e.target.value) })} style={{ maxWidth: 90 }} /></td>}
              <td className="num mono">{f1((z.area * z.pct) / 100)}</td>
              <td><button className="icon-btn" aria-label={`Remove ${z.name}`} onClick={() => save({ ...s, zones: s.zones.filter((_, j) => j !== i) })}><Icon name="x" size={14} /></button></td>
            </tr>)}</tbody>
          </table></div>
        ) : <EmptyState compact icon={<Icon name="upload" size={24} />} title="No zones yet" body="Import the results table from DesignBuilder (Daylighting → results grid → export CSV), Ladybug/Honeybee or IES VE, or a sensor point grid. Columns are recognised automatically and can be corrected before importing." />}
      </section>
    </div>
  );
};
export default Daylight;
