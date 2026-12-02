"""Short outputs for people, built on every export:

  Morning_Summary.html        – what changed since the last run: new files, matches waiting for sign-off, newly
                                overdue documents, queries due, drawing changes, points. Also saved as
                                _evidence_desk/MORNING_SUMMARY.html so the desk can show it.
  Client_Status_Report.docx   – one weekly page for the client: status, points by category, documents by consultant,
                                what is needed from each team, next steps.
  Query_Responses_DRAFT.docx  – a draft reply to every open IGBC / GBCI query in the workbook, with the evidence
                                on file for that credit. Project facts stay as [[placeholders]] until confirmed.

Also: narrative_fit() checks that a narrative placed under a credit is about that credit.
"""
import os, re, json, html, datetime
from collections import Counter
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
DONE = ("Ready", "Submitted", "Not applicable")
STOP = set("""the and for with that this from are was were will shall have has been into than then they their there these those which while where when
what each other more most such only also not all any can may per its our your within under over about above below between using used use project
building buildings credit credits point points requirement requirements document documents narrative provide provided show shown including include
total area areas case option options minimum maximum least more than igbc leed edge rating system version stage""".split())


SHORT = {"ev", "pv", "wc", "ac", "ach", "co2", "sri", "voc", "lpd", "wwr", "stp", "rwh", "owc", "dg"}


def _words(t):
    return [w for w in re.findall(r"[a-z][a-z0-9\-]{1,}", str(t).lower()) if (len(w) > 2 or w in SHORT) and w not in STOP]


# ---------- narrative fit ----------
def credit_profiles(wmap):
    """{credit id: Counter of words} from the narrative content and the tracker lines of the credit's tab."""
    import narrative, rules
    prof = {}
    try:
        with open(os.path.join(HERE, "narratives", narrative.rating_key(wmap["title"]) + ".json"), encoding="utf-8") as f:
            secs = json.load(f)
        for s in secs:
            for c in s.get("credits", []):
                txt = " ".join([c.get("name", ""), c.get("intent", "")] + c.get("approach", []) + c.get("evidence", []))
                prof[c["id"].upper()] = Counter(_words(re.sub(r"\{\{[^}]*\}\}|\[\[[^\]]*\]\]", " ", txt)))
    except (OSError, ValueError):
        pass
    idx, names = rules.credit_index(wmap)
    for cid, nm in names.items():
        prof.setdefault(cid, Counter()).update(_words(nm) * 3)
    return prof


def narrative_fit(docs, text_of, wmap):
    """[(rel, placed under, looks like, detail)] for narratives whose text matches another credit clearly better."""
    prof = credit_profiles(wmap)
    out = []
    for d in docs:
        if (d.get("type") != "narrative") or not d.get("folder_credit"):
            continue
        words = Counter(_words(text_of(d)))
        if sum(words.values()) < 8:
            continue

        def score(cid):
            p = prof.get(cid.upper())
            if not p:
                return 0.0
            return sum(min(words[w], 3) for w in p) / (len(p) ** 0.5)
        placed = d["folder_credit"][0]
        sp = score(placed)
        ranked = sorted(prof, key=score, reverse=True)
        best, sb = ranked[0], score(ranked[0])
        if best.upper() != placed.upper() and sb >= 0.3 and sb >= 2.0 * max(sp, 0.05):
            alts = [c for c in ranked[:3] if c.upper() != placed.upper() and score(c) >= sb * 0.6]
            out.append((d["rel"], placed, best, "The text reads like %s rather than %s (match %.2f against %.2f). Check that the right narrative is in this folder." %
                        (" / ".join(alts), placed, sb, sp)))
    return out


# ---------- workbook values ----------
def _val(wb, name):
    import narrative
    try:
        return narrative._resolve(wb, name)
    except Exception:
        return None


