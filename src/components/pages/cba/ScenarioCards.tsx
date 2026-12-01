import React, { useMemo, useState } from 'react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ReferenceLine, Cell } from 'recharts';
import { evalPackage, presetScenarios, scenarioState, snapshot, sensitivity, fmtYears, inr, type CbaState, type CbaScenario } from '../../../utils/cba';
import { uid } from '../../../utils/hub';
import type { CbaBasis } from '../../../data/cba';
import Icon from '../../ui/Icon';
import { useToast } from '../../ui/Toast';

const n0 = (v: number) => Math.round(v).toLocaleString('en-IN');
const pct = (v: number | null) => (v == null ? '—' : v === Infinity ? '> 999%' : `${(v * 100).toFixed(1)}%`);
const TICK = { fontSize: 11, fill: 'var(--muted)' };

/* ── tax and incentives ── */
export const TaxCard: React.FC<{ b: CbaBasis; setB: (p: Partial<CbaBasis>) => void; NumIn: React.FC<{ value: number; onChange: (v: number) => void; step?: number; min?: number; label: string }> }> = ({ b, setB, NumIn }) => {
  const [fsi, setFsi] = useState({ area: 0, pct: 5, value: 0 });
  const fsiValue = fsi.area * fsi.pct / 100 * fsi.value;
  return (
    <section className="card rise">
      <div className="card-hd"><div><div className="t">Tax and incentives</div><div className="s">After-tax view for a company, and the value of green-building incentives.</div></div></div>
      <div className="form-grid">
        <div className="field span2">
          <label className="check-row" style={{ display: 'flex', gap: 8, alignItems: 'center', fontWeight: 600 }}>
            <input type="checkbox" checked={b.afterTax} onChange={(e) => setB({ afterTax: e.target.checked })} />After-tax cash flows (tax on savings, depreciation tax shield)
          </label>
          <span className="hint">Depreciation by block under the Income-tax Act 2025 (s.34): solar and solar water heating 40%, VFDs/BMS/heat recovery 40%, STP 40%, other plant 15%, building elements 10% (written-down value). Confirm 40% eligibility with the client's tax adviser.</span>
        </div>
        <div className="field"><label>Corporate tax rate (%) <span className="badge b-pass" style={{ fontSize: '.66rem', marginLeft: 6 }}>Official</span></label><NumIn label="Tax rate" value={b.taxRate} step={0.01} min={0} onChange={(v) => setB({ taxRate: v })} /><span className="hint">25.17% = 22% concessional + surcharge + cess</span></div>
        <div className="field"><label>Upfront incentive (₹)</label><NumIn label="Upfront incentive" value={b.incentiveUpfront} min={0} onChange={(v) => setB({ incentiveUpfront: v })} /><span className="hint">e.g. value of incentive FSI, capital subsidy</span></div>
        <div className="field"><label>Yearly incentive (₹/yr)</label><NumIn label="Yearly incentive" value={b.incentiveAnnual} min={0} onChange={(v) => setB({ incentiveAnnual: v })} /><span className="hint">e.g. property-tax rebate</span></div>
        <div className="field"><label>for (years)</label><NumIn label="Incentive years" value={b.incentiveYears} min={0} onChange={(v) => setB({ incentiveYears: v })} /></div>
      </div>
      <div style={{ marginTop: 12, padding: '10px 12px', background: 'var(--surf-2)', borderRadius: 'var(--r-sm)' }}>
        <div className="cell-main" style={{ marginBottom: 6 }}>Maharashtra incentive FSI (UDCPR 2020, reg. 7.10) <span className="badge b-pass" style={{ fontSize: '.66rem', marginLeft: 6 }}>Official</span></div>
        <div className="form-grid">
          <div className="field"><label>Basic FSI built-up area (m²)</label><NumIn label="Basic FSI area" value={fsi.area} min={0} onChange={(v) => setFsi({ ...fsi, area: v })} /></div>
          <div className="field"><label>Rating</label>
            <select value={fsi.pct} onChange={(e) => setFsi({ ...fsi, pct: Number(e.target.value) })}>
              <option value={3}>GRIHA 3★ / IGBC Silver / LEED Silver: 3%</option><option value={5}>GRIHA 4★ / IGBC Gold / LEED Gold: 5%</option><option value={7}>GRIHA 5★ / IGBC Platinum / LEED Platinum: 7%</option>
            </select></div>
          <div className="field"><label>Net value of extra area (₹/m²)</label><NumIn label="Net value" value={fsi.value} min={0} onChange={(v) => setFsi({ ...fsi, value: v })} /><span className="hint">Sale or rental value less construction cost</span></div>
          <div className="field"><label>Incentive value</label><div className="mono" style={{ padding: '8px 0', fontWeight: 700 }}>{inr(fsiValue)}</div>
            <button className="btn btn-out btn-sm" disabled={!fsiValue} onClick={() => setB({ incentiveUpfront: Math.round(fsiValue) })}>Use as upfront incentive</button></div>
        </div>
      </div>
    </section>
  );
};

