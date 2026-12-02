"""Learning from the reviewer's corrections, kept on this PC and shared by all projects.

When you approve a file, the tool remembers, per rating system:
  * the supplier (GSTIN) or file-name pattern -> document type and the tracker lines you ticked;
  * a value type on a credit tab -> the workbook input you chose for it.
On later scans these choices are applied first. learned.json sits next to evidence_desk.py; delete it to start fresh.
"""
import os, re, json, threading

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "learned.json")
_LOCK = threading.Lock()


def _load():
    try:
        with open(PATH, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"keys": {}, "targets": {}, "n": 0}


def _save(db):
    tmp = PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=1)
    os.replace(tmp, PATH)


def doc_keys(d):
    """Identities that carry over to the next project: supplier GSTIN, and the file-name pattern without numbers or dates."""
    keys = []
    gst = next((f["value"] for f in d.get("fields", []) if f["key"] == "gstin"), "")
    if gst:
        keys.append("gst:" + gst)
    base = os.path.splitext(os.path.basename(d["rel"]))[0].lower()
    words = [w for w in re.findall(r"[a-z]{3,}", base) if w not in ("copy", "final", "rev", "new", "old", "scan", "img", "pdf", "doc", "page")]
    if len(words) >= 2:
        keys.append("name:" + " ".join(words[:3]))
    return keys


def row_key(r):
    return "%s|%s" % (r["tab"], r["doc"][:90])


def record(rating, d, dec, rows_by):
    if dec.get("status") not in ("approved", "needs_fix"):
        return
    with _LOCK:
        db = _load()
        for k in doc_keys(d):
            e = db["keys"].setdefault(rating + "||" + k, {"type": {}, "rows": {}})
            if dec.get("type"):
                e["type"][dec["type"]] = e["type"].get(dec["type"], 0) + 1
            for r in dec.get("rows", []):
                if r in rows_by:
                    rk = row_key(rows_by[r])
                    e["rows"][rk] = e["rows"].get(rk, 0) + 1
        for f in dec.get("fields", []):
            if f.get("accept") and f.get("target"):
                tabs = {rows_by[r]["tab"] for r in dec.get("rows", []) if r in rows_by}
                for t in tabs or {""}:
                    k = "%s||%s||%s" % (rating, f["key"].split(":s")[0], t)
                    e = db["targets"].setdefault(k, {})
                    e[f.get("target_label") or f["target"]] = e.get(f.get("target_label") or f["target"], 0) + 1
        db["n"] = db.get("n", 0) + 1
        _save(db)


def apply(rating, d, rows, wmap):
    """Adjust a fresh reading with what was learned. Returns (type or None, rows with learned ones first, note)."""
    db = _load()
    rk = {row_key(r): r["row"] for r in wmap["rows"]}
    typ, boost = None, {}
    for k in doc_keys(d):
        e = db["keys"].get(rating + "||" + k)
        if not e:
            continue
        if e["type"]:
            typ = max(e["type"], key=e["type"].get)
        for key, n in e["rows"].items():
            if key in rk:
                boost[rk[key]] = boost.get(rk[key], 0) + n
    if not boost and not typ:
        return None, rows, ""
    learned = [(r, 20.0 + n) for r, n in sorted(boost.items(), key=lambda x: -x[1])]
    rest = [x for x in rows if x[0] not in boost]
    return typ, learned + rest, "Matched from your earlier decisions on similar files"


def target_for(rating, field_key, tabs, names):
    db = _load()
    by_label = {n["label"]: n["name"] for n in names}
    by_name = {n["name"] for n in names}
    for t in list(tabs) + [""]:
        e = db["targets"].get("%s||%s||%s" % (rating, field_key.split(":s")[0], t))
        if e:
            best = max(e, key=e.get)
            if best in by_name:
                return best
            if best in by_label:
                return by_label[best]
    return ""


def count():
    return _load().get("n", 0)
