const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, LevelFormat, Header, Footer, PageNumber, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle } = require('docx');
const { SECTIONS } = require('./nb3_narr_content.js');

const FONT = 'Times New Roman';
const run = (text, o = {}) => new TextRun({ text, font: FONT, size: o.size || 24, bold: o.bold, italics: o.italics, highlight: o.highlight, color: o.color });

// optional values file (filled mode): { values: {Name: "formatted"}, targets: {"SSP CR1": "Yes"}, project: "...", generated: "..." }
const VAL = process.argv[3] ? JSON.parse(fs.readFileSync(process.argv[3], 'utf8')) : null;
let FACTS = [];

// split text on {{Name|fmt}} (workbook value) and [[...]] (manual field)
function runs(text, o = {}) {
  const out = [];
  const re = /\{\{([A-Za-z0-9_]+)\|([^}]*)\}\}|\[\[(.+?)\]\]/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) out.push(run(text.slice(last, m.index), o));
    if (m[1]) {
      if (!VAL) out.push(run('[workbook: ' + m[1] + ']', Object.assign({}, o, { highlight: 'cyan' })));
      else {
        const v = VAL.values[m[1]];
        if (v !== undefined && v !== null && v !== '') { out.push(run(v, Object.assign({}, o, { highlight: 'cyan' }))); FACTS.push([m[1], v]); }
        else out.push(run('[' + m[1] + ' – not filled in the workbook]', Object.assign({}, o, { highlight: 'yellow' })));
      }
    } else out.push(run('[' + m[3] + ']', Object.assign({}, o, { highlight: 'yellow' })));
    last = m.index + m[0].length;
  }
  if (last < text.length) out.push(run(text.slice(last), o));
  return out;
}

const SP = { before: 0, after: 0, line: 300 };
const bullet = (text, o = {}) => new Paragraph({ numbering: { reference: 'bul', level: 0 }, spacing: SP, children: runs(text, o) });
const h = (level, text) => new Paragraph({
  heading: [HeadingLevel.HEADING_1, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3][level - 1],
  numbering: { reference: 'hnum', level: level - 1 },
  spacing: { before: level === 1 ? 360 : level === 2 ? 240 : 160, after: 80, line: 300 },
  keepNext: true,
  children: [run(text, { size: [32, 28, 26][level - 1], bold: true })],
});

const kids = [];
kids.push(new Paragraph({ alignment: AlignmentType.LEFT, spacing: { before: 0, after: 120, line: 300 }, children: [run('IGBC Green New Buildings Rating System, Version 3.0', { size: 40, bold: true })] }));
kids.push(new Paragraph({ spacing: { before: 0, after: 120, line: 300 }, children: [run(VAL ? ('Narratives for ' + VAL.project + ' – DRAFT, generated ' + VAL.generated) : 'Narrative templates for new buildings (owner- and tenant-occupied)', { size: 28, bold: true })] }));
kids.push(new Paragraph({ spacing: SP, children: [run('Companion to the IGBC Green New Buildings V3.0 Calculation Workbook. Built 23 October 2026 from the IGBC Green New Buildings Rating System, Version 3.0 with the Fifth Addendum (September 2016). V3.0 closed to new registrations on 30 April 2026; this applies to projects already registered under V3.0.', { italics: true })] }));

kids.push(h(1, 'How to use these templates'));
[
  'Each credit has a first-submission narrative built as intent, approach, evidence and result. Blue-green fields come from the calculation workbook (filled automatically by the merge, or shown as [workbook: name] in the blank template). Yellow brackets are project facts to type. Replace every one with a confirmed project fact before the narrative goes to IGBC; none should remain in a submitted file.',
  'Project name, areas, quantities, dates and document titles must be confirmed by the project lead. Figures come from the workbook: the "Narrative Drafts" sheet rebuilds every sentence live, and the merge script writes them into this Word file with a list of facts to confirm under each credit.',
  'Delete any bullet that does not apply. Add a bullet if the project uses a route the template does not show.',
  'Owner-occupied and tenant-occupied projects use different point tables in EE CR2 and EE CR3, tenant-occupied projects get the WC CR6 tenant-metering point, and IEQ CR6 and CR7 apply to owner-occupied buildings only. Keep the lines for your project type and delete the others.',
  'Open points on the Guideline Log (for example SSP CR5 Case A and B, the EE CR2 exemplary threshold, the EE CR6 BMS functions and the ID CR2 steel and cement basis) are flagged in the credit that depends on them. Resolve them with a credit interpretation ruling before final submission.',
].forEach(t => kids.push(bullet(t)));

