import { storageGuard } from '../utils/storageGuard';
import React, { createContext, useContext, useReducer, useEffect, useMemo } from 'react';
import { v4 as uuid } from 'uuid';
import type { AppState, AppPage, Project, MaterialEntry, LCAResults, ComplianceResult, BuildingType, ResilienceState } from '../types/lca';
import { defaultResilience } from '../types/lca';
import { calculateLCA } from '../utils/lcaCalculator';
import { runAllCompliance } from '../utils/complianceChecker';
import { computeResilience, type ResilienceSummary } from '../utils/resilience';

type Action =
  | { type: 'SET_PAGE'; page: AppPage }
  | { type: 'SET_PROJECT'; project: Project }
  | { type: 'ADD_ENTRY'; entry: MaterialEntry }
  | { type: 'UPDATE_ENTRY'; entry: MaterialEntry }
  | { type: 'DELETE_ENTRY'; id: string }
  | { type: 'ADD_BASELINE'; entry: MaterialEntry }
  | { type: 'UPDATE_BASELINE'; entry: MaterialEntry }
  | { type: 'DELETE_BASELINE'; id: string }
  | { type: 'SET_HAS_BASELINE'; value: boolean }
  | { type: 'SET_RESILIENCE'; resilience: ResilienceState }
  | { type: 'LOAD'; project: Project; materialEntries: MaterialEntry[]; baselineEntries: MaterialEntry[]; resilience: ResilienceState }
  | { type: 'RESET' };

const defaultProject = (): Project => ({
  id: uuid(), name: 'New Building Project', description: '',
  buildingType: 'office' as BuildingType, grossFloorArea: 1000, stories: 5,
  lifespan: 60, location: '', country: 'US',
  createdAt: new Date().toISOString(), updatedAt: new Date().toISOString(),
});

const INITIAL: AppState = {
  project: defaultProject(), materialEntries: [], baselineEntries: [],
  hasBaseline: false, activePage: 'hub',
};

const reducer = (state: AppState, action: Action): AppState => {
  switch (action.type) {
    case 'SET_PAGE':      return { ...state, activePage: action.page };
    case 'SET_PROJECT':   return { ...state, project: action.project };
    case 'ADD_ENTRY':     return { ...state, materialEntries: [...state.materialEntries, action.entry] };
    case 'UPDATE_ENTRY':  return { ...state, materialEntries: state.materialEntries.map((e) => e.id === action.entry.id ? action.entry : e) };
    case 'DELETE_ENTRY':  return { ...state, materialEntries: state.materialEntries.filter((e) => e.id !== action.id) };
    case 'ADD_BASELINE':  return { ...state, baselineEntries: [...state.baselineEntries, action.entry] };
    case 'UPDATE_BASELINE': return { ...state, baselineEntries: state.baselineEntries.map((e) => e.id === action.entry.id ? action.entry : e) };
    case 'DELETE_BASELINE': return { ...state, baselineEntries: state.baselineEntries.filter((e) => e.id !== action.id) };
    case 'SET_HAS_BASELINE': return { ...state, hasBaseline: action.value };
    case 'SET_RESILIENCE': return { ...state, resilience: action.resilience };
    case 'LOAD':          return { ...state, project: action.project, materialEntries: action.materialEntries, baselineEntries: action.baselineEntries, hasBaseline: action.baselineEntries.length > 0, resilience: action.resilience };
    case 'RESET':         return { ...INITIAL, project: defaultProject() };
    default:              return state;
  }
};

interface LCACtx {
  state: AppState;
  dispatch: React.Dispatch<Action>;
  results: LCAResults | null;
  baselineResults: LCAResults | null;
  complianceResults: ComplianceResult[];
  resilience: ResilienceSummary;
}

const Ctx = createContext<LCACtx | null>(null);
const KEY = 'lca_tool_v1', PAGE_KEY = 'ui_page';

export const LCAProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [state, dispatch] = useReducer(reducer, INITIAL, (init) => {
    try {
      const s = localStorage.getItem(KEY);
      // The open page is a per-device preference (kept apart so cloud sync does not move other devices around).
      const page = localStorage.getItem(PAGE_KEY) as AppState['activePage'] | null;
      if (s) { const { activePage, ...rest } = JSON.parse(s) as AppState; return { ...init, ...rest, activePage: page ?? activePage ?? init.activePage }; }
    } catch { /* ignore */ }
    return init;
  });

  useEffect(() => {
    if (storageGuard.frozen) return;
    const { activePage, ...rest } = state;
    try { localStorage.setItem(KEY, JSON.stringify(rest)); localStorage.setItem(PAGE_KEY, activePage); } catch { /* ignore */ }
  }, [state]);

  const results = useMemo<LCAResults | null>(() => {
    if (!state.project || state.materialEntries.length === 0) return null;
    return calculateLCA(state.materialEntries, state.project);
  }, [state.materialEntries, state.project]);

  const baselineResults = useMemo<LCAResults | null>(() => {
    if (!state.hasBaseline || !state.project || state.baselineEntries.length === 0) return null;
    return calculateLCA(state.baselineEntries, state.project);
  }, [state.baselineEntries, state.project, state.hasBaseline]);

  const complianceResults = useMemo<ComplianceResult[]>(() => {
    if (!state.project || !results) return [];
    return runAllCompliance(results, baselineResults, state.project, state.materialEntries, state.hasBaseline);
  }, [results, baselineResults, state.project, state.materialEntries, state.hasBaseline]);

  const resilience = useMemo(
    () => computeResilience(state.resilience ?? defaultResilience(), state.materialEntries, state.project, results),
    [state.resilience, state.materialEntries, state.project, results]);

  return <Ctx.Provider value={{ state, dispatch, results, baselineResults, complianceResults, resilience }}>{children}</Ctx.Provider>;
};

export const useLCA = (): LCACtx => {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error('useLCA outside LCAProvider');
  return ctx;
};
