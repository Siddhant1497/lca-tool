/**
 * Word renderer for fee proposals, in the firm's proposal style: A4, 2.2 cm margins, Georgia headings (H1 16 / H2 13 pt)
 * and Arial body and tables (11 pt), navy title band with a thin green rule, navy H1 and table header text, slate-blue
 * H2 and footer, light grey-blue table header fill, numbered headings (1, 1.1) through real Heading styles, rows that
 * never split and a repeating header row. Option "house": Times New Roman throughout, 12 pt body, 16/14 pt headings.
 */
import {
  AlignmentType, BorderStyle, Document, Footer, HeadingLevel, LevelFormat, LineRuleType, Packer, PageNumber, Paragraph,
  ShadingType, Table, TableCell, TableLayoutType, TableRow, TextRun, WidthType, ImageRun,
} from 'docx';
import { proposalSections, longDate, type PBlock, type Proposal } from '../proposal';

const NAVY = '12263A', SLATE = '2C4A6B', INK = '1F2933', HEAD_FILL = 'E8EDF2', LABEL_FILL = 'F3F5F7', GREEN = '2E8B57';
const cm = (v: number) => Math.round(v * 567);

function dataUrlImage(url?: string) {
  const m = url?.match(/^data:image\/(png|jpe?g);base64,(.+)$/i); if (!m) return null;
  const bin = atob(m[2]); const bytes = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return { data: bytes, type: (m[1].toLowerCase() === 'png' ? 'png' : 'jpg') as 'png' | 'jpg' };
}

