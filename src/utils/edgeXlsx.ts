import { EDGE_MEASURES, EDGE_META, edgeLevel, edgeProgress, type EdgeProject } from './edge';
import { saveFile } from './platform';

type C = Record<string, unknown> | string | number | null | undefined;
const H = (value: string): C => ({ value, fontWeight: 'bold', textColor: '#FFFFFF', backgroundColor: '#0F766E', borderColor: '#0B5E57', borderStyle: 'thin', wrap: true, alignVertical: 'center' });
const S = (value: string | undefined | null): C => (value == null || value === '' ? null : { value: String(value), type: String, wrap: true, alignVertical: 'top' });
const N = (value: number | null | undefined, format = '0.0'): C => (value == null || !Number.isFinite(value) ? null : { value, type: Number, format });

/** EDGE evidence tracker: summary plus one row per document for each claimed measure. */
export async function exportEdgeWorkbook(p: EdgeProject) {
  const { default: write } = await import('write-excel-file/browser');
  const lvl = edgeLevel(p), prog = edgeProgress(p), today = new Date().toISOString().slice(0, 10);
  const sum: C[][] = [[{ value: `${p.name} — EDGE evidence tracker`, fontWeight: 'bold', fontSize: 14, columnSpan: 3 }], [S(`Generated ${today} by SustainHub. Evidence lists: ${EDGE_META.source}`)], [],
    [H('Item'), H('Value'), H('Note')],
    [S('Typology'), S(p.typology), null], [S('Audit stage'), S(p.stage), null],
    [S('Energy savings'), N(p.results.energy), S('% vs base case (EDGE App)')], [S('Water savings'), N(p.results.water), S('%')], [S('Materials savings'), N(p.results.materials), S('% embodied carbon')],
    [S('Level'), S(lvl.level), S(lvl.gaps.join(' '))],
    [S('Measures claimed'), N(prog.claimed, '0'), null], [S('Evidence in hand'), N(prog.pct, '0'), S(`% of ${p.stage.toLowerCase()} documents (${prog.done}/${prog.docs})`)]];
  const rows: C[][] = [[H('Measure'), H('Name'), H('Category'), H('Stage'), H('Document required'), H('In hand'), H('Status'), H('Owner'), H('Value in EDGE App'), H('Notes')]];
  for (const m of EDGE_MEASURES) {
    const st = p.measures[m.id]; if (!st?.claimed) continue;
    for (const [k, label] of [['design', 'Preliminary'], ['post', 'Post-construction']] as const)
      m[k].forEach((d, i) => rows.push([S(m.id), S(m.name), S(m.cat), S(label), S(d), S(st[k]?.[i] ? 'Yes' : 'No'), S(st.status ?? 'Not started'), S(st.owner), S(st.value), S(st.note)]));
  }
  const w = (...ws: number[]) => ws.map((width) => ({ width }));
  const blob = await write([
    { data: sum as never, sheet: 'Summary', columns: w(26, 26, 70), showGridLines: false },
    { data: rows as never, sheet: 'Evidence', columns: w(9, 34, 11, 16, 80, 9, 14, 14, 22, 40), stickyRowsCount: 1 },
  ] as never, { fontFamily: 'Calibri', fontSize: 11 } as never).toBlob();
  return saveFile(`${p.name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'edge'}-evidence-${today}.xlsx`, blob);
}
