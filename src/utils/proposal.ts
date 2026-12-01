/**
 * Fee proposals: scope first, then fee built from working days × day rate, travel at cost on its own lines.
 * Rules carried from the firm's proposal practice:
 *  - written in the firm's voice ("we"), plain sentences, no dashes as punctuation;
 *  - one individual can be either EDGE Expert or EDGE Auditor on a project, not both: such offers are alternatives;
 *  - a separately quoted gap analysis commits the client to nothing after it;
 *  - taxes, withholding, bank charges and certification body fees are excluded and stated.
 */
import { service, DEFAULT_ASSUMPTIONS, DEFAULT_EXCLUSIONS, DEFAULT_PAYMENT, type Activity } from '../data/proposalTemplates';

export interface Offer { id: string; serviceId: string; title: string; role: string; scope: string; deliverables: string[]; exclusions: string[]; activities: Activity[]; stages: { stage: string; timing: string }[]; standalone?: boolean }
export interface TravelLine { item: string; qty: number; unit: number }
export interface Proposal {
  id: string; ref: string; date: string; entity: string; lead: string; credentials: string; addressee: string;
  project: { name: string; client: string; location: string; typology: string; stage: string; area: string; areaUnit: string; subprojects: number; description: string };
  rate: number | null; usdRate: number | null; showUsd: boolean; governing: 'INR' | 'USD';
  offers: Offer[]; travel: TravelLine[]; payment: { pct: number; when: string }[];
  assumptions: string[]; exclusions: string[]; validityDays: number; style: 'proposal' | 'house'; status: 'Draft' | 'Sent' | 'Accepted' | 'Declined'; updatedAt: string;
}

export const offerFrom = (id: string, serviceId: string): Offer => {
  const s = service(serviceId);
  return { id, serviceId, title: s.label, role: s.role, scope: s.scope, deliverables: [...s.deliverables], exclusions: [...s.exclusions], activities: s.activities.map((a) => ({ ...a })), stages: s.stages.map((x) => ({ ...x })), standalone: s.standalone };
};

export const newProposal = (id: string, n: number, entity = '', lead = ''): Proposal => {
  const d = new Date();
  return {
    id, ref: `P-${d.getFullYear()}-${String(n).padStart(3, '0')}`, date: d.toISOString().slice(0, 10), entity, lead, credentials: '', addressee: '',
    project: { name: '', client: '', location: '', typology: '', stage: 'Design', area: '', areaUnit: 'm²', subprojects: 1, description: '' },
    rate: null, usdRate: null, showUsd: false, governing: 'INR',
    offers: [], travel: [], payment: DEFAULT_PAYMENT.map((p) => ({ ...p })), assumptions: [...DEFAULT_ASSUMPTIONS], exclusions: [...DEFAULT_EXCLUSIONS],
    validityDays: 30, style: 'proposal', status: 'Draft', updatedAt: d.toISOString(),
  };
};

export const actDays = (a: Activity, subs: number) => a.days * (a.perSub ? Math.max(1, subs) : 1);
export function feeSummary(p: Proposal) {
  const subs = Math.max(1, p.project.subprojects || 1), rate = p.rate ?? 0;
  const offers = p.offers.map((o) => { const days = o.activities.reduce((s, a) => s + actDays(a, subs), 0); return { id: o.id, title: o.title, role: o.role, days, fee: days * rate }; });
  const travel = p.travel.reduce((s, t) => s + t.qty * t.unit, 0);
  const fees = offers.reduce((s, o) => s + o.fee, 0);
  // Alternative offers (EDGE Expert vs Auditor) are not added together.
  const alt = edgeConflict(p);
  const total = alt ? Math.max(...offers.map((o) => o.fee), 0) + travel : fees + travel;
  return { subs, offers, travel, fees, total, alternatives: alt, usd: (v: number) => (p.usdRate ? v / p.usdRate : null) };
}
export const edgeConflict = (p: Proposal) => p.offers.some((o) => o.serviceId === 'edge-expert') && p.offers.some((o) => o.serviceId === 'edge-auditor');

