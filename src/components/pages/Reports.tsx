import React, { useEffect, useMemo, useRef, useState } from 'react';
import { useHub } from '../../context/HubContext';
import { ghgReport, strategyReport, cbaReport, certReport, type ReportDoc } from '../../utils/reports/model';
import { DEFAULT_BRANDING, type Branding } from '../../utils/reports/docx';
import { loadNarratives, summarise, type DocSummary } from '../../utils/docsProgress';
import { saveFile } from '../../utils/platform';
import Icon from '../ui/Icon';
import { useToast } from '../ui/Toast';

const KEY = 'sustainhub.branding';
const loadBrand = (): Branding => { try { return { ...DEFAULT_BRANDING, ...JSON.parse(localStorage.getItem(KEY) ?? '{}') }; } catch { return DEFAULT_BRANDING; } };

const KINDS = [
  { id: 'ghg', label: 'GHG inventory and disclosures', what: 'Summary, inventory by year, Scope 3 categories, intensity, method, emission factors and the GHG Protocol, GRI 305, BRSR and IFRS S2 tables.' },
  { id: 'strategy', label: 'Decarbonisation strategy', what: 'Targets, gap to target by scope and the roadmap of open levers.' },
  { id: 'cba', label: 'Cost–benefit analysis', what: 'Summary, assumptions, measures with payback and NPV, scenarios, sensitivity and sources.' },
  { id: 'cert', label: 'Certification status', what: 'Certification portfolio, documentation progress by credit, EDGE projects and daylight studies.' },
] as const;
type Kind = typeof KINDS[number]['id'];

