"""Project kick-off pack, built from the loaded rating workbook on day one.

Writes into <project>/_evidence_desk/kickoff/<date>/:
  Kickoff_Meeting_Pack.docx         – project and rating, targeted credits, how files are to be shared, each
                                      stakeholder's documents, declarations to be signed, data needed, agenda
  Kickoff_Responsibility_Matrix.xlsx – every tracker document with its lead and inputs, a by-stakeholder list,
                                      a summary, the data request and the folder structure
  <workbook>_KICKOFF.xlsx            – copy of the workbook with Responsible (and Due date, if dates are given)
                                      filled where they were blank; review it and use it as the project workbook
  Requests/Request_<stakeholder>.docx – one document request per stakeholder
  Declarations_and_Letters/          – drafts for every declaration, letter, lease clause and policy asked for
and, if asked, creates the credit folder structure inside the project folder (empty folders only, nothing moved).

Responsible parties come from the workbook's Responsible column; where it is blank they are guessed from the
document description (roles.py) and marked as proposed. Dates are only filled from the dates you give.
"""
import os, re, shutil, datetime
from openpyxl import load_workbook, Workbook
import roles, letters, narrative
from workbook import _sheet, read_map

DONE = ("Ready", "Submitted", "Not applicable")
GENERAL_FOLDER = "00_General (registration, approvals, covering letters)"
DRAWINGS_FOLDER = "90_Drawings (common sets: architecture, services, landscape)"


def _safe(s, n=60):
    s = re.sub(r'[\\/:*?"<>|\n\r\t]+', " ", str(s))
    return re.sub(r"\s+", " ", s).strip(" .")[:n].rstrip(" .")


def _cid(c):
    p = c.split(" ")
    return p[0] if re.match(r"(EEM|WEM|MEM)\d", c) else " ".join(p[:2])


def _stage_due(stage, dates):
    s = (stage or "").lower()
    if not dates:
        return None
    if any(k in s for k in ("cert", "post", "construction", "occupancy")) and "precert" not in s:
        return dates.get("final")
    return dates.get("design") or dates.get("final")


def tracker(wb_path, wmap):
    """Rows with lead and other roles, targets and credits."""
    wb = load_workbook(wb_path, data_only=True)
    ws = wb["Document Tracker"]
    hdr = next(r for r in range(1, 30) if str(ws.cell(r, 2).value or "").strip() == "Credit tab")
    tg = letters._targets(wb)
    out = []
    for r in range(hdr + 1, ws.max_row + 1):
        text = str(ws.cell(r, 3).value or "").strip()
        if not text:
            continue
        tab = str(ws.cell(r, 2).value or "General")
        creds = letters._row_credits(tab, text, wmap["credits"]) if tab in wmap["credits"] else []
        targets = {tg.get(_cid(c), "") for c in creds}
        if creds and targets == {"No"}:
            continue
        resp = ws.cell(r, 7).value
        inferred = roles.infer(text)
        given = str(resp or "").strip()
        lead = given if given and given.lower() not in ("none", "not assigned") else inferred[0]
        due = ws.cell(r, 8).value
        out.append(dict(row=r, tab=tab, text=text, stage=str(ws.cell(r, 4).value or ""), status=str(ws.cell(r, 6).value or "Not started"),
                        need=ws.cell(r, 5).value, lead=lead, proposed=not given or given.lower() in ("none", "not assigned"),
                        inputs=[x for x in inferred if x != lead][:3], credits=creds, due=due))
    data = []
    if "Data Request" in wb.sheetnames:
        dr = wb["Data Request"]
        h = next((r for r in range(1, 20) if str(dr.cell(r, 2).value or "").strip() == "Stakeholder"), None)
        if h:
            for r in range(h + 1, dr.max_row + 1):
                if dr.cell(r, 3).value:
                    data.append([str(dr.cell(r, 2).value or ""), str(dr.cell(r, 3).value), str(dr.cell(r, 4).value or "")])
    return out, tg, data


