import React, { useEffect, useMemo, useState } from 'react';
import { useHub } from '../../context/HubContext';
import { SERVICES } from '../../data/proposalTemplates';
import { actDays, feeSummary, inr, newProposal, offerFrom, proposalChecks, usd, type Offer, type Proposal } from '../../utils/proposal';
import { uid } from '../../utils/hub';
import { ask, saveFile } from '../../utils/platform';
import Icon from '../ui/Icon';
import EmptyState from '../ui/EmptyState';
import Kpi from '../ui/Kpi';
import { useToast } from '../ui/Toast';

const brand = () => { try { return JSON.parse(localStorage.getItem('sustainhub.branding') ?? '{}') as { firm?: string; preparedBy?: string; logo?: string; logoAspect?: number }; } catch { return {}; } };
const lines = (s: string) => s.split('\n').map((x) => x.trim()).filter(Boolean);
const STATUS_TONE = { Draft: 'b-na', Sent: 'b-info', Accepted: 'b-pass', Declined: 'b-fail' } as const;

/** Text area that edits a list, one item per line, without fighting the cursor. */
const ListBox: React.FC<{ value: string[]; onChange: (v: string[]) => void; label: string; rows?: number }> = ({ value, onChange, label, rows = 4 }) => {
  const [d, setD] = useState(value.join('\n'));
  useEffect(() => { if (lines(d).join('\n') !== value.join('\n')) setD(value.join('\n')); }, [value]);   // eslint-disable-line react-hooks/exhaustive-deps
  return <textarea aria-label={label} rows={rows} value={d} onChange={(e) => { setD(e.target.value); onChange(lines(e.target.value)); }} />;
};
const NumIn: React.FC<{ value: number | null; onChange: (v: number | null) => void; label: string; step?: number; style?: React.CSSProperties }> = ({ value, onChange, label, step = 1, style }) => {
  const [d, setD] = useState(value == null ? '' : String(value));
  useEffect(() => { if ((d === '' ? null : Number(d)) !== value) setD(value == null ? '' : String(value)); }, [value]);   // eslint-disable-line react-hooks/exhaustive-deps
  return <input type="number" inputMode="decimal" step={step} min={0} aria-label={label} value={d} style={style} onChange={(e) => { setD(e.target.value); const v = e.target.value.trim() === '' ? null : Number(e.target.value); if (v === null || Number.isFinite(v)) onChange(v); }} />;
};

