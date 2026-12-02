"""Recalculate the reviewed workbook and build the credit narratives in Word, on this computer.

Recalculation: Microsoft Excel (through pywin32) if installed, else LibreOffice, else none (the narrative then
marks calculated figures as 'open in Excel'). Narrative text comes from narratives/<rating>.json, the same
content as the Word templates and the Narrative Builder page. Every workbook figure is highlighted, every
[[project fact]] stays as a yellow placeholder, and each credit lists the documents and drawing figures found
for it, with their review status. Credits targeted 'No' on the Scorecard are left out.
"""
import os, re, json, glob, shutil, subprocess, tempfile, datetime
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
TOK = re.compile(r"\{\{([A-Za-z0-9_]+)\|([^}]*)\}\}|\[\[([^\]]+)\]\]")
FONT = "Times New Roman"


def rating_key(title):
    t = title.lower()
    if "edge" in t:
        return "edge"
    if "leed" in t:
        return "leed_om" if ("o+m" in t or "operations" in t or "existing buildings" in t) else "leed_bdc"
    if "homes" in t:
        return "homes"
    if "factory" in t:
        return "fac"
    if "warehouse" in t or "logistics" in t:
        return "wh"
    if "service" in t:
        return "svc"
    if "new buildings" in t and "v3" in t:
        return "nb3"
    return "nb4"


def recalc(path):
    """Recalculate in place. Returns the method used."""
    try:
        import win32com.client  # Excel on Windows
        xl = win32com.client.DispatchEx("Excel.Application")
        xl.Visible = False
        xl.DisplayAlerts = False
        try:
            wb = xl.Workbooks.Open(os.path.abspath(path))
            xl.CalculateFull()
            wb.Save()
            wb.Close(False)
        finally:
            xl.Quit()
        return "Excel"
    except Exception:
        pass
    soffice = shutil.which("soffice") or next(iter(glob.glob(r"C:\Program Files\LibreOffice\program\soffice.exe")), None)
    if soffice:
        tmp = tempfile.mkdtemp()
        try:
            subprocess.run([soffice, "--headless", "--calc", "--convert-to", "xlsx", "--outdir", tmp, os.path.abspath(path)], timeout=600, capture_output=True)
            out = os.path.join(tmp, os.path.basename(path))
            if os.path.exists(out):
                shutil.copy(out, path)
                return "LibreOffice"
        except Exception:
            pass
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    return ""


def fmt(v, f):
    if v is None or v == "":
        return ""
    if isinstance(v, (datetime.date, datetime.datetime)):
        return v.strftime("%d %b %Y")
    if f == "@" or isinstance(v, str):
        return str(v)
    try:
        x = float(v)
    except (TypeError, ValueError):
        return str(v)
    pct = f.endswith("%")
    if pct:
        x *= 100
        f = f[:-1]
    dec = len(f.split(".")[1]) if "." in f else 0
    s = ("{:,.%df}" if "," in f else "{:.%df}") % dec
    return s.format(x) + ("%" if pct else "")


def _resolve(wb, name):
    dn = wb.defined_names.get(name)
    if dn is None:
        return None
    m = re.match(r"^'?(.*?)'?!\$?([A-Z]+)\$?(\d+)$", dn.attr_text)
    if not m or m.group(1) not in wb.sheetnames:
        return None
    return wb[m.group(1)]["%s%s" % (m.group(2), m.group(3))].value


def _range(wb, name):
    dn = wb.defined_names.get(name)
    if dn is None:
        return []
    m = re.match(r"^'?(.*?)'?!\$?([A-Z]+)\$?(\d+):\$?([A-Z]+)\$?(\d+)$", dn.attr_text)
    ws = wb[m.group(1)]
    return [ws["%s%d" % (m.group(2), r)].value for r in range(int(m.group(3)), int(m.group(5)) + 1)]