kids.push(h(1, 'Writing rules for every narrative'));
[
  'Open with what the credit is checking, in plain words, then say what the project did.',
  'Name each supporting document by title and drawing or report number. Do not write "supporting documents confirm".',
  'State the result against the threshold with the number, for example "29.4% against 25% required".',
  'Keep to facts. Leave out praise, adjectives and claims the documents do not back up.',
  'Use the same site area, occupancy and typology names in every credit.',
].forEach(t => kids.push(bullet(t)));

kids.push(h(1, 'Reviewer response template'));
kids.push(bullet('Use this for any reviewer or assessor comment, on any credit. Keep it short and answer only what was asked.'));
[
  'Comment [[comment number]] on [[credit]] asked [[summarise the question in one line]].',
  'Already submitted: the [[value or fact]] is shown in [[document title, page or sheet]] submitted on [[date]]. For clarity, [[one-line explanation]].',
  'New or changed: the project has now [[describe the change or the new calculation]]. The [[document title and number]] shows [[what it demonstrates]].',
  'Standard reference: [[clause of the Base Guide, addendum or NBC / ECBC / ASHRAE reference]] requires [[requirement]].',
  'Result: [[value]] against [[threshold]]. The credit [[is met / earns N points]].',
  'List each new document and say what it shows. Do not add closing remarks.',
].forEach(t => kids.push(bullet(t)));
kids.push(bullet('Resubmission after a rejection: open with what changed since the earlier submission.'));

let sec = 4;
SECTIONS.forEach(S => {
  const credits = S.credits.filter(c => !VAL || c.id === 'Project' || (c.sc || [c.id]).some(i => (VAL.targets[i] || 'Yes') !== 'No'));
  if (!credits.length) return;
  kids.push(h(1, S.title));
  credits.forEach(c => {
    FACTS = [];
    kids.push(h(2, c.id === 'Project' ? c.name : c.id + ' – ' + c.name + ' (' + c.pts + ')'));
    kids.push(h(3, c.id === 'Project' ? 'Project description' : 'First-submission narrative'));
    kids.push(bullet('Intent: ' + c.intent));
    c.approach.forEach(a => kids.push(bullet('Approach: ' + a)));
    c.evidence.forEach(a => kids.push(bullet('Evidence: ' + a)));
    kids.push(bullet('Result: ' + c.result));
    if (VAL) {
      kids.push(h(3, 'Facts pulled from the workbook – confirm before submission'));
      const seen = {};
      const f = FACTS.filter(x => (seen[x[0]] ? false : (seen[x[0]] = true)));
      if (f.length) f.forEach(x => kids.push(bullet(((VAL.labels && VAL.labels[x[0]]) || x[0]) + ': ' + x[1] + '   [ ] confirmed by project lead')));
      else kids.push(bullet('No workbook figures in this narrative.'));
    }
    kids.push(h(3, 'Points reviewers raise on this credit'));
    c.preempt.forEach(a => kids.push(bullet(a)));
    kids.push(h(3, 'Where the figures come from'));
    kids.push(bullet('Workbook tab "' + c.tab + '" and the same credit on "Narrative Drafts". Required documents are listed on the Document Tracker.'));
  });
});

const doc = new Document({
  creator: 'GBCE', title: 'IGBC Green New Buildings V3.0 Narrative Templates',
  styles: {
    default: { document: { run: { font: FONT, size: 24 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 32, bold: true }, paragraph: { outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 28, bold: true }, paragraph: { outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 26, bold: true }, paragraph: { outlineLevel: 2 } },
    ],
  },
  numbering: {
    config: [
      { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } }, run: { font: FONT } } }] },
      { reference: 'hnum', levels: [
        { level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 540 } } } },
        { level: 1, format: LevelFormat.DECIMAL, text: '%1.%2', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 720 } } } },
        { level: 2, format: LevelFormat.DECIMAL, text: '%1.%2.%3', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 900, hanging: 900 } } } },
      ] },
    ],
  },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1300, right: 1200, bottom: 1200, left: 1200 } } },
    headers: { default: new Header({ children: [new Paragraph({ spacing: SP, children: [run('IGBC Green New Buildings V3.0 – Narrative templates', { size: 20, italics: true, color: '595959' })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, spacing: SP, children: [run('Page ', { size: 20 }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 20 })] })] }) },
    children: kids,
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(process.argv[2] || 'narratives.docx', b); console.log('ok'); });
