import React from 'react';
import { useStore } from '../store';
import { SCENARIOS, type Scenario, type Site } from '../types';

const SitePage: React.FC = () => {
  const { data, update } = useStore();
  const s = data.site;
  const set = <K extends keyof Site>(k: K, v: Site[K]) => update((d) => ({ ...d, site: { ...d.site, [k]: v } }));
  const endLife = s.commissioning + s.designLife;
  return (
    <div>
      <div className="ph"><div><div className="ph-eyebrow">Assessment</div><div className="ph-title">Site & scenario</div>
        <div className="ph-sub">Define the asset and the climate scenario every hazard is assessed against.</div></div></div>
      <div className="stack">
        <div className="card">
          <div className="card-title">Asset</div>
          <div className="form-grid">
            <div className="field"><label>Name</label><input value={s.name} onChange={(e) => set('name', e.target.value)} /></div>
            <div className="field"><label>Asset type</label><input value={s.assetType} onChange={(e) => set('assetType', e.target.value)} placeholder="Office, hospital, campus, portfolio…" /></div>
            <div className="field"><label>Location</label><input value={s.location} onChange={(e) => set('location', e.target.value)} placeholder="City / district" /></div>
            <div className="field"><label>Country</label><input value={s.country} onChange={(e) => set('country', e.target.value)} /></div>
            <div className="field"><label>Latitude (optional)</label><input value={s.lat} onChange={(e) => set('lat', e.target.value)} /></div>
            <div className="field"><label>Longitude (optional)</label><input value={s.lon} onChange={(e) => set('lon', e.target.value)} /></div>
            <div className="field full"><label>Notes</label><textarea rows={2} value={s.notes} onChange={(e) => set('notes', e.target.value)} /></div>
          </div>
        </div>
        <div className="card">
          <div className="card-title">Time horizon and climate scenario</div>
          <div className="form-grid">
            <div className="field"><label>Commissioning year</label><input type="number" value={s.commissioning} onChange={(e) => set('commissioning', Number(e.target.value) || 0)} /></div>
            <div className="field"><label>Design life (years)</label><input type="number" min={1} value={s.designLife} onChange={(e) => set('designLife', Number(e.target.value) || 0)} /></div>
            <div className="field"><label>Assessment horizon (year)</label>
              <select value={s.horizon} onChange={(e) => set('horizon', Number(e.target.value))}>{[2030, 2040, 2050, 2060, 2080, 2100].map((y) => <option key={y}>{y}</option>)}</select></div>
            <div className="field"><label>Climate scenario</label>
              <select value={s.scenario} onChange={(e) => set('scenario', e.target.value as Scenario)}>{Object.entries(SCENARIOS).map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select></div>
          </div>
          <p className="hint" style={{ marginTop: 12 }}>The asset is expected to operate until about {endLife}. {s.horizon < endLife ? `Your horizon (${s.horizon}) is before end of life: consider also testing ${Math.min(2100, endLife)}.` : 'Your horizon covers the asset life.'}
            {' '}Frameworks such as the EU Taxonomy ask for projections across a range of scenarios, so repeat the assessment for a higher-emissions scenario and compare.</p>
        </div>
      </div>
    </div>
  );
};
export default SitePage;
