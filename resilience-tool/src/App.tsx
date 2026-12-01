import React, { useEffect, useState } from 'react';
import { useStore } from './store';
import { Icon } from './components/ui';
import type { Page } from './types';
import Overview from './pages/Overview';
import SitePage from './pages/Site';
import Risk from './pages/Risk';
import Adaptation from './pages/Adaptation';
import Studies from './pages/Studies';
import Frameworks from './pages/Frameworks';
import Report from './pages/Report';

const NAV: { page: Page; label: string; icon: Parameters<typeof Icon>[0]['name']; sect?: string }[] = [
  { page: 'overview', label: 'Overview', icon: 'grid', sect: 'Assessment' },
  { page: 'site', label: 'Site & scenario', icon: 'pin' },
  { page: 'risk', label: 'Risk assessment', icon: 'alert' },
  { page: 'adaptation', label: 'Adaptation plan', icon: 'shield' },
  { page: 'studies', label: 'External studies', icon: 'book', sect: 'Evidence & standards' },
  { page: 'frameworks', label: 'Rating systems', icon: 'check' },
  { page: 'report', label: 'Report & export', icon: 'file', sect: 'Output' },
];
const PAGES: Record<Page, React.FC> = { overview: Overview, site: SitePage, risk: Risk, adaptation: Adaptation, studies: Studies, frameworks: Frameworks, report: Report };

const App: React.FC = () => {
  const { page, go, data, summary } = useStore();
  const [dark, setDark] = useState(() => { try { return localStorage.getItem('res_theme') === 'dark'; } catch { return false; } });
  useEffect(() => { document.documentElement.dataset.theme = dark ? 'dark' : 'light'; try { localStorage.setItem('res_theme', dark ? 'dark' : 'light'); } catch { /* ignore */ } }, [dark]);
  const Page = PAGES[page];
  return (
    <div className="shell">
      <header className="header">
        <div className="brand"><span className="brand-ic"><Icon name="shield" size={18} /></span>Climate Resilience Assessor</div>
        <div className="sp" />
        <span className="chip">{data.site.name}</span>
        <button className="btn btn-ghost btn-sm" onClick={() => setDark(!dark)} aria-label="Toggle dark mode"><Icon name={dark ? 'sun' : 'moon'} size={16} /></button>
      </header>
      <aside className="sidebar" aria-label="Primary">
        {NAV.map((n) => (
          <React.Fragment key={n.page}>
            {n.sect && <div className="nav-sect">{n.sect}</div>}
            <button className={`nav-item${page === n.page ? ' active' : ''}`} aria-current={page === n.page ? 'page' : undefined} onClick={() => go(n.page)}>
              <Icon name={n.icon} />{n.label}
              {n.page === 'risk' && summary.highResidual > 0 && <span className="nav-badge" title="High or extreme residual risks">{summary.highResidual}</span>}
            </button>
          </React.Fragment>
        ))}
      </aside>
      <main className="main"><Page /></main>
    </div>
  );
};
export default App;
