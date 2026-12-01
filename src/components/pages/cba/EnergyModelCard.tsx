import React, { useRef, useState } from 'react';
import { parseModelFile, compareRuns, type ModelRun } from '../../../utils/energyModel';
import type { CbaState } from '../../../utils/cba';
import { CBA_MEASURES, type CbaCategory } from '../../../data/cba';
import { uid } from '../../../utils/hub';
import Icon from '../../ui/Icon';
import { useToast } from '../../ui/Toast';

const n0 = (v: number) => Math.round(v).toLocaleString('en-IN');
const PF = 0.95;

/** Category for a run's custom measure: from its name, else from the end use that changed most. */
export function guessCategory(name: string, byUse: { use: string; saving: number }[]): CbaCategory {
  const n = name.toLowerCase();
  if (/glaz|window|dgu|shgc|roof|wall|shad|insul|facade|façade|envelope|cool roof/.test(n)) return 'Envelope';
  if (/light|led|lpd|daylight/.test(n)) return 'Lighting';
  if (/pv|solar|renewable|swh/.test(n)) return 'Renewables';
  if (/chiller|vrf|hvac|ahu|vfd|pump|fan|cooling|doas|heat recovery|erv/.test(n)) return 'HVAC';
  const top = [...byUse].sort((a, b) => b.saving - a.saving)[0]?.use ?? '';
  return /Lighting/.test(top) ? 'Lighting' : /Cooling|Fans|Pumps|Heat|Humid/.test(top) ? 'HVAC' : 'Design & process';
}

/** Puts one run's saving into the measure it is assigned to (or its own custom measure). */
export function applyRun(cba: CbaState, base: ModelRun, run: ModelRun & { target: string }, prevTarget?: string): CbaState {
  const c = compareRuns(base, run);
  const kva = c.peakKw != null ? Math.max(0, c.peakKw) / PF : undefined;
  let rows = { ...cba.rows }, custom = [...cba.custom];
  const cid = `run-${run.id}`;
  if (prevTarget && prevTarget !== run.target) {   // release the previous assignment
    if (prevTarget === 'custom') custom = custom.filter((x) => x.id !== cid);
    else if (rows[prevTarget]) rows[prevTarget] = { ...rows[prevTarget], kwh: undefined, kva: undefined };
  }
  if (run.target === 'custom') {
    const old = custom.find((x) => x.id === cid);
    const item = { id: cid, name: old?.name ?? run.name, cat: old?.cat ?? guessCategory(run.name, c.byUse), capex: old?.capex ?? 0, kl: old?.kl ?? 0, om: old?.om ?? 0, life: old?.life ?? 20, on: old?.on ?? true,
      kwh: c.kwh, kva, note: `Energy model: ${n0(base.totalKwh)} kWh baseline (${base.file}) − ${n0(run.totalKwh)} kWh (${run.file}) = ${n0(c.kwh)} kWh/yr${kva != null ? `; peak ${n0(c.peakKw!)} kW lower` : ''}. Enter the incremental capex.` };
    custom = old ? custom.map((x) => (x.id === cid ? item : x)) : [...custom, item];
  } else if (run.target) {
    rows[run.target] = { ...{ on: true, v: {} }, ...rows[run.target], on: true, kwh: c.kwh, kva };
  }
  return { ...cba, rows, custom };
}

