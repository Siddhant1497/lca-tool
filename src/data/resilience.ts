import type { MaterialCategory } from '../types/lca';

/**
 * Resilience screening data.
 * The hazard list, mitigation effects and material ratings are indicative screening values written for early-stage
 * design decisions. They are NOT test data or a substitute for a site-specific climate-risk study, a structural
 * engineer's design, or the reference guide of the rating system you are targeting.
 */

export type Dimension = 'flood' | 'fire' | 'heat' | 'impact' | 'durability';
export const DIMENSIONS: Dimension[] = ['flood', 'fire', 'heat', 'impact', 'durability'];
export const DIMENSION_LABEL: Record<Dimension, string> = {
  flood: 'Water / flood', fire: 'Fire', heat: 'Heat', impact: 'Wind & seismic', durability: 'Durability',
};

export interface Measure {
  id: string; label: string;
  /** Share of the hazard's risk score the measure removes (combined multiplicatively, capped at 75 %). */
  effect: number;
  /** Likely embodied-carbon penalty of adding the measure, so resilience and carbon are weighed together. */
  carbon: 'low' | 'medium' | 'high';
}
export interface Hazard {
  id: string; label: string; short: string; blurb: string;
  /** Material-performance dimension this hazard stresses (null = not a material issue). */
  dimension: Dimension | null;
  source: string; measures: Measure[];
}

