"""Versions and duplicates across the project folder.

Before any file is read, the whole folder is indexed by name, folder, size, date and fingerprint. Files are
grouped into families of the same document:
  * by name, once revision marks, dates and words like old / new / final / copy are stripped
    (Landscape_Plan_R1.dwg and Landscape Plan Rev 3.dwg are one family);
  * by content, as files are read: the same drawing number (LS-01) or the same certificate number.
Within a family the newest is CURRENT and the rest are SUPERSEDED. Newest is decided by, in order:
folder words (Old, Superseded, Archive ... against Latest, Current, GFC ...), revision (R3 > R1, Rev C > Rev B,
numbered revisions above lettered ones), validity date for certificates, date in the name, then file date.
Identical files (same fingerprint) are duplicates. Invoices are never versions: they are added up instead.
You can always overrule the choice on the review page.
"""
import os, re, difflib, datetime

OLD_WORDS = ("old", "superseded", "archive", "archived", "obsolete", "previous", "outdated", "earlier", "backup", "do not use")
NEW_WORDS = ("latest", "current", "final", "gfc", "good for construction", "issued for construction", "ifc", "as built", "as-built", "approved", "revised")
STRIP_WORDS = r"\b(old|new|latest|current|final|updated|revised|copy|draft|superseded|gfc|ifc|issued|for|construction|approval|approved|as ?built|backup|v\d+|r\d+|rev\s*[a-z0-9]{1,3})\b"
ADDITIVE_NAME = re.compile(r"(invoice|\binv\b|bill|challan|receipt|\bpo\b|purchase order|delivery note|manifest|weigh|gate pass)", re.I)
REV_RX = [re.compile(r"\brev(?:ision)?[\s._\-:]*([a-z]|\d{1,3})\b", re.I), re.compile(r"(?:^|[_\-\s.])r(\d{1,2})(?:$|[_\-\s.])", re.I),
          re.compile(r"(?:^|[_\-\s.])v(\d{1,2})(?:$|[_\-\s.])", re.I)]
DRG_RX = re.compile(r"(?:drawing|drg|dwg|sheet)\s*(?:no|number|#)\.?\s*[:\-]?\s*([A-Z0-9][A-Z0-9\-/_.]{2,20})", re.I)
DATE_RX = [re.compile(r"(20\d{2})[\-_.]?(\d{2})[\-_.]?(\d{2})"), re.compile(r"(\d{2})[\-_.](\d{2})[\-_.](20\d{2}|\d{2})")]


def rev_of(s):
    """(rank, label) from a name or text; numbered revisions rank above lettered ones."""
    for rx in REV_RX:
        m = rx.search(s)
        if m:
            v = m.group(1).lower()
            return (100 + int(v), "Rev " + v.upper()) if v.isdigit() else (ord(v) - 96, "Rev " + v.upper())
    return (0, "")


def date_in(s):
    for i, rx in enumerate(DATE_RX):
        m = rx.search(s)
        if not m:
            continue
        try:
            if i == 0:
                return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            y = int(m.group(3))
            return datetime.date(y + 2000 if y < 100 else y, int(m.group(2)), int(m.group(1)))
        except ValueError:
            continue
    return None


def folder_hint(rel):
    parts = [p.lower() for p in re.split(r"[\\/]", rel)]
    low = " ".join(parts)
    if any(w in low for w in OLD_WORDS):
        return -1
    if any(w in low for w in NEW_WORDS):
        return 1
    return 0


def name_key(rel):
    """Family key from the file name, or '' when the name says nothing useful or the file is additive (invoice...)."""
    base = os.path.splitext(os.path.basename(rel))[0].lower()
    if ADDITIVE_NAME.search(base) or os.path.splitext(rel)[1].lower() in (".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff", ".bmp", ".webp"):
        return ""  # photos are never versions of each other; invoices are added up instead
    k = re.sub(r"\(\d+\)|-\s*copy", " ", base)
    for rx in DATE_RX:
        k = rx.sub(" ", k)
    k = re.sub(STRIP_WORDS, " ", k.replace("_", " ").replace("-", " ").replace(".", " "))
    k = re.sub(r"[^a-z0-9]+", " ", k).strip()
    words = [w for w in re.findall(r"[a-z]{3,}", k) if w not in ("img", "dsc", "image", "photo", "scan", "whatsapp", "pic", "screenshot", "doc", "page")]
    return k if words and len(k.replace(" ", "")) >= 4 else ""


def drawing_no(text):
    m = DRG_RX.search(text[:20000])
    return m.group(1).upper().strip("._-/") if m else ""


def rank(d):
    """Sort key: higher is newer."""
    over = 1 if d.get("version_override") == "current" else 0
    vu = d.get("valid_until") or ""
    nd = date_in(os.path.basename(d["rel"]))
    return (over, folder_hint(d["rel"]), d.get("rev_rank", 0), vu, nd.isoformat() if nd else "", d.get("mtime", 0))


