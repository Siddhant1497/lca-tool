"""IGBC Evidence Desk – review a whole project document folder on your own computer.

Run:   python evidence_desk.py            (opens http://127.0.0.1:8765 in your browser)
       python evidence_desk.py --scan FOLDER WORKBOOK   (scan only, no browser; for testing)
       python evidence_desk.py --kickoff FOLDER WORKBOOK [design-date] [final-date] [--folders]   (kick-off pack only)

Flow: scan folder -> read text (OCR for scans) -> propose document type, Document Tracker lines and values
-> you approve / correct / reject each file -> export: reviewed copy of the workbook + Evidence Register.
Nothing leaves this computer. The server listens on 127.0.0.1 only.
"""
import os, re, sys, json, time, hashlib, threading, datetime, webbrowser, traceback, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rules, extract, workbook, cad, narrative, reports, versions, materials, checks, learn, pack, doc_review, letters, kickoff, markup, briefs  # noqa: E402

PORT = 8765
WORKDIR = "_evidence_desk"
LOCK = threading.RLock()
STATE = {"folder": "", "workbook": "", "map": None, "docs": [], "llm": "off", "model": "", "progress": None, "cad": True}
PROG = {"running": False, "loop": False, "exporting": False, "recent": [], "counts": {}, "done": 0, "total": 0, "current": "", "error": "", "last": None}
WATCH = {"on": False, "minutes": 10, "sig": None, "next": None}
DRAWING_EXT = (".dwg", ".dxf")
DOC_VER = "7"  # bump when matching changes: files are matched again from the text already read (no new OCR)
READ_NOTES = ("Scanned PDF", "Little or no text", "Image:", "Could not read", "PDF text layer", "Install python-pptx", "File type not read", "OCR failed",
              "Converted from DWG", "DWG", "Drawing", "Large drawing", "Reference PDF", "Units", "custom AutoCAD", "Archive", "Revit", "SketchUp", "Outlook", "Video")
INDEX = {"families": {}, "of": {}}  # name families found by the first pass over the folder


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def state_path():
    return os.path.join(STATE["folder"], WORKDIR, "review.json")


def save_state():
    with LOCK:
        os.makedirs(os.path.join(STATE["folder"], WORKDIR), exist_ok=True)
        data = {k: STATE[k] for k in ("folder", "workbook", "docs", "llm", "model", "cad")}
        tmp = state_path() + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, state_path())


def lock_path(folder):
    return os.path.join(folder, WORKDIR, "open.lock")


def lock_owner(folder):
    """Port of another running Evidence Desk window that has this project open, or None."""
    p = lock_path(folder)
    if not os.path.exists(p):
        return None
    try:
        with open(p, encoding="utf-8") as f:
            port = int(json.load(f)["port"])
        if port == PORT:
            return None
        import urllib.request
        with urllib.request.urlopen("http://127.0.0.1:%d/api/whoami" % port, timeout=2) as r:
            who = json.loads(r.read())
        if os.path.normcase(who.get("folder") or "") == os.path.normcase(os.path.abspath(folder)):
            return port
    except Exception:
        pass
    return None  # stale lock: that window is closed


def release_lock():
    try:
        if STATE["folder"] and os.path.exists(lock_path(STATE["folder"])):
            with open(lock_path(STATE["folder"]), encoding="utf-8") as f:
                if int(json.load(f)["port"]) == PORT:
                    os.remove(lock_path(STATE["folder"]))
    except Exception:
        pass


def load_state(folder, wbpath):
    folder = os.path.abspath(folder)
    other = lock_owner(folder)
    if other:
        raise RuntimeError("This project is already open in another Evidence Desk window: http://127.0.0.1:%d/ . Use that window, or close it first." % other)
    if PROG["running"]:
        raise RuntimeError("A scan is still running in this window. Wait for it to finish, or start another window for the other project.")
    release_lock()
    os.makedirs(os.path.join(folder, WORKDIR), exist_ok=True)
    with open(lock_path(folder), "w", encoding="utf-8") as f:
        json.dump({"port": PORT, "pid": os.getpid(), "at": now()}, f)
    STATE.update({"folder": os.path.abspath(folder), "workbook": os.path.abspath(wbpath), "docs": []})
    if os.path.exists(state_path()):
        with open(state_path(), encoding="utf-8") as f:
            old = json.load(f)
        STATE["docs"] = old.get("docs", [])
        STATE["llm"], STATE["model"] = old.get("llm", "off"), old.get("model", "")
        STATE["cad"] = old.get("cad", True)
    STATE["map"] = workbook.read_map(STATE["workbook"])


def text_path(doc_id):
    return os.path.join(STATE["folder"], WORKDIR, "text", doc_id + ".txt")


def list_files(folder):
    out = []
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d != WORKDIR and not d.startswith(".")]
        for fn in files:
            if fn.startswith("~$") or fn.startswith("."):
                continue
            out.append(os.path.join(root, fn))
    return sorted(out)


def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def suggest_target(field, tabs, names):
    """Best workbook input for a value, limited to the credit tabs the document maps to plus Project Inputs."""
    hints = []
    for f in rules.FIELDS:
        if f[0] == field["key"]:
            hints = f[5]
    if field.get("hints"):
        hints = field["hints"]
    elif field["key"].startswith("llm:"):
        hints = [w for w in rules.words(field["label"]) if len(w) > 2]
    if not hints:
        return ""
    best, score = "", 0
    try:
        float(str(field.get("value")).replace(",", ""))
        numeric = True
    except ValueError:
        numeric = False
    for n in names:
        if n["sheet"] not in tabs and n["sheet"] != "Project Inputs":
            continue
        if (numeric and n.get("options")) or rules.AVOID_TARGET.search(n["label"]):
            continue
        lab = n["label"].lower()
        s = sum(2 if h in lab else 0 for h in hints) + (1 if n["sheet"] in tabs else 0)
        if s > score and any(h in lab for h in hints):
            best, score = n["name"], s
    return best


