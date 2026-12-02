"""Draft declarations, letters, lease clauses and policies for every tracker line that asks for one.

The drafts are built only from what the loaded workbook says: the tracker line (what the certifying body asks for),
the credit it belongs to, the project name and the rating. Anything project-specific that the workbook does not
hold (dates, refrigerant, quantities, distances, names, registration number) stays as a yellow [[placeholder]].
No threshold or figure is invented. Each draft opens with a note saying which tracker line it answers; delete the
note, fill the yellow items, print on letterhead, sign and stamp.
"""
import os, re, datetime
from openpyxl import load_workbook, Workbook

DONE = ("Ready", "Submitted", "Not applicable")
PH = re.compile(r"(\[\[[^\]]+\]\])")
FONT = "Times New Roman"

SIGN_OWNER = "Owner / developer"
# Each kind: key, pattern on the tracker line, title, signatory, form ("letter" | "lease" | "policy"), body paragraphs,
# and whether it already answers a plain "declaration" on the same line (so the generic owner declaration is not repeated).
KINDS = [
    dict(key="covering", rx=r"covering letter", title="Covering letter for submission", signer="Green building consultant", form="letter", decl=False,
         body=["We submit the documentation for {project} under {rating} for [[Precertification / Certification]] review. Registration number: [[registration number]].",
               "Registration and review fees: [[payment reference, amount and date]].",
               "Owner contact: [[name, designation, phone, email]]. Consultant contact: [[name, designation, phone, email]].",
               "The documents are arranged credit by credit as listed in the enclosed index. Please contact us for any clarification."]),
    dict(key="authorisation", rx=r"authori[sz]ation letter|consultant representation", title="Authorisation of consultant", signer=SIGN_OWNER, form="letter", decl=False,
         body=["We, [[owner / developer name]], owners of {project} (registration number [[registration number]]), authorise [[consultant firm name]] to represent us before the certifying body for {rating} and to submit documents and correspond on our behalf.",
               "This authorisation remains valid until certification of the project or until we withdraw it in writing."]),
    dict(key="common", rx=r"common declaration|owner declarations? for each mandatory|declaration letter from the developer listing", title="Common declaration of green measures",
         signer=SIGN_OWNER, form="letter", decl=True, credits_list=True,
         body=["We, [[owner / developer name]], confirm that {project} [[is designed to include / has installed]] the measures listed below, as described in the drawings, calculations and documents submitted for each credit under {rating}.",
               "We will maintain these measures through construction and handover, and will inform the certifying body of any change."]),
    dict(key="approvals", rx=r"no approval is pending|statutory approvals|completion certificate \+ developer declaration|fit[- ]for[- ]occupancy letter",
         title="Declaration on statutory approvals", signer=SIGN_OWNER, form="letter", decl=True,
         body=["We confirm that {project} has obtained the statutory approvals applicable at the [[design / construction / occupancy]] stage, listed below, and that no approval is pending as on [[date]].",
               "Approvals obtained: [[authority, approval type, reference number and date for each]].",
               "[[If the occupancy certificate is awaited: completion certificate reference and date, and the date the occupancy certificate was applied for.]]"]),
    dict(key="topsoil", rx=r"donation letter", title="Letter confirming receipt of topsoil", signer="Receiving party", form="letter", decl=False, to_owner=True,
         body=["We, [[receiving organisation]], confirm that we received [[quantity, m3]] of topsoil from the site of {project} between [[date]] and [[date]], for use at [[location and purpose]].",
               "Transport records: [[challan / vehicle numbers]]."]),
    dict(key="water_meters", rx=r"water meters? in all|declaration for water meters", title="Declaration on water metering", signer=SIGN_OWNER, form="letter", decl=True,
         body=["We confirm that water meters [[are designed / have been installed]] at {project} for the following: [[all dwelling units / tenant spaces, and each application: domestic, flushing, irrigation, cooling tower make-up, treated water]].",
               "Meter make and model: [[make / model]]. Meter schedule and locations are shown in [[drawing number]]."]),
    dict(key="refrigerant", rx=r"refrigerant|halon", title="Declaration on refrigerants and fire suppression", signer=SIGN_OWNER, form="letter", decl=True,
         body=["We confirm that the HVAC&R equipment at {project} uses [[refrigerant designation, e.g. as per equipment cut-sheets]] and contains no CFC-based refrigerant.",
               "Equipment: [[list of equipment, make, model, refrigerant and charge]].",
               "The fire suppression systems [[are / will be]] free of halons and other ozone-depleting agents. System type: [[sprinkler / clean agent, name of agent]]."]),
    dict(key="asbestos", rx=r"asbestos", title="Declaration on asbestos-free materials", signer=SIGN_OWNER, form="letter", decl=True,
         body=["We confirm that no asbestos-containing material [[is specified / has been used]] in the construction of {project}.",
               "Materials checked: [[roofing, insulation, boards, pipes, gaskets and others as per the specification]]. Specification reference: [[document]]."]),
    dict(key="recycled", rx=r"recycled[- ]content declarations?", title="Manufacturer declaration of recycled content", signer="Manufacturer", form="letter", decl=False, to_owner=True,
         body=["We, [[manufacturer name]], confirm that [[product name and grade]] supplied to {project} contains [[pre-consumer %]] pre-consumer and [[post-consumer %]] post-consumer recycled content by weight.",
               "Basis: [[how the content is calculated, plant and period]]. Quantity supplied: [[quantity and invoice numbers]]."]),
    dict(key="location", rx=r"manufacturer (location )?letters?|letters? stating distance|manufacturer letters", title="Manufacturer letter on plant location and distance",
         signer="Manufacturer", form="letter", decl=False, to_owner=True,
         body=["We, [[manufacturer name]], confirm that [[product]] supplied to {project} was manufactured at our plant at [[full address]].",
               "Road distance from the plant to the project site: [[km]]. [[Where required: location of extraction of the main raw material and its distance from site.]]"]),
    dict(key="structural", rx=r"structural engineer", title="Structural engineer's letter on resource optimisation", signer="Structural engineer", form="letter", decl=False, to_owner=True,
         body=["We, [[structural consultant]], confirm that the structural design of {project} has optimised cement and steel as follows: [[measures, e.g. concrete grade, section optimisation, PT slabs]].",
               "Quantities against the base design are given in the enclosed calculation: [[cement and steel, base and design, with the source of the base]]."]),
    dict(key="data", rx=r"share five years|commitment to share", title="Commitment to share data", signer=SIGN_OWNER, form="letter", decl=False,
         body=["We, [[owner name]], commit to share with the certifying body the data described below for {project}, as required by {credit}.",
               "Requirement: {requirement_short}.",
               "Data contact: [[name, designation, email]]. Start date: [[date]]."]),
    dict(key="commitment", rx=r"commitment letter", title="Commitment letter", signer=SIGN_OWNER, form="letter", decl=False,
         body=["We, [[owner / developer name]], commit to the following for {project} under {credit}: [[what is committed, in the terms of the requirement below]].",
               "Requirement as listed in the documentation tracker: {requirement_short}.",
               "Responsible person: [[name and designation]]. Timeline: [[dates]]."]),
    dict(key="support", rx=r"financial support letter", title="Letter of financial support", signer=SIGN_OWNER, form="letter", decl=False,
         body=["We confirm that [[owner name]] has made a financial contribution of [[amount and currency]] to [[land trust / conservation organisation]] towards habitat protection, for {project}.",
               "Total site area used for the calculation: [[area]]. Payment reference: [[reference and date]]."]),
    dict(key="lease", rx=r"lease (agreement|clause)|binding lease|fit[- ]?out guide|tenant lease", title="Tenant lease clause", signer=SIGN_OWNER, form="lease", decl=False,
         body=["Draft clause for the tenant lease or fit-out guide of {project}, to cover the measures in tenant scope for {credit}:",
               "The Tenant shall design, install and operate the fit-out so that [[measures in tenant scope, as required: {requirement_short}]], and shall submit the drawings, cut-sheets and photographs the Landlord needs for {rating}.",
               "The Tenant shall not replace these systems with lower-performing ones during the lease term without the Landlord's written consent.",
               "Lease agreements covering [[% of leasable area]] of the leasable area carry this clause: [[list of tenants and areas]]."]),
]
POLICIES = [
    ("No-smoking policy", r"no[- ]smoking policy|smoking policy|tobacco"),
    ("Green procurement policy", r"(green|sustainable|environmentally preferable) (procurement|purchasing) policy|procurement policy|purchasing policy"),
    ("Waste management policy", r"waste management policy"),
    ("Green cleaning policy", r"green cleaning policy"),
    ("Site management policy", r"site management policy"),
    ("Facility maintenance and renovation policy", r"maintenance and renovations? policy"),
    ("Packaging policy", r"packaging policy"),
    ("GHG mitigation policy", r"mitigation policy"),
]
GENERIC_DECL = re.compile(r"(owner|developer)[ /a-z]*declaration|declaration (at|of|and|by|letter)|;\s*declaration\b|^declaration\b|\bdeclaration$|declaration;", re.I)
NOT_LETTER = re.compile(r"Environmental Product Declaration|\bEPD|Health Product Declaration|\bHPD|verification statement|assurance statement", re.I)