def folders(wmap, tg):
    """[(relative folder, credits)] for targeted credits (all credits when nothing is targeted yet)."""
    out = [(os.path.join("10_Submittal", GENERAL_FOLDER), "")]
    seen = set()
    cats = []
    for tab in wmap["credits"]:
        if tab.split()[0] not in cats:
            cats.append(tab.split()[0])
    for tab, cs in wmap["credits"].items():
        i = cats.index(tab.split()[0]) + 1
        for c in cs:
            cid = _cid(c)
            if tg and tg.get(cid) not in ("Yes", "Maybe"):
                continue
            if cid in seen:
                continue
            seen.add(cid)
            out.append((os.path.join("10_Submittal", "%02d %s" % (i, _safe(tab.split()[0], 30)), _safe(c, 70)), c))
    out.append((os.path.join("10_Submittal", DRAWINGS_FOLDER), ""))
    return out


def _line(r):
    """'SSP CR5: narrative ...' – credit codes, then the document without a repeated 'CR5:' prefix."""
    ids = ", ".join(_cid(c) for c in r["credits"]) or r["tab"]
    t = re.sub(r"^\s*(?:(?:MR|CR)\s*\d{1,2}(?:\s*(?:/|and|,|&)\s*(?:MR|CR)?\s*\d{1,2})*)\s*:\s*", "", r["text"]) if r["credits"] else r["text"]
    if re.match(r"^\s*((EEM|WEM|MEM)\d{2}|(IP|LT|SS|WE|EA|MR|EQ|IN|RP) [pc]\d{1,2})\b", t) and ":" in t:
        t = t.split(":", 1)[1].strip()
    return "%s: %s" % (ids, t[:1].upper() + t[1:])


def _fmt_date(d):
    return d.strftime("%d %b %Y") if hasattr(d, "strftime") else str(d or "")


def write_workbook_copy(src, dst, rows, dates):
    wb = load_workbook(src)
    ws = wb["Document Tracker"]
    n_r = n_d = 0
    for r in rows:
        c = ws.cell(r["row"], 7)
        if r["proposed"] and not c.value:
            c.value = r["lead"]
            n_r += 1
        d = ws.cell(r["row"], 8)
        due = _stage_due(r["stage"], dates)
        if due and not d.value and r["status"] not in DONE:
            d.value = due
            d.number_format = "dd mmm yyyy"
            n_d += 1
    wb.save(dst)
    return n_r, n_d


def write_matrix(path, rows, data, flist, drafts_idx):
    wb = Workbook()
    wb.remove(wb.active)
    _sheet(wb, "Matrix", ["Credit tab", "Credits", "Document", "Stage", "Lead", "Lead from", "Inputs from", "Due", "Tracker status"],
           [[r["tab"], "\n".join(r["credits"]), r["text"], r["stage"], r["lead"], "Proposed – check" if r["proposed"] else "Workbook",
             ", ".join(r["inputs"]), _fmt_date(r["due"]), r["status"]] for r in rows], [14, 30, 70, 12, 22, 14, 34, 12, 14])
    by = []
    for r in rows:
        by.append([r["lead"], "Lead", r["tab"], r["text"], r["stage"], _fmt_date(r["due"])])
        for x in r["inputs"]:
            by.append([x, "Input", r["tab"], r["text"], r["stage"], _fmt_date(r["due"])])
    by.sort(key=lambda x: (roles.ORDER.index(x[0]) if x[0] in roles.ORDER else 99, x[0], x[1] != "Lead", x[2]))
    _sheet(wb, "By Stakeholder", ["Stakeholder", "Role", "Credit tab", "Document", "Stage", "Due"], by, [24, 8, 14, 80, 12, 12])
    summ = {}
    for s, role, tab, doc, stage, due in by:
        e = summ.setdefault(s, [0, 0, 0, 0])
        e[0 if role == "Lead" else 1] += 1
        if role == "Lead":
            e[2 if re.search(r"pre|design|both", stage, re.I) else 3] += 1
    _sheet(wb, "Stakeholder Summary", ["Stakeholder", "Documents they lead", "Documents they give input to", "Lead – design / precertification", "Lead – certification / post-construction"],
           [[k] + v for k, v in sorted(summ.items(), key=lambda kv: -kv[1][0])], [26, 14, 16, 18, 20])
    _sheet(wb, "Data Request", ["Stakeholder", "Data item", "Used in"], data, [20, 70, 30])
    _sheet(wb, "Folder Structure", ["Folder", "Credit"], [[f, c] for f, c in flist], [80, 50])
    wb.save(path)


