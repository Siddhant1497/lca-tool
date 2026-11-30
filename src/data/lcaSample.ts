import type { MaterialEntry, Project, ResilienceState } from '../types/lca';
import { defaultResilience } from '../types/lca';
import { getMaterialById } from './materials';

/** A ready-made 10-storey office used by "Load sample project" so every page can be previewed with data. */
export const sampleProject = (): Project => ({
  id: 'sample-office', name: 'Riverside Office Tower (sample)',
  description: 'Illustrative 10-storey office building. Quantities are examples, not a real design.',
  buildingType: 'office', grossFloorArea: 12500, stories: 10, buildingHeight: 42, lifespan: 60,
  location: 'Mumbai', country: 'India', energyIntensity: 110, gridCarbonIntensity: 0.708,
  createdAt: new Date().toISOString(), updatedAt: new Date().toISOString(),
});

type Row = [materialId: string, quantity: number, component: string, replace: boolean];
const mk = (prefix: string, rows: Row[]): MaterialEntry[] =>
  rows.map(([materialId, quantity, component, replace], i) => ({
    id: `${prefix}${i + 1}`, materialId, quantity, unit: getMaterialById(materialId)?.unit ?? '', stage: 'A1-A3', component, includeReplacement: replace,
  }));

const PROPOSED: Row[] = [
  ['concrete_c30', 900, 'Foundation / Substructure', false],
  ['rebar_steel', 90000, 'Foundation / Substructure', false],
  ['concrete_c25', 620, 'Ground Floor / Slab', false],
  ['concrete_c30', 4200, 'Columns / Beams / Frame', false],
  ['rebar_steel', 420000, 'Columns / Beams / Frame', false],
  ['steel_section_recycled', 120000, 'Columns / Beams / Frame', false],
  ['concrete_c25', 2400, 'Floors / Ceilings', false],
  ['brick_clay', 180000, 'External Walls', false],
  ['mineral_wool_rock', 22000, 'Insulation', true],
  ['dg_unit', 2400, 'Windows / Glazing', true],
  ['aluminum_recycled', 16000, 'Cladding / Facades', true],
  ['gypsum_board', 85000, 'Internal Walls / Partitions', true],
  ['ceramic_tile', 60000, 'Internal Finishes', true],
  ['carpet_nylon', 9000, 'Internal Finishes', true],
  ['bitumen_membrane', 7500, 'Waterproofing', true],
  ['concrete_c25', 340, 'Roof Structure', false],
  ['pvc_pipe', 4200, 'MEP – Plumbing', true],
  ['copper', 6000, 'MEP – Electrical', true],
];
const BASELINE: Row[] = [
  ['concrete_c30', 900, 'Foundation / Substructure', false],
  ['rebar_steel', 110000, 'Foundation / Substructure', false],
  ['concrete_c30', 620, 'Ground Floor / Slab', false],
  ['concrete_c30', 4700, 'Columns / Beams / Frame', false],
  ['rebar_steel', 480000, 'Columns / Beams / Frame', false],
  ['steel_section_virgin', 150000, 'Columns / Beams / Frame', false],
  ['concrete_c30', 2700, 'Floors / Ceilings', false],
  ['brick_clay', 200000, 'External Walls', false],
  ['xps_insulation', 20000, 'Insulation', true],
  ['dg_unit', 2400, 'Windows / Glazing', true],
  ['aluminum_virgin', 18000, 'Cladding / Facades', true],
  ['gypsum_board', 90000, 'Internal Walls / Partitions', true],
  ['ceramic_tile', 60000, 'Internal Finishes', true],
  ['carpet_nylon', 9500, 'Internal Finishes', true],
  ['bitumen_membrane', 8000, 'Waterproofing', true],
  ['concrete_c30', 380, 'Roof Structure', false],
  ['pvc_pipe', 4500, 'MEP – Plumbing', true],
  ['copper', 6500, 'MEP – Electrical', true],
];

export const sampleEntries = () => mk('s', PROPOSED);
export const sampleBaseline = () => mk('b', BASELINE);

/** A partly-filled resilience assessment for a Mumbai-type coastal site. */
export const sampleResilience = (): ResilienceState => ({
  ...defaultResilience(),
  hazards: {
    heat: { likelihood: 4, consequence: 3, measures: ['shade', 'mass'] },
    flood: { likelihood: 4, consequence: 4, measures: ['elevate', 'drain'] },
    wind: { likelihood: 3, consequence: 3, measures: ['anchor'] },
    seismic: { likelihood: 2, consequence: 4, measures: ['ductile', 'regular'] },
    fire: { likelihood: 2, consequence: 4, measures: ['passive', 'active'] },
    slr: { likelihood: 3, consequence: 3, measures: [] },
    power: { likelihood: 3, consequence: 3, measures: ['backup'] },
  },
  checklist: { assess: true, future: true, critical: true, elevate: true, structure: true, rsl: true, passive: false, backup: true },
});