def basis(a, b):
    """Plain-language reason why a is newer than b."""
    if a.get("version_override") == "current":
        return "chosen by reviewer"
    if folder_hint(a["rel"]) != folder_hint(b["rel"]):
        return "folder name (%s)" % ("old / archive folder" if folder_hint(b["rel"]) < 0 else "latest / final folder")
    if a.get("rev_rank", 0) != b.get("rev_rank", 0):
        return "revision %s against %s" % (a.get("rev_label") or "none", b.get("rev_label") or "none")
    if (a.get("valid_until") or "") != (b.get("valid_until") or ""):
        return "validity %s against %s" % (a.get("valid_until") or "none", b.get("valid_until") or "none")
    da, db = date_in(os.path.basename(a["rel"])), date_in(os.path.basename(b["rel"]))
    if da != db:
        return "date in name %s against %s" % (da or "none", db or "none")
    return "file date (newer copy on disk)"


CAD_EXT = (".dwg", ".dxf")


def fmt_class(rel):
    """A DWG and the PDF of the same sheet are companions, not versions: compare like with like only."""
    return " (CAD)" if os.path.splitext(rel)[1].lower() in CAD_EXT else ""


def families(docs):
    """Group docs: name families (fuzzy), drawing-number families and certificate-number families."""
    groups = {}
    if docs and all("name_family" in d for d in docs):  # families already found by the first pass
        for d in docs:
            if d["name_family"]:
                groups.setdefault(d["name_family"] + fmt_class(d["rel"]), []).append(d)
        keyed = []
    else:
        keyed = [(d, d.get("name_key") or "") for d in docs]
    reps = []  # (key, family id)
    for d, k in keyed:
        if not k:
            continue
        fid = None
        for rk, rid in reps:
            if rk == k or (abs(len(rk) - len(k)) < 6 and difflib.SequenceMatcher(None, rk, k).ratio() >= 0.9):
                fid = rid
                break
        if fid is None:
            fid = "name:" + k
            reps.append((k, fid))
        groups.setdefault(fid + fmt_class(d["rel"]), []).append(d)
    for d in docs:
        if d.get("drawing_no"):
            groups.setdefault("drg:" + d["drawing_no"] + fmt_class(d["rel"]), []).append(d)
        cn = next((f["value"] for f in d.get("fields", []) if f["key"] == "cert_no"), "")
        if cn:
            groups.setdefault("cert:" + cn, []).append(d)
    groups = {k: v for k, v in groups.items() if len({x["rel"] for x in v}) > 1}
    # one document can be caught by name, drawing number and certificate number: merge groups that share a file
    merged = []
    for k, v in groups.items():
        rels = {x["rel"] for x in v}
        hit = [m for m in merged if m["rels"] & rels]
        for m in hit:
            merged.remove(m)
        keys = [k] + [kk for m in hit for kk in m["keys"]]
        members = v + [x for m in hit for x in m["docs"]]
        merged.append({"keys": keys, "rels": rels.union(*[m["rels"] for m in hit]) if hit else rels, "docs": members})
    pri = {"drg": 0, "cert": 1, "name": 2}
    out = {}
    for m in merged:
        fid = sorted(m["keys"], key=lambda x: pri.get(x.split(":", 1)[0], 3))[0]
        seen, docs_ = set(), []
        for x in m["docs"]:
            if x["rel"] not in seen:
                seen.add(x["rel"])
                docs_.append(x)
        out[fid] = docs_
    return out


def resolve(docs):
    """Set d['version'] on every doc. Returns list of (doc, old_role, new_role) that changed."""
    before = {d["rel"]: (d.get("version") or {}).get("role", "single") for d in docs}
    for d in docs:
        d["version"] = {"role": "single"}
    by_sha = {}
    for d in docs:
        if d.get("sha1"):
            by_sha.setdefault(d["sha1"], []).append(d)
    for fid, members in families(docs).items():
        uniq = {}
        for m in members:
            uniq.setdefault(m.get("sha1") or m["rel"], m)  # identical copies count once here
        ms = sorted(uniq.values(), key=rank, reverse=True)
        if len(ms) < 2:
            continue
        top = ms[0]
        tie = rank(ms[0])[:5] == rank(ms[1])[:5] and abs(ms[0].get("mtime", 0) - ms[1].get("mtime", 0)) < 120
        if top["version"]["role"] != "superseded":
            top["version"] = {"role": "current", "family": fid, "others": [m["rel"] for m in ms[1:]], "tie": tie}
        for m in ms[1:]:
            if m["version"].get("role") == "superseded":
                continue
            if tie and m is ms[1]:
                m["version"] = {"role": "unclear", "family": fid, "by": top["rel"], "basis": "could not tell which is newer"}
            else:
                m["version"] = {"role": "superseded", "family": fid, "by": top["rel"], "basis": basis(top, m)}
    changed = []
    for d in docs:
        new = d["version"]["role"]
        if before.get(d["rel"]) != new:
            changed.append((d, before.get(d["rel"]), new))
    return changed


def version_flag(d):
    v = d.get("version") or {}
    if v.get("role") == "superseded":
        return "Superseded by %s (%s)" % (v["by"], v["basis"])
    if v.get("role") == "unclear":
        return "Possible other version of %s; could not tell which is newer – choose on the review page" % v["by"]
    if v.get("role") == "current" and v.get("others"):
        return "Current version; older: %s" % ", ".join(v["others"][:4])
    return ""