def review_one(path, rel, prev, wmap):
    ext = os.path.splitext(path)[1].lower()
    st = os.stat(path)
    doc = {"id": hashlib.sha1(rel.encode()).hexdigest()[:16], "rel": rel, "ext": ext, "size": st.st_size, "mtime": int(st.st_mtime)}
    doc["sha1"] = sha1(path)
    ocr_new = prev and ((extract.tesseract() and any("Tesseract" in f for f in prev.get("flags", [])))
                        or (cad.oda_path() and any("ODA File Converter" in f for f in prev.get("flags", []))))
    cad_changed = ext in DRAWING_EXT and prev and (prev.get("scanned_cad", True) != STATE["cad"] or prev.get("cad_ver") != cad.CAD_VER)
    same = prev and not ocr_new and not cad_changed and "name_key" in prev and prev.get("sha1") == doc["sha1"] and prev.get("scanned_llm", "off") == STATE["llm"]
    if same and prev.get("doc_ver") == DOC_VER:
        prev["name_family"] = INDEX["of"].get(rel, "")
        return prev
    flags = []
    cadinfo = None
    cached = None
    if same and os.path.exists(text_path(doc["id"])):
        with open(text_path(doc["id"]), encoding="utf-8") as fh:
            cached = fh.read()
    if cached is not None:
        # the file is unchanged: match it again from the text already read instead of reading (and OCR-ing) it again
        r = {"text": cached, "pages": prev.get("pages", 0), "kind": prev.get("kind", "document"),
             "notes": [f for f in prev.get("flags", []) if f.startswith(READ_NOTES)]}
        if ext in DRAWING_EXT and prev.get("cad_tables") is not None:
            base = os.path.join(STATE["folder"], WORKDIR)
            cadinfo = {"summary": prev.get("summary", ""), "fields": [f for f in prev.get("fields", []) if f["key"].startswith("cad:")],
                       "pdf": os.path.join(base, prev["cad_pdf"]) if prev.get("cad_pdf") else "", "dir": os.path.join(base, prev.get("cad_dir", "")),
                       "rooms": prev.get("rooms", []), "tables": prev.get("cad_tables", []), "purposes": prev.get("cad_purposes", [])}
            doc["cad_purpose_override"] = prev.get("cad_purpose_override", "")
    elif ext in DRAWING_EXT and not STATE["cad"]:
        r = {"text": "", "pages": 0, "notes": ["Drawing reading is switched off for this project; the PDF of this sheet is used instead"], "kind": "drawing"}
    elif ext in DRAWING_EXT:
        doc["cad_purpose_override"] = (prev or {}).get("cad_purpose_override", "")
        r = cad_in_child(path, rel, doc["sha1"], doc["cad_purpose_override"])
        cadinfo = r.get("cad")
    elif ext in extract.SKIP_EXT:
        r = {"text": "", "pages": 0, "notes": [extract.SKIP_EXT[ext]], "kind": "other"}
    elif ext in extract.READ_EXT:
        r = extract.read_any(path)
    else:
        r = {"text": "", "pages": 0, "notes": ["File type not read"], "kind": "other"}
    text = r["text"]
    if cached is None:
        os.makedirs(os.path.dirname(text_path(doc["id"])), exist_ok=True)
        with open(text_path(doc["id"]), "w", encoding="utf-8") as f:
            f.write(text)
    scores = rules.classify(text, rel)
    top = [t for t, s in scores[:3] if s > 0]
    if r["kind"] == "image" and len(text.strip()) < 60:
        top = ["photo"] + top
    ftype = top[0] if top else ("photo" if r["kind"] == "image" else "")
    conf = scores[0][1] if scores else 0
    # the credit named by the folder (e.g. "EE MR 02 CR 01", "EAc2", "EEM01") is the strongest evidence of where a file belongs
    fids, ftabs = rules.folder_credits(rel, wmap)
    base_name = os.path.splitext(os.path.basename(rel))[0].lower()
    if ext in (".docx", ".doc", ".pdf") and ("narrative" in base_name or (fids and rules.CODE_RX.fullmatch(re.sub(r"[^A-Za-z0-9 ]", " ", base_name).strip().upper() or "-"))):
        top = ["narrative"] + [t for t in top if t != "narrative"]
        ftype, conf = "narrative", max(conf, 6.0)
    if fids:
        doc["folder_credit"] = fids
        in_tab = [x for x in wmap["rows"] if x["tab"] in ftabs]
        cid_rows = [x for x in in_tab if any(x["doc"].upper().startswith(f_ + " ") or x["doc"].upper().startswith(f_ + ":") for f_ in fids)]
        pool = cid_rows or in_tab  # LEED / EDGE tracker lines start with the credit id: prefer that credit's own lines
        ranked = rules.match_rows(text, rel, top[:3], pool, top=len(pool)) or []
        seen_r = {r_ for r_, _ in ranked}
        ranked += [(x["row"], 0.0) for x in pool if x["row"] not in seen_r]
        rows = [(r_, round(15.0 + s_, 2)) for r_, s_ in ranked]
    else:
        rows = rules.match_rows(text, rel, top[:3], wmap["rows"])
    fields = rules.extract_fields(text)
    if ext in (".xlsx", ".xlsm") and (cached is None or (prev and prev.get("doc_ver") != DOC_VER)):
        fields += calc_sheet_fields(path, rel, ftabs, wmap)
    if r["kind"] == "image":
        doc["photo"] = checks.photo_info(path)
    ltype, rows, lnote = learn.apply(wmap["title"], {"rel": rel, "fields": fields}, rows, wmap)
    if ltype in rules.DOC_TYPES:
        top = [ltype] + [t for t in top if t != ltype]
        ftype, conf = ltype, max(conf, 5.0)
    if lnote:
        doc["learned"] = lnote
    summary = ""
    if ext in DRAWING_EXT:
        ftype, conf = "drawing", max(conf, 5.0)
        if cadinfo:
            fields = cadinfo["fields"] + [f for f in fields if f["key"] in ("issue_date", "area_m2")]
            summary = cadinfo["summary"]
            doc["cad_pdf"] = os.path.relpath(cadinfo["pdf"], os.path.join(STATE["folder"], WORKDIR)) if cadinfo["pdf"] else ""
            doc["cad_dir"] = os.path.relpath(cadinfo["dir"], os.path.join(STATE["folder"], WORKDIR))
            doc["rooms"] = cadinfo["rooms"][:400]
            doc["cad_tables"] = cadinfo.get("tables", [])
            doc["cad_purposes"] = cadinfo.get("purposes", [])
    if ext not in DRAWING_EXT and STATE["llm"] != "off" and STATE["model"] and text.strip() and (STATE["llm"] == "all" or conf < 2.5 or not rows):
        try:
            res = extract.ollama_review(STATE["model"], text, rel, [(k, v[0]) for k, v in rules.DOC_TYPES.items()], wmap["rows"])
            if res["doc_type"] in rules.DOC_TYPES:
                ftype = res["doc_type"]
            if res["rows"]:
                known = {r_ for r_, _ in rows}
                rows = [(r_, 9.0) for r_ in res["rows"]] + [x for x in rows if x[0] not in res["rows"]]
            fields += res["values"]
            summary = res["summary"]
        except Exception as e:
            flags.append("Local model skipped (%s)" % type(e).__name__)
    tabs = {next((x["tab"] for x in wmap["rows"] if x["row"] == r_), "") for r_, _ in rows[:3]}
    if fids:
        tabs = set(ftabs)
    for f in fields:
        if not f.get("target"):
            f["target"] = learn.target_for(wmap["title"], f["key"], tabs, wmap["names"]) or suggest_target(f, tabs, wmap["names"])
        f["accept"] = False
    today = datetime.date.today()
    vu = sorted(f["value"] for f in fields if f["key"] == "valid_until")
    if vu:
        doc["valid_until"] = vu[-1]
        d = datetime.date.fromisoformat(vu[-1])
        if d < today:
            flags.append("Expired on %s" % vu[-1])
        elif (d - today).days <= 90:
            flags.append("Expires within 90 days (%s)" % vu[-1])
    flags += r["notes"]
    op = checks.other_project(text, wmap.get("project", ""))
    if op:
        flags.append("Names a different project ('%s'): not matched automatically – check it belongs to this project" % op)
    if text.strip() == "" and (ext in extract.READ_EXT or (ext in DRAWING_EXT and STATE["cad"])) and r["kind"] != "image":
        flags.append("No readable text")
    # detailed review: everything this rating needs from this kind of document, found or missing
    try:
        kind, rrows = doc_review.review(text, rel, ftype, [(x["tab"], x["doc"]) for x in wmap["rows"]], tuple(doc.get("cad_purposes") or ()))
        doc["review"] = {"kind": kind, "rows": rrows, "summary": doc_review.summary(rrows)}
    except Exception as e:
        doc["review"] = {"kind": "", "rows": [], "summary": "Review not run (%s)" % type(e).__name__}
    if not summary:
        summary = " ".join(text.split())[:240]
    doc["name_key"] = versions.name_key(rel)
    doc["name_family"] = INDEX["of"].get(rel, "")
    doc["drawing_no"] = versions.drawing_no(text) if text else ""
    rv = versions.rev_of(os.path.basename(rel))
    if not rv[0] and text and (doc["drawing_no"] or ftype == "drawing" or ext in DRAWING_EXT):
        rv = versions.rev_of(text[:20000])  # title block revision
    doc["rev_rank"], doc["rev_label"] = rv
    doc["items"] = materials.extract_items(text) if (ftype == "invoice" or versions.ADDITIVE_NAME.search(os.path.basename(rel))) else []
    doc.update({"kind": r["kind"], "pages": r["pages"], "chars": len(text), "type": ftype, "type_alt": top[:3], "confidence": round(conf, 1),
                "proposed_rows": [r_ for r_, _ in rows], "row_scores": dict((str(r_), s) for r_, s in rows), "fields": fields, "summary": summary,
                "flags": flags, "scanned": now(), "scanned_llm": STATE["llm"], "scanned_cad": STATE["cad"], "cad_ver": cad.CAD_VER, "doc_ver": DOC_VER})
    if prev and prev.get("decision"):
        doc["decision"] = prev["decision"]
        if doc["decision"].get("status") == "auto" and prev.get("doc_ver") != DOC_VER:
            doc.pop("decision")  # matching has improved: automatic matches are redone; your own decisions are kept
        elif prev.get("sha1") != doc["sha1"]:
            if doc["decision"].get("status") == "auto":
                doc.pop("decision")  # automatic decisions are simply redone
            else:
                doc["flags"].append("File changed after it was reviewed: check the decision again")
                doc["decision"]["stale"] = True
    return doc


