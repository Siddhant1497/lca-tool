/**
 * External studies and indices you can record. This tool does not pull data from these services; you copy the result you
 * obtained into a study record so it can be compared with your own assessment.
 */
export type Scale = 'think4' | 'five' | 'index';

export const SCALE_LEVELS: Record<'think4' | 'five', { v: number; label: string }[]> = {
  // ThinkHazard reports Very low / Low / Medium / High, mapped onto 1–4 of the 5-point likelihood scale.
  think4: [{ v: 1, label: 'Very low' }, { v: 2, label: 'Low' }, { v: 3, label: 'Medium' }, { v: 4, label: 'High' }],
  five: [{ v: 1, label: 'Very low' }, { v: 2, label: 'Low' }, { v: 3, label: 'Moderate' }, { v: 4, label: 'High' }, { v: 5, label: 'Very high' }],
};

export interface StudyKind { id: string; label: string; scale: Scale; url?: string; how: string; hazards?: string[] }
export const STUDY_KINDS: StudyKind[] = [
  { id: 'thinkhazard', label: 'ThinkHazard (GFDRR / World Bank)', scale: 'think4', url: 'https://thinkhazard.org',
    how: 'Search the location, then copy the hazard level shown for each hazard (Very low, Low, Medium, High). Use the most local admin level offered.' },
  { id: 'fema_nri', label: 'FEMA National Risk Index (US sites)', scale: 'five', url: 'https://hazards.fema.gov/nri',
    how: 'Look up the census tract or county and copy the "Risk rating" for each hazard (Very low to Very high).' },
  { id: 'aqueduct', label: 'WRI Aqueduct (water risk)', scale: 'five', url: 'https://www.wri.org/aqueduct',
    how: 'Use the Aqueduct Water Risk Atlas for water stress, riverine and coastal flood risk; map its Low to Extremely high bands onto the scale.',
    hazards: ['water_scarcity', 'river_flood', 'coastal_flood'] },
  { id: 'climate_central', label: 'Climate Central Coastal Risk Screening', scale: 'five', url: 'https://coastal.climatecentral.org',
    how: 'Check the site elevation against projected flood levels for your scenario and year, then rate the exposure.',
    hazards: ['coastal_flood', 'sea_level_rise'] },
  { id: 'ipcc_atlas', label: 'IPCC Interactive Atlas (projections)', scale: 'five', url: 'https://interactive-atlas.ipcc.ch',
    how: 'Read projected change for the site (heat, rainfall, drought) under your scenario and horizon, then rate the hazard.',
    hazards: ['extreme_heat', 'water_scarcity', 'urban_flood', 'river_flood', 'wildfire', 'cyclone'] },
  { id: 'wb_cckp', label: 'World Bank Climate Change Knowledge Portal', scale: 'five', url: 'https://climateknowledgeportal.worldbank.org',
    how: 'Use country or sub-national projections and extremes; record the level you take from them.' },
  { id: 'other_hazard', label: 'Other hazard study (consultant, municipal, insurer)', scale: 'five',
    how: 'Record any site-specific study, such as a flood risk assessment or a climate-risk report, converted to the 5-point scale.' },
  { id: 'bric', label: 'BRIC – Baseline Resilience Indicators for Communities', scale: 'index',
    how: 'A community-level resilience index (US counties). Record the overall score or percentile and the scale it is on.' },
  { id: 'other_index', label: 'Other resilience index or rating', scale: 'index',
    how: 'Any score-based resilience study, such as a city resilience index or an insurer or lender rating. Record the score and its maximum.' },
];
export const kindById = (id: string) => STUDY_KINDS.find((k) => k.id === id);
export const levelLabel = (scale: Scale, v: number) => (scale === 'index' ? '' : SCALE_LEVELS[scale].find((l) => l.v === v)?.label ?? '');