export async function proposalToDocx(p: Proposal, brand: { logo?: string; logoAspect?: number } = {}): Promise<Blob> {
  const house = p.style === 'house';
  const HF = house ? 'Times New Roman' : 'Georgia', BF = house ? 'Times New Roman' : 'Arial';
  const body = house ? 24 : 22, h1 = 32, h2 = house ? 28 : 26;
  const sp = { line: 300, lineRule: LineRuleType.AUTO };
  const border = { style: BorderStyle.SINGLE, size: 4, color: 'C9D2DC' };

  const block = (b: PBlock, next?: PBlock): (Paragraph | Table)[] => {
    if (b.kind === 'p') return [new Paragraph({ spacing: { after: 120, ...sp }, keepNext: /:$/.test(b.text) || next?.kind === 'table', children: [new TextRun({ text: b.text, font: BF, size: body, color: INK })] })];
    if (b.kind === 'bullets') return b.items.map((t, i) => new Paragraph({ numbering: { reference: 'bullets', level: 0 }, spacing: { before: 0, after: i === b.items.length - 1 ? 120 : 0, ...sp }, children: [new TextRun({ text: t, font: BF, size: body, color: INK })] }));
    const n = b.head.length, small = b.rows.length <= 10;
    const widths = b.head.map((h, i) => Math.max(...b.rows.map((r) => String(r[i] ?? '').length), Math.min(h.length, 14)));
    // Never narrower than the longest word in the column, so words and numbers never break.
    const minW = b.head.map((h, i) => Math.max(...[h, ...b.rows.map((r) => String(r[i] ?? ''))].flatMap((t) => (b.align?.[i] === 'r' ? [t] : t.split(/\s+/))).map((w) => w.length)));
    const capped = widths.map((w, i) => Math.max(minW[i] + (b.align?.[i] === 'r' ? 4 : 2), b.align?.[i] === 'r' ? w + 4 : Math.min(w, 40) + 2));
    const tot = capped.reduce((a, c) => a + c, 0);
    const pct = capped.map((c) => Math.max(8, Math.round((c / tot) * 100)));
    const cell = (text: string, i: number, kind: 'head' | 'label' | 'body' | 'total') => new TableCell({
      width: { size: pct[i], type: WidthType.PERCENTAGE },
      shading: kind === 'head' ? { type: ShadingType.CLEAR, color: 'auto', fill: HEAD_FILL } : kind === 'label' || kind === 'total' ? { type: ShadingType.CLEAR, color: 'auto', fill: LABEL_FILL } : undefined,
      margins: { top: 50, bottom: 50, left: 90, right: 90 },
      children: [new Paragraph({ alignment: b.align?.[i] === 'r' ? AlignmentType.RIGHT : AlignmentType.LEFT, spacing: { before: 0, after: 0, ...sp }, keepNext: small || kind === 'head',
        children: [new TextRun({ text: b.align?.[i] === 'r' ? text.replace(/ /g, ' ') : text, font: BF, size: body, bold: kind === 'head' || kind === 'total', color: kind === 'head' ? NAVY : INK })] })],
    });
    return [new Table({
      layout: TableLayoutType.AUTOFIT, width: { size: 100, type: WidthType.PERCENTAGE },
      borders: { top: border, bottom: border, left: border, right: border, insideHorizontal: border, insideVertical: border },
      rows: [new TableRow({ tableHeader: true, cantSplit: true, children: b.head.map((h, i) => cell(h, i, 'head')) }),
        ...b.rows.map((r, ri) => new TableRow({ cantSplit: true, children: r.slice(0, n).map((c, i) => cell(String(c), i, b.total && ri === b.rows.length - 1 ? 'total' : b.label && i === 0 ? 'label' : 'body')) }))],
    }), new Paragraph({ spacing: { before: 0, after: 160 }, children: [] })];
  };

  const children: (Paragraph | Table)[] = [];
  const logo = dataUrlImage(brand.logo);
  if (logo) { const a = brand.logoAspect && brand.logoAspect > 0 ? brand.logoAspect : 2.5; const h = a > 4 ? 200 / a : 50; children.push(new Paragraph({ spacing: { after: 200, line: 240, lineRule: LineRuleType.AUTO }, children: [new ImageRun({ data: logo.data, type: logo.type, transformation: { width: Math.round(h * a), height: Math.round(h) } })] })); }
  // Title band: navy fill, white text, thin green rule beneath.
  const band = (text: string, size: number, bold: boolean, last = false) => new Paragraph({
    shading: { type: ShadingType.CLEAR, color: 'auto', fill: NAVY }, spacing: { before: 0, after: 0, line: 276, lineRule: LineRuleType.AUTO },
    indent: { left: 120, right: 120 }, border: last ? { bottom: { style: BorderStyle.SINGLE, size: 18, color: GREEN, space: 4 } } : undefined,
    children: [new TextRun({ text, font: HF, size, bold, color: 'FFFFFF' })],
  });
  const title = p.offers.length === 1 ? `Proposal for ${p.offers[0].title.charAt(0).toLowerCase() + p.offers[0].title.slice(1)}` : 'Proposal for sustainability services';
  children.push(band(' ', 16, false), band(title, 40, true), band(p.project.name || p.project.client || ' ', 26, false), band(`${p.ref} · ${longDate(p.date)}`, 20, false, true));
  children.push(new Paragraph({ spacing: { before: 240, after: 0, ...sp }, children: [
    ...(p.addressee.trim() ? [new TextRun({ text: `To: ${p.addressee.trim()}`, font: BF, size: body, color: INK, break: 0 }), new TextRun({ text: '', break: 1 })] : []),
    new TextRun({ text: `Prepared by: ${[p.lead, p.entity].filter(Boolean).join(', ')}`, font: BF, size: body, color: INK })] }));
  children.push(new Paragraph({ spacing: { after: 240 }, children: [] }));

  for (const s of proposalSections(p)) {
    children.push(new Paragraph({ text: s.title, heading: s.level === 1 ? HeadingLevel.HEADING_1 : HeadingLevel.HEADING_2, numbering: { reference: 'headings', level: s.level - 1 } }));
    s.blocks.forEach((b, i) => children.push(...block(b, s.blocks[i + 1])));
  }

  const doc = new Document({
    creator: p.entity || 'SustainHub', title: `${title} ${p.ref}`,
    styles: {
      default: { document: { run: { font: BF, size: body, color: INK }, paragraph: { spacing: sp } } },
      paragraphStyles: [
        { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: HF, size: h1, bold: true, color: NAVY }, paragraph: { spacing: { before: 320, after: 120 }, keepNext: true, keepLines: true } },
        { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: HF, size: h2, bold: true, color: SLATE }, paragraph: { spacing: { before: 220, after: 100 }, keepNext: true, keepLines: true } },
      ],
    },
    numbering: { config: [
      { reference: 'headings', levels: [
        { level: 0, format: LevelFormat.DECIMAL, text: '%1', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 432, hanging: 432 } } } },
        { level: 1, format: LevelFormat.DECIMAL, text: '%1.%2', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 576, hanging: 576 } } } },
      ] },
      { reference: 'bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 360 } }, run: { font: BF } } }] },
    ] },
    sections: [{
      properties: { page: { size: { width: cm(21), height: cm(29.7) }, margin: { top: cm(2.2), bottom: cm(2.2), left: cm(2.2), right: cm(2.2) } } },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.LEFT, border: { top: { style: BorderStyle.SINGLE, size: 6, color: GREEN, space: 6 } }, children: [
        new TextRun({ text: `${p.entity || ''}${p.entity ? ' · ' : ''}${p.ref} · Page `, font: BF, size: 20, color: SLATE }),
        new TextRun({ children: [PageNumber.CURRENT], font: BF, size: 20, color: SLATE })] })] }) },
      children,
    }],
  });
  return Packer.toBlob(doc);
}