def _dash(wb):
    """Label -> value pairs from the Dashboard sheet (values workbook)."""
    out, cats = {}, []
    if "Dashboard" not in wb.sheetnames:
        return out, cats
    ws = wb["Dashboard"]
    in_cat = False
    for row in ws.iter_rows(min_row=1, max_row=60, values_only=True):
        v = [x for x in row if x is not None]
        if not v:
            continue
        if v[0] == "Category":
            in_cat = True
            continue
        if in_cat:
            if isinstance(v[0], str) and len(v) >= 4 and all(isinstance(x, (int, float)) for x in v[1:4]):
                cats.append(v[:5])
                continue
            in_cat = False
        if isinstance(v[0], str) and len(v) >= 2 and len(v[0]) < 60:
            out[v[0]] = v[1]
    return out, cats


def _fmt(v):
    if isinstance(v, float):
        return ("%.0f%%" % (v * 100)) if 0 < v <= 1 else ("%.1f" % v)
    if hasattr(v, "strftime"):
        return v.strftime("%d %b %Y")
    return "" if v is None else str(v)


def overdue_rows(values_wb):
    wb = load_workbook(values_wb, data_only=True)
    ws = wb["Document Tracker"]
    hdr = next(r for r in range(1, 30) if str(ws.cell(r, 2).value or "").strip() == "Credit tab")
    today = datetime.date.today()
    out = []
    for r in range(hdr + 1, ws.max_row + 1):
        doc, due, st = ws.cell(r, 3).value, ws.cell(r, 8).value, str(ws.cell(r, 6).value or "")
        if not doc or st in DONE or not hasattr(due, "strftime"):
            continue
        dd = due.date() if hasattr(due, "date") else due
        if dd < today:
            out.append((r, str(ws.cell(r, 2).value or ""), str(doc), dd))
    return out


def open_queries(values_wb):
    """Rows of the IGBC Queries sheet that are not submitted or closed."""
    wb = load_workbook(values_wb, data_only=True)
    if "IGBC Queries" not in wb.sheetnames:
        return []
    ws = wb["IGBC Queries"]
    hdr = None
    for r in range(1, 30):
        vals = [str(c.value or "").strip() for c in ws[r]]
        if "Query no." in vals and "Credit" in vals:
            hdr = (r, {v: i + 1 for i, v in enumerate(vals) if v})
            break
    if not hdr:
        return []
    r0, col = hdr
    out = []
    for r in range(r0 + 1, ws.max_row + 1):
        g = lambda k: ws.cell(r, col[k]).value if k in col else None
        comment = g("Reviewer comment (paste)")
        st = str(g("Status") or "Open")
        if not comment or st.startswith(("Submitted", "Closed")):
            continue
        out.append({"row": r, "no": g("Query no.") or "", "credit": str(g("Credit") or ""), "comment": str(comment), "response": str(g("Our response (key facts)") or ""),
                    "docs": str(g("New / revised documents") or ""), "status": st, "due": g("Due"), "round": g("Round") or ""})
    return out