def _addressee(title, to_owner, project):
    t = title.lower()
    if to_owner:
        return ["[[Owner / developer name]]", project]
    if "leed" in t:
        return ["Green Business Certification Inc. (GBCI)", "LEED Online submission"]
    if "edge" in t:
        return ["[[EDGE certification provider]]"]
    return ["Indian Green Building Council (IGBC)", "CII – Sohrabji Godrej Green Business Centre, Hyderabad"]


def _row_credits(tab, text, credits):
    """Credits of the tab that this tracker line is about: 'CR5: ...' on tab 'SSP CR5-6' -> SSP CR5."""
    items = credits.get(tab, [])
    m = re.match(r"^\s*((?:MR|CR)\s*\d{1,2}(?:\s*(?:/|and|,)\s*(?:MR|CR)?\s*\d{1,2})*)", text)
    if m:
        codes = re.findall(r"(MR|CR)?\s*(\d{1,2})", m.group(1))
        last, want = "", []
        for k, n in codes:
            last = k or last
            want.append("%s%s" % (last, n))
        hit = [c for c in items if any(re.search(r"\b%s\b" % w, c.split(" ", 2)[1] if len(c.split()) > 1 else "") for w in want)]
        if hit:
            return hit
    first = text.split(":", 1)[0].strip()
    hit = [c for c in items if c.upper().startswith(first.upper()) or first.upper().startswith(c.split()[0].upper() + " " + (c.split()[1].upper() if len(c.split()) > 1 else ""))]
    return hit or items