def write_requests(out_dir, rows, wmap, dates):
    os.makedirs(out_dir, exist_ok=True)
    groups = {}
    for r in rows:
        if r["status"] in DONE:
            continue
        groups.setdefault(r["lead"], []).append(r)
    made = []
    for who, items in sorted(groups.items(), key=lambda kv: roles.ORDER.index(kv[0]) if kv[0] in roles.ORDER else 99):
        doc = letters._new_doc()
        letters._note(doc, "Request prepared by the Evidence Desk from the workbook's Document Tracker. Check the list, fill the yellow items and send.")
        doc.add_paragraph("Documents requested from the %s" % who.lower(), style="Title")
        letters._runs(doc.add_paragraph(), "Project: %s. Rating: %s. Issued on [[date]] by [[consultant name]]." % (wmap.get("project") or "[[project name]]", wmap["title"]))
        letters._runs(doc.add_paragraph(), "Please send the documents below by the dates shown, in the project folder for each credit (see the folder list in the kick-off pack), "
                                           "or tell us which do not apply. Send drawings as signed PDF with the DWG, and mark revisions in the file name (R0, R1 ...).")
        stages = {}
        for r in items:
            stages.setdefault("Design / precertification" if re.search(r"pre|design|both", r["stage"], re.I) or not r["stage"] else "Construction / certification", []).append(r)
        for st in ("Design / precertification", "Construction / certification"):
            if st not in stages:
                continue
            doc.add_heading(st, level=1)
            for r in stages[st]:
                due = _fmt_date(r["due"]) or (_fmt_date(_stage_due(r["stage"], dates)) if dates else "") or "[[due date]]"
                letters._runs(narrative._bullet(doc), "%s – due %s" % (_line(r), due))
        p = os.path.join(out_dir, "Request_%s.docx" % _safe(who, 40).replace(" ", "_"))
        doc.save(p)
        made.append((who, len(items), p))
    return made


