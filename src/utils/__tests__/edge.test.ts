import { describe, it, expect } from 'vitest';
import { EDGE_MEASURES, edgeLevel, edgeProgress, newEdgeProject } from '../edge';

const P = (energy: number | null, water: number | null, materials: number | null, zc = {}) => ({ ...newEdgeProject('p', 'P'), results: { energy, water, materials }, zc: { ...newEdgeProject('p', 'P').zc, ...zc } });

describe('EDGE v3 measure data', () => {
  it('has all 63 measures from the IFC user guides with evidence for both stages', () => {
    expect(EDGE_MEASURES).toHaveLength(63);
    expect(EDGE_MEASURES.filter((m) => m.cat === 'Energy')).toHaveLength(37);
    expect(EDGE_MEASURES.filter((m) => m.cat === 'Water')).toHaveLength(15);
    expect(EDGE_MEASURES.filter((m) => m.cat === 'Materials')).toHaveLength(11);
    for (const m of EDGE_MEASURES) { expect(m.design.length, m.id).toBeGreaterThan(0); expect(m.post.length, m.id).toBeGreaterThan(0); }
    expect(EDGE_MEASURES.find((m) => m.id === 'EEM01')!.name).toBe('Windows-to-Wall Ratio');
    expect(EDGE_MEASURES.find((m) => m.id === 'WEM01')!.post.some((d) => /3 bar|on site test/i.test(d))).toBe(true);
    for (const m of EDGE_MEASURES) for (const d of [...m.design, ...m.post]) expect(d, m.id).not.toMatch(/International Finance|Official Document/);
  });
});

describe('EDGE levels (Part 1 Certification Guidance)', () => {
  it('20% in all three categories = EDGE Certified; any below = not yet', () => {
    expect(edgeLevel(P(20, 20, 20)).level).toBe('EDGE Certified');
    expect(edgeLevel(P(35, 19.9, 30)).level).toBe('Not yet');
    expect(edgeLevel(P(null, 30, 30)).level).toBe('Not yet');
  });
  it('40% energy with 20% water and materials = EDGE Advanced', () => {
    expect(edgeLevel(P(40, 20, 20)).level).toBe('EDGE Advanced');
    expect(edgeLevel(P(45, 18, 25)).level).toBe('Not yet');
  });
  it('Zero Carbon needs Advanced, 100% cover, 12 months and 75% occupancy for commercial', () => {
    const base = { onsitePct: 30, offsitePct: 50, offsetPct: 20, months: 12, occupancyPct: 80 };
    const z = edgeLevel(P(42, 25, 25, base));
    expect(z.level).toBe('EDGE Zero Carbon'); expect(z.zc.expiry).toMatch(/2 years/);
    expect(edgeLevel(P(42, 25, 25, { ...base, onsitePct: 100, offsitePct: 0, offsetPct: 0 })).zc.expiry).toMatch(/4 years/);
    expect(edgeLevel(P(42, 25, 25, { ...base, occupancyPct: 60 })).level).toBe('EDGE Advanced');
    expect(edgeLevel(P(42, 25, 25, { ...base, offsetPct: 10 })).level).toBe('EDGE Advanced');
    expect(edgeLevel(P(35, 25, 25, base)).level).toBe('EDGE Certified');
  });
  it('counts evidence for claimed measures at the current stage', () => {
    const p = { ...P(30, 30, 30), measures: { EEM01: { claimed: true, design: [true, false] }, WEM01: { claimed: true, design: [true, true] }, EEM02: { claimed: false, design: [true] } } };
    const g = edgeProgress(p);
    const docs = EDGE_MEASURES.find((m) => m.id === 'EEM01')!.design.length + EDGE_MEASURES.find((m) => m.id === 'WEM01')!.design.length;
    expect(g.claimed).toBe(2); expect(g.done).toBe(3); expect(g.docs).toBe(docs); expect(g.ready).toBe(1);
  });
});

describe('EDGE evidence requests for the client portal', async () => {
  const { edgeRequests, buildPayload } = await import('../share');
  const { buildPortalUpdate } = await import('../portal');
  const { SAMPLE } = await import('../../data/hubSample');
  const p = { ...newEdgeProject('e1', 'Tower A'), measures: { EEM01: { claimed: true, design: [true, false] }, WEM01: { claimed: true, design: [true, true] }, EEM02: { claimed: false } } };
  const hub = { ...SAMPLE, loaded: true, isSample: false, edge: [p] };
  it('asks only for documents not yet in hand on claimed measures', () => {
    const r = edgeRequests(hub, ['e1']);
    expect(r).toHaveLength(1);
    expect(r[0].ref).toBe('EDGE EEM01');
    expect(r[0].title).toContain(EDGE_MEASURES.find((m) => m.id === 'EEM01')!.design[1]);
    expect(edgeRequests(hub, [])).toHaveLength(0);
  });
  it('reaches the portal update only when certifications or documentation are shared', () => {
    const cfg = { sections: ['certs'] as never[], frameworks: [], projectIds: [], edgeIds: ['e1'], title: '', preparedBy: '', note: '', createdAt: '' };
    expect(buildPortalUpdate(buildPayload(hub, 'Acme', cfg)).requests).toHaveLength(1);
    expect(buildPortalUpdate(buildPayload(hub, 'Acme', { ...cfg, sections: ['kpis'] as never[] })).requests).toBeUndefined();
    expect(JSON.stringify(buildPayload(hub, 'Acme', cfg).state)).not.toContain('Tower A');   // EDGE workspace data itself is not shared
  });
});
