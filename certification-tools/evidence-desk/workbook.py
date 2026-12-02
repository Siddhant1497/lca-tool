"""Read the credit map out of an IGBC, LEED or EDGE workbook, and write approved evidence back.

The map comes from the workbook itself, so any of the six ratings works:
  Document Tracker  -> every document line for every credit tab
  Name Index        -> every named input cell with its label and sheet
  Scorecard         -> credit IDs and names for each tab
The original workbook is never changed; the reviewed copy is saved under a new name.
"""
import os, re, datetime
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import range_boundaries, get_column_letter

NON_INPUT_SHEETS = {"Name Index", "Lists", "Guideline Values", "GV Original", "Verification", "Scorecard", "Dashboard",
                    "Review Checks", "Next Points", "Narrative Drafts", "README", "Guideline Log", "Document Tracker", "Data Request"}
DT_STATUSES = ["Not started", "Requested", "Received – under review", "Ready", "Submitted", "Not applicable"]


def _cell_of(wb, name):
    if name.startswith("@"):
        sh, ref = name[1:].rsplit("!", 1)
        return (wb[sh], ref) if sh in wb.sheetnames else (None, None)
    dn = wb.defined_names.get(name)
    if dn is None:
        return None, None
    m = re.match(r"^'?(.*?)'?!\$?([A-Z]+)\$?(\d+)$", dn.attr_text)
    if not m or m.group(1) not in wb.sheetnames:
        return None, None
    return wb[m.group(1)], "%s%s" % (m.group(2), m.group(3))


def _named_list(wb, f):
    f = f.lstrip("=")
    dn = wb.defined_names.get(f)
    txt = dn.attr_text if dn is not None else f
    m = re.match(r"^'?(.*?)'?!\$?([A-Z]+)\$?(\d+):\$?([A-Z]+)\$?(\d+)$", txt)
    if not m or m.group(1) not in wb.sheetnames:
        return []
    ws = wb[m.group(1)]
    c1, r1, c2, r2 = range_boundaries("%s%s:%s%s" % m.groups()[1:])
    return [str(ws.cell(r, c).value) for r in range(r1, r2 + 1) for c in range(c1, c2 + 1) if ws.cell(r, c).value not in (None, "")]


def _list_options(ws, wb):
    opts = {}
    for dv in ws.data_validations.dataValidation:
        f = (dv.formula1 or "").strip()
        if dv.type != "list" or not f:
            continue
        vals = [v.strip() for v in f.strip('"').split(",")] if f.startswith('"') else _named_list(wb, f)
        if not vals:
            continue
        for rng in str(dv.sqref).split():
            c1, r1, c2, r2 = range_boundaries(rng)
            if (r2 - r1 + 1) * (c2 - c1 + 1) > 5000:
                continue
            for r in range(r1, r2 + 1):
                for c in range(c1, c2 + 1):
                    opts[(ws.title, "%s%d" % (get_column_letter(c), r))] = vals
    return opts


