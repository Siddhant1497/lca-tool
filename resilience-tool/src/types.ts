export type Scenario = 'ssp126' | 'ssp245' | 'ssp585';
export const SCENARIOS: Record<Scenario, string> = {
  ssp126: 'SSP1-2.6 · low emissions (≈ RCP2.6)',
  ssp245: 'SSP2-4.5 · intermediate (≈ RCP4.5)',
  ssp585: 'SSP5-8.5 · high emissions (≈ RCP8.5)',
};

export interface Site {
  name: string; assetType: string; location: string; country: string;
  lat: string; lon: string;
  commissioning: number;     // year the asset enters service
  designLife: number;        // years
  scenario: Scenario;
  horizon: number;           // assessment year, e.g. 2050
  notes: string;
}

export type MeasureStatus = 'none' | 'planned' | 'designed' | 'implemented';
export interface HazardState {
  now: number;      // likelihood today, 1–5 (0 = not rated)
  future: number;   // likelihood at the assessment horizon under the chosen scenario
  impact: number;   // consequence for this asset, 1–5
  measures: Record<string, MeasureStatus>;
  notes: string;
}

export interface Study {
  id: string; kind: string; title: string; date: string; source: string; notes: string;
  /** Hazard-level studies: hazard id → level (0 = not covered). */
  levels: Record<string, number>;
  /** Index studies (e.g. community resilience indices): score and the scale maximum. */
  value: number | null; max: number;
}

export type ItemStatus = 'todo' | 'progress' | 'done' | 'na';
export interface ItemState { status: ItemStatus; evidence: string }
export interface CustomItem { id: string; system: string; text: string }

export interface AppData {
  site: Site;
  hazards: Record<string, HazardState>;
  studies: Study[];
  items: Record<string, ItemState>;
  custom: CustomItem[];
}

export const emptyData = (): AppData => ({
  site: {
    name: 'New asset', assetType: 'Office building', location: '', country: '', lat: '', lon: '',
    commissioning: new Date().getFullYear() + 2, designLife: 60, scenario: 'ssp245', horizon: 2050, notes: '',
  },
  hazards: {}, studies: [], items: {}, custom: [],
});

export type Page = 'overview' | 'site' | 'risk' | 'adaptation' | 'studies' | 'frameworks' | 'report';