def kinds_for(text):
    """The drafts a tracker line asks for: [(kind dict)] plus policy names. Generic owner declaration if nothing specific covers it."""
    # LEED / EDGE lines start with the credit name ("EA p4 Fundamental Refrigerant Management: schedule ..."): match the document part only
    if re.match(r"^\s*((EEM|WEM|MEM)\d{2}|(IP|LT|SS|WE|EA|MR|EQ|IN|RP) [pc]\d{1,2})\b", text) and ":" in text:
        text = text.split(":", 1)[1]
    if NOT_LETTER.search(text) and not re.search(r"owner declaration|developer declaration", text, re.I):
        return [], []
    ks = [k for k in KINDS if re.search(k["rx"], text, re.I)]
    pols = [name for name, rx in POLICIES if re.search(rx, text, re.I)]
    if GENERIC_DECL.search(text) and not any(k["decl"] for k in ks):
        ks.append(dict(key="decl", title="Owner declaration", signer=SIGN_OWNER, form="letter", decl=True, body=None))
    return ks, pols


def items_of(text):
    """The other documents on the same line, which the declaration refers to."""
    t = text.split(":", 1)[1] if re.match(r"^\s*[A-Z0-9 /&,-]{2,30}:", text) else text
    parts = [p.strip(" .") for p in re.split(r";", t) if p.strip(" .")]
    return [p for p in parts if not re.search(r"declaration|letter|commitment", p, re.I)]


