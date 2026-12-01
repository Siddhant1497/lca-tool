/**
 * Service templates for fee proposals. Scope text is written in the firm's voice ("we"), plain sentences, no dashes
 * as punctuation. Effort days are a starting point for the consultant to adjust per project; nothing here is a price.
 */
export interface Activity { name: string; days: number; perSub: boolean }
export interface ServiceTemplate {
  id: string; label: string; role: string;
  scope: string; deliverables: string[]; exclusions: string[];
  activities: Activity[]; stages: { stage: string; timing: string }[];
  standalone?: boolean;   // e.g. gap analysis: commits the client to nothing after it
}

const certExcl = ['Certification body registration, review and certification fees, paid by the client directly.', 'Design changes, drawings or specifications by the design team.', 'Commissioning, testing and measurement on site unless listed above.'];

export const SERVICES: ServiceTemplate[] = [
  { id: 'gap', label: 'Gap analysis (pre-assessment)', role: 'Consultant', standalone: true,
    scope: 'We review the current design against the chosen rating system, score every credit as achieved, achievable or not pursued, and set out the changes and costs needed to reach the target level. The gap analysis stands on its own and commits the client to nothing after it.',
    deliverables: ['Credit-by-credit scorecard with the likely level.', 'Gap report with recommended measures, responsibility and indicative cost impact.', 'One review meeting to walk the project team through the findings.'],
    exclusions: ['Credit documentation and submission.', 'Energy, daylight or other simulation.'],
    activities: [{ name: 'Document and drawing review', days: 1.5, perSub: true }, { name: 'Scorecard and gap report', days: 1.5, perSub: true }, { name: 'Review meeting', days: 0.5, perSub: false }],
    stages: [{ stage: 'Document review', timing: 'Week 1' }, { stage: 'Gap report issued', timing: 'Week 2' }, { stage: 'Review meeting', timing: 'Week 3' }] },
  { id: 'leed', label: 'LEED BD+C certification consulting', role: 'LEED consultant',
    scope: 'We manage the LEED BD+C process from registration to certification: we set the credit strategy with the design team, prepare and coordinate documentation for every targeted prerequisite and credit, upload it to LEED Online, and answer reviewer comments for the design and construction reviews.',
    deliverables: ['LEED scorecard and credit responsibility matrix.', 'Prerequisite and credit documentation, narratives and calculations for targeted credits.', 'Design and construction review submissions on LEED Online.', 'Responses to reviewer comments for one round per review.', 'Site visits during construction as listed in the effort table.'],
    exclusions: [...certExcl, 'Energy modelling and daylight simulation unless taken as separate offers.', 'Fundamental and enhanced commissioning.'],
    activities: [{ name: 'Kick-off and credit strategy workshop', days: 1, perSub: false }, { name: 'Design-stage documentation', days: 8, perSub: true }, { name: 'Construction-stage documentation and tracking', days: 8, perSub: true }, { name: 'Site visits', days: 3, perSub: true }, { name: 'Review responses', days: 3, perSub: true }],
    stages: [{ stage: 'Registration and strategy', timing: 'Month 1' }, { stage: 'Design review submission', timing: 'Design completion' }, { stage: 'Construction tracking', timing: 'Through construction' }, { stage: 'Construction review and certification', timing: 'Occupancy' }] },
  { id: 'igbc', label: 'IGBC certification consulting', role: 'IGBC consultant',
    scope: 'We guide the project through IGBC certification: credit strategy with the design team, documentation for mandatory requirements and targeted credits, submission to IGBC, and responses to the review comments at precertification and final certification.',
    deliverables: ['IGBC checklist with the target rating and credit owners.', 'Documentation and narratives for mandatory requirements and targeted credits.', 'Precertification and final certification submissions.', 'Responses to IGBC review comments for one round per submission.', 'Site visits during construction as listed in the effort table.'],
    exclusions: [...certExcl, 'Energy and daylight simulation unless taken as separate offers.'],
    activities: [{ name: 'Kick-off and credit strategy', days: 1, perSub: false }, { name: 'Precertification documentation', days: 5, perSub: true }, { name: 'Final certification documentation', days: 6, perSub: true }, { name: 'Site visits', days: 2, perSub: true }, { name: 'Review responses', days: 2, perSub: true }],
    stages: [{ stage: 'Registration and strategy', timing: 'Month 1' }, { stage: 'Precertification submission', timing: 'Design stage' }, { stage: 'Construction tracking', timing: 'Through construction' }, { stage: 'Final certification', timing: 'Occupancy' }] },
  { id: 'griha', label: 'GRIHA certification consulting', role: 'GRIHA consultant',
    scope: 'We take the project through GRIHA rating: criteria strategy, documentation for mandatory and optional criteria, coordination of the GRIHA due-diligence visits, and responses to the evaluation comments.',
    deliverables: ['GRIHA criteria checklist with the target star rating.', 'Documentation and calculations for targeted criteria.', 'Support at due-diligence visits.', 'Responses to evaluation comments for one round per stage.'],
    exclusions: [...certExcl, 'Simulation unless taken as a separate offer.'],
    activities: [{ name: 'Kick-off and criteria strategy', days: 1, perSub: false }, { name: 'Pre-construction documentation', days: 5, perSub: true }, { name: 'Construction and post-construction documentation', days: 6, perSub: true }, { name: 'Due-diligence visits', days: 2, perSub: true }, { name: 'Evaluation responses', days: 2, perSub: true }],
    stages: [{ stage: 'Registration and strategy', timing: 'Month 1' }, { stage: 'Pre-construction stage', timing: 'Design stage' }, { stage: 'Construction stage', timing: 'Through construction' }, { stage: 'Post-construction and rating', timing: 'Occupancy' }] },
  { id: 'edge-expert', label: 'EDGE Expert services', role: 'EDGE Expert',
    scope: 'As EDGE Expert we model the project in the EDGE App, advise the design team on measures to reach the target level, assemble the evidence for each claimed measure, and prepare the preliminary (design) and post-construction submissions for the EDGE Auditor.',
    deliverables: ['EDGE App model with energy, water and materials savings.', 'Measure recommendations to reach the target level.', 'Evidence package for each claimed measure at both stages.', 'Responses to auditor queries for one round per stage.'],
    exclusions: ['EDGE audit and certification fees.', 'EDGE Auditor role: one individual can be either EDGE Expert or EDGE Auditor on a project, not both.'],
    activities: [{ name: 'EDGE App modelling and measure advice', days: 2, perSub: true }, { name: 'Preliminary evidence package', days: 2, perSub: true }, { name: 'Post-construction evidence package', days: 2, perSub: true }, { name: 'Auditor query responses', days: 1, perSub: true }],
    stages: [{ stage: 'EDGE App model and measures', timing: 'Weeks 1 to 2' }, { stage: 'Preliminary submission', timing: 'Design completion' }, { stage: 'Post-construction submission', timing: 'Occupancy' }] },
  { id: 'edge-auditor', label: 'EDGE audit (Auditor)', role: 'EDGE Auditor',
    scope: 'As EDGE Auditor we verify the design-stage and post-construction submissions against the EDGE user guides, carry out the site visit, and issue the audit reports to the certification body. As Auditor we give no design advice on this project.',
    deliverables: ['Design-stage audit with a comment log.', 'Post-construction site visit and audit report.', 'Recommendation to the certification body.'],
    exclusions: ['Certification body fees.', 'Design advice or EDGE Expert work on the same project.'],
    activities: [{ name: 'Design-stage document review', days: 1, perSub: true }, { name: 'Site visit and travel', days: 1, perSub: true }, { name: 'Evidence verification and report', days: 1, perSub: true }, { name: 'Query resolution', days: 0.5, perSub: true }],
    stages: [{ stage: 'Design-stage audit', timing: 'Within 2 weeks of submission' }, { stage: 'Site visit', timing: 'At completion' }, { stage: 'Post-construction audit report', timing: 'Within 2 weeks of the visit' }] },
  { id: 'energy', label: 'Energy simulation (ECSBC / LEED / IGBC)', role: 'Energy modeller',
    scope: 'We build baseline and proposed energy models in DesignBuilder (EnergyPlus) to the method the rating system or code requires, test the energy conservation measures with the design team, and report savings and compliance.',
    deliverables: ['Baseline and proposed models with input summary.', 'Energy conservation measure study with savings and indicative payback.', 'Compliance report and forms for the rating system or ECSBC.', 'Responses to reviewer comments for one round.'],
    exclusions: ['Detailed HVAC design or load calculations for tender.', 'Changes after the design is frozen beyond one model update.'],
    activities: [{ name: 'Input collection and geometry', days: 2, perSub: true }, { name: 'Baseline and proposed models', days: 3, perSub: true }, { name: 'Measure study', days: 2, perSub: true }, { name: 'Report and compliance forms', days: 1.5, perSub: true }, { name: 'Review responses', days: 1, perSub: true }],
    stages: [{ stage: 'Inputs and model build', timing: 'Weeks 1 to 2' }, { stage: 'Measure study', timing: 'Week 3' }, { stage: 'Final report', timing: 'Week 4' }] },
  { id: 'daylight', label: 'Daylight simulation', role: 'Daylight modeller',
    scope: 'We simulate daylight for the regularly occupied spaces in DesignBuilder (Radiance) to the metric the rating system or ECSBC requires, test glazing and shading options, and report the compliant floor area.',
    deliverables: ['Daylight model with reflectances, glazing VLT and context.', 'Results by zone with compliant area and plans.', 'Option study for glazing, shading or layout where the target is missed.', 'Daylight report for submission.'],
    exclusions: ['Glare studies beyond the metric required.', 'Physical measurements on site.'],
    activities: [{ name: 'Model set-up', days: 1.5, perSub: true }, { name: 'Simulation and option study', days: 2, perSub: true }, { name: 'Report', days: 1, perSub: true }],
    stages: [{ stage: 'Model set-up', timing: 'Week 1' }, { stage: 'Simulation and options', timing: 'Week 2' }, { stage: 'Report', timing: 'Week 3' }] },
  { id: 'ghg', label: 'GHG inventory and ESG reporting', role: 'GHG and ESG consultant',
    scope: 'We set the organisational and operational boundaries, collect activity data, calculate Scope 1, 2 and relevant Scope 3 emissions under the GHG Protocol with documented emission factors, and prepare the disclosures the client needs (BRSR, GRI 305, CDP or IFRS S2).',
    deliverables: ['Boundary and methodology note.', 'Data request templates and calculation workbook.', 'GHG inventory report with Scope 1, 2 and 3 results.', 'Disclosure tables for the chosen frameworks.'],
    exclusions: ['Third-party assurance or verification.', 'Data collection on site beyond the visits listed.'],
    activities: [{ name: 'Boundary and data request', days: 1.5, perSub: false }, { name: 'Data review and calculation', days: 4, perSub: true }, { name: 'Inventory report and disclosures', days: 3, perSub: false }, { name: 'Review round', days: 1, perSub: false }],
    stages: [{ stage: 'Boundary and data request', timing: 'Weeks 1 to 2' }, { stage: 'Calculation', timing: 'Weeks 3 to 5' }, { stage: 'Report and disclosures', timing: 'Week 6' }] },
  { id: 'lca', label: 'Building LCA (embodied carbon)', role: 'LCA consultant',
    scope: 'We carry out a whole-building life cycle assessment to EN 15978 from the bill of quantities, compare the design with a reference building, and identify the material changes that cut embodied carbon the most, for LEED, IGBC, EDGE or the client’s own targets.',
    deliverables: ['Material quantity take-off from the bill of quantities.', 'LCA model with stages A1 to C4 and the data sources used.', 'Reference versus design comparison and reduction options.', 'LCA report for submission.'],
    exclusions: ['Product EPDs commissioned from manufacturers.', 'Quantity surveying beyond the bill of quantities supplied.'],
    activities: [{ name: 'Quantity take-off and mapping', days: 2, perSub: true }, { name: 'LCA model and reference building', days: 2, perSub: true }, { name: 'Reduction options and report', days: 1.5, perSub: true }],
    stages: [{ stage: 'Take-off and mapping', timing: 'Week 1' }, { stage: 'Model and comparison', timing: 'Week 2' }, { stage: 'Report', timing: 'Week 3' }] },
  { id: 'well', label: 'WELL / Fitwel certification consulting', role: 'WELL / Fitwel consultant',
    scope: 'We set the feature or strategy plan for WELL or Fitwel, coordinate the documentation with the design and operations teams, and support performance verification and the responses to reviewer comments.',
    deliverables: ['Scorecard with targeted features or strategies.', 'Documentation for each targeted item.', 'Support at performance verification.', 'Responses to reviewer comments for one round.'],
    exclusions: [...certExcl, 'Performance testing by the testing agent.'],
    activities: [{ name: 'Scorecard and strategy', days: 1.5, perSub: false }, { name: 'Documentation', days: 6, perSub: true }, { name: 'Performance verification support', days: 1.5, perSub: true }, { name: 'Review responses', days: 1.5, perSub: true }],
    stages: [{ stage: 'Scorecard', timing: 'Month 1' }, { stage: 'Documentation', timing: 'Months 2 to 4' }, { stage: 'Verification and certification', timing: 'At occupancy' }] },
];
export const service = (id: string) => SERVICES.find((s) => s.id === id) ?? SERVICES[0];

export const DEFAULT_ASSUMPTIONS = [
  'Documents are supplied in English, or translated by the client.',
  'One review round per submission is included; further rounds are charged at the day rate.',
  'The client gives access to site and to the design and construction teams when needed.',
  'Where subprojects are identical, one set of calculations is reused across them.',
];
export const DEFAULT_EXCLUSIONS = ['GST and other taxes, charged at the prevailing rate.', 'Withholding tax and bank charges.', 'Certification body fees.'];
export const DEFAULT_PAYMENT = [{ pct: 30, when: 'On acceptance of this proposal' }, { pct: 40, when: 'On the design-stage submission' }, { pct: 30, when: 'On the final submission' }];