export const HAZARDS: Hazard[] = [
  { id: 'heat', label: 'Extreme heat', short: 'HT', dimension: 'heat',
    blurb: 'Heatwaves, overheating and higher cooling loads under future climate.',
    source: 'IPCC AR6 Interactive Atlas; future weather files (e.g. CIBSE / climate.onebuilding)',
    measures: [
      { id: 'shade', label: 'Cool roof, external shading and a controlled glazing ratio', effect: 0.20, carbon: 'low' },
      { id: 'mass', label: 'Exposed thermal mass with night-purge / natural ventilation', effect: 0.20, carbon: 'low' },
      { id: 'hvac', label: 'HVAC sized for future climate, with N+1 redundancy', effect: 0.15, carbon: 'medium' },
      { id: 'greenroof', label: 'Green roof / vegetation against urban heat island', effect: 0.10, carbon: 'medium' },
    ] },
  { id: 'flood', label: 'Flooding', short: 'FL', dimension: 'flood',
    blurb: 'River, flash (pluvial) and coastal flooding of the site or basement.',
    source: 'ThinkHazard! (GFDRR); FEMA flood maps; local flood authority / municipal drainage plan',
    measures: [
      { id: 'elevate', label: 'Raise finished floor and critical plant above the design flood level', effect: 0.30, carbon: 'medium' },
      { id: 'floodmat', label: 'Flood-resistant materials below flood level (concrete, masonry, tile)', effect: 0.20, carbon: 'low' },
      { id: 'drain', label: 'Site drainage, SuDS and back-flow prevention', effect: 0.20, carbon: 'low' },
      { id: 'barrier', label: 'Dry flood-proofing / demountable barriers', effect: 0.15, carbon: 'low' },
    ] },
  { id: 'wind', label: 'Storm / cyclone', short: 'WD', dimension: 'impact',
    blurb: 'High wind, cyclone, windborne debris and driving rain.',
    source: 'IS 875 (Part 3) basic wind speed (India); ASCE 7 wind maps; national met-service return periods',
    measures: [
      { id: 'anchor', label: 'Wind-rated envelope, roof anchorage and cladding fixings', effect: 0.25, carbon: 'medium' },
      { id: 'shutter', label: 'Impact-rated glazing or storm shutters', effect: 0.15, carbon: 'medium' },
      { id: 'aero', label: 'Aerodynamic massing, parapets and tied-down roof equipment', effect: 0.10, carbon: 'low' },
    ] },
  { id: 'seismic', label: 'Earthquake', short: 'EQ', dimension: 'impact',
    blurb: 'Ground shaking, soft-storey failure and non-structural damage.',
    source: 'IS 1893 seismic zone map (India); USGS hazard maps; national seismic code',
    measures: [
      { id: 'ductile', label: 'Ductile detailing / shear walls to the code seismic zone', effect: 0.30, carbon: 'medium' },
      { id: 'isolate', label: 'Base isolation or dampers (high-value or critical buildings)', effect: 0.30, carbon: 'high' },
      { id: 'nonstruct', label: 'Seismic bracing of MEP, ceilings and cladding', effect: 0.15, carbon: 'low' },
      { id: 'regular', label: 'Regular, symmetric plan with no soft storey', effect: 0.15, carbon: 'low' },
    ] },
  { id: 'fire', label: 'Fire / wildfire', short: 'FR', dimension: 'fire',
    blurb: 'Building fire and, where relevant, wildfire exposure.',
    source: 'National Building Code / IBC fire provisions; regional wildfire hazard maps',
    measures: [
      { id: 'passive', label: 'Passive fire protection: compartmentation, protected structure', effect: 0.25, carbon: 'low' },
      { id: 'noncomb', label: 'Non-combustible cladding and insulation', effect: 0.20, carbon: 'medium' },
      { id: 'active', label: 'Sprinklers, detection and smoke control', effect: 0.20, carbon: 'low' },
      { id: 'defend', label: 'Defensible space and ember-resistant openings', effect: 0.15, carbon: 'low' },
    ] },
  { id: 'drought', label: 'Drought / water scarcity', short: 'DR', dimension: null,
    blurb: 'Reduced or interrupted water supply, restrictions and heat-driven demand.',
    source: 'WRI Aqueduct water-risk atlas; local water-authority supply record',
    measures: [
      { id: 'rain', label: 'Rainwater harvesting with storage', effect: 0.20, carbon: 'low' },
      { id: 'lowflow', label: 'Low-flow fixtures and greywater reuse', effect: 0.20, carbon: 'low' },
      { id: 'landscape', label: 'Native, drought-tolerant landscape with no irrigation', effect: 0.15, carbon: 'low' },
    ] },
  { id: 'slr', label: 'Sea-level rise / surge', short: 'SL', dimension: 'flood',
    blurb: 'Permanent inundation, storm surge and salt-laden air on coastal sites.',
    source: 'Climate Central Coastal Risk Screening Tool; national sea-level projections',
    measures: [
      { id: 'elev', label: 'Elevated site / ground floor and critical systems', effect: 0.30, carbon: 'medium' },
      { id: 'corrode', label: 'Marine-grade corrosion protection (cover, coatings, stainless)', effect: 0.20, carbon: 'medium' },
      { id: 'defence', label: 'Surge barriers or an adaptive-design pathway', effect: 0.20, carbon: 'high' },
    ] },
  { id: 'power', label: 'Grid / power outage', short: 'PW', dimension: null,
    blurb: 'Prolonged loss of grid power and the services that depend on it.',
    source: 'Utility reliability records (SAIDI / SAIFI); local outage history',
    measures: [
      { id: 'backup', label: 'Back-up generation or battery for critical loads', effect: 0.30, carbon: 'medium' },
      { id: 'pv', label: 'Rooftop PV with islandable battery storage', effect: 0.25, carbon: 'medium' },
      { id: 'passivesurv', label: 'Passive survivability: daylight, natural ventilation, safe thermal haven', effect: 0.20, carbon: 'low' },
      { id: 'eff', label: 'High envelope efficiency to cut load during outages', effect: 0.10, carbon: 'low' },
    ] },
];

export const LIKELIHOOD = ['Not rated', 'Rare', 'Unlikely', 'Possible', 'Likely', 'Almost certain'];
export const CONSEQUENCE = ['Not rated', 'Negligible', 'Minor', 'Moderate', 'Major', 'Severe'];

export type Band = 'Low' | 'Moderate' | 'High' | 'Extreme';
export const bandOf = (score: number): Band => (score >= 17 ? 'Extreme' : score >= 10 ? 'High' : score >= 5 ? 'Moderate' : 'Low');
export const BAND_COLOR: Record<Band, string> = { Low: 'var(--acc)', Moderate: 'var(--warn)', High: '#EA580C', Extreme: 'var(--err)' };