const Reports: React.FC = () => {
  const { hub } = useHub();
  const toast = useToast();
  const [brand, setBrand] = useState<Branding>(loadBrand);
  const [client, setClient] = useState(hub.settings.orgName || '');
  const [pick, setPick] = useState<Record<Kind, boolean>>({ ghg: true, strategy: true, cba: true, cert: true });
  const [docs, setDocs] = useState<DocSummary[]>([]);
  const [busy, setBusy] = useState(false);
  const logoRef = useRef<HTMLInputElement>(null);

  useEffect(() => { localStorage.setItem(KEY, JSON.stringify(brand)); }, [brand]);
  useEffect(() => { setClient((c) => c || hub.settings.orgName || ''); }, [hub.settings.orgName]);
  useEffect(() => {
    if (!hub.docs.length) { setDocs([]); return; }
    let live = true;
    loadNarratives().then((D) => { if (live) setDocs(hub.docs.map((d) => summarise(d, D)).filter(Boolean) as DocSummary[]); });
    return () => { live = false; };
  }, [hub.docs]);

  const name = client.trim() || 'Client';
  const built: Record<Kind, ReportDoc | null> = useMemo(() => ({
    ghg: ghgReport(hub, name), strategy: strategyReport(hub, name), cba: cbaReport(hub.cba, name), cert: certReport(hub, name, docs),
  }), [hub, name, docs]);
  const chosen = KINDS.filter((k) => pick[k.id] && built[k.id]).map((k) => built[k.id]!) ;

  const onLogo = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]; e.target.value = ''; if (!f) return;
    if (!/^image\/(png|jpe?g)$/.test(f.type)) { toast('Use a PNG or JPG logo', 'err'); return; }
    if (f.size > 400_000) { toast('Logo is over 400 KB; use a smaller file', 'err'); return; }
    const r = new FileReader(); r.onload = () => { const url = String(r.result); const img = new Image(); img.onload = () => setBrand({ ...brand, logo: url, logoAspect: img.naturalWidth / Math.max(1, img.naturalHeight) }); img.src = url; }; r.readAsDataURL(f);
  };
  const generate = async () => {
    if (!chosen.length) return;
    setBusy(true);
    try {
      const { reportToDocx } = await import('../../utils/reports/docx');
      const blob = await reportToDocx(chosen, brand);
      const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
      const file = `${slug(name)}-${chosen.length === 1 ? slug(chosen[0].title) : 'sustainability-report'}-${new Date().toISOString().slice(0, 10)}.docx`;
      if (await saveFile(file, blob)) toast('Word report ready. Open it in Word and use File → Save as PDF for a PDF copy.');
    } catch (e) { toast(`Report failed: ${(e as Error).message}`, 'err'); }
    setBusy(false);
  };

  return (
    <div>
      <div className="ph">
        <div>
          <div className="ph-eyebrow">Carbon & portfolio</div>
          <div className="ph-title">Client reports</div>
          <div className="ph-sub">Branded Word reports built from this workspace, in house style: Times New Roman, numbered headings, bulleted text and tables with repeating header rows.</div>
        </div>
        <div className="ph-actions"><button className="btn btn-pri" disabled={!chosen.length || busy} onClick={generate}><Icon name="download" size={16} />{busy ? 'Building…' : `Download Word report (${chosen.length})`}</button></div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(min(100%, 420px), 1fr))', gap: 16, marginBottom: 16 }}>
        <section className="card rise">
          <div className="card-hd"><div><div className="t">Branding</div><div className="s">Saved on this computer and used for every client.</div></div></div>
          <div className="form-grid">
            <div className="field"><label>Firm name</label><input value={brand.firm} placeholder="e.g. VerdeAxis Consulting" onChange={(e) => setBrand({ ...brand, firm: e.target.value })} /></div>
            <div className="field"><label>Prepared by</label><input value={brand.preparedBy} placeholder="Name, credential" onChange={(e) => setBrand({ ...brand, preparedBy: e.target.value })} /></div>
            <div className="field"><label>Accent colour</label><div className="row" style={{ gap: 8, alignItems: 'center' }}><input type="color" value={brand.color} aria-label="Accent colour" onChange={(e) => setBrand({ ...brand, color: e.target.value })} style={{ width: 48, padding: 2 }} /><span className="mono muted">{brand.color}</span></div></div>
            <div className="field"><label>Logo (PNG or JPG)</label>
              <div className="row" style={{ gap: 8, alignItems: 'center' }}>
                <input ref={logoRef} type="file" accept="image/png,image/jpeg" hidden onChange={onLogo} />
                {brand.logo && <img src={brand.logo} alt="Logo" style={{ height: 32, maxWidth: 120, objectFit: 'contain', background: '#fff', borderRadius: 4, padding: 2, border: '1px solid var(--border)' }} />}
                <button className="btn btn-out btn-sm" onClick={() => logoRef.current?.click()}><Icon name="upload" size={14} />{brand.logo ? 'Replace' : 'Upload'}</button>
                {brand.logo && <button className="btn btn-out btn-sm" onClick={() => setBrand({ ...brand, logo: undefined, logoAspect: undefined })}>Remove</button>}
              </div></div>
            <div className="field span2"><label>Footer note</label><input value={brand.footer ?? ''} onChange={(e) => setBrand({ ...brand, footer: e.target.value })} /></div>
          </div>
        </section>

        <section className="card rise">
          <div className="card-hd"><div><div className="t">Contents</div><div className="s">Tick the reports to include; together they make one document with a cover page.</div></div></div>
          <div className="field" style={{ marginBottom: 12 }}><label>Client name on the cover</label><input value={client} onChange={(e) => setClient(e.target.value)} /></div>
          <div style={{ display: 'grid', gap: 8 }}>
            {KINDS.map((k) => {
              const r = built[k.id];
              return (
                <label key={k.id} style={{ display: 'flex', gap: 10, alignItems: 'flex-start', padding: '10px 12px', border: '1px solid var(--border)', borderRadius: 'var(--r-sm)', opacity: r ? 1 : 0.55, cursor: r ? 'pointer' : 'default' }}>
                  <input type="checkbox" style={{ marginTop: 3, flexShrink: 0 }} checked={!!r && pick[k.id]} disabled={!r} onChange={(e) => setPick({ ...pick, [k.id]: e.target.checked })} />
                  <span style={{ flex: 1 }}>
                    <span className="cell-main">{k.label}</span>
                    <span className="cell-sub" style={{ display: 'block' }}>{r ? `${r.sections.length} section${r.sections.length === 1 ? '' : 's'} · ${k.what}` : k.id === 'cba' ? 'Set up the project on the Cost–Benefit page first (enter the project basis or tick a measure).' : k.id === 'cert' ? 'Add certification projects, documentation sets, EDGE projects or daylight studies first.' : 'Add at least one inventory year first.'}</span>
                  </span>
                </label>
              );
            })}
          </div>
        </section>
      </div>

      {chosen.length > 0 && (
        <section className="card rise">
          <div className="card-hd"><div><div className="t">Outline</div><div className="s">Headings as they will appear, numbered automatically in Word.</div></div></div>
          <div style={{ columns: '2 320px', fontSize: '.85rem', lineHeight: 1.7 }}>
            {(() => {
              const out: React.ReactNode[] = []; const c = [0, 0, 0];
              const multi = chosen.length > 1;
              chosen.forEach((r) => {
                if (multi) { c[0]++; c[1] = 0; c[2] = 0; out.push(<div key={r.id} style={{ fontWeight: 700, color: 'var(--pri)', breakInside: 'avoid' }}>{c[0]}. {r.title}</div>); }
                r.sections.forEach((s, i) => {
                  const lv = Math.min(3, s.level + (multi ? 1 : 0));
                  if (lv === 1) { c[0]++; c[1] = 0; c[2] = 0; } else if (lv === 2) { c[1]++; c[2] = 0; } else c[2]++;
                  const num = lv === 1 ? `${c[0]}.` : lv === 2 ? `${c[0]}.${c[1]}` : `${c[0]}.${c[1]}.${c[2]}`;
                  out.push(<div key={`${r.id}-${i}`} style={{ paddingLeft: (lv - 1) * 16, fontWeight: lv === 1 ? 700 : 400, breakInside: 'avoid' }}>{num} {s.title}</div>);
                });
              });
              return out;
            })()}
          </div>
        </section>
      )}
    </div>
  );
};

export default Reports;