const Proposals: React.FC = () => {
  const { hub, dispatch } = useHub();
  const toast = useToast();
  const list = hub.proposals ?? [];
  const [activeId, setActiveId] = useState<string | null>(list[0]?.id ?? null);
  const [svc, setSvc] = useState(SERVICES[0].id);
  const [open, setOpen] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const p = list.find((x) => x.id === activeId) ?? list[0];
  const save = (next: Proposal) => dispatch({ type: 'UPSERT_PROPOSAL', item: next });
  const create = () => { const b = brand(); const x = newProposal(uid(), list.length + 1, b.firm ?? '', b.preparedBy ?? ''); x.project.client = hub.settings.orgName || ''; save(x); setActiveId(x.id); };
  const f = useMemo(() => (p ? feeSummary(p) : null), [p]);
  const checks = useMemo(() => (p ? proposalChecks(p) : []), [p]);

  if (!p || !f) {
    return (
      <div>
        <div className="ph"><div><div className="ph-eyebrow">Business</div><div className="ph-title">Proposals</div>
          <div className="ph-sub">Fee proposals built scope first: working days per activity × day rate, travel at cost, payment milestones, assumptions and exclusions, exported to Word.</div></div></div>
        <div className="card"><EmptyState icon={<Icon name="file" size={30} />} title="No proposals yet"
          body={`Start from ${SERVICES.length} service templates (gap analysis, LEED, IGBC, GRIHA, EDGE Expert or Auditor, energy and daylight simulation, GHG and ESG, building LCA, WELL and Fitwel), set your day rate and adjust the effort.`}>
          <button className="btn btn-pri btn-lg" onClick={create}><Icon name="plus" size={16} />New proposal</button>
        </EmptyState></div>
      </div>
    );
  }

  const setProj = (patch: Partial<Proposal['project']>) => save({ ...p, project: { ...p.project, ...patch } });
  const setOffer = (id: string, patch: Partial<Offer>) => save({ ...p, offers: p.offers.map((o) => (o.id === id ? { ...o, ...patch } : o)) });
  const addOffer = () => { const o = offerFrom(uid(), svc); save({ ...p, offers: [...p.offers, o] }); setOpen(o.id); };
  const download = async () => {
    setBusy(true);
    try {
      const { proposalToDocx } = await import('../../utils/reports/proposalDocx');
      const blob = await proposalToDocx(p, brand());
      const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
      if (await saveFile(`${slug(p.ref)}-${slug(p.project.name || p.project.client || 'proposal')}.docx`, blob)) toast('Proposal ready. Check the fee figures and exchange rate before sending.');
    } catch (e) { toast(`Export failed: ${(e as Error).message}`, 'err'); }
    setBusy(false);
  };
  const usdOn = p.showUsd && !!p.usdRate;

  return (
    <div>
      <div className="ph">
        <div>
          <div className="ph-eyebrow">Business · Proposal {p.ref}</div>
          <div className="ph-title">{p.project.name || 'Untitled proposal'}</div>
          <div className="ph-sub">Scope first, then the fee from days × day rate. Written in the firm's voice; check the figures before it goes out.</div>
        </div>
        <div className="ph-actions">
          {list.length > 1 && <select value={p.id} aria-label="Proposal" onChange={(e) => setActiveId(e.target.value)}>{list.map((x) => <option key={x.id} value={x.id}>{x.ref} · {x.project.name || 'Untitled'}</option>)}</select>}
          <button className="btn btn-out" onClick={create}><Icon name="plus" size={16} />New</button>
          <button className="btn btn-pri" disabled={busy || !p.offers.length} onClick={download}><Icon name="download" size={16} />{busy ? 'Building…' : 'Download Word'}</button>
        </div>
      </div>

      <div className="kpi-grid">
        <Kpi i={0} icon="calc" tone="pri" label={f.alternatives ? 'Total (higher alternative)' : 'Total fee'} value={p.rate ? inr(f.total) : '—'} foot={usdOn ? usd(f.total / p.usdRate!) : p.rate ? 'Excluding taxes' : 'Enter the day rate'} />
        <Kpi i={1} icon="clipboard" tone="acc" label="Working days" value={f.offers.reduce((s, o) => s + o.days, 0).toLocaleString('en-IN')} foot={`${p.offers.length} offer${p.offers.length === 1 ? '' : 's'} · ${f.subs} subproject${f.subs === 1 ? '' : 's'}`} />
        <Kpi i={2} icon="building" tone="s2" label="Travel at cost" value={f.travel ? inr(f.travel) : '—'} foot="Estimated, charged against receipts" />
        <Kpi i={3} icon="check" tone={checks.length ? 'err' : 's1'} label="Checks" value={checks.length ? `${checks.length} to fix` : 'Ready'} foot={<span className={`badge ${STATUS_TONE[p.status]}`}>{p.status}</span> } />
      </div>

      {checks.length > 0 && <div className="notice"><Icon name="alert" size={16} /><ul style={{ margin: 0, paddingLeft: 18 }}>{checks.map((c) => <li key={c}>{c}</li>)}</ul></div>}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 420px), 1fr))', gap: 16, marginBottom: 16 }}>
        <section className="card rise">
          <div className="card-hd"><div><div className="t">Sender</div><div className="s">Defaults come from Client reports → Branding.</div></div></div>
          <div className="form-grid">
            <div className="field"><label>Sending entity</label><input value={p.entity} placeholder="Firm name" onChange={(e) => save({ ...p, entity: e.target.value })} /></div>
            <div className="field"><label>Lead</label><input value={p.lead} placeholder="Name" onChange={(e) => save({ ...p, lead: e.target.value })} /></div>
            <div className="field span2"><label>Lead's credentials (stated once, in About)</label><input value={p.credentials} placeholder="e.g. LEED AP BD+C, IGBC AP, EDGE Expert" onChange={(e) => save({ ...p, credentials: e.target.value })} /></div>
            <div className="field"><label>Reference</label><input value={p.ref} onChange={(e) => save({ ...p, ref: e.target.value })} /></div>
            <div className="field"><label>Date</label><input type="date" value={p.date} onChange={(e) => save({ ...p, date: e.target.value })} /></div>
            <div className="field"><label>Addressee (leave empty if unknown)</label><input value={p.addressee} onChange={(e) => save({ ...p, addressee: e.target.value })} /></div>
            <div className="field"><label>Status</label><select value={p.status} onChange={(e) => save({ ...p, status: e.target.value as Proposal['status'] })}>{Object.keys(STATUS_TONE).map((s) => <option key={s}>{s}</option>)}</select></div>
            <div className="field span2"><label>Document style</label><select value={p.style} onChange={(e) => save({ ...p, style: e.target.value as Proposal['style'] })}>
              <option value="proposal">Proposal style: Georgia headings, Arial body, navy and slate with a green rule</option>
              <option value="house">House style: Times New Roman throughout</option></select></div>
          </div>
        </section>
        <section className="card rise">
          <div className="card-hd"><div><div className="t">Project understanding</div><div className="s">From the client's request. Only confirmed facts.</div></div></div>
          <div className="form-grid">
            <div className="field"><label>Project</label><input value={p.project.name} onChange={(e) => setProj({ name: e.target.value })} /></div>
            <div className="field"><label>Client</label><input value={p.project.client} onChange={(e) => setProj({ client: e.target.value })} /></div>
            <div className="field"><label>Location</label><input value={p.project.location} onChange={(e) => setProj({ location: e.target.value })} /></div>
            <div className="field"><label>Typology</label><input value={p.project.typology} placeholder="e.g. Office" onChange={(e) => setProj({ typology: e.target.value })} /></div>
            <div className="field"><label>Stage</label><input value={p.project.stage} onChange={(e) => setProj({ stage: e.target.value })} /></div>
            <div className="field"><label>Floor area</label><div className="row" style={{ gap: 6 }}><input value={p.project.area} placeholder="e.g. 45,000" onChange={(e) => setProj({ area: e.target.value })} /><select aria-label="Area unit" value={p.project.areaUnit} onChange={(e) => setProj({ areaUnit: e.target.value })} style={{ maxWidth: 90 }}><option>m²</option><option>sq ft</option><option value="">unit?</option></select></div></div>
            <div className="field"><label>Subprojects (towers, buildings)</label><NumIn label="Subprojects" value={p.project.subprojects} onChange={(v) => setProj({ subprojects: Math.max(1, Math.round(v ?? 1)) })} /></div>
            <div className="field span2"><label>Description (optional, prose)</label><textarea rows={3} value={p.project.description} onChange={(e) => setProj({ description: e.target.value })} /></div>
          </div>
        </section>
      </div>

      <section className="card rise" style={{ marginBottom: 16 }}>
        <div className="card-hd"><div><div className="t">Offers and scope</div><div className="s">Each offer has its own scope, deliverables, exclusions, effort and stages. Effort days are a starting point: set them for this project.</div></div>
          <div className="r"><select aria-label="Service template" value={svc} onChange={(e) => setSvc(e.target.value)}>{SERVICES.map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}</select>
            <button className="btn btn-pri btn-sm" onClick={addOffer}><Icon name="plus" size={14} />Add offer</button></div></div>
        {!p.offers.length && <p className="muted">Pick a service template and add it as an offer.</p>}
        <div style={{ display: 'grid', gap: 10 }}>
          {p.offers.map((o) => {
            const days = o.activities.reduce((s, a) => s + actDays(a, f.subs), 0);
            const isOpen = open === o.id;
            return (
              <div key={o.id} style={{ border: '1px solid var(--border)', borderRadius: 'var(--r-sm)', padding: '10px 12px' }}>
                <div className="row" style={{ gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
                  <button className="btn-link" style={{ fontWeight: 700, textAlign: 'left', flex: '1 1 220px' }} aria-expanded={isOpen} onClick={() => setOpen(isOpen ? null : o.id)}>{isOpen ? '▾' : '▸'} {o.title}</button>
                  <span className="muted" style={{ fontSize: '.82rem' }}>{o.role} · {days.toLocaleString('en-IN')} days{p.rate ? ` · ${inr(days * p.rate)}` : ''}</span>
                  <button className="icon-btn" aria-label={`Remove ${o.title}`} onClick={async () => { if (await ask(`Remove the offer "${o.title}"?`)) save({ ...p, offers: p.offers.filter((x) => x.id !== o.id) }); }}><Icon name="trash" size={14} /></button>
                </div>
                {isOpen && (
                  <div style={{ marginTop: 10 }}>
                    <div className="form-grid">
                      <div className="field"><label>Offer title</label><input value={o.title} onChange={(e) => setOffer(o.id, { title: e.target.value })} /></div>
                      <div className="field"><label>Our role</label><input value={o.role} onChange={(e) => setOffer(o.id, { role: e.target.value })} /></div>
                      <div className="field span2"><label>Scope (prose)</label><textarea rows={3} value={o.scope} onChange={(e) => setOffer(o.id, { scope: e.target.value })} /></div>
                      <div className="field"><label>Deliverables (one per line)</label><ListBox label="Deliverables" value={o.deliverables} onChange={(v) => setOffer(o.id, { deliverables: v })} /></div>
                      <div className="field"><label>Not included (one per line)</label><ListBox label="Exclusions" value={o.exclusions} onChange={(v) => setOffer(o.id, { exclusions: v })} /></div>
                    </div>
                    <div className="tbl-wrap" style={{ marginTop: 10 }}><table>
                      <thead><tr><th>Activity</th><th className="num">Days</th><th>Per subproject</th><th className="num">Total days</th><th /></tr></thead>
                      <tbody>{o.activities.map((a, i) => <tr key={i}>
                        <td><input aria-label="Activity" value={a.name} onChange={(e) => setOffer(o.id, { activities: o.activities.map((x, j) => (j === i ? { ...x, name: e.target.value } : x)) })} style={{ minWidth: 200 }} /></td>
                        <td className="num"><NumIn label="Days" step={0.5} value={a.days} style={{ maxWidth: 80 }} onChange={(v) => setOffer(o.id, { activities: o.activities.map((x, j) => (j === i ? { ...x, days: v ?? 0 } : x)) })} /></td>
                        <td><input type="checkbox" aria-label="Per subproject" checked={a.perSub} onChange={(e) => setOffer(o.id, { activities: o.activities.map((x, j) => (j === i ? { ...x, perSub: e.target.checked } : x)) })} /></td>
                        <td className="num mono">{actDays(a, f.subs)}</td>
                        <td><button className="icon-btn" aria-label="Remove activity" onClick={() => setOffer(o.id, { activities: o.activities.filter((_, j) => j !== i) })}><Icon name="x" size={14} /></button></td>
                      </tr>)}</tbody>
                    </table></div>
                    <button className="btn btn-out btn-sm" style={{ marginTop: 8 }} onClick={() => setOffer(o.id, { activities: [...o.activities, { name: 'New activity', days: 1, perSub: true }] })}><Icon name="plus" size={14} />Add activity</button>
                    <div className="field" style={{ marginTop: 10 }}><label>Stages (one per line: stage | timing)</label>
                      <ListBox label="Stages" value={o.stages.map((s) => `${s.stage} | ${s.timing}`)} onChange={(v) => setOffer(o.id, { stages: v.map((l) => { const [a, ...b] = l.split('|'); return { stage: a.trim(), timing: b.join('|').trim() }; }) })} /></div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </section>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 420px), 1fr))', gap: 16, marginBottom: 16 }}>
        <section className="card rise">
          <div className="card-hd"><div><div className="t">Fee</div><div className="s">Your day rate × days. Taxes, withholding, bank charges and certification fees stay excluded.</div></div></div>
          <div className="form-grid">
            <div className="field"><label>Day rate (INR)</label><NumIn label="Day rate" step={500} value={p.rate} onChange={(v) => save({ ...p, rate: v })} /></div>
            <div className="field"><label>Show USD</label><select value={p.showUsd ? 'y' : 'n'} onChange={(e) => save({ ...p, showUsd: e.target.value === 'y' })}><option value="n">No (Indian client)</option><option value="y">Yes (overseas client)</option></select></div>
            {p.showUsd && <><div className="field"><label>Exchange rate (INR per USD)</label><NumIn label="Exchange rate" step={0.01} value={p.usdRate} onChange={(v) => save({ ...p, usdRate: v })} /></div>
              <div className="field"><label>Governing currency</label><select value={p.governing} onChange={(e) => save({ ...p, governing: e.target.value as Proposal['governing'] })}><option>INR</option><option>USD</option></select></div></>}
          </div>
          <div className="tbl-wrap" style={{ marginTop: 12 }}><table>
            <thead><tr><th>Item</th><th className="num">Days</th><th className="num">INR</th>{usdOn && <th className="num">USD</th>}</tr></thead>
            <tbody>
              {f.offers.map((o) => <tr key={o.id}><td>{o.title}</td><td className="num mono">{o.days}</td><td className="num mono">{p.rate ? inr(o.fee) : '—'}</td>{usdOn && <td className="num mono">{usd(o.fee / p.usdRate!)}</td>}</tr>)}
              {f.travel > 0 && <tr><td>Travel at cost</td><td /><td className="num mono">{inr(f.travel)}</td>{usdOn && <td className="num mono">{usd(f.travel / p.usdRate!)}</td>}</tr>}
              <tr style={{ fontWeight: 700 }}><td>{f.alternatives ? 'Total (higher alternative + travel)' : 'Total'}</td><td /><td className="num mono">{p.rate ? inr(f.total) : '—'}</td>{usdOn && <td className="num mono">{usd(f.total / p.usdRate!)}</td>}</tr>
            </tbody>
          </table></div>
        </section>
        <section className="card rise">
          <div className="card-hd"><div><div className="t">Travel and payment</div><div className="s">Travel is itemised and charged at cost.</div></div></div>
          {p.travel.map((t, i) => <div key={i} className="row" style={{ gap: 6, marginBottom: 6, flexWrap: 'wrap', alignItems: 'center' }}>
            <input aria-label="Travel item" value={t.item} style={{ flex: '1 1 160px' }} onChange={(e) => save({ ...p, travel: p.travel.map((x, j) => (j === i ? { ...x, item: e.target.value } : x)) })} />
            <NumIn label="Quantity" value={t.qty} style={{ maxWidth: 70 }} onChange={(v) => save({ ...p, travel: p.travel.map((x, j) => (j === i ? { ...x, qty: v ?? 0 } : x)) })} /><span className="muted">×</span>
            <NumIn label="Unit cost INR" step={500} value={t.unit} style={{ maxWidth: 110 }} onChange={(v) => save({ ...p, travel: p.travel.map((x, j) => (j === i ? { ...x, unit: v ?? 0 } : x)) })} />
            <button className="icon-btn" aria-label="Remove travel line" onClick={() => save({ ...p, travel: p.travel.filter((_, j) => j !== i) })}><Icon name="x" size={14} /></button></div>)}
          <div className="row" style={{ gap: 6, flexWrap: 'wrap', marginBottom: 14 }}>
            {['Flights (return)', 'Hotel nights', 'Local transport (days)'].map((it) => <button key={it} className="btn btn-out btn-sm" onClick={() => save({ ...p, travel: [...p.travel, { item: it, qty: 1, unit: 0 }] })}><Icon name="plus" size={14} />{it}</button>)}
          </div>
          <div className="field"><label>Payment milestones (one per line: % | when)</label>
            <ListBox label="Payment milestones" value={p.payment.map((x) => `${x.pct} | ${x.when}`)} onChange={(v) => save({ ...p, payment: v.map((l) => { const [a, ...b] = l.split('|'); return { pct: Number(a.replace('%', '').trim()) || 0, when: b.join('|').trim() }; }) })} /></div>
        </section>
      </div>

      <section className="card rise">
        <div className="card-hd"><div><div className="t">Assumptions and terms</div><div className="s">Plain statements. The fee is conditional on these.</div></div>
          <div className="r"><button className="btn btn-out btn-sm" onClick={async () => { if (await ask(`Delete proposal ${p.ref}?`)) { dispatch({ type: 'DELETE_PROPOSAL', id: p.id }); setActiveId(null); } }}><Icon name="trash" size={14} />Delete proposal</button></div></div>
        <div className="form-grid">
          <div className="field"><label>Assumptions (one per line)</label><ListBox label="Assumptions" rows={5} value={p.assumptions} onChange={(v) => save({ ...p, assumptions: v })} /></div>
          <div className="field"><label>Not included in the fee (one per line)</label><ListBox label="Fee exclusions" rows={5} value={p.exclusions} onChange={(v) => save({ ...p, exclusions: v })} /></div>
          <div className="field"><label>Validity (days)</label><NumIn label="Validity" value={p.validityDays} onChange={(v) => save({ ...p, validityDays: Math.max(1, Math.round(v ?? 30)) })} /></div>
        </div>
      </section>
    </div>
  );
};
export default Proposals;
