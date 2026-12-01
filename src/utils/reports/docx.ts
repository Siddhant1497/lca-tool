/**
 * Renders a ReportDoc to Word in the house style:
 * Times New Roman everywhere; body and tables 12 pt (wide tables 11 pt); H1 16 / H2 14 / H3 13 pt bold;
 * headings numbered 1 / 1.1 / 1.1.1 through a linked multilevel list; every body paragraph a round bullet with
 * 0 pt between bullets and 1.25 line spacing; light theme; tables auto-fit with wrapped text and a bold,
 * lightly shaded header row that repeats on each page.
 */
import {
  AlignmentType, BorderStyle, LineRuleType, Document, Footer, Header, HeadingLevel, ImageRun, LevelFormat, Packer, PageNumber,
  Paragraph, ShadingType, Table, TableCell, TableLayoutType, TableRow, TextRun, WidthType, PageBreak,
} from 'docx';
import type { ReportDoc, Block } from './model';

export interface Branding { firm: string; preparedBy: string; color: string; logo?: string; logoAspect?: number; footer?: string }
export const DEFAULT_BRANDING: Branding = { firm: '', preparedBy: '', color: '#0F766E', footer: 'Confidential: prepared for the client named on the cover.' };

const FONT = 'Times New Roman';
const LINE = 300;   // 1.25 × 240 twips
const L125 = { line: LINE, lineRule: LineRuleType.AUTO };
const hex = (c: string) => c.replace('#', '').toUpperCase().padEnd(6, '0').slice(0, 6);
const tint = (c: string, k = 0.88) => { const h = hex(c); const ch = (i: number) => Math.round(parseInt(h.slice(i, i + 2), 16) + (255 - parseInt(h.slice(i, i + 2), 16)) * k).toString(16).padStart(2, '0'); return (ch(0) + ch(2) + ch(4)).toUpperCase(); };

function dataUrlImage(url?: string) {
  const m = url?.match(/^data:image\/(png|jpe?g|gif|bmp);base64,(.+)$/i); if (!m) return null;
  const bin = atob(m[2]); const bytes = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return { data: bytes, type: (m[1].toLowerCase() === 'jpeg' ? 'jpg' : m[1].toLowerCase()) as 'png' | 'jpg' | 'gif' | 'bmp' };
}

function blockToDocx(b: Block, accent: string): (Paragraph | Table)[] {
  if (b.kind === 'bullets') return b.items.map((t) => new Paragraph({ text: t, numbering: { reference: 'bullets', level: 0 }, spacing: { before: 0, after: 0, ...L125 } }));
  const wide = b.head.length > 6, size = wide ? 22 : 24;
  // Widths follow content (house style: fit to content, never break a number or a word). Numeric columns get the
  // width of their longest value; text columns share the rest by typical length, never below their longest word.
  const isNum = (i: number) => b.align?.[i] === 'r';
  const cols = b.head.map((h, i) => {
    const vals = b.rows.map((r) => String(r[i] ?? ''));
    if (vals.every((v) => v.length <= 12)) return Math.max(...vals.map((v) => v.length), ...h.split(/\s+/).map((w) => w.length)) + 1.5;   // short labels stay on one line
    const longestWord = Math.max(...[h, ...vals].flatMap((t) => t.split(/\s+/).map((w) => w.length)));
    if (isNum(i)) return Math.max(longestWord, ...vals.map((v) => v.length)) + 1.5;
    const avg = [h, ...vals].reduce((a, t) => a + t.length, 0) / (vals.length + 1);
    return Math.max(longestWord + 1.5, Math.min(avg, 40));
  });
  const totalW = cols.reduce((a, c) => a + c, 0);
  const pctW = cols.map((c) => Math.max(6, Math.round((c / totalW) * 100)));
  const cell = (text: string, i: number, head = false) => new TableCell({
    width: { size: pctW[i], type: WidthType.PERCENTAGE },
    children: [new Paragraph({ alignment: b.align?.[i] === 'r' ? AlignmentType.RIGHT : AlignmentType.LEFT, spacing: { before: 0, after: 0, ...L125 },
      children: [new TextRun({ text: !head && (isNum(i) || text.length <= 12) ? text.replace(/ /g, '\u00A0') : text, bold: head, size, font: FONT })] })],
    shading: head ? { type: ShadingType.CLEAR, color: 'auto', fill: tint(accent) } : undefined,
    margins: { top: 40, bottom: 40, left: 80, right: 80 },
  });
  const border = { style: BorderStyle.SINGLE, size: 4, color: 'BFC8C6' };
  const table = new Table({
    layout: TableLayoutType.AUTOFIT, width: { size: 100, type: WidthType.PERCENTAGE }, columnWidths: pctW.map((w) => Math.round(w * 90)),
    borders: { top: border, bottom: border, left: border, right: border, insideHorizontal: border, insideVertical: border },
    rows: [new TableRow({ tableHeader: true, cantSplit: true, children: b.head.map((h, i) => cell(h, i, true)) }),
      ...b.rows.map((r) => new TableRow({ cantSplit: true, children: r.map((c, i) => cell(String(c), i)) }))],
  });
  const out: (Paragraph | Table)[] = [table];
  if (b.note) out.push(new Paragraph({ text: b.note, numbering: { reference: 'bullets', level: 0 }, spacing: { before: 60, after: 0, ...L125 } }));
  else out.push(new Paragraph({ spacing: { before: 0, after: 120 }, children: [] }));   // keeps the next heading off the table border
  return out;
}