# ---------- Word helpers (python-docx) ----------
def _numbering(doc):
    """Multilevel heading numbering 1 / 1.1 linked to Heading 1 and Heading 2, and a round bullet list."""
    from docx.oxml.ns import qn
    from docx.oxml import parse_xml
    numbering = doc.part.numbering_part.element
    W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    head = parse_xml('<w:abstractNum %s w:abstractNumId="90"><w:multiLevelType w:val="multilevel"/>'
                     '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="Heading1"/><w:lvlText w:val="%%1."/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="432" w:hanging="432"/></w:pPr></w:lvl>'
                     '<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="Heading2"/><w:lvlText w:val="%%1.%%2"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="576" w:hanging="576"/></w:pPr></w:lvl>'
                     '<w:lvl w:ilvl="2"><w:start w:val="1"/><w:numFmt w:val="decimal"/><w:pStyle w:val="Heading3"/><w:lvlText w:val="%%1.%%2.%%3"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="720"/></w:pPr></w:lvl>'
                     '</w:abstractNum>' % W)
    bul = parse_xml('<w:abstractNum %s w:abstractNumId="91"><w:multiLevelType w:val="singleLevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/>'
                    '<w:numFmt w:val="bullet"/><w:lvlText w:val="\u2022"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="360" w:hanging="260"/></w:pPr>'
                    '<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/></w:rPr></w:lvl></w:abstractNum>' % W)
    first_num = numbering.find(qn("w:num"))
    for a in (head, bul):
        if first_num is not None:
            first_num.addprevious(a)
        else:
            numbering.append(a)
    numbering.append(parse_xml('<w:num %s w:numId="90"><w:abstractNumId w:val="90"/></w:num>' % W))
    numbering.append(parse_xml('<w:num %s w:numId="91"><w:abstractNumId w:val="91"/></w:num>' % W))
    for lvl, st in enumerate(("Heading 1", "Heading 2", "Heading 3")):
        pPr = doc.styles[st].element.get_or_add_pPr()
        pPr.append(parse_xml('<w:numPr %s><w:ilvl w:val="%d"/><w:numId w:val="90"/></w:numPr>' % (W, lvl)))


def _styles(doc):
    from docx.shared import Pt, RGBColor
    from docx.oxml.ns import qn
    for name, size, bold in (("Normal", 12, False), ("Heading 1", 16, True), ("Heading 2", 14, True), ("Heading 3", 13, True), ("Title", 20, True)):
        st = doc.styles[name]
        st.font.name = FONT
        st.font.size = Pt(size)
        st.font.bold = bold
        st.font.color.rgb = RGBColor(0x1F, 0x5C, 0x3D) if name != "Normal" else RGBColor(0, 0, 0)
        rpr = st.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = rpr.makeelement(qn("w:rFonts"), {})
            rpr.append(rf)
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), FONT)
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rf.get(qn(a)) is not None:
                del rf.attrib[qn(a)]
        pf = st.paragraph_format
        pf.space_before = Pt(10 if name.startswith("Heading") else 0)
        pf.space_after = Pt(4 if name.startswith("Heading") else 0)
        pf.line_spacing = 1.25


def _bullet(doc, parts=None, text=None):
    from docx.oxml import parse_xml
    p = doc.add_paragraph()
    p._p.get_or_add_pPr().append(parse_xml('<w:numPr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:ilvl w:val="0"/><w:numId w:val="91"/></w:numPr>'))
    if text is not None:
        p.add_run(text)
    for t, hl, b in parts or []:
        r = p.add_run(t)
        r.bold = b
        if hl:
            from docx.enum.text import WD_COLOR_INDEX
            r.font.highlight_color = getattr(WD_COLOR_INDEX, hl)
    return p


