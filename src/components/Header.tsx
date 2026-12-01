import React, { useEffect, useState } from 'react';
import { canInstall, onInstallChange, install } from '../utils/install';
import { useLCA } from '../context/LCAContext';
import { useUi } from '../context/UiContext';
import { useHub } from '../context/HubContext';
import Icon from './ui/Icon';
import { sectionOf } from './nav';
import ClientSwitcher from './ClientSwitcher';
import { useCloud } from '../context/CloudContext';

const Header: React.FC = () => {
  const { state, dispatch } = useLCA();
  const { hub } = useHub();
  const cloud = useCloud();
  const [installable, setInstallable] = useState(canInstall());
  useEffect(() => onInstallChange(() => setInstallable(canInstall())), []);
  const dot = { off: '', signedOut: 'warn', idle: 'ok', syncing: 'busy', offline: 'warn', error: 'err' }[cloud.status];
  const tip = { off: 'Cloud sync is off: data is saved in this browser only', signedOut: 'Cloud sync: signed out', idle: 'Cloud sync: up to date', syncing: 'Cloud sync: syncing', offline: 'Cloud sync: offline, changes will upload later', error: `Cloud sync problem: ${cloud.error ?? ''}` }[cloud.status];
  const { theme, toggleTheme } = useUi();
  const { sect, label } = sectionOf(state.activePage);
  const isHub = sect !== 'Building LCA';
  return (
    <header className="header">
      <div className="brand">
        <span className="brand-mark"><Icon name="leaf" size={18} /></span>
        <span className="brand-name">Sustain<span>Hub</span></span>
      </div>
      <nav className="crumbs" aria-label="Breadcrumb">
        <span className="hide-sm">{sect}</span><Icon name="chevR" size={14} /><b>{label}</b>
      </nav>
      <div className="hdr-right">
        <button className="hdr-search" aria-label="Open command palette (Ctrl+K)"
          onClick={() => window.dispatchEvent(new KeyboardEvent('keydown', { key: 'k', ctrlKey: true }))}>
          <Icon name="search" size={15} /><span>Search or jump to…</span><kbd>Ctrl K</kbd>
        </button>
        {isHub ? <ClientSwitcher /> : <span className="chip" title="Active LCA project"><span className="dot" />{state.project?.name ?? 'LCA project'}</span>}
        {installable && <button className="icon-btn hide-sm" aria-label="Install SustainHub as an app" title="Install SustainHub as an app (works offline)" onClick={() => install()}><Icon name="download" /></button>}
        <button className="icon-btn hide-sm" aria-label={tip} title={tip} onClick={async () => { (await import('./pages/DataManager')).openDataTab('cloud'); dispatch({ type: 'SET_PAGE', page: 'data' }); }} style={{ position: 'relative' }}>
          <Icon name="database" />{dot && <span className={`cloud-dot ${dot}`} style={{ position: 'absolute', right: 6, top: 6 }} />}
        </button>
        <button className="icon-btn" onClick={toggleTheme} aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`} title="Toggle theme">
          <Icon name={theme === 'dark' ? 'sun' : 'moon'} />
        </button>
      </div>
    </header>
  );
};
export default Header;