def _norm(s):
    s = re.sub(r"\(.*?\)", " ", str(s).lower())
    return " ".join(w for w in re.findall(r"[a-z0-9]+", s) if w not in ("the", "of", "and", "in", "for", "total", "a", "to", "per", "m2", "sqm", "kw", "nos"))


def calc_sheet_fields(path, rel, ftabs, wmap):
    """Numbers in your own calculation workbooks whose label matches an input of the credit (same folder credit),
    or of Project Inputs. Best match per input; 'match' is the label similarity (0-1)."""
    import difflib
    pairs = extract.xls_pairs(path)
    if not pairs:
        return []
    names = [n for n in wmap["names"] if not n.get("options") and (n["sheet"] in ftabs or n["sheet"] == "Project Inputs" or not ftabs)]
    cand = {}
    for sh, cell, label, val in pairs:
        nl = _norm(label)
        if len(nl) < 4:
            continue
        for n in names:
            tl = _norm(n["label"])
            if not tl:
                continue
            a, b = set(nl.split()), set(tl.split())
            jac = len(a & b) / max(1, len(a | b))
            sc = max(difflib.SequenceMatcher(None, nl, tl).ratio(), jac)
            if sc >= (0.8 if ftabs else 0.9) and sc > cand.get(n["name"], (0,))[0]:
                cand[n["name"]] = (sc, sh, cell, label, val, n)
    out = []
    for name, (sc, sh, cell, label, val, n) in cand.items():
        out.append({"key": "xls:" + name, "label": n["label"][:80], "unit": "", "value": ("%g" % val), "source": "your calculation sheet",
                    "quote": "%s – %s!%s: '%s' = %g" % (os.path.basename(rel), sh, cell, label[:60], val), "target": name, "match": round(sc, 2)})
    return out


def free_mb():
    """Free physical memory in MB (Windows or Linux); None if unknown."""
    try:
        if os.name == "nt":
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                            ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = MS()
            m.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.ullAvailPhys // 1048576
        with open("/proc/meminfo") as f:
            for l in f:
                if l.startswith("MemAvailable"):
                    return int(l.split()[1]) // 1024
    except Exception:
        return None


LOW_MB = 1200


def wait_for_memory():
    """Pause between files while the PC is short of memory, instead of pushing Windows into the page file."""
    import gc
    gc.collect()
    for _ in range(12):
        f = free_mb()
        if f is None or f >= LOW_MB:
            return
        PROG["current"] = "Waiting: only %d MB of memory free (close other programs or Ollama to speed up)" % f
        time.sleep(5)


def cad_in_child(path, rel, sha, purpose=""):
    """Drawings run in a separate process: when it ends, all its memory is released, and a drawing that is
    too big cannot take the Evidence Desk down with it."""
    import subprocess, tempfile
    out = tempfile.mktemp(suffix=".json")
    env = dict(os.environ)
    f = free_mb()
    if f is not None and f < 2500:
        env["DESK_LOW_MEMORY"] = "1"
    try:
        subprocess.run([sys.executable, os.path.join(HERE, "cad.py"), path, rel, os.path.join(STATE["folder"], WORKDIR), sha, out] + ([purpose] if purpose else []),
                       timeout=1200, capture_output=True, env=env, cwd=HERE)
        with open(out, encoding="utf-8") as fh:
            return json.load(fh)
    except subprocess.TimeoutExpired:
        return {"text": "", "pages": 0, "notes": ["Drawing took longer than 20 minutes and was stopped; purge or split it, or export the sheets to PDF"], "kind": "drawing", "cad": None}
    except Exception as e:
        return {"text": "", "pages": 0, "notes": ["Drawing could not be read (%s); it may be too large for the free memory" % type(e).__name__], "kind": "drawing", "cad": None}
    finally:
        try:
            os.remove(out)
        except OSError:
            pass


