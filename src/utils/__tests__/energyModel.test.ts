import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { parseModelFile, parseEnergyPlusHtml, parseResultsCsv, compareRuns, splitCsv } from '../energyModel';

const sample = (k: string) => readFileSync(`docs/samples/EnergyPlus_${k}_SAMPLE.htm`, 'utf8');

describe('EnergyPlus HTML report', () => {
  it('reads end uses, total, floor area and peak demand', () => {
    const r = parseModelFile(sample('baseline'), 'base.htm', 'Baseline', 'b');
    expect(r.format).toBe('EnergyPlus HTML');
    expect(r.totalKwh).toBe(1_510_000);
    expect(r.electricity.Cooling).toBe(520_000);
    expect(r.electricity['Interior Lighting']).toBe(285_000);
    expect(r.areaM2).toBe(10_000);
    expect(r.peakKw).toBeCloseTo(1450, 6);
  });
  it('compares a parametric run with the baseline', () => {
    const b = parseModelFile(sample('baseline'), 'b.htm', 'B', 'b'), g = parseModelFile(sample('run1_glazing'), 'g.htm', 'G', 'g');
    const c = compareRuns(b, g);
    expect(c.kwh).toBe(93_000);
    expect(c.byUse.find((u) => u.use === 'Cooling')!.saving).toBe(68_000);
    expect(c.peakKw).toBeCloseTo(130, 6);
  });
  it('converts GJ (EnergyPlus default units) to kWh', () => {
    const html = `<p>Report:<b> Annual Building Utility Performance Summary</b></p><b>End Uses</b><br><table>
      <tr><td></td><td>Electricity [GJ]</td><td>Natural Gas [GJ]</td></tr>
      <tr><td>Cooling</td><td>36.00</td><td>0</td></tr><tr><td>Interior Lighting</td><td>18.00</td><td>0</td></tr>
      <tr><td>Total End Uses</td><td>54.00</td><td>3.6</td></tr></table>`;
    const r = parseEnergyPlusHtml(html, 'x', 'x.htm', 'x');
    expect(r.totalKwh).toBeCloseTo(15_000, 6);
    expect(r.electricity.Cooling).toBeCloseTo(10_000, 6);
    expect(r.otherFuelsKwh).toBeCloseTo(1_000, 6);
  });
  it('explains when the file is not a tabular report', () => {
    expect(() => parseEnergyPlusHtml('<html><body>nothing</body></html>', 'x', 'x.htm', 'x')).toThrow(/End Uses/);
  });
});

describe('CSV results', () => {
  it('sums monthly DesignBuilder columns and maps them to end uses', () => {
    const csv = 'Date/Time,Room Electricity (kWh),Lighting (kWh),System Fans (kWh),Chiller (Electricity) (kWh),Outside Dry-Bulb Temperature (°C)\n'
      + '01/01/2026,1000,500,200,800,22\n01/02/2026,1000,500,200,900,25\n';
    const r = parseResultsCsv(csv, 'DB', 'db.csv', 'd');
    expect(r.totalKwh).toBe(2000 + 1000 + 400 + 1700);
    expect(r.electricity['Interior Equipment']).toBe(2000);
    expect(r.electricity.Cooling).toBe(1700);
    expect(r.electricity.Fans).toBe(400);
  });
  it('prefers an explicit total electricity column and handles MWh and quoted fields', () => {
    const csv = '"Month","Electricity:Facility [MWh](Monthly)","InteriorLights:Electricity [MWh](Monthly)"\n"Jan",120.5,30\n"Feb",110,28\n';
    const r = parseResultsCsv(csv, 'E+', 'meters.csv', 'm');
    expect(r.totalKwh).toBeCloseTo(230_500, 6);
    expect(r.electricity['Interior Lighting']).toBeCloseTo(58_000, 6);
  });
  it('splits quoted commas correctly', () => {
    expect(splitCsv('a,"b,c",d\n1,2,3')).toEqual([['a', 'b,c', 'd'], ['1', '2', '3']]);
  });
});

describe('applying runs to the cost–benefit model', async () => {
  const { applyRun } = await import('../../components/pages/cba/EnergyModelCard');
  const { defaultCba, evalPackage } = await import('../cba');
  const b = parseModelFile(sample('baseline'), 'b.htm', 'Baseline', 'b');
  const ch = { ...parseModelFile(sample('run2_chiller'), 'c.htm', 'Chiller run', 'c'), target: 'chiller' };
  it('fills the chosen library measure with the simulated kWh and peak demand saving', () => {
    const s = applyRun(defaultCba(), b, ch);
    expect(s.rows.chiller.kwh).toBe(132_000);
    expect(s.rows.chiller.kva).toBeCloseTo(85 / 0.95, 6);
    expect(s.rows.chiller.on).toBe(true);
    const r = evalPackage(s).rows.find((x) => x.id === 'chiller')!;
    expect(r.kwh).toBe(132_000); expect(r.overridden).toBe(true);
  });
  it('moving a run to its own measure releases the library measure', () => {
    const s1 = applyRun(defaultCba(), b, ch);
    const s2 = applyRun(s1, b, { ...ch, target: 'custom' }, 'chiller');
    expect(s2.rows.chiller.kwh).toBeUndefined();
    expect(s2.custom.find((c) => c.id === 'run-c')!.kwh).toBe(132_000);
  });
});
