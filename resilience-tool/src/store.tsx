import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { emptyData, type AppData, type Page } from './types';
import { assess, type Summary } from './utils/assess';

const KEY = 'resilience_tool_v1';
interface Ctx { data: AppData; update: (fn: (d: AppData) => AppData) => void; replace: (d: AppData) => void; summary: Summary; page: Page; go: (p: Page) => void }
const C = createContext<Ctx | null>(null);

const load = (): AppData => {
  try {
    const s = localStorage.getItem(KEY);
    if (s) { const p = JSON.parse(s) as Partial<AppData>; const e = emptyData(); return { ...e, ...p, site: { ...e.site, ...p.site } }; }
  } catch { /* ignore */ }
  return emptyData();
};

export const uid = () => (crypto.randomUUID ? crypto.randomUUID() : Math.random().toString(36).slice(2, 10));

export const Provider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [data, setData] = useState<AppData>(load);
  const [page, setPage] = useState<Page>('overview');
  useEffect(() => { try { localStorage.setItem(KEY, JSON.stringify(data)); } catch { /* ignore */ } }, [data]);
  const update = useCallback((fn: (d: AppData) => AppData) => setData((d) => fn(d)), []);
  const go = useCallback((p: Page) => { setPage(p); window.scrollTo(0, 0); document.querySelector('.main')?.scrollTo(0, 0); }, []);
  const summary = useMemo(() => assess(data), [data]);
  const value = useMemo(() => ({ data, update, replace: setData, summary, page, go }), [data, update, summary, page, go]);
  return <C.Provider value={value}>{children}</C.Provider>;
};
export const useStore = (): Ctx => { const c = useContext(C); if (!c) throw new Error('useStore outside Provider'); return c; };