def index_folder(files):
    """First pass, names only: group files into families and put the newest of each family first,
    so later copies arrive already knowing they are older."""
    rels = [os.path.relpath(p, STATE["folder"]) for p in files]
    stub = []
    for p, rel in zip(files, rels):
        try:
            mt = int(os.path.getmtime(p))
        except OSError:
            mt = 0
        rv = versions.rev_of(os.path.basename(rel))
        stub.append({"rel": rel, "name_key": versions.name_key(rel), "rev_rank": rv[0], "rev_label": rv[1], "mtime": mt, "p": p})
    fams = versions.families(stub)
    INDEX["families"] = {k: [x["rel"] for x in sorted(v, key=versions.rank, reverse=True)] for k, v in fams.items()}
    INDEX["of"] = {rel: k.replace(" (CAD)", "") for k, v in INDEX["families"].items() for rel in v}
    pos = {}
    order = []
    for st in stub:
        fam = INDEX["of"].get(st["rel"])
        if fam:
            if fam in pos:
                continue
            pos[fam] = True
            order += [x["p"] for x in sorted([y for y in stub if INDEX["of"].get(y["rel"]) == fam], key=versions.rank, reverse=True)]
        else:
            order.append(st["p"])
    PROG["index"] = {"files": len(files), "families": len(fams), "groups": [{"family": k.split(":", 1)[1], "files": v} for k, v in list(INDEX["families"].items())[:200]]}
    return order


def apply_versions():
    """Re-decide current / superseded after each file. Returns docs whose role changed."""
    changed = versions.resolve(STATE["docs"])
    out = []
    for d in STATE["docs"]:
        d["flags"] = [f for f in d.get("flags", []) if not f.startswith(("Superseded by", "Possible other version", "Current version;", "Superseded after"))]
        vf = versions.version_flag(d)
        if vf:
            d["flags"].append(vf)
    for d, old, new in changed:
        dec = d.get("decision") or {}
        if new in ("superseded", "unclear"):
            if dec.get("status") == "auto":
                d.pop("decision", None)
            elif dec.get("status") in ("approved", "needs_fix"):
                d["flags"].append("Superseded after it was approved: its values are no longer written; check the newer file")
        out.append(d)
    return out


def live_entry(d):
    rows = {r["row"]: r for r in STATE["map"]["rows"]}
    dec = d.get("decision") or {}
    rs = dec.get("rows") or d.get("proposed_rows", [])[:2]
    return {"id": d["id"], "rel": d["rel"], "type": rules.DOC_TYPES.get(dec.get("type") or d.get("type"), ("Not identified",))[0],
            "status": dec.get("status", "none"), "tabs": list(dict.fromkeys(rows[r]["tab"] for r in rs if r in rows)),
            "values": ["%s: %s %s" % (f["label"], f["value"], f.get("unit", "")) for f in (dec.get("fields") or []) if f.get("accept")][:6],
            "found": len(d.get("fields", [])), "flags": d.get("flags", [])[:3], "role": (d.get("version") or {}).get("role", "single"),
            "items": len(d.get("items") or []), "at": datetime.datetime.now().strftime("%H:%M:%S")}


def scan():
    """Files are processed one by one and each result is published straight away: in a full loop it is matched
    automatically at once, shows in the Live tab and can be signed off while the rest of the folder is still being read."""
    with LOCK:
        PROG.update({"running": True, "done": 0, "total": 0, "current": "", "error": "", "recent": [], "counts": {"auto": 0, "open": 0, "flagged": 0}})
    try:
        STATE["map"] = workbook.read_map(STATE["workbook"])
        files = [p for p in list_files(STATE["folder"]) if os.path.abspath(p) != STATE["workbook"]]
        PROG["total"] = len(files)
        prev = {d["rel"]: d for d in STATE["docs"]}
        PROG["current"] = "Indexing the folder: grouping files by name, folder and date"
        files = index_folder(files)
        keep = {os.path.relpath(p, STATE["folder"]) for p in files}
        with LOCK:
            STATE["docs"] = [d for d in STATE["docs"] if d["rel"] in keep]  # files removed from the folder drop out
        seen, last_save = {}, time.time()
        for i, p in enumerate(files):
            rel = os.path.relpath(p, STATE["folder"])
            wait_for_memory()
            PROG["current"] = rel
            try:
                d = review_one(p, rel, prev.get(rel), STATE["map"])
            except Exception as e:
                d = {"id": hashlib.sha1(rel.encode()).hexdigest()[:16], "rel": rel, "ext": os.path.splitext(p)[1].lower(), "type": "",
                     "proposed_rows": [], "fields": [], "flags": ["Error while reading: %s" % e], "summary": ""}
            if d.get("sha1"):
                d["flags"] = [f for f in d.get("flags", []) if not f.startswith("Duplicate")]
                if d["sha1"] in seen:
                    d["flags"].append("Duplicate of %s" % seen[d["sha1"]])
                else:
                    seen[d["sha1"]] = rel
            with LOCK:
                idx = next((k for k, x in enumerate(STATE["docs"]) if x["rel"] == rel), None)
                if idx is None:
                    STATE["docs"].append(d)
                else:
                    STATE["docs"][idx] = d
                for other in apply_versions():  # an older copy that has just been overtaken
                    if other is not d:
                        PROG["recent"] = [live_entry(other)] + [x for x in PROG["recent"] if x["rel"] != other["rel"]]
                auto_decide(d)  # matched straight away (pending your review), whether you pressed Scan or Run full loop
                e = live_entry(d)
                PROG["recent"] = ([e] + [x for x in PROG["recent"] if x["rel"] != rel])[:300]
                c = PROG["counts"]
                c["auto"] += e["status"] == "auto"
                c["open"] += e["status"] == "none"
                c["flagged"] += bool(e["flags"])
                if time.time() - last_save > 5:
                    save_state()
                    last_save = time.time()
            PROG["done"] = i + 1
            if os.environ.get("DESK_TEST_DELAY"):
                time.sleep(float(os.environ["DESK_TEST_DELAY"]))
        with LOCK:
            checks.photos(STATE["docs"])
            save_state()
    except Exception as e:
        PROG["error"] = "%s: %s" % (type(e).__name__, e)
        traceback.print_exc()
    finally:
        if not PROG["loop"]:
            PROG["running"] = False


AUTO_ROW_MIN = 3.0