# ---------- query replies ----------
def query_replies(values_wb, state, out_path):
    qs = open_queries(values_wb)
    if not qs:
        return 0
    import narrative, letters, rules
    wb = load_workbook(values_wb, data_only=True)
    stat = dict(zip(narrative._range(wb, "SC_ID"), narrative._range(wb, "SC_STAT"))) if wb.defined_names.get("SC_STAT") is not None else {}
    idx, names = rules.credit_index(state["map"])
    rows = {r["row"]: r for r in state["map"]["rows"]}
    doc = letters._new_doc()
    letters._note(doc, "Draft replies prepared by the Evidence Desk from the IGBC Queries sheet and the files on record. Every yellow item is a project fact "
                       "to confirm before sending. Answer only what was asked; delete any line that does not apply.")
    doc.add_paragraph("Responses to reviewer comments – %s" % (state["map"].get("project") or "[[project name]]"), style="Title")
    for q in qs:
        cid = q["credit"].upper()
        tab = idx.get(cid, "")
        doc.add_heading("%s%s – %s" % (("Comment %s on " % q["no"]) if q["no"] else "", q["credit"], names.get(cid, "")), level=1)
        p = doc.add_paragraph()
        r_ = p.add_run("Reviewer comment: ")
        r_.bold = True
        p.add_run(q["comment"])
        files = []
        for d in state["docs"]:
            dec = d.get("decision") or {}
            if dec.get("status") not in ("approved", "auto") or (d.get("version") or {}).get("role") == "superseded":
                continue
            if any(rows.get(x, {}).get("tab") == tab for x in dec.get("rows", [])) or cid in [c.upper() for c in d.get("folder_credit") or []]:
                files.append((d["rel"], "signed off" if dec["status"] == "approved" else "pending senior review"))
        pend = [r["doc"] for r in state["map"]["rows"] if r["tab"] == tab and r["status"] not in DONE]
        letters._runs(doc.add_paragraph(style=None), "Response: " + (q["response"] if q["response"] and q["response"] != "None" else
                      "[[State whether the information was already submitted (document and page) or what is new, in the terms of the comment.]]"))
        if files:
            letters._runs(doc.add_paragraph(), "Documents on record for this credit (name the ones that answer the comment):")
            for f, s in files[:12]:
                letters._runs(narrative._bullet(doc), "%s (%s) – [[what it shows, page / sheet]]" % (os.path.basename(f), s))
        else:
            letters._runs(doc.add_paragraph(), "No file is on record for this credit yet. [[Name the new or revised document submitted with this response.]]")
        if q["docs"] and q["docs"] != "None":
            letters._runs(doc.add_paragraph(), "New / revised documents listed in the tracker: " + q["docs"])
        if pend:
            letters._runs(doc.add_paragraph(), "Still open in the Document Tracker for this tab (check whether the comment needs one of these):")
            for x in pend[:6]:
                letters._runs(narrative._bullet(doc), x)
        st = stat.get(q["credit"]) or stat.get(cid)
        letters._runs(doc.add_paragraph(), "Result: " + (("the calculation workbook shows '%s' for this credit; [[state the figure against the threshold]]." % st) if st else
                                                          "[[state the result against the threshold, with the figure from the calculation workbook]]."))
    doc.save(out_path)
    return len(qs)


