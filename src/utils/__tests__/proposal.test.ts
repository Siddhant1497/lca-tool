import { describe, it, expect } from 'vitest';
import { mkdirSync, writeFileSync } from 'node:fs';
import { newProposal, offerFrom, feeSummary, proposalChecks, proposalSections, edgeConflict, type Proposal } from '../proposal';
import { SERVICES } from '../../data/proposalTemplates';

const base = (): Proposal => {
  const p = newProposal('p', 7, 'Sample Consulting', 'A. Consultant');
  p.date = '2026-12-01';
  p.project = { ...p.project, name: 'Riverside Offices', client: 'Sample Developers', location: 'Pune', typology: 'Office', stage: 'Design', area: '42,000', areaUnit: 'm²', subprojects: 2 };
  p.rate = 18000;
  return p;
};

describe('proposal fees', () => {
  it('builds the fee from days × rate, multiplying per-subproject activities', () => {
    const p = base(); p.offers = [offerFrom('a', 'gap')];   // 1.5 + 1.5 per sub, 0.5 once
    const f = feeSummary(p);
    expect(f.offers[0].days).toBe(1.5 * 2 + 1.5 * 2 + 0.5);
    expect(f.offers[0].fee).toBe(6.5 * 18000);
    expect(f.total).toBe(117000);
  });
  it('adds travel at cost and converts to USD', () => {
    const p = base(); p.offers = [offerFrom('a', 'edge-auditor')]; p.travel = [{ item: 'Flights', qty: 2, unit: 12000 }, { item: 'Hotel', qty: 3, unit: 6000 }];
    p.showUsd = true; p.usdRate = 85;
    const f = feeSummary(p);
    expect(f.travel).toBe(42000);
    expect(f.total).toBe(f.fees + 42000);
    expect(f.usd(8500)).toBe(100);
  });
  it('treats EDGE Expert and EDGE Auditor as alternatives, not a sum', () => {
    const p = base(); p.offers = [offerFrom('e', 'edge-expert'), offerFrom('a', 'edge-auditor')];
    expect(edgeConflict(p)).toBe(true);
    const f = feeSummary(p);
    expect(f.total).toBe(Math.max(...f.offers.map((o) => o.fee)));
    expect(proposalChecks(p).join(' ')).toMatch(/only one role/);
    const offers = proposalSections(p).find((s) => s.title === 'Offers and roles')!;
    expect(JSON.stringify(offers)).toMatch(/either EDGE Expert or EDGE Auditor/);
  });
});

describe('proposal checks and text', () => {
  it('flags missing rate, entity, payment not 100% and first-person text', () => {
    const p = base(); p.rate = null; p.entity = ''; p.payment = [{ pct: 50, when: 'x' }]; p.offers = [{ ...offerFrom('a', 'leed'), scope: 'I will manage the process.' }];
    const c = proposalChecks(p).join(' | ');
    expect(c).toMatch(/day rate/); expect(c).toMatch(/sending entity/); expect(c).toMatch(/50%/); expect(c).toMatch(/First person/);
  });
  it('a clean proposal passes', () => {
    const p = base(); p.offers = [offerFrom('a', 'leed')];
    expect(proposalChecks(p)).toEqual([]);
  });
  it('templates are in the firm voice with no em dashes', () => {
    for (const s of SERVICES) {
      const t = [s.scope, ...s.deliverables, ...s.exclusions].join(' ');
      expect(t, s.id).not.toMatch(/—/);
      expect(t, s.id).not.toMatch(/\b(I|I'm|my|me)\b/);
    }
  });
  it('follows the house structure and drops "Offers and roles" for a single offer', () => {
    const p = base(); p.offers = [offerFrom('a', 'energy')];
    const top = proposalSections(p).filter((s) => s.level === 1).map((s) => s.title);
    expect(top).toEqual(['Project understanding', 'Scope of work', 'Approach and timeline', 'About Sample Consulting', 'Fee', 'Assumptions and terms', 'Next steps']);
    p.offers.push(offerFrom('b', 'gap'));
    const t2 = proposalSections(p).map((s) => s.title);
    expect(t2).toContain('Offers and roles');
    expect(JSON.stringify(proposalSections(p))).toMatch(/commits the client to nothing after it/);
  });
  it('fee table total matches the summary', () => {
    const p = base(); p.offers = [offerFrom('a', 'igbc'), offerFrom('b', 'daylight')]; p.travel = [{ item: 'Flights', qty: 1, unit: 10000 }];
    const fee = proposalSections(p).find((s) => s.title === 'Fee')!;
    const tbl = fee.blocks.filter((b) => b.kind === 'table')[1] as { rows: string[][] };
    const total = Number(tbl.rows[tbl.rows.length - 1][2].replace(/,/g, ''));
    expect(total).toBe(feeSummary(p).total);
  });
  it('writes a Word file', async () => {
    const { proposalToDocx } = await import('../reports/proposalDocx');
    const p = base(); p.offers = [offerFrom('a', 'gap'), offerFrom('b', 'leed')]; p.travel = [{ item: 'Flights (return)', qty: 2, unit: 11000 }]; p.credentials = 'LEED AP BD+C, IGBC AP';
    const buf = Buffer.from(await (await proposalToDocx(p)).arrayBuffer());
    expect(buf.subarray(0, 2).toString()).toBe('PK');
    mkdirSync('node_modules/.cache', { recursive: true });
    writeFileSync('node_modules/.cache/proposal-sample.docx', buf);
  });
});