def _targets(wb):
    import narrative
    return {str(i).strip(): str(t or "").strip() for i, t in zip(narrative._range(wb, "SC_ID"), narrative._range(wb, "SC_TARGET")) if i}


def plan(values_wb, wmap, state=None):
    """List of drafts to write: one per (tracker row, kind). Rows already done, not needed, for credits targeted 'No',
    or with an approved file are left out."""
    wb = load_workbook(values_wb, data_only=True)
    ws = wb["Document Tracker"]
    hdr = next(r for r in range(1, 30) if str(ws.cell(r, 2).value or "").strip() == "Credit tab")
    tg = _targets(wb)
    approved = set()
    for d in (state or {}).get("docs", []):
        dec = d.get("decision") or {}
        if dec.get("status") == "approved":
            approved.update(dec.get("rows", []))
    out = []
    for r in range(hdr + 1, ws.max_row + 1):
        text = str(ws.cell(r, 3).value or "").strip()
        if not text:
            continue
        status, need = str(ws.cell(r, 6).value or ""), ws.cell(r, 5).value
        tab = str(ws.cell(r, 2).value or "General")
        ks, pols = kinds_for(text)
        if not ks and not pols:
            continue
        creds = _row_credits(tab, text, wmap["credits"]) if tab in wmap["credits"] else []
        ids = [c.split(" ", 2)[0] + " " + c.split(" ", 2)[1] if not re.match(r"(EEM|WEM|MEM)\d", c) else c.split()[0] for c in creds]
        if creds and all(tg.get(i, "") == "No" for i in ids):
            skip = "Credit targeted No"
        elif status in DONE or need == "No":
            skip = ("Tracker status: %s" % status) if status in DONE else "Not needed at this stage (Needed now? = No)"
        elif r in approved:
            skip = "Approved file already received"
        else:
            skip = ""
        for k in ks:
            out.append(dict(row=r, tab=tab, text=text, credits=creds, kind=k, policy=None, stage=str(ws.cell(r, 4).value or ""), skip=skip,
                            signer=k["signer"]))
        for p in pols:
            out.append(dict(row=r, tab=tab, text=text, credits=creds, kind=None, policy=p, stage=str(ws.cell(r, 4).value or ""), skip=skip, signer=SIGN_OWNER))
    return out, tg


# ---------- Word ----------
def _runs(p, text, bold=False):
    from docx.enum.text import WD_COLOR_INDEX
    for part in PH.split(text):
        if not part:
            continue
        r = p.add_run(part)
        r.bold = bold
        r.font.name = FONT
        if PH.fullmatch(part):
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p


def _new_doc():
    from docx import Document
    from docx.shared import Cm
    import narrative
    doc = Document()
    narrative._styles(doc)
    narrative._numbering(doc)
    for s in doc.sections:
        s.top_margin = s.bottom_margin = Cm(2.2)
        s.left_margin = s.right_margin = Cm(2.4)
    return doc


def _note(doc, text):
    from docx.shared import Pt, RGBColor
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x80, 0x40, 0x00)
    r.font.name = FONT
    p.paragraph_format.space_after = Pt(8)


def _fill(s, ctx):
    return s.format(**ctx)