/* ── scenarios ── */
export const ScenarioCard: React.FC<{ cba: CbaState; save: (s: CbaState) => void }> = ({ cba, save }) => {
  const toast = useToast();
  const [name, setName] = useState('');
  const presets = useMemo(() => presetScenarios(cba), [cba]);
  const current: CbaScenario = snapshot(cba, 'Current selection', 'current');
  const list: (CbaScenario & { kind: 'current' | 'preset' | 'saved' })[] = [
    { ...current, kind: 'current' }, ...presets.map((p) => ({ ...p, kind: 'preset' as const })), ...(cba.scenarios ?? []).map((p) => ({ ...p, kind: 'saved' as const })),
  ];
  const res = useMemo(() => list.map((sc) => ({ sc, p: evalPackage(scenarioState(cba, sc)).pkg })), [cba]);   // eslint-disable-line react-hooks/exhaustive-deps
  const best = res.filter((x) => x.p).sort((a, b) => b.p!.npv - a.p!.npv)[0]?.sc.id;
  const load = (sc: CbaScenario) => { save(scenarioState(cba, sc)); toast(`Loaded "${sc.name}" into the measures table`); };
  return (
    <section className="card rise" style={{ marginBottom: 16 }}>
      <div className="card-hd">
        <div><div className="t">Scenarios</div><div className="s">Compare packages side by side. Presets are relative to an ECSBC 2024 baseline; save your own selections to compare design options.</div></div>
        <div className="r" style={{ display: 'flex', gap: 6 }}>
          <input placeholder="Name this selection" value={name} onChange={(e) => setName(e.target.value)} style={{ width: 200 }} aria-label="Scenario name" />
          <button className="btn btn-pri btn-sm" disabled={!name.trim()} onClick={() => { save({ ...cba, scenarios: [...(cba.scenarios ?? []), snapshot(cba, name.trim(), uid())] }); setName(''); toast('Scenario saved'); }}><Icon name="save" size={14} />Save</button>
        </div>
      </div>
      <div className="tbl-wrap"><table>
        <thead><tr><th>Scenario</th><th style={{ textAlign: 'right' }}>Measures</th><th style={{ textAlign: 'right' }}>Capex</th><th style={{ textAlign: 'right' }}>Saving yr 1</th><th style={{ textAlign: 'right' }}>kWh/yr</th><th style={{ textAlign: 'right' }}>Payback</th><th style={{ textAlign: 'right' }}>NPV</th><th style={{ textAlign: 'right' }}>IRR</th><th style={{ textAlign: 'right' }}>tCO₂e/yr</th><th></th></tr></thead>
        <tbody>{res.map(({ sc, p }) => {
          const kind = list.find((x) => x.id === sc.id)!.kind;
          return (
            <tr key={sc.id} style={kind === 'current' ? { background: 'var(--surf-2)', fontWeight: 600 } : undefined}>
              <td><div className="cell-main">{sc.name}{sc.id === best && <span className="badge b-pass" style={{ marginLeft: 6 }}>Highest NPV</span>}{kind === 'preset' && <span className="badge b-na" style={{ marginLeft: 6 }}>Preset</span>}</div>{sc.note && <div className="cell-sub">{sc.note}</div>}</td>
              {p ? <>
                <td className="mono" style={{ textAlign: 'right' }}>{p.count}</td><td className="mono" style={{ textAlign: 'right' }}>{inr(p.capex)}</td><td className="mono" style={{ textAlign: 'right' }}>{inr(p.yr1)}</td>
                <td className="mono" style={{ textAlign: 'right' }}>{n0(p.kwh)}</td><td className="mono" style={{ textAlign: 'right' }}>{fmtYears(p.simple)}</td>
                <td className="mono" style={{ textAlign: 'right', color: p.npv >= 0 ? 'var(--acc)' : 'var(--err)' }}>{inr(p.npv)}</td><td className="mono" style={{ textAlign: 'right' }}>{pct(p.irr)}</td>
                <td className="mono" style={{ textAlign: 'right' }}>{p.co2Yr.toFixed(0)}</td>
              </> : <td colSpan={8} className="muted">No measures selected</td>}
              <td style={{ whiteSpace: 'nowrap', textAlign: 'right' }}>
                {kind !== 'current' && <button className="btn btn-out btn-sm" onClick={() => load(sc)}>Load</button>}
                {kind === 'saved' && <button className="icon-btn" aria-label={`Delete ${sc.name}`} style={{ marginLeft: 6, display: 'inline-grid' }} onClick={() => save({ ...cba, scenarios: (cba.scenarios ?? []).filter((x) => x.id !== sc.id) })}><Icon name="trash" size={14} /></button>}
              </td>
            </tr>
          );
        })}</tbody>
      </table></div>
      <div className="hint" style={{ marginTop: 8 }}>Loading a scenario replaces the measure selection and inputs below; save the current selection first if you want to keep it.</div>
    </section>
  );
};