const EnergyModelCard: React.FC<{ cba: CbaState; save: (s: CbaState) => void }> = ({ cba, save }) => {
  const toast = useToast();
  const baseRef = useRef<HTMLInputElement>(null), runRef = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const model = cba.model ?? { runs: [] };
  const base = model.baseline;

  const read = async (f: File, name: string) => parseModelFile(await f.text(), f.name, name, uid());

  const onBase = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]; e.target.value = ''; if (!f) return;
    setBusy(true);
    try {
      const b = await read(f, 'Baseline');
      let next: CbaState = { ...cba, model: { ...model, baseline: b }, basis: { ...cba.basis, annualKwh: Math.round(b.totalKwh), ...(b.areaM2 ? { gfa: Math.round(b.areaM2) } : {}) } };
      for (const r of model.runs) next = applyRun(next, b, r);
      save(next);
      toast(`Baseline read: ${n0(b.totalKwh)} kWh/yr electricity${b.areaM2 ? `, ${n0(b.areaM2)} m²` : ''}. Project electricity${b.areaM2 ? ' and floor area' : ''} updated.`);
    } catch (err) { toast((err as Error).message, 'err'); }
    setBusy(false);
  };
  const onRuns = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = [...(e.target.files ?? [])]; e.target.value = ''; if (!files.length) return;
    setBusy(true);
    const added: CbaModel['runs'] = [];
    for (const f of files) {
      try { const r = await read(f, f.name.replace(/\.(html?|csv)$/i, '').replace(/[_-]+/g, ' ')); added.push({ ...r, target: 'custom' }); }
      catch (err) { toast(`${f.name}: ${(err as Error).message}`, 'err'); }
    }
    let next: CbaState = { ...cba, model: { ...model, runs: [...model.runs, ...added] } };
    if (base) for (const r of added) next = applyRun(next, base, r);
    save(next); setBusy(false);
    if (added.length) toast(`${added.length} run${added.length > 1 ? 's' : ''} imported${base ? ' and priced as custom measures' : '; import the baseline to price them'}`);
  };
  const setTarget = (id: string, target: string) => {
    const old = model.runs.find((r) => r.id === id); if (!old) return;
    const runs = model.runs.map((r) => (r.id === id ? { ...r, target } : r));
    let next: CbaState = { ...cba, model: { ...model, runs } };
    if (base) next = applyRun(next, base, { ...old, target }, old.target);
    save(next);
  };
  const remove = (id: string) => {
    const old = model.runs.find((r) => r.id === id); if (!old) return;
    let next: CbaState = { ...cba, model: { ...model, runs: model.runs.filter((r) => r.id !== id) } };
    if (old.target === 'custom') next = { ...next, custom: next.custom.filter((c) => c.id !== `run-${id}`) };
    else if (next.rows[old.target]) next = { ...next, rows: { ...next.rows, [old.target]: { ...next.rows[old.target], kwh: undefined, kva: undefined } } };
    save(next);
  };
  const taken = new Set(model.runs.map((r) => r.target).filter((t) => t !== 'custom'));

  return (
    <section className="card rise" style={{ marginBottom: 16 }}>
      <div className="card-hd">
        <div><div className="t">Energy model results</div>
          <div className="s">Import the DesignBuilder / EnergyPlus baseline and one file per parametric run (EnergyPlus HTML tabular report or results CSV). Each run's saving replaces the formula for the measure you pick.</div></div>
        <div className="r">
          <input ref={baseRef} type="file" accept=".htm,.html,.csv" hidden onChange={onBase} />
          <input ref={runRef} type="file" accept=".htm,.html,.csv" multiple hidden onChange={onRuns} />
          <button className="btn btn-out btn-sm" disabled={busy} onClick={() => baseRef.current?.click()}><Icon name="upload" size={14} />{base ? 'Replace baseline' : 'Import baseline'}</button>
          <button className="btn btn-pri btn-sm" disabled={busy} onClick={() => runRef.current?.click()}><Icon name="plus" size={14} />Import runs</button>
        </div>
      </div>
      {!base && !model.runs.length ? (
        <div className="hint" style={{ padding: '4px 2px' }}>No model imported yet. In DesignBuilder, export the EnergyPlus tabular report (HTML) or the annual results grid (CSV) for the baseline and for each ECM run. Sample files are in the repository under docs/samples (EnergyPlus_*_SAMPLE.htm).</div>
      ) : (
        <div className="tbl-wrap"><table>
          <thead><tr><th>Run</th><th style={{ textAlign: 'right' }}>Electricity kWh/yr</th><th style={{ textAlign: 'right' }}>Saving vs baseline</th><th style={{ textAlign: 'right' }}>Peak kW saved</th><th>Largest changes</th><th>Use for</th><th></th></tr></thead>
          <tbody>
            {base && <tr style={{ background: 'var(--surf-2)' }}><td><div className="cell-main">Baseline</div><div className="cell-sub">{base.file} · {base.format}{base.areaM2 ? ` · ${n0(base.areaM2)} m²` : ''}</div></td>
              <td className="mono" style={{ textAlign: 'right' }}>{n0(base.totalKwh)}</td><td></td><td className="mono" style={{ textAlign: 'right' }}>{base.peakKw != null ? `${n0(base.peakKw)} peak` : '—'}</td>
              <td className="cell-sub">{Object.entries(base.electricity).sort((a, b) => (b[1] ?? 0) - (a[1] ?? 0)).slice(0, 3).map(([k, v]) => `${k} ${n0((v ?? 0) / base.totalKwh * 100)}%`).join(' · ')}</td><td></td><td></td></tr>}
            {model.runs.map((r) => {
              const c = base ? compareRuns(base, r) : null;
              const top = c ? [...c.byUse].sort((a, b) => Math.abs(b.saving) - Math.abs(a.saving)).slice(0, 3).filter((u) => Math.abs(u.saving) > 0.5) : [];
              return (
                <tr key={r.id}>
                  <td><div className="cell-main">{r.name}</div><div className="cell-sub">{r.file} · {r.format}</div></td>
                  <td className="mono" style={{ textAlign: 'right' }}>{n0(r.totalKwh)}</td>
                  <td className="mono" style={{ textAlign: 'right', color: c && c.kwh < 0 ? 'var(--err)' : 'var(--acc)' }}>{c ? `${n0(c.kwh)} (${(c.pct * 100).toFixed(1)}%)` : 'needs baseline'}</td>
                  <td className="mono" style={{ textAlign: 'right' }}>{c?.peakKw != null ? n0(c.peakKw) : '—'}</td>
                  <td className="cell-sub">{top.map((u) => `${u.use} ${u.saving > 0 ? '−' : '+'}${n0(Math.abs(u.saving))}`).join(' · ') || '—'}</td>
                  <td>
                    <select style={{ maxWidth: 240 }} value={r.target} aria-label={`Use ${r.name} for`} onChange={(e) => setTarget(r.id, e.target.value)}>
                      <option value="custom">Its own measure (enter capex)</option>
                      {CBA_MEASURES.filter((m) => m.cat !== 'Materials' && m.cat !== 'Water').map((m) => <option key={m.id} value={m.id} disabled={taken.has(m.id) && r.target !== m.id}>{m.name}</option>)}
                    </select>
                  </td>
                  <td><button className="icon-btn" aria-label={`Remove ${r.name}`} onClick={() => remove(r.id)}><Icon name="trash" size={14} /></button></td>
                </tr>
              );
            })}
          </tbody>
        </table></div>
      )}
      {[base, ...model.runs].flatMap((r) => (r ? r.notes.filter((x) => !/rows? summed/.test(x)).map((x) => `${r.name}: ${x}`) : [])).slice(0, 4).map((x, i) => <div key={i} className="hint" style={{ marginTop: 6 }}>{x}</div>)}
      {model.runs.length > 1 && <div className="hint" style={{ marginTop: 8 }}>Runs are each compared with the baseline on their own. If you also select library measures that overlap with a run, the package may double count; use one or the other for each system.</div>}
    </section>
  );
};
type CbaModel = NonNullable<CbaState['model']>;
export default EnergyModelCard;