# ---------- client report ----------
def client_report(values_wb, state, pending_rows, drawing_counts, out_path):
    import narrative, letters
    from docx.shared import Pt
    wb = load_workbook(values_wb, data_only=True)
    d, cats = _dash(wb)
    proj = state["map"].get("project") or "[[project name]]"
    doc = letters._new_doc()
    doc.add_paragraph("Project status – %s" % proj, style="Title")
    letters._runs(doc.add_paragraph(), "%s. Status on %s. [[Prepared by / for]]" % (state["map"]["title"], datetime.date.today().strftime("%d %b %Y")))
    doc.add_heading("Where the project stands", level=1)
    keys = ["Stage", "Claimed points (Yes credits)", "Certification level on claimed points", "Potential points (with Maybe credits)", "Points needed for the next level",
            "Mandatory requirements", "Documentation progress (this stage)", "Open IGBC queries / overdue"]
    shown = 0
    for k in keys:
        if k in d and d[k] not in (None, ""):
            letters._runs(narrative._bullet(doc), "%s: %s" % (k, _fmt(d[k])))
            shown += 1
    if not shown:
        tp, cl = _val(wb, "Total_Points"), _val(wb, "Cert_Level")
        letters._runs(narrative._bullet(doc), "Points claimed: %s; level: %s" % (_fmt(tp) or "[[open the reviewed workbook in Excel]]", _fmt(cl) or "[[level]]"))
    if cats:
        doc.add_heading("Points by category", level=1)
        t = doc.add_table(rows=1, cols=4)
        t.style = "Table Grid"
        for i, h in enumerate(("Category", "Available", "Claimed", "Potential")):
            t.rows[0].cells[i].text = h
        for c in cats:
            cells = t.add_row().cells
            for i in range(4):
                cells[i].text = _fmt(c[i]) if i else str(c[0])
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.name = "Times New Roman"
                        r.font.size = Pt(11)
                        r.bold = row is t.rows[0]
    doc.add_heading("Documents by consultant", level=1)
    rec = Counter()
    for x in state["docs"]:
        dec = x.get("decision") or {}
        if dec.get("status") in ("approved", "auto") and (x.get("version") or {}).get("role") != "superseded":
            rec["received"] += 1
    by = Counter(r[0] for r in pending_rows)
    letters._runs(narrative._bullet(doc), "%d document(s) received and matched to credits; %d still pending." % (rec["received"], len(pending_rows)))
    for who, n in by.most_common():
        letters._runs(narrative._bullet(doc), "%s: %d pending" % (who, n))
    if drawing_counts:
        letters._runs(narrative._bullet(doc), "Drawings: %d change(s) requested from the design team; %d item(s) marked by us without needing revised drawings." % drawing_counts)
    doc.add_heading("Needed from your team", level=1)
    groups = {}
    for r in pending_rows:
        groups.setdefault(r[0], []).append(r)
    for who, items in groups.items():
        doc.add_heading(who, level=2)
        for r in items[:5]:
            letters._runs(narrative._bullet(doc), "%s: %s%s" % (r[1], r[3][:160], (" – due " + r[6]) if r[6] else ""))
        if len(items) > 5:
            letters._runs(narrative._bullet(doc), "and %d more in the attached pending list" % (len(items) - 5))
    doc.add_heading("Next steps", level=1)
    for t_ in ("[[Next submission and its date]]", "[[Decisions needed from the client]]", "[[Next site visit / review meeting]]"):
        letters._runs(narrative._bullet(doc), t_)
    doc.save(out_path)