def build(values_wb, out_docx, title, evidence, provisional_tabs, recalc_method, mat_totals=()):
    """evidence: {tab: [dict(file, status, lines, values=[(label, value, unit)])]}"""
    from docx import Document
    from docx.shared import Pt, RGBColor
    key = rating_key(title)
    with open(os.path.join(HERE, "narratives", key + ".json"), encoding="utf-8") as f:
        sections = json.load(f)
    wb = load_workbook(values_wb, data_only=True)
    labels = {}
    if "Name Index" in wb.sheetnames:
        ni = wb["Name Index"]
        for row in ni.iter_rows(values_only=True):
            vals = [v for v in row if v is not None]
            if len(vals) >= 2 and isinstance(vals[0], str) and wb.defined_names.get(vals[0]) is not None:
                labels[vals[0]] = str(vals[1])
    targets = {i: t for i, t in zip(_range(wb, "SC_ID"), _range(wb, "SC_TARGET")) if i}
    doc = Document()
    _styles(doc)
    _numbering(doc)
    project = str(_resolve(wb, "Proj_Name") or "the project")
    doc.add_paragraph(title + " – Credit Narratives", style="Title")
    draft = bool(provisional_tabs)
    p = doc.add_paragraph()
    r = p.add_run(("DRAFT – contains documents accepted automatically and awaiting senior review. " if draft else "Built from senior-reviewed evidence. ")
                  + "Project: %s. Generated %s." % (project, datetime.date.today().strftime("%d %b %Y")))
    r.bold = True
    r.font.color.rgb = RGBColor(0xB3, 0x26, 0x1E) if draft else RGBColor(0x1F, 0x7A, 0x4D)
    _bullet(doc, text="Blue-highlighted figures come from the calculation workbook. Yellow brackets are project facts still to be typed and confirmed. Replace every one before the narrative goes to IGBC.")
    _bullet(doc, text="Each credit lists the documents and drawing figures found for it. 'Auto – pending review' items were matched by the Evidence Desk and have not yet been signed off.")
    if not recalc_method:
        _bullet(doc, text="The workbook could not be recalculated here (Excel not found), so calculated results show as 'open in Excel'. Open the reviewed workbook in Excel, save it, and rebuild.")
    missing_all = []
    n_cred = 0
    for S in sections:
        creds = [c for c in S["credits"] if targets.get(c["id"], "Yes") != "No"]
        if not creds:
            continue
        doc.add_heading(S["title"], level=1)
        for c in creds:
            n_cred += 1
            doc.add_heading("%s %s%s" % (c["id"] if c["id"] != "Project" else "", c["name"], (" (%s)" % c["pts"]) if c.get("pts") else ""), level=2)
            if c.get("tab") in provisional_tabs:
                q = doc.add_paragraph()
                rr = q.add_run("Contains auto-accepted evidence pending senior review.")
                rr.italic = True
                rr.font.color.rgb = RGBColor(0xB3, 0x26, 0x1E)
            facts = []

            def parts_of(text):
                out, pos = [], 0
                for m in TOK.finditer(text):
                    out.append((text[pos:m.start()], None, False))
                    if m.group(1):
                        v = _resolve(wb, m.group(1))
                        s = fmt(v, m.group(2))
                        if s:
                            out.append((s, "TURQUOISE", False))
                            facts.append((labels.get(m.group(1), m.group(1)), s))
                        else:
                            lab = labels.get(m.group(1), m.group(1))
                            out.append(("[%s – %s]" % (lab, "not filled in the workbook" if recalc_method else "open in Excel"), "YELLOW", False))
                            missing_all.append((c["id"], lab))
                    else:
                        out.append(("[" + m.group(3) + "]", "YELLOW", False))
                    pos = m.end()
                out.append((text[pos:], None, False))
                return out
            mine = [e for e in evidence.get(c.get("tab"), []) if e.get("narrative_text") and (not e.get("credits") or c["id"].upper() in [x.upper() for x in e["credits"]])]
            seen_txt = set()
            for e in mine:
                key = " ".join(e["narrative_text"].split())[:400]
                if key in seen_txt:
                    continue
                seen_txt.add(key)
                doc.add_heading("Narrative already prepared for this credit", level=3)
                q = doc.add_paragraph()
                rr = q.add_run("From %s (%s). Kept as written; check it against the workbook figures below." % (e["file"], e["status"]))
                rr.italic = True
                if e.get("mismatch"):
                    from docx.enum.text import WD_COLOR_INDEX
                    w_ = doc.add_paragraph().add_run("Check: this narrative may belong to another credit. " + e["mismatch"])
                    w_.bold = True
                    w_.font.highlight_color = WD_COLOR_INDEX.YELLOW
                for para in [p_.strip() for p_ in e["narrative_text"].split("\n") if p_.strip()][:80]:
                    _bullet(doc, text=para)
            if mine:
                doc.add_heading("Template narrative from the workbook", level=3)
            _bullet(doc, [("Intent: ", None, True)] + parts_of(c["intent"]))
            for a in c.get("approach", []):
                _bullet(doc, [("Approach: ", None, True)] + parts_of(a))
            for e in c.get("evidence", []):
                _bullet(doc, [("Evidence: ", None, True)] + parts_of(e))
            _bullet(doc, [("Result: ", None, True)] + parts_of(c["result"]))
            ev = evidence.get(c.get("tab"), [])
            if ev:
                doc.add_heading("Documents on file for this credit", level=3)
                for e in ev:
                    _bullet(doc, [(e["file"], None, True), ("  (%s)" % e["status"], "YELLOW" if e["status"].startswith("Auto") else None, False),
                                  (" – " + e["lines"] if e["lines"] else "", None, False)])
                    for lab, val, unit in e.get("values", [])[:12]:
                        _bullet(doc, text="    %s: %s %s" % (lab, val, unit))
            if facts:
                doc.add_heading("Figures to confirm", level=3)
                for lab, s in facts:
                    _bullet(doc, text="%s: %s   [ ] confirmed" % (lab, s))
    if mat_totals:
        doc.add_heading("Material quantities from purchase invoices", level=1)
        _bullet(doc, text="Totals of each material across all current invoices and challans in the project folder. The same invoice found twice is counted once; superseded and rejected files are left out. Check these against the material sheet of the workbook.")
        for t in mat_totals:
            _bullet(doc, [(t["material"] + ": ", None, True), ("{:,.2f} {}".format(t["total"], t["unit"]), "TURQUOISE", False),
                          (" from %d file(s)%s%s" % (t["n_files"], (", invoices " + t["invoices"]) if t["invoices"] else "",
                                                     "" if t["status"].startswith("All") else " – includes files not yet signed off"), None, False)])
    doc.save(out_docx)
    return {"credits": n_cred, "missing": missing_all, "draft": draft}
