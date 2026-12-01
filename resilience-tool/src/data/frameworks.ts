/**
 * Frameworks and rating systems that ask for a climate-risk or resilience assessment.
 * Items are plain-language paraphrases of the type of evidence each framework expects, for tracking progress. Credit IDs,
 * wording and points change between versions: confirm against the current text before you rely on them for a submission.
 */
export interface FwItem { id: string; text: string; ref?: string }
export interface FwSystem { id: string; label: string; blurb: string; verify: boolean; items: FwItem[] }

export const SYSTEMS: FwSystem[] = [
  { id: 'eu_tax', label: 'EU Taxonomy – climate adaptation (DNSH)', verify: false,
    blurb: 'Generic criteria for "do no significant harm" to climate change adaptation (Annex I, Appendix A of the Climate Delegated Act).',
    items: [
      { id: 'eu1', text: 'Screen the asset against the physical climate hazards in the Appendix A list (temperature, wind, water, solid mass; chronic and acute)' },
      { id: 'eu2', text: 'Carry out a robust climate risk and vulnerability assessment for each hazard found material' },
      { id: 'eu3', text: 'Use up-to-date climate projections across a range of future scenarios that match the asset lifetime' },
      { id: 'eu4', text: 'Identify adaptation solutions that reduce the most important physical risks' },
      { id: 'eu5', text: 'Show that the solutions do not adversely affect people, nature or other assets (nature-based solutions preferred)' },
      { id: 'eu6', text: 'Align with local, regional or national adaptation strategies and monitor against set indicators' },
    ] },
  { id: 'iso', label: 'ISO 14091 / ISO 14090 – risk assessment and adaptation', verify: false,
    blurb: 'Guidance on assessing vulnerability, impacts and risk (14091) and on adaptation principles and planning (14090).',
    items: [
      { id: 'iso1', text: 'Define the scope: asset, boundary, time horizon, scenarios and stakeholders', ref: 'ISO 14091' },
      { id: 'iso2', text: 'Identify hazards (drivers), exposure and vulnerability of the asset and its users', ref: 'ISO 14091' },
      { id: 'iso3', text: 'Analyse and evaluate risk, and prioritise what to act on', ref: 'ISO 14091' },
      { id: 'iso4', text: 'Plan adaptation options and select a pathway, including trigger points for later action', ref: 'ISO 14090' },
      { id: 'iso5', text: 'Communicate results and set up monitoring and periodic review', ref: 'ISO 14090 / 14091' },
    ] },
  { id: 'ifrs', label: 'TCFD / IFRS S2 – physical climate risk disclosure', verify: false,
    blurb: 'Disclosure of physical risks and the resilience of strategy under climate scenarios.',
    items: [
      { id: 'if1', text: 'Identify acute and chronic physical risks that could affect the asset or business' },
      { id: 'if2', text: 'Run scenario analysis, including a high-emissions scenario and a lower one' },
      { id: 'if3', text: 'Quantify the share of assets or revenue exposed, and the likely financial effects' },
      { id: 'if4', text: 'Describe how resilient the strategy and asset are to the scenarios tested' },
      { id: 'if5', text: 'Set metrics, targets and governance for managing physical risk' },
    ] },
  { id: 'leed', label: 'LEED – climate resilience (v5 prerequisite and v4.1 pilot credits)', verify: true,
    blurb: 'LEED v5 requires a climate resilience assessment as an Integrative Process prerequisite; v4.1 had resilience pilot credits. Check the current credit IDs and requirements.',
    items: [
      { id: 'le0', text: 'Climate resilience assessment: identify the hazards the project faces over its service life, with data sources, and plan for them', ref: 'LEED v5 prerequisite (IP p1)' },
      { id: 'le1', text: 'Hazard assessment completed and documented for the site', ref: 'Assessment & Planning for Resilience' },
      { id: 'le2', text: 'Resilience and emergency operations plan prepared', ref: 'Assessment & Planning for Resilience' },
      { id: 'le3', text: 'Design strategies address the hazards found, with documented rationale', ref: 'Design for Enhanced Resilience' },
      { id: 'le4', text: 'Passive survivability and back-up power or water for critical loads', ref: 'Passive survivability / back-up power' },
    ] },
  { id: 'reli', label: 'RELi 2.0 – resilient design and construction', verify: true,
    blurb: 'GBCI rating system for resilient buildings and communities. Confirm credit areas and requirements in the current guide.',
    items: [
      { id: 'rl1', text: 'Hazard preparedness and adaptation strategies in place for assessed hazards', ref: 'Hazard preparedness / adaptation' },
      { id: 'rl2', text: 'Community and stakeholder engagement in resilience planning', ref: 'Community / panoramic planning' },
      { id: 'rl3', text: 'Energy, water and access remain available during disruption', ref: 'Services during disruption' },
      { id: 'rl4', text: 'Design for durability and adaptability over the asset life', ref: 'Durability and adaptability' },
    ] },
  { id: 'breeam', label: 'BREEAM UK New Construction 2018 – resilience-related credits', verify: true,
    blurb: 'Credits that address flood risk, durability and future-climate comfort. Check the version you are certifying against.',
    items: [
      { id: 'br1', text: 'Flood risk assessment and surface-water management', ref: 'Pol 03' },
      { id: 'br2', text: 'Durability and resilience of exposed building elements', ref: 'Mat 05' },
      { id: 'br3', text: 'Thermal comfort modelled with future climate data', ref: 'Hea 04' },
    ] },
];
export const itemKey = (id: string) => id;
export const ALL_ITEMS = SYSTEMS.flatMap((s) => s.items.map((i) => ({ ...i, system: s.id })));
