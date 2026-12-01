import { describe, it, expect } from 'vitest';
import { writeFileSync, mkdirSync } from 'node:fs';
import { SAMPLE } from '../../data/hubSample';
import type { HubState } from '../../types/hub';
import { defaultCba } from '../cba';
import { newEdgeProject } from '../edge';
import { ghgReport, strategyReport, cbaReport, certReport } from '../reports/model';
import { reportToDocx, DEFAULT_BRANDING } from '../reports/docx';

const hub: HubState = { ...SAMPLE, loaded: true, isSample: true, cba: defaultCba(), edge: [{ ...newEdgeProject('e1', 'Tower A'), results: { energy: 42, water: 28, materials: 22 }, measures: { EEM01: { claimed: true, design: [true] } } }] };

describe('client report content', () => {
  it('builds all four reports from the sample workspace with no broken values', () => {
    const reps = [ghgReport(hub, 'Acme'), strategyReport(hub, 'Acme'), cbaReport(hub.cba, 'Acme'), certReport(hub, 'Acme')];
    for (const r of reps) {
      expect(r).not.toBeNull();
      const text = JSON.stringify(r);
      expect(text).not.toMatch(/NaN|undefined|Infinity|\[object Object\]/);
      for (const s of r!.sections) for (const b of s.blocks) if (b.kind === 'table') for (const row of b.rows) expect(row.length).toBe(b.head.length);
    }
    const ghg = reps[0]!;
    const latest = SAMPLE.ghg[SAMPLE.ghg.length - 1];
    expect(ghg.sections[0].blocks[0].kind === 'bullets' && ghg.sections[0].blocks[0].items[0]).toContain(String(latest.year));
    expect(reps[3]!.sections.some((s) => s.title === 'EDGE: Tower A')).toBe(true);
  });
  it('returns null when there is nothing to report', () => {
    const empty: HubState = { ...hub, ghg: [], projects: [], edge: [] };
    expect(ghgReport(empty, 'x')).toBeNull(); expect(certReport(empty, 'x')).toBeNull(); expect(cbaReport(undefined, 'x')).toBeNull();
  });
  it('writes a Word file', async () => {
    const reps = [ghgReport(hub, 'Acme Realty'), strategyReport(hub, 'Acme Realty'), cbaReport(hub.cba, 'Acme Realty'), certReport(hub, 'Acme Realty')].filter(Boolean) as never[];
    const blob = await reportToDocx(reps, { ...DEFAULT_BRANDING, firm: 'Sample Consulting', preparedBy: 'A. Consultant' });
    const buf = Buffer.from(await blob.arrayBuffer());
    expect(buf.subarray(0, 2).toString()).toBe('PK');
    mkdirSync('node_modules/.cache', { recursive: true });
    writeFileSync('node_modules/.cache/report-sample.docx', buf);
  });
});