# ---------- morning summary ----------
def morning_summary(values_wb, state, workdir, out_dir, extra):
    """extra: dict(pending=int, letters=int, drawing_author=int, drawing_mine=int, narrative_issues=[...], gaps=[...])."""
    snap_path = os.path.join(workdir, "last_summary.json")
    try:
        with open(snap_path, encoding="utf-8") as f:
            prev = json.load(f)
    except (OSError, ValueError):
        prev = {}
    wb = load_workbook(values_wb, data_only=True)
    d, _ = _dash(wb)
    pts, lvl = d.get("Claimed points (Yes credits)", _val(wb, "Total_Points")), d.get("Certification level on claimed points", _val(wb, "Cert_Level"))
    docs = [x for x in state["docs"] if (x.get("version") or {}).get("role") != "superseded"]
    seen = set(prev.get("ids", []))
    new = [x for x in docs if x["id"] not in seen] if prev else []
    auto = [x for x in docs if (x.get("decision") or {}).get("status") == "auto"]
    od = overdue_rows(values_wb)
    od_new = [o for o in od if str(o[0]) not in set(map(str, prev.get("overdue", [])))] if prev else od
    qs = open_queries(values_wb)
    qdue = [q for q in qs if hasattr(q["due"], "strftime") and (q["due"].date() if hasattr(q["due"], "date") else q["due"]) <= datetime.date.today() + datetime.timedelta(days=3)]
    esc = html.escape
    since = prev.get("at", "")

    def ul(items):
        return "<ul>" + "".join("<li>%s</li>" % i for i in items) + "</ul>" if items else "<p class='mut'>Nothing.</p>"
    parts = ["<h1>Morning summary – %s</h1><p class='mut'>%s · %s%s</p>" % (esc(state["map"].get("project") or state["map"]["title"]), esc(state["map"]["title"]),
             datetime.datetime.now().strftime("%d %b %Y %H:%M"), (" · changes since " + esc(since)) if since else " · first run")]
    tiles = [("Points claimed", "%s%s" % (_fmt(pts) or "–", (" (" + _fmt(lvl) + ")") if lvl else "")), ("New files", len(new) if prev else "first run"), ("Waiting for your sign-off", len(auto)),
             ("Documents overdue", len(od)), ("Queries due in 3 days", len(qdue)), ("Drawing changes to request", extra.get("drawing_author", 0))]
    if prev and prev.get("points") not in (None, pts):
        tiles[0] = ("Points claimed", "%s (was %s)" % (_fmt(pts), _fmt(prev.get("points"))))
    parts.append("<div class='tiles'>" + "".join("<div class='tile'><div class='n'>%s</div><div>%s</div></div>" % (esc(str(v)), esc(k)) for k, v in tiles) + "</div>")
    parts.append("<h2>1. New since last run</h2>" + ul(["%s – %s" % (esc(x["rel"]), esc(((x.get("decision") or {}).get("status") or "not matched").replace("auto", "matched automatically")))
                                                          for x in new[:40]]))
    parts.append("<h2>2. Waiting for your sign-off</h2>" + ul(["%s – %s" % (esc(x["rel"]), esc(", ".join(sorted({r["tab"] for r in state["map"]["rows"] if r["row"] in (x.get("decision") or {}).get("rows", [])}))))
                                                              for x in auto[:40]]))
    parts.append("<h2>3. Newly overdue documents</h2>" + ul(["%s: %s (due %s)" % (esc(o[1]), esc(o[2][:140]), o[3].strftime("%d %b")) for o in od_new[:30]]))
    parts.append("<h2>4. Queries due</h2>" + ul(["%s: %s (due %s)" % (esc(q["credit"]), esc(q["comment"][:140]), _fmt(q["due"])) for q in qdue]))
    flags = ["%s – %s" % (esc(n[0]), esc(n[3])) for n in extra.get("narrative_issues", [])]
    flags += ["%s: %s – %s" % (esc(g[0]), esc(g[2]), esc(g[3][:140])) for g in extra.get("gaps", []) if g[0] in ("Conflicting values", "Validity", "Project name differs", "Site area differs") or
              str(g[0]).startswith(("Project name", "Site area", "Bought after"))][:20]
    parts.append("<h2>5. Things that look wrong</h2>" + ul(flags))
    parts.append("<h2>6. Ready to send</h2>" + ul([
        "Pending documents request: %d item(s)" % extra.get("pending", 0),
        "Drawing update request: %d change(s) for the design team; %d item(s) we marked ourselves" % (extra.get("drawing_author", 0), extra.get("drawing_mine", 0)),
        "Declaration / letter drafts: %d" % extra.get("letters", 0),
        "Client status report and query replies (if any) are in the same outputs folder"]))
    css = ("body{font-family:'Times New Roman',serif;max-width:980px;margin:24px auto;color:#1d1d1d;background:#fff}h1{color:#1f5c3d;margin-bottom:2px}"
           "h2{color:#1f5c3d;font-size:18px;border-bottom:1px solid #dcefe3;padding-bottom:3px;margin-top:22px}.mut{color:#666}"
           ".tiles{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;margin:14px 0}.tile{background:#f3faf5;border:1px solid #dcefe3;border-radius:6px;padding:8px}"
           ".tile .n{font-size:22px;font-weight:bold;color:#1f5c3d}li{margin:2px 0}")
    page = "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Morning summary</title><style>%s</style></head><body>%s</body></html>" % (css, "".join(parts))
    out = os.path.join(out_dir, "Morning_Summary.html")
    for p in (out, os.path.join(workdir, "MORNING_SUMMARY.html")):
        with open(p, "w", encoding="utf-8") as f:
            f.write(page)
    with open(snap_path, "w", encoding="utf-8") as f:
        json.dump({"at": datetime.datetime.now().strftime("%d %b %Y %H:%M"), "ids": [x["id"] for x in docs], "overdue": [o[0] for o in od], "points": pts}, f)
    return out, {"new": len(new), "auto": len(auto), "overdue": len(od), "queries_due": len(qdue)}