def write_pack(path, wmap, rows, tg, data, flist, drafts, dates):
    doc = letters._new_doc()
    proj = wmap.get("project") or "[[project name]]"
    letters._runs(doc.add_paragraph(style="Title"), "Kick-off pack – %s" % proj)
    letters._runs(doc.add_paragraph(), "%s. Prepared on %s from the project workbook. Yellow items are to be confirmed at the meeting." % (wmap["title"], datetime.date.today().strftime("%d %b %Y")))
    doc.add_heading("Project and rating", level=1)
    for t in ("Project: %s" % proj, "Rating: %s" % wmap["title"], "Registration number: [[registration number]]",
              "Owner / developer: [[name]]; consultant: [[name]]", "Kick-off meeting: [[date and venue]]",
              "Design / precertification submission: %s" % (_fmt_date(dates.get("design")) if dates and dates.get("design") else "[[date]]"),
              "Final / certification submission: %s" % (_fmt_date(dates.get("final")) if dates and dates.get("final") else "[[date]]")):
        letters._runs(narrative._bullet(doc), t)
    doc.add_heading("Credits targeted", level=1)
    if not tg or not any(v in ("Yes", "Maybe") for v in tg.values()):
        letters._runs(narrative._bullet(doc), "[[Targets not set yet: mark each credit Yes / Maybe / No on the Scorecard before the meeting, then build the pack again.]]")
    cats = {}
    for tab, cs in wmap["credits"].items():
        cats.setdefault(tab.split()[0], []).extend(cs)
    for cat, cs in cats.items():
        chosen = [(c, tg.get(_cid(c), "")) for c in cs if not tg or tg.get(_cid(c)) in ("Yes", "Maybe")]
        if not chosen:
            continue
        doc.add_heading("%s (%d)" % (cat, len(chosen)), level=2)
        for c, t in chosen:
            letters._runs(narrative._bullet(doc), c + (" – Maybe" if t == "Maybe" else ""))
    doc.add_heading("How documents will be shared", level=1)
    for t in ("Every document goes into the project folder under 10_Submittal, in the folder of its credit. Folder names start with the credit code (for example %s), "
              "so the Evidence Desk files each document against the right credit." % (flist[1][0].split(os.sep)[-1] if len(flist) > 1 else "SSP CR1"),
              "Project-wide items (registration, approvals, covering letters) go in %s; full drawing sets go in %s." % (GENERAL_FOLDER, DRAWINGS_FOLDER),
              "Drawings as signed PDF together with the DWG. Revisions are marked in the file name (R0, R1 ...); older revisions can stay, the desk sets them aside.",
              "Invoices, test reports and certificates as clear scans; photographs with location (geotag) switched on.",
              "The folder is reviewed [[every night / weekly]]; the pending list and corrections go to each stakeholder [[weekly]]."):
        letters._runs(narrative._bullet(doc), t)
    doc.add_heading("Responsibilities", level=1)
    groups = {}
    for r in rows:
        groups.setdefault(r["lead"], []).append(r)
    for who in sorted(groups, key=lambda w: roles.ORDER.index(w) if w in roles.ORDER else 99):
        items = groups[who]
        doc.add_heading("%s (%d)" % (who, len(items)), level=2)
        for r in items:
            letters._runs(narrative._bullet(doc), "%s (stage: %s%s)" % (_line(r), r["stage"] or "not set", "; lead proposed, please confirm" if r["proposed"] else ""))
    if drafts:
        doc.add_heading("Declarations, letters and policies to be signed", level=1)
        for f, title, signer in drafts:
            letters._runs(narrative._bullet(doc), "%s – %s (draft: Declarations_and_Letters/%s)" % (title, signer, f))
    if data:
        doc.add_heading("Data needed for the calculations", level=1)
        for s, item, used in data:
            letters._runs(narrative._bullet(doc), "%s: %s%s" % (s or "[[who]]", item, (" – used in " + used) if used else ""))
    doc.add_heading("Meeting agenda", level=1)
    for t in ("Introductions, roles and single points of contact for each stakeholder",
              "Rating, registration and the credits targeted; credits still Maybe and what decides them",
              "Mandatory requirements and how each will be met",
              "Document list by stakeholder, folder structure and naming",
              "Declarations and policies the owner has to sign",
              "Dates: design / precertification and final submissions, site visits and photographs",
              "Next review date and how pending items will be followed up"):
        letters._runs(narrative._bullet(doc), t)
    doc.add_heading("Decisions and actions from the meeting", level=1)
    for _ in range(3):
        letters._runs(narrative._bullet(doc), "[[Action]] – [[who]] – [[by when]]")
    doc.save(path)


def build(wb_path, project_folder, dates=None, make_folders=False, out_root=None):
    """dates: {'design': date, 'final': date} (either may be missing). Returns a summary dict."""
    dates = {k: v for k, v in (dates or {}).items() if v}
    wmap = read_map(wb_path)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    out = os.path.join(out_root or os.path.join(project_folder, "_evidence_desk", "kickoff"), stamp)
    os.makedirs(out, exist_ok=True)
    rows, tg, data = tracker(wb_path, wmap)
    flist = folders(wmap, tg)
    n_letters, idx = letters.build(wb_path, wmap, os.path.join(out, "Declarations_and_Letters"))
    drafts = []
    ws = load_workbook(idx)["Drafts"]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] and str(r[7] or "").startswith("Drafted"):
            drafts.append((r[0], r[1], r[2]))
    stem = os.path.splitext(os.path.basename(wb_path))[0]
    wcopy = os.path.join(out, "%s_KICKOFF.xlsx" % stem)
    n_resp, n_due = write_workbook_copy(wb_path, wcopy, rows, dates)
    write_matrix(os.path.join(out, "Kickoff_Responsibility_Matrix.xlsx"), rows, data, flist, idx)
    reqs = write_requests(os.path.join(out, "Requests"), rows, wmap, dates)
    write_pack(os.path.join(out, "Kickoff_Meeting_Pack.docx"), wmap, rows, tg, data, flist, drafts, dates)
    created = 0
    if make_folders:
        for f, _ in flist:
            p = os.path.join(project_folder, f)
            if not os.path.isdir(p):
                os.makedirs(p)
                created += 1
    return {"folder": out, "documents": len(rows), "stakeholders": len({r["lead"] for r in rows}), "requests": len(reqs),
            "letters": n_letters, "responsible_filled": n_resp, "due_filled": n_due, "folders_created": created, "folders_planned": len(flist),
            "workbook_copy": wcopy}