/** Checks before the proposal goes out. */
export function proposalChecks(p: Proposal): string[] {
  const out: string[] = [];
  if (!p.entity.trim()) out.push('Enter the sending entity (firm name).');
  if (!p.offers.length) out.push('Add at least one offer.');
  if (!(p.rate && p.rate > 0)) out.push('Enter the day rate. Fees are days × day rate.');
  if (p.showUsd && !(p.usdRate && p.usdRate > 0)) out.push('Enter the exchange rate (INR per USD) or switch off USD.');
  const paid = p.payment.reduce((s, x) => s + (x.pct || 0), 0);
  if (p.payment.length && Math.abs(paid - 100) > 0.01) out.push(`Payment milestones add up to ${paid}%, not 100%.`);
  if (p.project.area.trim() && !p.project.areaUnit.trim()) out.push('Floor area has no unit.');
  if (edgeConflict(p)) out.push('EDGE Expert and EDGE Auditor are both offered: one individual can take only one role on a project. They are presented as alternatives.');
  const text = [p.project.description, ...p.offers.flatMap((o) => [o.scope, ...o.deliverables, ...o.exclusions]), ...p.assumptions, ...p.exclusions].join(' ');
  if (/—/.test(text)) out.push('Replace em dashes in the text with commas, colons or full stops.');
  if (/\b(I|I'm|my|me)\b/.test(text)) out.push('First person singular found ("I", "my", "me"). Proposals go out in the firm’s voice: "we", "our".');
  return out;
}

const inrFmt = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 });
const usdFmt = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });
export const inr = (v: number) => `INR ${inrFmt.format(Math.round(v))}`;
export const usd = (v: number) => `USD ${usdFmt.format(Math.round(v))}`;
const dd = (v: number) => (Math.round(v * 100) / 100).toString();
const list = (xs: string[]) => (xs.length <= 1 ? xs.join('') : `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}`);
/** Lower-case the first letter unless the word is an acronym (GST, LEED). */
const lc = (t: string) => (/^[A-Z][A-Z0-9]/.test(t) ? t : t.charAt(0).toLowerCase() + t.slice(1));
const longDate = (iso: string) => new Date(iso + 'T00:00:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });

/* ── document model ── */
export type PBlock = { kind: 'p'; text: string } | { kind: 'bullets'; items: string[] } | { kind: 'table'; head: string[]; rows: string[][]; align?: ('l' | 'r')[]; label?: boolean; total?: boolean };
export interface PSection { title: string; level: 1 | 2; blocks: PBlock[] }

export function proposalSections(p: Proposal): PSection[] {
  const f = feeSummary(p), pr = p.project, S: PSection[] = [];
  const who = pr.client.trim() || 'the client';
  const what = list(p.offers.map((o) => lc(o.title)));
  const subs = f.subs;
  S.push({ title: 'Project understanding', level: 1, blocks: [
    { kind: 'p', text: `We understand that ${who} ${pr.name ? `is developing ${pr.name}` : 'is developing the project'}${pr.typology ? `, a ${pr.typology.toLowerCase()} project` : ''}${pr.location ? ` in ${pr.location}` : ''}${pr.stage ? `, now at the ${pr.stage.toLowerCase()} stage` : ''}, and has asked us for ${what || 'sustainability services'}.${subs > 1 ? ` The project has ${subs} subprojects.` : ''}` },
    ...(pr.description.trim() ? [{ kind: 'p' as const, text: pr.description.trim() }] : []),
    { kind: 'table', label: true, head: ['Item', 'Details'], rows: ([['Project', pr.name], ['Client', pr.client], ['Location', pr.location], ['Typology', pr.typology], ['Stage', pr.stage], ['Floor area', pr.area ? `${pr.area} ${pr.areaUnit}`.trim() : ''], ['Subprojects', String(subs)]] as string[][]).filter(([, v]) => v && v.trim()) },
  ] });
  if (p.offers.length > 1) {
    S.push({ title: 'Offers and roles', level: 1, blocks: [
      { kind: 'p', text: f.alternatives
        ? 'This proposal contains alternative offers. One individual can act as either EDGE Expert or EDGE Auditor on a project, not both, and an EDGE Auditor gives no design advice on a project they audit. The client can accept the Expert offer or the Auditor offer, not both.'
        : `This proposal contains ${p.offers.length} offers. Each can be accepted on its own${p.offers.some((o) => o.standalone) ? '; the gap analysis commits the client to nothing after it' : ''}.` },
      { kind: 'table', head: ['Offer', 'Our role', 'Fee'], align: ['l', 'l', 'r'], rows: f.offers.map((o) => [o.title, o.role, p.rate ? inr(o.fee) : 'Day rate to be set']) },
    ] });
  }
  S.push({ title: 'Scope of work', level: 1, blocks: p.offers.length === 1 ? [] : [{ kind: 'p', text: 'The scope of each offer follows.' }] });
  for (const o of p.offers) {
    const blocks: PBlock[] = [{ kind: 'p', text: o.scope }];
    if (o.deliverables.length) blocks.push({ kind: 'p', text: 'Deliverables:' }, { kind: 'bullets', items: o.deliverables });
    if (o.exclusions.length) blocks.push({ kind: 'p', text: 'Not included:' }, { kind: 'bullets', items: o.exclusions });
    if (p.offers.length === 1) S[S.length - 1].blocks.push(...blocks); else S.push({ title: o.title, level: 2, blocks });
  }
  S.push({ title: 'Approach and timeline', level: 1, blocks: [
    { kind: 'p', text: 'We work in stages so that each submission is reviewed with the project team before it goes to the certification body or reviewer. Timings depend on the project programme and on documents reaching us on time.' },
    { kind: 'table', head: p.offers.length > 1 ? ['Offer', 'Stage', 'Timing'] : ['Stage', 'Timing'], rows: p.offers.flatMap((o) => o.stages.map((s) => (p.offers.length > 1 ? [o.title, s.stage, s.timing] : [s.stage, s.timing]))) },
  ] });
  S.push({ title: `About ${p.entity || 'us'}`, level: 1, blocks: [
    { kind: 'p', text: `${p.entity || 'We'} ${p.entity ? 'provides' : 'provide'} sustainability consulting for buildings and organisations: green building certification (LEED, IGBC, GRIHA, EDGE, WELL and Fitwel), energy and daylight simulation, life cycle assessment, and GHG and ESG reporting.${p.lead ? ` Our work is led by ${p.lead}${p.credentials ? `, ${p.credentials}` : ''}.` : ''}` },
  ] });
  const curCols = p.showUsd && p.usdRate ? ['Fee (INR)', 'Fee (USD)'] : ['Fee (INR)'];
  const money = (v: number) => (p.showUsd && p.usdRate ? [inrFmt.format(Math.round(v)), usdFmt.format(Math.round(v / p.usdRate))] : [inrFmt.format(Math.round(v))]);
  const feeBlocks: PBlock[] = [
    { kind: 'p', text: p.rate ? `Fees are built up from working days at a day rate of ${inr(p.rate)}${p.showUsd && p.usdRate ? ` (${usd(p.rate / p.usdRate)})` : ''}. In the effort table, Times is the number of subprojects an activity is repeated for (${subs} here) and Total is days × times.` : 'Fees are built up from working days at the day rate.' },
    { kind: 'table', head: ['Offer', 'Activity', 'Days', 'Times', 'Total'], align: ['l', 'l', 'r', 'r', 'r'],
      rows: p.offers.flatMap((o) => o.activities.map((a) => [o.title, a.name, dd(a.days), a.perSub ? String(subs) : '1', dd(actDays(a, subs))])) },
    { kind: 'p', text: 'Fee summary:' },
    { kind: 'table', total: true, head: ['Item', 'Days', ...curCols], align: ['l', 'r', ...curCols.map(() => 'r' as const)], rows: [
      ...f.offers.map((o) => [o.title, dd(o.days), ...money(o.fee)]),
      ...p.travel.filter((t) => t.qty * t.unit > 0).map((t) => [`Travel at cost: ${t.item} (${t.qty} × ${inrFmt.format(t.unit)})`, '', ...money(t.qty * t.unit)]),
      [f.alternatives ? 'Total (higher of the alternative offers, with travel)' : 'Total', '', ...money(f.total)],
    ] },
  ];
  if (p.showUsd && p.usdRate) feeBlocks.push({ kind: 'p', text: `USD figures use an exchange rate of ${p.usdRate} INR per USD. The ${p.governing} figure governs.` });
  feeBlocks.push({ kind: 'p', text: 'Travel is charged at cost against receipts; the figures above are estimates.' });
  S.push({ title: 'Fee', level: 1, blocks: feeBlocks });
  if (p.payment.length) S.push({ title: 'Payment', level: 2, blocks: [{ kind: 'bullets', items: p.payment.map((x) => `${x.pct}% ${lc(x.when)}.`) }] });
  S.push({ title: 'Additional work', level: 2, blocks: [{ kind: 'p', text: `Work outside this scope, including further review rounds, is charged at the day rate${p.rate ? ` of ${inr(p.rate)}` : ''} and agreed in writing before it starts.` }] });
  S.push({ title: 'Assumptions and terms', level: 1, blocks: [{ kind: 'bullets', items: [
    ...p.assumptions, ...p.exclusions.map((e) => `Not included in the fee: ${lc(e)}`),
    `This proposal is valid for ${p.validityDays} days from ${longDate(p.date)}.`,
  ] }] });
  S.push({ title: 'Next steps', level: 1, blocks: [{ kind: 'p', text: `To proceed, please confirm in writing which offer${p.offers.length > 1 ? 's' : ''} you accept and quote reference ${p.ref}. We will then send the data request and agree a kick-off date with the project team.` }] });
  return S;
}
export { longDate };