/* ── tornado ── */
export const TornadoCard: React.FC<{ cba: CbaState }> = ({ cba }) => {
  const t = useMemo(() => sensitivity(cba), [cba]);
  if (!t) return null;
  const data = t.bars.map((x) => ({ name: x.label, lo: Math.min(x.low, x.high) - t.base, hi: Math.max(x.low, x.high) - t.base, x }));
  return (
    <section className="card rise">
      <div className="card-hd"><div><div className="t">Sensitivity of package NPV</div><div className="s">Base NPV {inr(t.base)}. Each bar moves one assumption; the widest bar matters most.</div></div></div>
      <div style={{ height: 60 + data.length * 38 }}>
        <ResponsiveContainer>
          <BarChart data={data} layout="vertical" margin={{ top: 4, right: 16, left: 8, bottom: 0 }}>
            <CartesianGrid stroke="var(--border)" horizontal={false} />
            <XAxis type="number" tick={TICK} tickLine={false} axisLine={false} tickFormatter={(v) => inr(v + t.base).replace('₹', '')} />
            <YAxis type="category" dataKey="name" tick={{ ...TICK, fontSize: 10.5 }} width={150} tickLine={false} axisLine={false} />
            <ReferenceLine x={0} stroke="var(--text)" />
            <Tooltip cursor={{ fill: 'var(--hover)' }} contentStyle={{ background: 'var(--surf)', border: '1px solid var(--border)', borderRadius: 8, fontSize: 12 }}
              formatter={(_v: number, k: string, it: { payload?: (typeof data)[number] }) => { const x = it.payload!.x; return k === 'lo' ? [`${inr(Math.min(x.low, x.high))} (${x.low < x.high ? x.lowLabel : x.highLabel})`, 'Worse case'] : [`${inr(Math.max(x.low, x.high))} (${x.low < x.high ? x.highLabel : x.lowLabel})`, 'Better case']; }} />
            <Bar dataKey="lo" barSize={16}>{data.map((d, i) => <Cell key={i} fill="var(--err)" fillOpacity={0.7} />)}</Bar>
            <Bar dataKey="hi" barSize={16}>{data.map((d, i) => <Cell key={i} fill="var(--acc)" fillOpacity={0.7} />)}</Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
};
