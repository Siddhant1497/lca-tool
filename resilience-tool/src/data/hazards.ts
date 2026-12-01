/**
 * Hazard taxonomy and adaptation measures.
 * Groups follow the physical-risk classification used by the EU Taxonomy (temperature, wind, water, solid mass); earthquake and
 * tsunami are geophysical, not climate hazards, but are kept because ThinkHazard and most resilience credits cover them.
 * Measure effects are indicative screening values (share of the risk score a measure removes when fully implemented).
 */
export type Group = 'Temperature' | 'Wind' | 'Water' | 'Solid mass' | 'Geophysical (non-climate)';
export type Cost = 'low' | 'medium' | 'high';

export interface Measure { id: string; label: string; effect: number; cost: Cost; nature?: boolean }
export interface HazardDef {
  id: string; label: string; short: string; group: Group; type: 'acute' | 'chronic'; blurb: string;
  /** Typical data sources for site-specific likelihood. */
  sources: string; measures: Measure[];
}

export const HAZARDS: HazardDef[] = [
  { id: 'extreme_heat', label: 'Extreme heat', short: 'HT', group: 'Temperature', type: 'chronic',
    blurb: 'Heatwaves, overheating of occupied spaces and rising cooling demand.',
    sources: 'ThinkHazard; IPCC Interactive Atlas; future weather files',
    measures: [
      { id: 'shade', label: 'Cool roof, external shading and controlled glazing ratio', effect: 0.20, cost: 'low' },
      { id: 'mass', label: 'Exposed thermal mass with night-purge ventilation', effect: 0.20, cost: 'low' },
      { id: 'hvac', label: 'Cooling plant sized for future climate with N+1 redundancy', effect: 0.15, cost: 'medium' },
      { id: 'green', label: 'Green roof, trees and shaded landscape', effect: 0.10, cost: 'medium', nature: true },
    ] },
  { id: 'wildfire', label: 'Wildfire', short: 'WF', group: 'Temperature', type: 'acute',
    blurb: 'Fire spreading from vegetation to the site, ember attack and smoke.',
    sources: 'ThinkHazard; regional wildfire hazard maps; fire-service data',
    measures: [
      { id: 'defend', label: 'Defensible space and managed vegetation', effect: 0.25, cost: 'low', nature: true },
      { id: 'noncomb', label: 'Non-combustible cladding, roof and ember-resistant vents', effect: 0.25, cost: 'medium' },
      { id: 'smoke', label: 'Smoke-tolerant ventilation with filtration', effect: 0.15, cost: 'medium' },
    ] },
  { id: 'water_scarcity', label: 'Water scarcity / drought', short: 'WS', group: 'Water', type: 'chronic',
    blurb: 'Reduced or restricted water supply and drought-driven demand.',
    sources: 'ThinkHazard; WRI Aqueduct; water-authority supply records',
    measures: [
      { id: 'rain', label: 'Rainwater harvesting with storage', effect: 0.20, cost: 'low' },
      { id: 'reuse', label: 'Greywater reuse and low-flow fixtures', effect: 0.20, cost: 'low' },
      { id: 'landscape', label: 'Drought-tolerant landscape, no irrigation', effect: 0.15, cost: 'low', nature: true },
    ] },
  { id: 'river_flood', label: 'River flood', short: 'RF', group: 'Water', type: 'acute',
    blurb: 'Overbank flooding from rivers and streams.',
    sources: 'ThinkHazard; national flood maps (e.g. FEMA, local flood authority); WRI Aqueduct',
    measures: [
      { id: 'elevate', label: 'Raise floor level and critical plant above the design flood level', effect: 0.30, cost: 'medium' },
      { id: 'floodmat', label: 'Flood-resilient materials and finishes below flood level', effect: 0.20, cost: 'low' },
      { id: 'barrier', label: 'Dry flood-proofing / demountable barriers', effect: 0.15, cost: 'low' },
      { id: 'floodplain', label: 'Floodplain storage and set-back from the river', effect: 0.20, cost: 'medium', nature: true },
    ] },
  { id: 'urban_flood', label: 'Urban / surface-water flood', short: 'UF', group: 'Water', type: 'acute',
    blurb: 'Intense rainfall overwhelming drainage; basement and ground-floor flooding.',
    sources: 'ThinkHazard; municipal drainage master plan; rainfall intensity-duration data',
    measures: [
      { id: 'suds', label: 'Sustainable drainage: permeable surfaces, swales, attenuation', effect: 0.25, cost: 'medium', nature: true },
      { id: 'backflow', label: 'Back-flow prevention and pumped basement drainage', effect: 0.20, cost: 'low' },
      { id: 'levels', label: 'Site grading that routes overland flow away from the building', effect: 0.20, cost: 'low' },
    ] },
  { id: 'coastal_flood', label: 'Coastal flood / storm surge', short: 'CF', group: 'Water', type: 'acute',
    blurb: 'Surge and wave overtopping during storms on coastal sites.',
    sources: 'ThinkHazard; Climate Central Coastal Risk Screening Tool; national coastal-hazard maps',
    measures: [
      { id: 'elevate', label: 'Elevated ground floor and critical systems', effect: 0.30, cost: 'medium' },
      { id: 'surge', label: 'Surge barriers or an adaptive-design pathway', effect: 0.20, cost: 'high' },
      { id: 'mangrove', label: 'Natural buffers: dunes, mangroves, vegetated shoreline', effect: 0.15, cost: 'medium', nature: true },
    ] },
  { id: 'sea_level_rise', label: 'Sea-level rise', short: 'SL', group: 'Water', type: 'chronic',
    blurb: 'Permanent inundation, higher groundwater and salt-laden air over the asset life.',
    sources: 'Climate Central; IPCC AR6 sea-level projections; national projections',
    measures: [
      { id: 'elevate', label: 'Design floor and plant levels for end-of-life sea level', effect: 0.30, cost: 'medium' },
      { id: 'corrode', label: 'Marine-grade corrosion protection', effect: 0.20, cost: 'medium' },
      { id: 'pathway', label: 'Adaptive pathway with trigger points and managed retreat option', effect: 0.20, cost: 'low' },
    ] },
  { id: 'cyclone', label: 'Cyclone / storm wind', short: 'CY', group: 'Wind', type: 'acute',
    blurb: 'High wind, windborne debris and driving rain.',
    sources: 'ThinkHazard; national wind-load code maps (e.g. IS 875-3, ASCE 7); met-service return periods',
    measures: [
      { id: 'anchor', label: 'Wind-rated envelope, roof anchorage and cladding fixings', effect: 0.25, cost: 'medium' },
      { id: 'glazing', label: 'Impact-rated glazing or storm shutters', effect: 0.15, cost: 'medium' },
      { id: 'tiedown', label: 'Aerodynamic massing and tied-down rooftop equipment', effect: 0.10, cost: 'low' },
    ] },
  { id: 'earthquake', label: 'Earthquake', short: 'EQ', group: 'Geophysical (non-climate)', type: 'acute',
    blurb: 'Ground shaking, soft-storey failure and non-structural damage.',
    sources: 'ThinkHazard; national seismic zone map (e.g. IS 1893); USGS hazard maps',
    measures: [
      { id: 'ductile', label: 'Ductile detailing / shear walls to the code seismic zone', effect: 0.30, cost: 'medium' },
      { id: 'isolate', label: 'Base isolation or dampers for critical buildings', effect: 0.30, cost: 'high' },
      { id: 'nonstruct', label: 'Seismic bracing of MEP, ceilings and cladding', effect: 0.15, cost: 'low' },
      { id: 'regular', label: 'Regular, symmetric layout with no soft storey', effect: 0.15, cost: 'low' },
    ] },
  { id: 'landslide', label: 'Landslide', short: 'LS', group: 'Solid mass', type: 'acute',
    blurb: 'Slope failure, debris flow and rockfall affecting the site or access.',
    sources: 'ThinkHazard; geological survey landslide susceptibility maps; site geotechnical report',
    measures: [
      { id: 'stabilise', label: 'Slope stabilisation, retaining structures and drainage', effect: 0.30, cost: 'high' },
      { id: 'setback', label: 'Set the building back from unstable slopes', effect: 0.25, cost: 'low' },
      { id: 'veg', label: 'Deep-rooted vegetation and bio-engineering', effect: 0.15, cost: 'low', nature: true },
    ] },
  { id: 'tsunami', label: 'Tsunami', short: 'TS', group: 'Geophysical (non-climate)', type: 'acute',
    blurb: 'Rapid coastal inundation following an offshore earthquake or landslide.',
    sources: 'ThinkHazard; national tsunami inundation maps and warning systems',
    measures: [
      { id: 'elevate', label: 'Elevated structure or vertical evacuation refuge', effect: 0.30, cost: 'high' },
      { id: 'sacrificial', label: 'Sacrificial, flow-through ground floor', effect: 0.20, cost: 'medium' },
      { id: 'evac', label: 'Warning system and evacuation plan', effect: 0.20, cost: 'low' },
    ] },
];
export const hazardById = (id: string) => HAZARDS.find((h) => h.id === id);

export const LIKELIHOOD = ['Not rated', 'Rare', 'Unlikely', 'Possible', 'Likely', 'Almost certain'];
export const IMPACT = ['Not rated', 'Negligible', 'Minor', 'Moderate', 'Major', 'Severe'];

export type Band = 'Low' | 'Moderate' | 'High' | 'Extreme';
export const bandOf = (score: number): Band => (score >= 17 ? 'Extreme' : score >= 10 ? 'High' : score >= 5 ? 'Moderate' : 'Low');
export const BAND_COLOR: Record<Band, string> = { Low: 'var(--acc)', Moderate: 'var(--warn)', High: '#EA580C', Extreme: 'var(--err)' };
export const BAND_BADGE: Record<Band, string> = { Low: 'b-pass', Moderate: 'b-warn', High: 'b-fail', Extreme: 'b-fail' };

/** How much of a measure's effect counts, by delivery status. */
export const STATUS_CREDIT = { none: 0, planned: 0.4, designed: 0.7, implemented: 1 } as const;
export const STATUS_LABEL = { none: 'Not selected', planned: 'Planned', designed: 'In design', implemented: 'Implemented' } as const;
