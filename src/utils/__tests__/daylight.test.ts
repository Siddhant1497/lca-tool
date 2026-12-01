import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { guessRoles, splitRows, zonesFromTable, zoneFromGrid, scoreStudy, newStudy, ECSBC_TABLE_5_1, type DlZone } from '../daylight';

const study = (criterionId: string, zones: DlZone[], extra = {}) => ({ ...newStudy('s', 'S', criterionId), zones, ...extra });
const Z = (name: string, area: number, pct: number, occupied = true, cap?: number): DlZone => ({ name, area, pct, occupied, cap: cap ?? null });

describe('daylight import', () => {
  const rows = splitRows(readFileSync('docs/samples/Daylight_zone_results_SAMPLE.csv', 'utf8'));
  it('recognises DesignBuilder-style columns', () => {
    expect(guessRoles(rows[0])).toEqual(['ignore', 'zone', 'area', 'compliantArea', 'pct', 'avgLux', 'occupied']);
  });
  it('reads zones, skips the total row, respects the occupied flag', () => {
    const { zones, warnings } = zonesFromTable(rows.slice(1), guessRoles(rows[0]));
    expect(zones).toHaveLength(7);
    expect(zones.find((z) => z.name === 'L01 Core store')!.occupied).toBe(false);
    expect(warnings.join(' ')).toMatch(/1 row/);
  });
  it('derives % from compliant area and accepts 0–1 fractions', () => {
    const a = zonesFromTable([['A', '100', '40']], ['zone', 'area', 'compliantArea']).zones[0];
    expect(a.pct).toBe(40);
    const b = zonesFromTable([['A', '100', '0.4'], ['B', '50', '0.9']], ['zone', 'area', 'pct']).zones;
    expect(b.map((z) => z.pct)).toEqual([40, 90]);
  });
  it('asks for missing columns', () => {
    expect(zonesFromTable([['A', '1']], ['zone', 'ignore']).warnings[0]).toMatch(/floor-area/);
  });
  it('scores a point grid: a point passes only if every time step is in band', () => {
    const g = splitRows(readFileSync('docs/samples/Daylight_point_grid_SAMPLE.csv', 'utf8'));
    const { zone, points } = zoneFromGrid(g, 300, 3000, 'grid', 0.5);
    expect(points).toBe(200);
    expect(zone!.area).toBe(100);
    const manual = g.slice(1).filter((r) => [3, 4].every((c) => +r[c] >= 300 && +r[c] <= 3000)).length / 200 * 100;
    expect(zone!.pct).toBeCloseTo(manual, 6);
  });
});

describe('daylight scoring', () => {
  it('area-weights over regularly occupied zones only', () => {
    const r = scoreStudy(study('custom', [Z('a', 100, 80), Z('b', 300, 40), Z('store', 1000, 0, false)]));
    expect(r.area).toBe(400);
    expect(r.pct).toBeCloseTo(50, 6);
  });
  it('ECSBC 2024 Table 5.1 levels by category, assembly exempt', () => {
    expect(ECSBC_TABLE_5_1['Business / Educational']).toEqual([40, 50, 60]);
    const r = scoreStudy(study('ecsbc-udi', [Z('a', 100, 52)], { category: 'Business / Educational' }));
    expect(r.best!.label).toBe('ECSBC+');
    expect(r.next!.label).toBe('Super ECSBC');
    expect(r.gapArea).toBeCloseTo(8, 6);
    expect(scoreStudy(study('ecsbc-udi', [Z('a', 100, 12)], { category: 'Shopping complex' })).best!.label).toBe('ECSBC');
    expect(scoreStudy(study('ecsbc-udi', [Z('a', 100, 0)], { category: 'Assembly' })).exempt).toBe(true);
  });
  it('LEED v4 option 1: points need ASE within its cap', () => {
    expect(scoreStudy(study('leed-v4-sda', [Z('a', 100, 78, true, 6)])).points).toBe(3);
    const r = scoreStudy(study('leed-v4-sda', [Z('a', 100, 78, true, 14)]));
    expect(r.capOk).toBe(false);
    expect(r.points).toBe(0);
  });
  it('custom thresholds override the preset', () => {
    const r = scoreStudy(study('igbc-nb', [Z('a', 100, 60)], { levels: [{ min: 55, label: 'My level', points: 1 }] }));
    expect(r.best!.label).toBe('My level');
  });
});

describe('daylight in the client report', () => {
  it('adds a section with the result and zone table', async () => {
    const { certReport } = await import('../reports/model');
    const hub = { projects: [], edge: [], daylight: [study('ecsbc-udi', [Z('Office', 200, 45), Z('Store', 50, 0, false)], { name: 'Tower A', category: 'Business / Educational' })] } as never;
    const r = certReport(hub, 'Client')!;
    const s = r.sections.find((x) => x.title === 'Daylight: Tower A')!;
    const text = JSON.stringify(s);
    expect(text).toContain('45% of 200 m²');
    expect(text).toContain('Level reached: ECSBC.');
    expect(text).toContain('Table 5.1');
  });
});