/** Indicative 0–100 performance of each material category against each dimension (higher = more resilient). */
export const MATERIAL_RESILIENCE: Record<MaterialCategory, Record<Dimension, number>> = {
  concrete:   { flood: 90, fire: 95, heat: 90, impact: 80, durability: 85 },
  steel:      { flood: 55, fire: 40, heat: 80, impact: 90, durability: 65 },
  timber:     { flood: 40, fire: 50, heat: 70, impact: 70, durability: 55 },
  masonry:    { flood: 80, fire: 90, heat: 85, impact: 50, durability: 85 },
  insulation: { flood: 40, fire: 45, heat: 60, impact: 30, durability: 60 },
  glazing:    { flood: 70, fire: 40, heat: 40, impact: 35, durability: 60 },
  cladding:   { flood: 60, fire: 55, heat: 65, impact: 50, durability: 65 },
  finishes:   { flood: 35, fire: 40, heat: 55, impact: 30, durability: 45 },
  mep:        { flood: 30, fire: 50, heat: 50, impact: 45, durability: 50 },
  roofing:    { flood: 65, fire: 55, heat: 60, impact: 55, durability: 60 },
  other:      { flood: 50, fire: 50, heat: 50, impact: 50, durability: 50 },
};

export interface CheckItem { id: string; group: string; text: string; ref?: string }
export const CHECK_GROUPS = ['Assess & plan', 'Design', 'Materials & durability', 'Operations'] as const;
export const CHECKLIST: CheckItem[] = [
  { id: 'assess', group: 'Assess & plan', text: 'Climate and natural-hazard risk assessment completed for the site', ref: 'LEED pilot credit: Assessment & Planning for Resilience' },
  { id: 'future', group: 'Assess & plan', text: 'Design uses projected future climate data, not only historic weather', ref: 'LEED pilot / RELi' },
  { id: 'plan', group: 'Assess & plan', text: 'Resilience plan and emergency operations plan documented with stakeholders', ref: 'LEED pilot credit' },
  { id: 'critical', group: 'Assess & plan', text: 'Critical functions and systems identified (what must keep working)', ref: 'RELi / LEED pilot' },
  { id: 'tophaz', group: 'Design', text: 'Design measures address every hazard rated High or Extreme', ref: 'LEED pilot credit: Design for Enhanced Resilience' },
  { id: 'elevate', group: 'Design', text: 'Critical electrical, mechanical and IT equipment is above flood level or protected', ref: 'LEED pilot credit' },
  { id: 'structure', group: 'Design', text: 'Structure designed to the applicable seismic and wind codes with margin', ref: 'National building code' },
  { id: 'passive', group: 'Design', text: 'Passive survivability: the building stays habitable for several days without power or HVAC', ref: 'LEED pilot credit: Passive Survivability' },
  { id: 'backup', group: 'Design', text: 'Back-up power and potable water for critical loads', ref: 'LEED pilot credit: Passive Survivability and Back-up Power' },
  { id: 'site', group: 'Design', text: 'Site design manages stormwater and heat (permeable surfaces, shade, vegetation)', ref: 'LEED SS / BREEAM Pol 03' },
  { id: 'rsl', group: 'Materials & durability', text: 'Reference service life declared for every major element (feeds B2–B5 in the LCA)', ref: 'EN 15978 / ISO 15686' },
  { id: 'exposed', group: 'Materials & durability', text: 'Exposed and vulnerable elements specified for durability and weathering', ref: 'BREEAM Mat 05 – Designing for durability and resilience' },
  { id: 'maintain', group: 'Materials & durability', text: 'Maintenance and replacement plan supports the service lives used in the LCA', ref: 'EN 15978 B2–B5' },
  { id: 'repair', group: 'Materials & durability', text: 'Damaged elements can be repaired or swapped without major demolition', ref: 'Design for adaptability' },
  { id: 'monitor', group: 'Operations', text: 'Monitoring and early-warning in place for resilience systems; commissioned', ref: 'Operations' },
  { id: 'drill', group: 'Operations', text: 'Operator training and emergency drills scheduled', ref: 'Operations' },
  { id: 'review', group: 'Operations', text: 'Resilience assessment reviewed on a fixed cycle (for example every five years)', ref: 'Operations' },
];
export const CHECKLIST_DISCLAIMER =
  'Credit names are shown for orientation only. Credit IDs, wording and points change between versions of LEED, BREEAM and RELi; confirm against the current reference guide of the rating system you are targeting before you submit.';