def write_letter(item, ctx, path, targets=None, all_credits=None):
    import narrative
    from docx.shared import Pt
    doc = _new_doc()
    k = item["kind"]
    _note(doc, "Draft prepared by the Evidence Desk for the tracker line \"%s\" (%s, row %d). Delete this note, fill every yellow item, "
               "print on the letterhead of the %s, sign and stamp." % (item["text"][:300], item["tab"], item["row"], item["signer"].lower()))
    _runs(doc.add_paragraph(), "[[Letterhead of the %s]]" % item["signer"].lower())
    _runs(doc.add_paragraph(), "Date: [[dd Mmm yyyy]]          Ref: [[reference number]]")
    doc.add_paragraph()
    _runs(doc.add_paragraph(), "To")
    for line in _addressee(ctx["rating"], k.get("to_owner"), ctx["project"]):
        _runs(doc.add_paragraph(), line)
    doc.add_paragraph()
    subj = "Subject: %s – %s%s" % (k["title"] if k["form"] != "lease" else "Tenant lease clause", ctx["project"], (" – " + ctx["credit"]) if ctx["credit"] else "")
    _runs(doc.add_paragraph(), subj, bold=True)
    if k["form"] != "lease":
        _runs(doc.add_paragraph(), "Dear Sir / Madam,")
    if k.get("body") is None:  # generic owner declaration built from the tracker line
        _runs(doc.add_paragraph(), "We, [[owner / developer name]], declare for %s under %s, %s, that:" % (ctx["project"], ctx["rating"], ctx["credit"] or item["tab"]))
        its = items_of(item["text"])
        _runs(narrative._bullet(doc), "the measures for this credit [[are designed / have been installed]] as shown in the documents listed below, and the information in them is correct;")
        _runs(narrative._bullet(doc), "[[the specific statement the credit needs, in the terms of the requirement: %s]];" % ctx["requirement_short"])
        _runs(narrative._bullet(doc), "we will maintain these measures and inform the certifying body of any change before certification.")
        if its:
            _runs(doc.add_paragraph(), "Documents referred to:")
            for i in its:
                _runs(narrative._bullet(doc), i[0].upper() + i[1:] + ": [[document or drawing number and revision]]")
    else:
        for para in k["body"]:
            _runs(doc.add_paragraph(), _fill(para, ctx))
        if k.get("credits_list"):
            for cid, name, tgt in all_credits or []:
                _runs(narrative._bullet(doc), "%s %s%s: [[measure as designed or installed]]" % (cid, name, " (targeted Maybe)" if tgt == "Maybe" else ""))
    if k["form"] != "lease":
        doc.add_paragraph()
        _runs(doc.add_paragraph(), "Yours faithfully,")
        doc.add_paragraph()
        for line in ("[[Signature and company seal]]", "Name: [[name]]", "Designation: [[designation]]", "Organisation: [[organisation]]"):
            _runs(doc.add_paragraph(), line)
    else:
        doc.add_paragraph()
        _runs(doc.add_paragraph(), "Landlord: [[name, signature]]          Tenant: [[name, signature]]")
    for p in doc.paragraphs:
        p.paragraph_format.space_after = Pt(2)
    doc.save(path)