def read_map(path):
    wb = load_workbook(path)
    title = ""
    if "Scorecard" in wb.sheetnames:
        sc = wb["Scorecard"]
        t = next((str(c.value) for row in sc.iter_rows(max_row=3) for c in row if isinstance(c.value, str) and ("IGBC" in c.value or "–" in c.value)), "")
        title = t.split("–", 1)[-1].strip() if "–" in t else t
    # Document Tracker
    rows = []
    ws = wb["Document Tracker"]
    hdr = next(r for r in range(1, 30) if str(ws.cell(r, 2).value or "").strip() == "Credit tab")
    for r in range(hdr + 1, ws.max_row + 1):
        tab, doc = ws.cell(r, 2).value, ws.cell(r, 3).value
        if not doc:
            continue
        rows.append({"row": r, "tab": str(tab or "General"), "doc": str(doc), "stage": str(ws.cell(r, 4).value or ""),
                     "status": str(ws.cell(r, 6).value or ""), "ref": str(ws.cell(r, 9).value or "")})
    # Scorecard credits by tab
    credits = {}
    if "Scorecard" in wb.sheetnames:
        sc = wb["Scorecard"]
        for r in range(1, sc.max_row + 1):
            cid, cname = sc.cell(r, 2).value, sc.cell(r, 3).value
            if not cid or not cname or not re.match(r"^([A-Z&]+ ?(MR|CR|IP|ID)|(IP|LT|SS|WE|EA|MR|EQ|IN|RP) [pc]\d{1,2}$|(EEM|WEM|MEM)\d{2}$)", str(cid)):
                continue
            tab = None
            for c in range(4, sc.max_column + 1):
                m = re.search(r'DT_TAB,"([^"]+)"', str(sc.cell(r, c).value or ""))
                if m:
                    tab = m.group(1)
                    break
            credits.setdefault(tab or "?", []).append("%s %s" % (cid, cname))
    # Name Index -> input cells
    names = []
    if "Name Index" in wb.sheetnames:
        ni = wb["Name Index"]
        h = None
        for r in range(1, 12):
            for c in range(1, 5):
                if str(ni.cell(r, c).value or "").strip() == "Name":
                    h = (r, c)
                    break
            if h:
                break
        opts = {}
        for s in wb.worksheets:
            if s.title not in NON_INPUT_SHEETS:
                opts.update(_list_options(s, wb))
        if h:
            for r in range(h[0] + 1, ni.max_row + 1):
                n, lab, sh = ni.cell(r, h[1]).value, ni.cell(r, h[1] + 1).value, ni.cell(r, h[1] + 2).value
                if not n:
                    continue
                cws, ref = _cell_of(wb, n)
                if cws is None or cws.title in NON_INPUT_SHEETS:
                    continue
                v = cws[ref].value
                if isinstance(v, str) and v.startswith("="):
                    continue
                names.append({"name": n, "label": str(lab or n), "sheet": cws.title, "cell": ref, "current": "" if v is None else str(v),
                              "pct": "%" in (cws[ref].number_format or ""), "options": opts.get((cws.title, ref), [])})
    # labelled input cells that have no defined name: column C unlocked, label in column B
    named = {(n["sheet"], n["cell"]) for n in names}
    for s in wb.worksheets:
        if s.title in NON_INPUT_SHEETS or not s.protection.sheet:
            continue
        for r in range(1, s.max_row + 1):
            c = s.cell(r, 3)
            lab = s.cell(r, 2).value
            if c.protection.locked is not False or not isinstance(lab, str) or not lab.strip() or (s.title, c.coordinate) in named:
                continue
            if isinstance(c.value, str) and c.value.startswith("="):
                continue
            unit = s.cell(r, 4).value if isinstance(s.cell(r, 4).value, str) and len(str(s.cell(r, 4).value)) < 25 and s.cell(r, 4).protection.locked is not False else ""
            names.append({"name": "@%s!%s" % (s.title, c.coordinate), "label": lab.strip()[:140] + (" (%s)" % unit if unit else ""), "sheet": s.title, "cell": c.coordinate,
                          "current": "" if c.value is None else str(c.value), "pct": "%" in (c.number_format or ""), "options": opts.get((s.title, c.coordinate), [])})
    tabs = []
    for r in rows:
        if r["tab"] not in tabs:
            tabs.append(r["tab"])
    pn_ws, pn_ref = _cell_of(wb, "Proj_Name")
    sa_ws, sa_ref = _cell_of(wb, "Site_Area")
    project = pn_ws[pn_ref].value if pn_ws is not None else ""
    site_area = sa_ws[sa_ref].value if sa_ws is not None else None
    return {"title": title or os.path.basename(path), "rows": rows, "tabs": tabs, "credits": credits, "names": names,
            "project": "" if (project is None or str(project).startswith("=")) else str(project),
            "site_area": site_area if isinstance(site_area, (int, float)) else None}


# ---------- export ----------
TNR = "Times New Roman"
HFILL = PatternFill("solid", fgColor="DCEFE3")
THIN = Side(style="thin", color="B7C9BD")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def _coerce(val, cellinfo):
    s = str(val).strip()
    if s == "":
        return None
    try:
        x = float(s.replace(",", ""))
    except ValueError:
        try:
            return datetime.date.fromisoformat(s)
        except ValueError:
            return s
    if cellinfo.get("pct") and x > 1:
        x = x / 100.0
    return int(x) if x.is_integer() and "." not in s else x