def auto_decide(d):
    """Provisional decision for a file nobody has reviewed: strong matches only, values only when unambiguous.
    Marked 'auto' so it shows as pending senior review everywhere (tracker, narratives, pending list)."""
    strong_xls = [f for f in d.get("fields", []) if f["key"].startswith("xls:") and f.get("match", 0) >= 0.95]
    if d.get("decision") or (not d.get("proposed_rows") and not strong_xls):
        return False
    if (d.get("version") or {}).get("role") in ("superseded", "unclear"):
        return False
    if any(f.startswith("Names a different project") for f in d.get("flags", [])):
        return False
    if any(k in f for f in d.get("flags", []) for k in ("No readable text", "Error while reading", "Duplicate of")):
        return False
    sc = d.get("row_scores", {})
    top = max((sc.get(str(r), 0) for r in d["proposed_rows"]), default=0)
    rows = [r for r in d["proposed_rows"] if sc.get(str(r), 0) >= max(AUTO_ROW_MIN, 0.6 * top)][:2]
    if strong_xls and not d.get("folder_credit"):
        rows = rows[:1] if d.get("confidence", 0) >= 2 else []  # a project-level calculation sheet: its figures count even without a credit line
    elif not rows or (d.get("confidence", 0) < 2 and d.get("type") != "drawing" and not d.get("folder_credit")):
        return False
    per_target = {}
    for f in d.get("fields", []):
        if f.get("target"):
            per_target.setdefault(f["target"], set()).add(str(f["value"]))
    def ok(f):
        k = f["key"]
        allowed = (k in rules.AUTO_KEYS or (k.startswith("cad:") and any("(%s)" % g in f["label"] for g in rules.AUTO_CAD))
                   or (k.startswith("xls:") and f.get("match", 0) >= 0.9))
        return allowed and bool(f.get("target")) and len(per_target.get(f["target"], ())) == 1
    fields = [dict(f, accept=ok(f)) for f in d.get("fields", [])]
    d["decision"] = {"status": "auto", "type": d.get("type"), "rows": rows, "dt_status": "", "fields": fields, "note": "", "at": now()}
    return True


def outputs_dir():
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    p = os.path.join(STATE["folder"], WORKDIR, "outputs", stamp)
    os.makedirs(p, exist_ok=True)
    return p, stamp


def short(t, n=90):
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(";,") + " …"


def evidence_by_tab():
    rows = {r["row"]: r for r in STATE["map"]["rows"]}
    lab = {"approved": "Approved", "auto": "Auto – pending review", "needs_fix": "Needs fix"}
    mism = narrative_issues()
    ev = {}
    for d in STATE["docs"]:
        dec = d.get("decision") or {}
        if dec.get("status") not in lab or (d.get("version") or {}).get("role") == "superseded":
            continue
        skip = ("issue_date", "gstin", "invoice_no")
        vals = [(f["label"] + (" (written to workbook)" if f.get("accept") else ""), f["value"], f.get("unit", "")) for f in dec.get("fields", []) if f["key"] not in skip]
        for tab in dict.fromkeys(rows[r]["tab"] for r in dec.get("rows", []) if r in rows):
            lines = "; ".join(short(rows[r]["doc"]) for r in dec["rows"] if r in rows and rows[r]["tab"] == tab)
            item = {"file": d["rel"], "status": lab[dec["status"]], "lines": lines, "values": vals}
            if (dec.get("type") or d.get("type")) == "narrative":
                item["narrative_text"] = doc_text(d)[:8000]
                item["credits"] = d.get("folder_credit", [])
                item["mismatch"] = next((n[3] for n in mism if n[0] == d["rel"]), "")
            ev.setdefault(tab, []).append(item)
    return ev


def gaps():
    out = []
    rows = STATE["map"]["rows"]
    covered = set()
    for d in STATE["docs"]:
        dec = d.get("decision") or {}
        if dec.get("status") in ("approved", "needs_fix", "auto"):
            covered.update(dec.get("rows", []))
    for r in rows:
        if r["row"] not in covered and r["status"] not in ("Ready", "Submitted", "Not applicable"):
            out.append(["No approved document", r["tab"], r["doc"], "Stage: %s; tracker status: %s" % (r["stage"], r["status"] or "Not started")])
    vals = {}
    for d in STATE["docs"]:
        dec = d.get("decision") or {}
        if dec.get("status") in ("approved", "needs_fix", "auto"):
            for f in dec.get("fields", []):
                if f.get("accept") and f.get("target"):
                    vals.setdefault(f["target"], []).append((str(f["value"]), d["rel"]))
        for fl in d.get("flags", []):
            if fl.startswith(("Expired", "Expires")):
                out.append(["Validity", "", d["rel"], fl])
            elif fl.startswith(("No geotag", "Photo taken")):
                out.append(["Photo", "", d["rel"], fl])
            elif fl.startswith(("Superseded", "Possible other version")):
                out.append(["Version", "", d["rel"], fl])
            elif fl.startswith(("Duplicate", "File changed")):
                out.append(["Check", "", d["rel"], fl])
            elif any(k in fl for k in ("Tesseract", "Could not", "not read", "No readable", "export", "Archive", "Error")):
                out.append(["Not read", "", d["rel"], fl])
        if not d.get("decision") and not d.get("proposed_rows"):
            out.append(["No credit match", "", d["rel"], "Review and map by hand, or mark rejected if not needed"])
    for tgt, vs in vals.items():
        if len({v for v, _ in vs}) > 1:
            out.append(["Conflicting values", "", tgt, "; ".join("%s from %s" % v for v in vs)])
    for c, f, det in cross_checks():
        out.append([c, "", f, det])
    for rel, placed, best, det in narrative_issues():
        out.append(["Narrative may be for another credit", placed, rel, det])
    return out


def narrative_issues():
    try:
        return briefs.narrative_fit(STATE["docs"], doc_text, STATE["map"])
    except Exception:
        traceback.print_exc()
        return []