def write_policy(item, ctx, path):
    import narrative
    doc = _new_doc()
    name = item["policy"]
    _note(doc, "Draft prepared by the Evidence Desk for the tracker line \"%s\" (%s, row %d). The headings follow what a policy needs to show; the "
               "commitments in yellow must be written to match the credit requirement and what the owner will actually do. Delete this note before issue." % (item["text"][:300], item["tab"], item["row"]))
    _runs(doc.add_paragraph(style="Title"), "%s – %s" % (name, ctx["project"]))
    _runs(doc.add_paragraph(), "Issued by [[organisation]] on [[date]]. Version [[1.0]]. Next review: [[date]].")
    doc.add_heading("Purpose", level=1)
    _runs(narrative._bullet(doc), "This policy sets out how [[organisation]] will meet the %s requirement for %s under %s." % (name.lower(), ctx["project"], ctx["rating"]))
    _runs(narrative._bullet(doc), "Requirement as listed in the documentation tracker: %s." % ctx["requirement_short"])
    doc.add_heading("Scope", level=1)
    _runs(narrative._bullet(doc), "Applies to [[buildings, areas, occupants, staff, contractors and vendors covered]] at %s." % ctx["project"])
    doc.add_heading("Policy commitments", level=1)
    for i in range(1, 4):
        _runs(narrative._bullet(doc), "[[Commitment %d, written in the terms of the credit requirement]]" % i)
    doc.add_heading("Responsibilities", level=1)
    _runs(narrative._bullet(doc), "[[Role]] is responsible for putting this policy into practice and keeping records.")
    _runs(narrative._bullet(doc), "[[Role]] checks compliance [[frequency]] and reports to [[management]].")
    doc.add_heading("Communication and records", level=1)
    _runs(narrative._bullet(doc), "The policy is communicated through [[signage, induction, notices, tenant guidelines]].")
    _runs(narrative._bullet(doc), "Records kept: [[logs, invoices, photographs, training records]], retained for [[period]].")
    doc.add_heading("Approval", level=1)
    for line in ("[[Signature and company seal]]", "Name: [[name]]", "Designation: [[managing director / head of the organisation]]", "Date: [[date]]"):
        _runs(doc.add_paragraph(), line)
    doc.save(path)


def _safe(s, n=70):
    s = re.sub(r'[\\/:*?"<>|\n\r\t]+', " ", s)
    s = re.sub(r"\s+", " ", s).strip(" .")
    return s[:n].rstrip(" .")


def build(values_wb, wmap, out_dir, state=None, include_skipped=False):
    """Write the drafts and an index. Returns (number written, index path)."""
    os.makedirs(out_dir, exist_ok=True)
    items, tg = plan(values_wb, wmap, state)
    rating = wmap.get("title", "")
    project = wmap.get("project") or "[[project name]]"
    allc = []
    for tab, cs in wmap["credits"].items():
        for c in cs:
            parts = c.split(" ")
            cid = parts[0] if re.match(r"(EEM|WEM|MEM)\d", c) else " ".join(parts[:2])
            t = tg.get(cid, "")
            if t in ("Yes", "Maybe") or not tg:
                allc.append((cid, c[len(cid):].strip(), t))
    rows, seen, n = [], set(), 0
    for it in items:
        k = it["kind"]
        if k and k["key"] in ("common", "covering", "authorisation"):
            key = (k["key"],)
        else:
            key = (k["key"] if k else it["policy"], it["tab"], tuple(it["credits"]))
        if key in seen:
            continue
        seen.add(key)
        credit = "; ".join(it["credits"][:3]) if it["credits"] else ""
        title = k["title"] if k else it["policy"]
        fname = "%s - %s.docx" % (_safe(credit.split(";")[0] or it["tab"], 40), _safe(title, 60))
        if it["skip"] and not include_skipped:
            rows.append([fname, title, it["signer"], it["tab"], credit, it["text"], it["stage"], "Not drafted: " + it["skip"]])
            continue
        req = it["text"].split(":", 1)[1].strip() if re.match(r"^\s*[A-Z0-9 /&,.-]{2,40}:", it["text"]) else it["text"]
        ctx = dict(project=project, rating=rating, credit=credit, requirement_short=req[:400].rstrip(" ."))
        path = os.path.join(out_dir, fname)
        if k:
            write_letter(it, ctx, path, tg, allc)
        else:
            write_policy(it, ctx, path)
        n += 1
        rows.append([fname, title, it["signer"], it["tab"], credit, it["text"], it["stage"], "Drafted – fill the yellow items, then sign"])
    idx = os.path.join(out_dir, "Declarations_and_Letters_Index.xlsx")
    from workbook import _sheet
    wb = Workbook()
    wb.remove(wb.active)
    _sheet(wb, "Drafts", ["File", "Draft", "To be signed by", "Credit tab", "Credits", "Tracker line it answers", "Stage", "Status"], rows, [44, 34, 22, 16, 30, 70, 14, 34])
    wb.save(idx)
    return n, idx
