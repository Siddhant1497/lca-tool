import type { AppData, Study } from '../types';
import { emptyData } from '../types';

/**
 * Illustrative sample so every page can be previewed. The "study" values below are made up for the demo:
 * they are NOT real ThinkHazard or index outputs for any location.
 */
export const sampleData = (): AppData => {
  const study = (id: string, kind: string, title: string, levels: Study['levels'], value: number | null = null, max = 100): Study =>
    ({ id, kind, title, date: '2026-01-15', source: 'Sample values – replace with your own lookup', notes: 'Illustrative only', levels, value, max });
  return {
    ...emptyData(),
    site: {
      name: 'Riverside Office Tower (sample)', assetType: 'Office building', location: 'Coastal city, sample', country: 'India',
      lat: '', lon: '', commissioning: 2028, designLife: 60, scenario: 'ssp245', horizon: 2050,
      notes: 'Sample project to preview the tool. Replace every value with real site data.',
    },
    hazards: {
      extreme_heat: { now: 4, future: 5, impact: 3, notes: '', measures: { shade: 'designed', mass: 'planned' } },
      river_flood: { now: 2, future: 3, impact: 4, notes: '', measures: {} },
      urban_flood: { now: 4, future: 5, impact: 4, notes: 'Basement plant room', measures: { suds: 'designed', backflow: 'implemented' } },
      coastal_flood: { now: 3, future: 4, impact: 4, notes: '', measures: { elevate: 'designed' } },
      sea_level_rise: { now: 2, future: 3, impact: 4, notes: '', measures: {} },
      cyclone: { now: 3, future: 4, impact: 3, notes: '', measures: { anchor: 'designed' } },
      earthquake: { now: 2, future: 2, impact: 5, notes: '', measures: { ductile: 'implemented', regular: 'implemented' } },
      water_scarcity: { now: 3, future: 4, impact: 2, notes: '', measures: { rain: 'planned' } },
    },
    studies: [
      study('s1', 'thinkhazard', 'ThinkHazard (sample values)', { extreme_heat: 4, river_flood: 4, urban_flood: 4, coastal_flood: 4, cyclone: 3, earthquake: 2, water_scarcity: 3, landslide: 1, wildfire: 1, tsunami: 1 }),
      study('s2', 'other_hazard', 'Flood risk assessment (sample)', { urban_flood: 5, coastal_flood: 3 }),
      study('s3', 'bric', 'BRIC community resilience (sample)', {}, 58, 100),
    ],
    items: {
      eu1: { status: 'done', evidence: 'Screening table in risk register' }, eu2: { status: 'progress', evidence: '' },
      eu3: { status: 'progress', evidence: 'SSP2-4.5 to 2050' }, eu4: { status: 'progress', evidence: '' },
      iso1: { status: 'done', evidence: '' }, iso2: { status: 'done', evidence: '' }, iso3: { status: 'progress', evidence: '' },
      le1: { status: 'done', evidence: '' }, le3: { status: 'progress', evidence: '' },
      br1: { status: 'done', evidence: 'FRA report' }, br3: { status: 'na', evidence: 'Not targeting Hea 04' },
    },
    custom: [{ id: 'c1', system: 'IGBC (your own list)', text: 'Add the resilience-related requirement text from your IGBC rating guide here' }],
  };
};