def write_reviewed(src, out, docs, names, root, blocked=None, get_text=None, mat_totals=()):
    """Apply approved decisions to a copy of the workbook. Returns a log list."""
    wb = load_workbook(src)
    ws = wb["Document Tracker"]
    by_name = {n["name"]: n for n in names}
    log = []
    today = datetime.date.today().isoformat()
    touched = {}
    # a target that gets two different accepted values is left alone and reported
    seen = {}
    for d in docs:
        if (d.get("decision") or {}).get("status") in ("approved", "needs_fix"):
            for f in d["decision"].get("fields", []):
                if f.get("accept") and f.get("target"):
                    seen.setdefault(f["target"], set()).add(str(f.get("value")).strip())
    clash = {t for t, v in seen.items() if len(v) > 1}
    for t in clash:
        log.append(("Skipped", t, "Different values accepted from different places (%s); enter the right one by hand" % ", ".join(sorted(seen[t]))))
    for d in docs:
        dec = d.get("decision") or {}
        if dec.get("status") not in ("approved", "needs_fix", "auto"):
            continue
        if (d.get("version") or {}).get("role") == "superseded":
            log.append(("Skipped", d["rel"], "Older version: superseded by %s, so nothing from it is written" % d["version"].get("by", "")))
            continue
        st = dec.get("dt_status") or ("Ready" if dec["status"] == "approved" else "Received – under review")
        if dec["status"] == "auto":
            st = "Received – under review"
        if not dec.get("dt_status") and any(fl.startswith("Expired") for fl in d.get("flags", [])):
            st = "Received – under review"
            log.append(("Tracker", d["rel"], "Certificate has expired, so its tracker line is not set to Ready"))
        for r in dec.get("rows", []):
            touched.setdefault(r, {"refs": [], "status": []})
            touched[r]["refs"].append(d["rel"])
            touched[r]["status"].append(st)
        for f in dec.get("fields", []):
            if not f.get("accept") or not f.get("target"):
                continue
            info = by_name.get(f["target"])
            if not info or f["target"] in clash:
                continue
            if blocked and f["target"] in blocked and dec["status"] == "auto":
                log.append(("Skipped", f["target"], "Not written automatically: %s. Approve the file yourself to write it." % blocked[f["target"]]))
                continue
            cws, ref = _cell_of(wb, f["target"])
            cur = cws[ref].value
            if isinstance(cur, str) and cur.startswith("="):
                log.append(("Skipped", f["target"], "Cell holds a formula; not overwritten"))
                continue
            v = _coerce(f.get("value"), info)
            if info.get("options") and str(v) not in info["options"]:
                log.append(("Skipped", f["target"], "'%s' is not one of the allowed entries (%s)" % (v, ", ".join(info["options"]))))
                continue
            cws[ref].value = v
            log.append(("Written", f["target"], "%s = %s (from %s)" % (info["label"], v, d["rel"])))
    rank = {s: i for i, s in enumerate(["Not started", "Requested", "Received – under review", "Ready", "Submitted"])}
    for r, t in touched.items():
        cur = str(ws.cell(r, 6).value or "")
        # one tracker line can hold several files: it is only Ready when every approved file is Ready
        new = cur if cur in ("Submitted", "Not applicable") else min(t["status"], key=lambda s: rank.get(s, 0))
        ws.cell(r, 6).value = new
        old = str(ws.cell(r, 9).value or "")
        refs = [x for x in t["refs"] if x not in old]
        ws.cell(r, 9).value = "; ".join([x for x in [old] + refs if x])[:1500]
        rem = str(ws.cell(r, 10).value or "")
        tag = "Evidence Desk %s" % today
        if tag not in rem:
            ws.cell(r, 10).value = (rem + "; " if rem else "") + tag
        log.append(("Tracker", "row %d" % r, "%s | %d file(s)" % (new, len(t["refs"]))))
    if get_text is not None:
        import grids
        opts = {}
        for s_ in wb.worksheets:
            if s_.title not in NON_INPUT_SHEETS:
                opts.update(_list_options(s_, wb))
        grids.fill(wb, docs, get_text, opts, mat_totals, log)
    wb.calculation.fullCalcOnLoad = True
    wb.save(out)
    return log


def _sheet(wb, title, headers, rows, widths):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for c in ws[1]:
        c.font = Font(name=TNR, size=12, bold=True)
        c.fill = HFILL
        c.alignment = Alignment(wrap_text=True, vertical="top")
        c.border = BOX
    for r in rows:
        ws.append(list(r))
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name=TNR, size=11)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = BOX
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