export async function reportToDocx(reports: ReportDoc[], brand: Branding): Promise<Blob> {
  const accent = brand.color || DEFAULT_BRANDING.color;
  const logo = dataUrlImage(brand.logo);
  const today = new Date().toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' });
  const client = reports[0]?.client ?? '';
  const title = reports.length === 1 ? reports[0].title : 'Sustainability report';

  const cover: Paragraph[] = [
    ...(logo ? [new Paragraph({ children: [new ImageRun({ data: logo.data, type: logo.type, transformation: (() => { const a = brand.logoAspect && brand.logoAspect > 0 ? brand.logoAspect : 160 / 60; const h = a > 4 ? 240 / a : 60; return { width: Math.round(h * a), height: Math.round(h) }; })() })], spacing: { after: 600, line: 240, lineRule: LineRuleType.AUTO } })] : [new Paragraph({ spacing: { after: 1200 }, children: [] })]),
    new Paragraph({ children: [new TextRun({ text: title, bold: true, size: 48, color: hex(accent), font: FONT })], spacing: { after: 200 } }),
    new Paragraph({ children: [new TextRun({ text: client, size: 32, font: FONT })], spacing: { after: 120 } }),
    ...(reports.length === 1 ? [new Paragraph({ children: [new TextRun({ text: reports[0].subtitle, size: 28, color: '555555', font: FONT })], spacing: { after: 600 } })]
      : [new Paragraph({ children: [new TextRun({ text: reports.map((r) => r.title).join(' · '), size: 28, color: '555555', font: FONT })], spacing: { after: 600 } })]),
    new Paragraph({ children: [new TextRun({ text: `Prepared by ${[brand.preparedBy, brand.firm].filter(Boolean).join(', ') || 'the sustainability consultant'}`, size: 24, font: FONT })] }),
    new Paragraph({ children: [new TextRun({ text: today, size: 24, font: FONT })] }),
    new Paragraph({ children: [new PageBreak()] }),
  ];

  const body: (Paragraph | Table)[] = [];
  for (const r of reports) {
    if (reports.length > 1) body.push(new Paragraph({ text: r.title, heading: HeadingLevel.HEADING_1, numbering: { reference: 'headings', level: 0 } }));
    for (const s of r.sections) {
      const level = Math.min(3, s.level + (reports.length > 1 ? 1 : 0)) as 1 | 2 | 3;
      body.push(new Paragraph({ text: s.title, heading: level === 1 ? HeadingLevel.HEADING_1 : level === 2 ? HeadingLevel.HEADING_2 : HeadingLevel.HEADING_3, numbering: { reference: 'headings', level: level - 1 } }));
      for (const b of s.blocks) body.push(...blockToDocx(b, accent));
    }
  }

  const doc = new Document({
    creator: brand.firm || 'SustainHub', title: `${title} — ${client}`,
    styles: {
      default: { document: { run: { font: FONT, size: 24 }, paragraph: { spacing: L125 } } },
      paragraphStyles: [
        { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 32, bold: true, color: hex(accent) }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true } },
        { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 28, bold: true }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true } },
        { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 26, bold: true }, paragraph: { spacing: { before: 160, after: 80 }, keepNext: true } },
      ],
    },
    numbering: { config: [
      { reference: 'headings', levels: [
        { level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 432, hanging: 432 } } } },
        { level: 1, format: LevelFormat.DECIMAL, text: '%1.%2', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 576, hanging: 576 } } } },
        { level: 2, format: LevelFormat.DECIMAL, text: '%1.%2.%3', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 720 } } } },
      ] },
      { reference: 'bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 360 } }, run: { font: FONT } } }] },
    ] },
    sections: [
      { properties: { titlePage: true }, children: cover },
      {
        headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: `${title} · ${client}`, size: 18, color: '777777', font: FONT })] })] }) },
        footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
          new TextRun({ text: [brand.firm, brand.footer].filter(Boolean).join(' · ') + ' · Page ', size: 18, color: '777777', font: FONT }),
          new TextRun({ children: [PageNumber.CURRENT], size: 18, color: '777777', font: FONT })] })] }) },
        children: body,
      },
    ],
  });
  return Packer.toBlob(doc);
}