def doc_text(d):
    try:
        with open(text_path(d["id"]), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def cross_checks():
    m = STATE["map"] or {}
    return checks.consistency(STATE["docs"], text_path, m.get("project", ""), m.get("site_area"))


def export(interim=False):
    """Reviewed workbook (recalculated) + narratives + Evidence Register + pending documents, all in one dated folder.
    interim=True while a scan is still running: the same set, built from the files done so far, in a folder marked INTERIM."""
    out, stamp = outputs_dir()
    if interim:
        os.rename(out, out + "_INTERIM")
        out += "_INTERIM"
    stem = os.path.splitext(os.path.basename(STATE["workbook"]))[0]
    if not interim:
        PROG["current"] = "Writing the reviewed workbook"
    out_wb = os.path.join(out, "%s_REVIEWED.xlsx" % stem)
    blocked = {}
    for c, f, det in cross_checks():
        if c.startswith("Site area differs"):
            blocked["Site_Area"] = "site area differs between drawing, area statement and workbook (%s)" % det[:160]
    mat_tot, mat_lines = materials.aggregate(STATE["docs"])
    log = workbook.write_reviewed(STATE["workbook"], out_wb, STATE["docs"], STATE["map"]["names"], STATE["folder"], blocked, doc_text, mat_tot)
    if not interim:
        PROG["current"] = "Recalculating the workbook"
    method = narrative.recalc(out_wb)
    pending_auto = any((d.get("decision") or {}).get("status") == "auto" for d in STATE["docs"])
    ev = evidence_by_tab()
    prov = {t for t, items in ev.items() if any(i["status"].startswith("Auto") for i in items)}
    if not interim:
        PROG["current"] = "Building the narratives"
    narr = os.path.join(out, "Narratives_%s.docx" % ("INTERIM_%d_of_%d_files_read" % (PROG["done"], PROG["total"]) if interim else ("DRAFT_pending_senior_review" if pending_auto else "REVIEWED")))
    nres = narrative.build(out_wb, narr, STATE["map"]["title"], ev, prov, method, mat_tot)
    if not interim:
        PROG["current"] = "Writing the register and pending list"
    reg = os.path.join(out, "Evidence_Register.xlsx")
    fam_rows = []
    for d in STATE["docs"]:
        v = d.get("version") or {}
        if v.get("role") in ("superseded", "unclear"):
            fam_rows.append([v.get("family", ""), v.get("by", ""), d["rel"], "Superseded" if v["role"] == "superseded" else "Unclear – choose", v.get("basis", "")])
    extra = [("Versions", ["Family", "Current file", "Older / other file", "Status", "How it was decided"], sorted(fam_rows), [24, 44, 44, 18, 40]),
             ("Material Totals", ["Material", "Unit", "Total quantity", "Files", "Invoice numbers", "Source files", "Status"],
              [[t["material"], t["unit"], t["total"], t["n_files"], t["invoices"], t["files"], t["status"]] for t in mat_tot], [40, 8, 14, 8, 30, 50, 26]),
             ("Consistency Checks", ["Check", "File", "Detail"], cross_checks(), [30, 44, 90]),
             ("Document Reviews", ["File", "Document kind", "Check", "Status", "Value found", "Credit tabs", "Request to the author", "Words found"],
              [[d["rel"], (d.get("review") or {}).get("kind", ""), r["param"], r["status"], r["value"], r["credits"], r["request"], r["quote"][:160]]
               for d in STATE["docs"] if (d.get("version") or {}).get("role") != "superseded" and (d.get("decision") or {}).get("status") != "rejected"
               for r in (d.get("review") or {}).get("rows", [])], [36, 16, 34, 10, 14, 18, 60, 50]),
             ("Photos", ["File", "Geotagged", "Latitude", "Longitude", "Date taken", "Km from other photos"], checks.photos(STATE["docs"])[0], [44, 10, 12, 12, 12, 12]),
             ("Drawing Take-offs", ["Drawing", "Type", "Table", "Row"],
              [[d["rel"], ", ".join(cad.PURPOSES[p][0] for p in d.get("cad_purposes", []) if p in cad.PURPOSES), tb["title"], " | ".join(str(c) for c in r)]
               for d in STATE["docs"] if (d.get("version") or {}).get("role") != "superseded" for tb in d.get("cad_tables", []) for r in tb["rows"]], [34, 26, 26, 90]),
             ("Material Lines", ["File", "Invoice", "GSTIN", "Line as read", "Grouped as", "Quantity", "Unit", "Counted", "Note", "Review status"],
              [[l["file"], l["invoice"], l["gstin"], l["quote"], l.get("group", ""), l["qty"], l["unit"], "Yes" if l["counted"] else "No", l["note"], l["status"]] for l in mat_lines],
              [32, 14, 18, 50, 30, 10, 7, 8, 30, 18])]
    workbook.write_register(reg, STATE, gaps(), log, extra)
    npend, ndata = reports.write(out_wb, STATE, os.path.join(out, "Pending_Documents.xlsx"), os.path.join(out, "Pending_Documents_Request.docx"))
    nlet = 0
    if not interim:
        PROG["current"] = "Drafting declarations and letters"
        try:
            nlet = letters.build(out_wb, STATE["map"], os.path.join(out, "Declarations_and_Letters"), STATE)[0]
        except Exception:
            traceback.print_exc()
    dr_author = dr_mine = 0
    if not interim:
        PROG["current"] = "Marking up drawings"
        try:
            _, _, _, dr_author, dr_mine = markup.build(STATE, STATE["folder"], os.path.join(out, "Drawing_Markups"), cross_checks())
        except Exception:
            traceback.print_exc()
        PROG["current"] = "Writing the client report, query replies and morning summary"
        try:
            prow = reports.pending(out_wb, STATE)[0]
            briefs.client_report(out_wb, STATE, prow, (dr_author, dr_mine), os.path.join(out, "Client_Status_Report.docx"))
            nq = briefs.query_replies(out_wb, STATE, os.path.join(out, "Query_Responses_DRAFT.docx"))
            briefs.morning_summary(out_wb, STATE, os.path.join(STATE["folder"], WORKDIR), out,
                                   {"pending": npend, "letters": nlet, "drawing_author": dr_author, "drawing_mine": dr_mine,
                                    "narrative_issues": narrative_issues(), "gaps": gaps()})
        except Exception:
            traceback.print_exc()
    pk = None
    if not interim and any((d.get("decision") or {}).get("status") == "approved" for d in STATE["docs"]):
        if not interim:
            PROG["current"] = "Building the submission pack"
        try:
            pk = pack.build(STATE, out, [narr, reg, out_wb], {k: v[0] for k, v in rules.DOC_TYPES.items()})
        except Exception as e:
            traceback.print_exc()
            pk = {"error": "%s: %s" % (type(e).__name__, e)}
    res = {"folder": out, "workbook": out_wb, "narratives": narr, "register": reg, "recalc": method or "not recalculated (Excel not found)",
           "written": sum(1 for l in log if l[0] == "Written"), "grid_rows": sum(1 for l in log if l[0] == "Grid"), "pack": pk, "tracker": sum(1 for l in log if l[0] == "Tracker"),
           "skipped": [l for l in log if l[0] == "Skipped"], "pending_docs": npend, "letters": nlet, "drawing_changes": dr_author, "drawing_marked": dr_mine, "pending_data": ndata, "credits": nres["credits"],
           "draft": nres["draft"] or interim, "interim": interim, "auto_pending": sum(1 for d in STATE["docs"] if (d.get("decision") or {}).get("status") == "auto"), "at": now()}
    with open(os.path.join(STATE["folder"], WORKDIR, "outputs", "LATEST_INTERIM.json" if interim else "LATEST.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=str)
    if not interim:
        PROG["last"] = res
    return res


def run_loop():
    """Scan -> automatic decisions -> workbook -> recalculation -> narratives -> register -> pending list."""
    if PROG["running"]:
        return
    PROG.update({"loop": True, "running": True, "error": ""})
    try:
        scan()
        PROG["current"] = "Matching documents automatically"
        with LOCK:
            n = sum(auto_decide(d) for d in STATE["docs"])
            save_state()
        PROG["current"] = "%d new automatic match(es); exporting" % n
        with LOCK:
            export()
        WATCH["sig"] = folder_sig()
        PROG["current"] = "Loop finished %s" % now()
    except Exception as e:
        PROG["error"] = "%s: %s" % (type(e).__name__, e)
        traceback.print_exc()
    finally:
        PROG.update({"loop": False, "running": False})


def folder_sig():
    try:
        return hashlib.sha1("|".join("%s:%d:%d" % (p, os.path.getsize(p), int(os.path.getmtime(p))) for p in list_files(STATE["folder"])).encode()).hexdigest()
    except Exception:
        return None


def watcher():
    """While switched on, rerun the loop whenever files are added, changed or removed."""
    while True:
        time.sleep(30)
        if not WATCH["on"] or not STATE["map"] or PROG["running"]:
            continue
        if WATCH["next"] and time.time() < WATCH["next"]:
            continue
        WATCH["next"] = time.time() + 60 * WATCH["minutes"]
        sig = folder_sig()
        if sig and sig != WATCH["sig"]:
            run_loop()


# ---------- web server ----------
class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        if not isinstance(body, (bytes, bytearray)):
            body = json.dumps(body, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def doc(self, qs):
        did = urllib.parse.parse_qs(qs).get("id", [""])[0]
        return next((d for d in STATE["docs"] if d["id"] == did), None)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        try:
            if u.path == "/":
                with open(os.path.join(HERE, "ui.html"), "rb") as f:
                    return self.send(200, f.read(), "text/html; charset=utf-8")
            if u.path == "/summary":
                p = os.path.join(STATE["folder"], WORKDIR, "MORNING_SUMMARY.html") if STATE["folder"] else ""
                if p and os.path.exists(p):
                    with open(p, "rb") as f:
                        return self.send(200, f.read(), "text/html; charset=utf-8")
                return self.send(200, b"<p style='font-family:serif'>No summary yet: run the full loop (or Export) once.</p>", "text/html; charset=utf-8")
            if u.path == "/api/state":
                with LOCK:
                    m = STATE["map"]
                    return self.send(200, {"folder": STATE["folder"], "workbook": STATE["workbook"], "llm": STATE["llm"], "model": STATE["model"],
                                           "map": m, "docs": STATE["docs"], "progress": PROG, "types": {k: v[0] for k, v in rules.DOC_TYPES.items()},
                                           "statuses": workbook.DT_STATUSES, "ocr": bool(extract.tesseract()), "models": extract.ollama_models(),
                                           "oda": bool(cad.oda_path()), "learned": learn.count(), "purposes": {k: v[0] for k, v in cad.PURPOSES.items()}, "watch": WATCH, "cad": STATE["cad"]})
            if u.path == "/api/whoami":
                return self.send(200, {"folder": STATE["folder"], "port": PORT})
            if u.path == "/api/progress":
                return self.send(200, PROG)
            if u.path == "/api/text":
                d = self.doc(u.query)
                if not d:
                    return self.send(404, {"error": "not found"})
                p = text_path(d["id"])
                return self.send(200, {"text": open(p, encoding="utf-8").read() if os.path.exists(p) else ""})
            if u.path == "/file":
                d = self.doc(u.query)
                if not d:
                    return self.send(404, {"error": "not found"})
                p = os.path.realpath(os.path.join(STATE["folder"], d["rel"]))
                if not p.startswith(os.path.realpath(STATE["folder"]) + os.sep):
                    return self.send(403, {"error": "outside folder"})
                ct = {".pdf": "application/pdf", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".txt": "text/plain; charset=utf-8",
                      ".csv": "text/plain; charset=utf-8", ".webp": "image/webp", ".bmp": "image/bmp"}.get(d["ext"], "application/octet-stream")
                with open(p, "rb") as f:
                    return self.send(200, f.read(), ct)
            if u.path == "/cadpdf":
                d = self.doc(u.query)
                base = os.path.realpath(os.path.join(STATE["folder"], WORKDIR))
                p = os.path.realpath(os.path.join(base, d.get("cad_pdf", ""))) if d and d.get("cad_pdf") else ""
                if not p or not p.startswith(base + os.sep) or not os.path.exists(p):
                    return self.send(404, {"error": "no drawing PDF"})
                with open(p, "rb") as f:
                    return self.send(200, f.read(), "application/pdf")
            return self.send(404, {"error": "unknown"})
        except Exception as e:
            traceback.print_exc()
            return self.send(500, {"error": str(e)})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        try:
            b = self.body()
            if u.path in ("/api/kickoff", "/api/gaps", "/api/export", "/api/scan", "/api/run-loop", "/api/decide", "/api/signoff") and not STATE["map"]:
                return self.send(400, {"error": "Open a project first: paste the project folder and workbook paths at the top and click Open project."})
            if u.path == "/api/open-project":
                folder, wbp = b.get("folder", "").strip().strip('"'), b.get("workbook", "").strip().strip('"')
                if not os.path.isdir(folder):
                    return self.send(400, {"error": "Folder not found: %s" % folder})
                if not os.path.isfile(wbp):
                    return self.send(400, {"error": "Workbook not found: %s" % wbp})
                try:
                    with LOCK:
                        load_state(folder, wbp)
                except RuntimeError as e:
                    return self.send(409, {"error": str(e)})
                return self.send(200, {"ok": True})
            if u.path == "/api/scan":
                if PROG["running"]:
                    return self.send(409, {"error": "Scan already running"})
                STATE["llm"], STATE["model"] = b.get("llm", "off"), b.get("model", "")
                STATE["cad"] = bool(b.get("cad", True))
                if b.get("force"):
                    for d in STATE["docs"]:
                        d.pop("sha1", None)
                threading.Thread(target=scan, daemon=True).start()
                return self.send(200, {"ok": True})
            if u.path == "/api/decide":
                with LOCK:
                    d = next((x for x in STATE["docs"] if x["id"] == b.get("id")), None)
                    if not d:
                        return self.send(404, {"error": "not found"})
                    if b.get("status") == "clear":
                        d.pop("decision", None)
                    else:
                        d["decision"] = {"status": b["status"], "type": b.get("type", d.get("type")), "rows": [int(r) for r in b.get("rows", [])],
                                         "dt_status": b.get("dt_status", ""), "fields": b.get("fields", []), "note": b.get("note", ""), "at": now()}
                        d["flags"] = [f for f in d.get("flags", []) if not f.startswith("File changed")]
                        learn.record(STATE["map"]["title"], d, d["decision"], {r["row"]: r for r in STATE["map"]["rows"]})
                    save_state()
                return self.send(200, {"ok": True})
            if u.path == "/api/run-loop":
                if PROG["running"]:
                    return self.send(409, {"error": "Already running"})
                STATE["llm"], STATE["model"] = b.get("llm", STATE["llm"]), b.get("model", STATE["model"])
                STATE["cad"] = bool(b.get("cad", STATE["cad"]))
                threading.Thread(target=run_loop, daemon=True).start()
                return self.send(200, {"ok": True})
            if u.path == "/api/watch":
                WATCH["on"] = bool(b.get("on"))
                WATCH["minutes"] = max(2, int(b.get("minutes", 10)))
                WATCH["next"] = None
                return self.send(200, WATCH)
            if u.path == "/api/signoff":
                ids = set(b.get("ids", []))
                with LOCK:
                    n = 0
                    for d in STATE["docs"]:
                        dec = d.get("decision") or {}
                        if d["id"] in ids and dec.get("status") == "auto":
                            dec.update({"status": "approved", "signed": now()})
                            n += 1
                    save_state()
                return self.send(200, {"signed": n})
            if u.path == "/api/version":
                with LOCK:
                    d = next((x for x in STATE["docs"] if x["id"] == b.get("id")), None)
                    if not d:
                        return self.send(404, {"error": "not found"})
                    if b.get("action") == "current":
                        for x in STATE["docs"]:
                            if (x.get("version") or {}).get("family") and (x.get("version") or {}).get("family") == (d.get("version") or {}).get("family"):
                                x.pop("version_override", None)
                        d["version_override"] = "current"
                    else:
                        d.pop("version_override", None)
                    apply_versions()
                    save_state()
                return self.send(200, {"ok": True})
            if u.path == "/api/cad-purpose":
                d = next((x for x in STATE["docs"] if x["id"] == b.get("id")), None)
                if not d or d["ext"] not in DRAWING_EXT:
                    return self.send(404, {"error": "not a drawing"})
                if PROG["running"]:
                    return self.send(409, {"error": "Wait for the scan to finish, then change the drawing type"})

                def redo():
                    PROG.update({"running": True, "current": "Re-reading %s as %s" % (d["rel"], b.get("purpose") or "auto")})
                    try:
                        dec = d.pop("decision", None)
                        d["cad_purpose_override"] = b.get("purpose", "")
                        d["sha1"] = ""  # force a fresh read
                        nd = review_one(os.path.join(STATE["folder"], d["rel"]), d["rel"], d, STATE["map"])
                        nd["cad_purpose_override"] = b.get("purpose", "")
                        if dec and dec.get("status") != "auto":
                            nd["decision"] = dict(dec, stale=True)
                            nd["flags"].append("Drawing re-read as a different type: check the decision again")
                        with LOCK:
                            STATE["docs"] = [nd if x["rel"] == d["rel"] else x for x in STATE["docs"]]
                            apply_versions()
                            save_state()
                    finally:
                        PROG["running"] = False
                threading.Thread(target=redo, daemon=True).start()
                return self.send(200, {"ok": True})
            if u.path == "/api/materials":
                with LOCK:
                    t, l = materials.aggregate(STATE["docs"])
                fams = {}
                for d in STATE["docs"]:
                    v = d.get("version") or {}
                    if v.get("family"):
                        fams.setdefault(v["family"], []).append({"id": d["id"], "rel": d["rel"], "role": v["role"], "basis": v.get("basis", ""),
                                                                 "rev": d.get("rev_label", ""), "drg": d.get("drawing_no", "")})
                return self.send(200, {"totals": t, "lines": l, "families": fams, "index": PROG.get("index")})
            if u.path == "/api/gaps":
                return self.send(200, {"gaps": gaps()})
            if u.path == "/api/kickoff":
                def _d(v):
                    try:
                        return datetime.datetime.strptime(v, "%Y-%m-%d") if v else None
                    except ValueError:
                        return None
                with LOCK:
                    return self.send(200, kickoff.build(STATE["workbook"], STATE["folder"], {"design": _d(b.get("design")), "final": _d(b.get("final"))},
                                                        make_folders=bool(b.get("folders"))))
            if u.path == "/api/export":
                if PROG.get("exporting"):
                    return self.send(409, {"error": "An export is already being built, please wait"})
                interim = PROG["running"]
                PROG["exporting"] = True
                was = PROG["running"]
                PROG["running"] = True
                try:
                    with LOCK:
                        return self.send(200, export(interim=interim))
                finally:
                    PROG["exporting"] = False
                    PROG["running"] = was or PROG["loop"]
            if u.path == "/api/open-file":
                d = self.doc("id=" + b.get("id", ""))
                if d and hasattr(os, "startfile"):
                    os.startfile(os.path.join(STATE["folder"], d["rel"]))
                    return self.send(200, {"ok": True})
                return self.send(400, {"error": "Opening files directly works on Windows only"})
            if u.path == "/api/open-folder":
                p = os.path.dirname(b.get("path", "")) or STATE["folder"]
                if hasattr(os, "startfile") and os.path.isdir(p):
                    os.startfile(p)
                return self.send(200, {"ok": True})
            return self.send(404, {"error": "unknown"})
        except Exception as e:
            traceback.print_exc()
            return self.send(500, {"error": "%s: %s" % (type(e).__name__, e)})


def main():
    if len(sys.argv) >= 4 and sys.argv[1] == "--scan":
        load_state(sys.argv[2], sys.argv[3])
        if len(sys.argv) >= 6:
            STATE["llm"], STATE["model"] = sys.argv[4], sys.argv[5]
        scan()
        release_lock()
        print(json.dumps({"files": len(STATE["docs"]), "error": PROG["error"]}))
        return
    if len(sys.argv) >= 4 and sys.argv[1] == "--kickoff":
        # --kickoff FOLDER WORKBOOK [design yyyy-mm-dd] [final yyyy-mm-dd] [--folders]
        ds = [datetime.datetime.strptime(a, "%Y-%m-%d") for a in sys.argv[4:6] if re.match(r"\d{4}-\d\d-\d\d$", a)]
        print(json.dumps(kickoff.build(sys.argv[3], sys.argv[2], {"design": ds[0] if ds else None, "final": ds[1] if len(ds) > 1 else None},
                                       make_folders="--folders" in sys.argv), indent=1, default=str))
        return
    if len(sys.argv) >= 2 and sys.argv[1] == "--selftest":
        import selftest
        sys.exit(1 if selftest.run(sys.modules[__name__]) else 0)
    if len(sys.argv) >= 4 and sys.argv[1] == "--loop":
        load_state(sys.argv[2], sys.argv[3])
        run_loop()
        release_lock()
        print(json.dumps(PROG.get("last"), default=str, indent=1), PROG["error"])
        return
    threading.Thread(target=watcher, daemon=True).start()
    global PORT
    srv = None
    for port in range(8765, 8785):  # each window gets its own port, so several projects can run side by side
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), H)
            PORT = port
            break
        except OSError:
            continue
    if srv is None:
        print("No free port between 8765 and 8784. Close some Evidence Desk windows and try again.")
        return
    import atexit
    atexit.register(release_lock)
    url = "http://127.0.0.1:%d/" % PORT
    print("IGBC Evidence Desk running at %s  (close this window to stop)" % url)
    if "--no-browser" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
