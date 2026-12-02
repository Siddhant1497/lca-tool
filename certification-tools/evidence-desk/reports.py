"""Pending and missing documents list (Excel and a Word request letter grouped by responsible party)."""
import datetime
from openpyxl import load_workbook, Workbook
from workbook import _sheet, TNR
import roles

DONE = ("Ready", "Submitted", "Not applicable")


def pending(values_wb, state):
    """Rows: responsible, tab, credits, document, stage, status, due, reason, files."""
    wb = load_workbook(values_wb, data_only=True)
    ws = wb["Document Tracker"]
    hdr = next(r for r in range(1, 30) if str(ws.cell(r, 2).value or "").strip() == "Credit tab")
    by_row = {}
    for d in state["docs"]:
        dec = d.get("decision") or {}
        for r in dec.get("rows", []):
            by_row.setdefault(r, []).append((d, dec))
    out = []
    for r in range(hdr + 1, ws.max_row + 1):
        doc = ws.cell(r, 3).value
        if not doc:
            continue
        need, status = ws.cell(r, 5).value, str(ws.cell(r, 6).value or "Not started")
        if status in DONE or need == "No":
            continue
        got = by_row.get(r, [])
        signed = [d for d, dec in got if dec.get("status") == "approved"]
        auto = [d for d, dec in got if dec.get("status") == "auto"]
        fix = [(d, dec) for d, dec in got if dec.get("status") == "needs_fix"]
        expired = [d for d, _ in got if any(f.startswith("Expired") for f in d.get("flags", []))]
        if expired:
            reason = "Certificate expired: ask for the current one"
        elif fix:
            reason = "File received but needs correction: " + "; ".join(dec.get("note") or "see review note" for _, dec in fix)
        elif auto and not signed:
            reason = "File found, awaiting senior review"
        elif signed:
            continue
        else:
            reason = "No file found in the project folder"
        due = ws.cell(r, 8).value
        out.append([roles.lead(doc, ws.cell(r, 7).value), str(ws.cell(r, 2).value or ""), "\n".join(state["map"]["credits"].get(str(ws.cell(r, 2).value), [])),
                    str(doc), str(ws.cell(r, 4).value or ""), status, due.strftime("%d %b %Y") if hasattr(due, "strftime") else str(due or ""), reason,
                    "; ".join(d["rel"] for d, _ in got)])
    data = []
    if "Data Request" in wb.sheetnames:
        dr = wb["Data Request"]
        h = next((r for r in range(1, 20) if str(dr.cell(r, 2).value or "").strip() == "Stakeholder"), None)
        if h:
            for r in range(h + 1, dr.max_row + 1):
                if dr.cell(r, 3).value and dr.cell(r, 5).value != "Yes":
                    data.append([str(dr.cell(r, 2).value or ""), str(dr.cell(r, 3).value), str(dr.cell(r, 4).value or ""), "Not yet in the workbook"])
    out.sort(key=lambda x: (x[0], x[1]))
    return out, data


WHO = {"architectural": "Architect", "landscape": "Landscape consultant", "plumbing": "Plumbing / PHE consultant", "lighting": "Electrical consultant",
       "hvac": "HVAC consultant", "datasheet": "Contractor / supplier", "invoice": "Contractor / supplier", "test_report": "Contractor / supplier",
       "certificate": "Contractor / supplier", "calculation": "Consultant who prepared the calculation", "energy_model": "Energy modeller", "policy": "Owner / developer"}


def corrections(state):
    """Missing items found by the document review, as requests to the person who issues that kind of document.
    Only current files (not older versions, not rejected) are included."""
    out = []
    for d in state["docs"]:
        if (d.get("version") or {}).get("role") == "superseded" or (d.get("decision") or {}).get("status") == "rejected":
            continue
        rv = d.get("review") or {}
        for r in rv.get("rows", []):
            if r["status"] == "Missing" and r.get("request"):
                out.append([WHO.get(rv.get("kind"), "Document author"), d["rel"], r["request"], r["credits"]])
    out.sort(key=lambda x: (x[0], x[1]))
    return out


def write(values_wb, state, xlsx, docx_path):
    rows, data = pending(values_wb, state)
    wb = Workbook()
    wb.remove(wb.active)
    _sheet(wb, "Pending Documents", ["Responsible", "Credit tab", "Credits", "Document needed", "Stage", "Tracker status", "Due", "Why it is pending", "Files found"],
           rows, [16, 16, 34, 60, 12, 16, 12, 36, 34])
    _sheet(wb, "Pending Data", ["Stakeholder", "Data item", "Used in", "Status"], data, [18, 60, 30, 22])
    fixes = corrections(state)
    _sheet(wb, "Corrections Requested", ["Who", "File", "What is missing", "Credit tabs"], fixes, [26, 44, 70, 20])
    wb.save(xlsx)
    from docx import Document
    from docx.shared import Pt
    import narrative
    doc = Document()
    narrative._styles(doc)
    narrative._numbering(doc)
    doc.add_paragraph("Pending documents and data – %s" % state["map"]["title"], style="Title")
    doc.add_paragraph("Status on %s. Please send the items below, or tell us which do not apply." % datetime.date.today().strftime("%d %b %Y"))
    groups = {}
    for r in rows:
        groups.setdefault(r[0], []).append(r)
    for who, items in groups.items():
        doc.add_heading(who, level=1)
        for r in items:
            narrative._bullet(doc, [("%s: " % r[1], None, True), (r[3], None, False), (" – %s%s" % (r[7], (", due " + r[6]) if r[6] else ""), None, False)])
    if fixes:
        doc.add_heading("Corrections requested on documents already received", level=1)
        by = {}
        for who, f, req, tabs in fixes:
            by.setdefault(who, {}).setdefault(f, []).append((req, tabs))
        for who, files in by.items():
            doc.add_heading(who, level=2)
            for f, reqs in files.items():
                narrative._bullet(doc, [(f + ": ", None, True), ("; ".join(r for r, _ in reqs), None, False)])
    if data:
        doc.add_heading("Data still needed for the calculations", level=1)
        for d in data:
            narrative._bullet(doc, [("%s: " % d[0], None, True), (d[1], None, False)])
    doc.save(docx_path)
    return len(rows), len(data)