def write_register(out, state, gaps, log, extra=()):
    from rules import DOC_TYPES
    wb = Workbook()
    wb.remove(wb.active)
    rows_by = {r["row"]: r for r in state["map"]["rows"]}
    docs = []
    for d in state["docs"]:
        dec = d.get("decision") or {}
        t = dec.get("type") or d.get("type")
        lines = "\n".join("%s | %s" % (rows_by[r]["tab"], rows_by[r]["doc"][:90]) for r in dec.get("rows", d.get("proposed_rows", [])) if r in rows_by)
        docs.append([d["rel"], DOC_TYPES.get(t, ("",))[0], {"approved": "Approved", "needs_fix": "Accepted – needs fix", "rejected": "Rejected", "auto": "Auto – pending senior review"}.get(dec.get("status"), "Not reviewed"),
                     lines, d.get("valid_until") or "", "; ".join(d.get("flags", [])), dec.get("note", ""), d.get("summary", "")])
    _sheet(wb, "Documents", ["File", "Document type", "Review decision", "Credit tab | tracker line", "Valid until", "Flags", "Reviewer note", "Summary"],
           docs, [38, 26, 18, 60, 13, 40, 30, 50])
    vals = []
    nm = {n["name"]: n for n in state["map"]["names"]}
    for d in state["docs"]:
        dec = d.get("decision") or {}
        flds = dec.get("fields") if dec.get("status") in ("approved", "needs_fix", "auto") else d.get("fields", [])
        for f in flds or []:
            tgt = f.get("target") or ""
            vals.append([d["rel"], f.get("label", ""), f.get("value", ""), f.get("unit", ""), f.get("source", ""), f.get("quote", "")[:250],
                         tgt, nm.get(tgt, {}).get("label", ""), nm.get(tgt, {}).get("sheet", ""), "Yes" if f.get("accept") else "No"])
    _sheet(wb, "Extracted Values", ["File", "Field", "Value", "Unit", "Found by", "Text in the document", "Workbook input (name)", "Input label", "Sheet", "Accepted"],
           vals, [34, 20, 14, 9, 11, 60, 18, 36, 18, 10])
    _sheet(wb, "Gaps & Flags", ["Type", "Credit tab", "Item", "Detail"], gaps, [22, 18, 60, 60])
    cov = []
    for tab in state["map"]["tabs"]:
        lines = [r for r in state["map"]["rows"] if r["tab"] == tab]
        got = [r for r in lines if any(r["row"] in ((d.get("decision") or {}).get("rows", [])) and (d.get("decision") or {}).get("status") in ("approved", "needs_fix", "auto") for d in state["docs"])]
        cov.append([tab, "\n".join(state["map"]["credits"].get(tab, [])), len(lines), len(got), len(lines) - len(got)])
    _sheet(wb, "Credit Coverage", ["Credit tab", "Credits on this tab", "Tracker lines", "Lines with approved evidence", "Lines still open"], cov, [18, 50, 12, 16, 14])
    for title, hdr, rows, widths in extra:
        _sheet(wb, title, hdr, rows, widths)
    _sheet(wb, "Write Log", ["Action", "Target", "Detail"], log, [12, 22, 90])
    ws = wb.create_sheet("About", 0)
    info = [("IGBC Evidence Register", ""), ("Project folder", state["folder"]), ("Workbook", state["workbook"]), ("Rating", state["map"]["title"]),
            ("Generated", datetime.datetime.now().strftime("%Y-%m-%d %H:%M")), ("Documents scanned", len(state["docs"])),
            ("Approved / auto pending review / needs fix / rejected", "%d / %d / %d / %d" % tuple(sum(1 for d in state["docs"] if (d.get("decision") or {}).get("status") == s) for s in ("approved", "auto", "needs_fix", "rejected"))),
            ("Note", "Values were proposed by keyword rules or the local model and written to the workbook only when the reviewer accepted them. Check every figure against the source document before submission.")]
    for i, (a, b) in enumerate(info, 1):
        ws.cell(i, 1, a).font = Font(name=TNR, size=16 if i == 1 else 12, bold=True)
        ws.cell(i, 2, b).font = Font(name=TNR, size=12)
        ws.cell(i, 2).alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 100
    wb.save(out)
