import React, { Suspense, lazy, useEffect } from 'react';
import { useLCA } from './context/LCAContext';
import { useUi } from './context/UiContext';
import { useHub } from './context/HubContext';
import { NAV } from './components/nav';
import Header from './components/Header';
import Sidebar from './components/Sidebar';
import HubSkeleton from './components/ui/Skeleton';
import CommandPalette from './components/CommandPalette';
import { useToast } from './components/ui/Toast';
import { takeCloudNote } from './context/CloudContext';
import Dashboard from './components/pages/Dashboard';
import ProjectSetup from './components/pages/ProjectSetup';
import MaterialInventory from './components/pages/MaterialInventory';
import LCAResults from './components/pages/LCAResults';
import ComplianceReport from './components/pages/ComplianceReport';
import ExportReport from './components/pages/ExportReport';

const CommandCenter = lazy(() => import('./components/pages/CommandCenter'));
const DataManager = lazy(() => import('./components/pages/DataManager'));
const Disclosures = lazy(() => import('./components/pages/Disclosures'));
const CarbonCalculator = lazy(() => import('./components/pages/CarbonCalculator'));
const Strategy = lazy(() => import('./components/pages/Strategy'));
const CostBenefit = lazy(() => import('./components/pages/CostBenefit'));
const Edge = lazy(() => import('./components/pages/Edge'));
const Daylight = lazy(() => import('./components/pages/Daylight'));
const Proposals = lazy(() => import('./components/pages/Proposals'));
const Reports = lazy(() => import('./components/pages/Reports'));
const ClientShare = lazy(() => import('./components/pages/ClientShare'));
const Resilience = lazy(() => import('./components/pages/Resilience'));
const Documentation = lazy(() => import('./components/pages/Documentation'));

const PAGE_MAP = {
  hub:        CommandCenter,
  calculator: CarbonCalculator,
  strategy:   Strategy,
  cba:        CostBenefit,
  edge:       Edge,
  daylight:   Daylight,
  proposals:  Proposals,
  reportsDoc: Reports,
  share:      ClientShare,
  docs:       Documentation,
  data:       DataManager,
  reports:    Disclosures,
  dashboard:  Dashboard,
  project:    ProjectSetup,
  materials:  MaterialInventory,
  results:    LCAResults,
  compliance: ComplianceReport,
  resilience: Resilience,
  export:     ExportReport,
} as const;

const AppInner: React.FC = () => {
  const { state } = useLCA();
  const { collapsed } = useUi();
  const { hub } = useHub();
  // A page whose module is switched off falls back to the Command Center.
  const mod = NAV.find((x) => x.page === state.activePage)?.module;
  const hidden = !!mod && !hub.settings.modules[mod];
  const Page = hidden ? CommandCenter : (PAGE_MAP[state.activePage] ?? CommandCenter);
  // New page → start at the top (the scroll container is <main>, not the window).
  useEffect(() => { document.getElementById('main')?.scrollTo({ top: 0 }); }, [state.activePage]);
  const toast = useToast();
  useEffect(() => { const n = takeCloudNote(); if (n) toast(n, 'info'); }, [toast]);
  return (
    <div className={`shell${collapsed ? ' collapsed' : ''}`}>
      <Header />
      <Sidebar />
      <main className="main" id="main">
        <Suspense fallback={<HubSkeleton />}>
          <Page />
        </Suspense>
      </main>
      <CommandPalette />
    </div>
  );
};

const App: React.FC = () => <AppInner />;
export default App;
