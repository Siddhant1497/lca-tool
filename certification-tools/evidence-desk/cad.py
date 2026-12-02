"""Read AutoCAD drawings on this computer.

DWG -> DXF with the free ODA File Converter (if installed); DXF is read with ezdxf.
The original DWG is never changed. Converted copies live in <project>\\_evidence_desk\\cad\\<file id>\\ with a
source.json that records the original path, size, SHA-1 and conversion date, and every PDF page carries a stamp
naming the original file, so a figure can always be traced back to the drawing it came from.

What is taken off: drawing units, layers, closed-polyline and hatch areas by layer, block counts (trees,
fixtures, parking, chargers...), text and room tags with the area of the room outline they sit in, dimension
values, and checks (dimension text overridden, area written in a room tag that does not match the outline).
"""
import os, re, glob, json, shutil, subprocess, tempfile, datetime, textwrap, logging

logging.getLogger("ezdxf").setLevel(logging.ERROR)  # proxy-object notices are expected; they are counted and reported instead

LARGE_MB = 40          # above this a DXF is streamed entity by entity instead of loaded whole
RENDER_MAX_ENTITIES = 120000  # above this no reference PDF is drawn (open the original in AutoCAD instead)
UNITS = {0: None, 1: ("inch", 0.0254), 2: ("feet", 0.3048), 4: ("mm", 0.001), 5: ("cm", 0.01), 6: ("m", 1.0)}

def oda_path():
    pats = [r"C:\Program Files\ODA\ODAFileConverter*\ODAFileConverter.exe", r"C:\Program Files (x86)\ODA\ODAFileConverter*\ODAFileConverter.exe"]
    hits = []
    for p in pats:
        hits += glob.glob(p)
    return sorted(hits)[-1] if hits else shutil.which("ODAFileConverter")


def convert_dwg(src, outdir):
    """Convert one DWG to DXF. Returns (dxf path or None, note)."""
    exe = oda_path()
    if not exe:
        return None, "DWG: install ODA File Converter (free) to read it, or export the drawing to DXF / PDF"
    tin = tempfile.mkdtemp()
    tout = tempfile.mkdtemp()
    shutil.copy2(src, os.path.join(tin, os.path.basename(src)))
    try:
        subprocess.run([exe, tin, tout, "ACAD2018", "DXF", "0", "1", "*.DWG"], timeout=300, capture_output=True)
        dxf = [f for f in os.listdir(tout) if f.lower().endswith(".dxf")]
        if not dxf:
            return None, "DWG conversion produced no DXF (file may be damaged or a newer DWG format)"
        os.makedirs(outdir, exist_ok=True)
        dst = os.path.join(outdir, os.path.splitext(os.path.basename(src))[0] + ".dxf")
        shutil.move(os.path.join(tout, dxf[0]), dst)
        return dst, "Converted from DWG with ODA File Converter"
    except Exception as e:
        return None, "DWG conversion failed (%s)" % type(e).__name__
    finally:
        shutil.rmtree(tin, ignore_errors=True)
        shutil.rmtree(tout, ignore_errors=True)


def _area(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i][0], pts[i][1]
        x2, y2 = pts[(i + 1) % len(pts)][0], pts[(i + 1) % len(pts)][1]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2.0


def _inside(pt, poly):
    x, y = pt
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i][0], poly[i][1]
        xj, yj = poly[j][0], poly[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def _group(name, groups):
    n = name.lower().replace("_", " ").replace("-", " ")
    for key, words, _ in groups:
        if any(w in n for w in words):
            return key
    return None


# ---------- what each kind of drawing is read for ----------
# Only the purpose of the drawing is taken off: a landscape plan gives landscape areas and trees, a lighting
# layout gives fittings per room and LPD, a floor plan gives rooms and windows, an elevation gives WWR.
PURPOSES = {
    "landscape": ("Landscape plan", ["landscape", "softscape", "hardscape", "planting", "plantation", "lawn", "turf", "horticulture", "ls-", "tree plan"]),
    "site": ("Site / master plan", ["site plan", "master plan", "layout plan", "site layout", "plot plan", "site boundary", "sp-", "parking plan", "key plan"]),
    "floor_plan": ("Floor plan (rooms and windows)", ["floor plan", "ground floor", "first floor", "typical floor", "basement plan", "gf plan", "ff plan", "furniture layout", "door window schedule", "window schedule", "working drawing"]),
    "elevation": ("Elevation / facade (WWR)", ["elevation", "facade", "façade", "elev"]),
    "lighting": ("Lighting layout (fittings and LPD)", ["lighting", "light layout", "luminaire", "electrical layout", "el-", "elec", "lux", "fixture layout"]),
    "plumbing": ("Plumbing / toilet layout (fixtures)", ["plumbing", "sanitary", "toilet detail", "toilet layout", "ph-", "water supply", "drainage", "public health"]),
}
LAYER_HINTS = {
    "landscape": ["soft", "landscape", "lawn", "turf", "shrub", "tree", "plant", "green", "paver", "hardscape"],
    "site": ["site", "plot", "boundary", "road", "parking", "footprint", "bldg outline", "building outline", "compound"],
    "floor_plan": ["room", "door", "window", "wall", "furniture", "a-area", "space"],
    "elevation": ["glaz", "glass", "facade", "curtain", "elev"],
    "lighting": ["light", "lgt", "lum", "elec", "e-lt"],
    "plumbing": ["plumb", "sanit", "ph-", "toilet", "wc", "cp fit", "fixture"],
}
LS_CATS = [("paver", ["paver", "grass paver", "open grid", "open-grid", "grasscrete"]), ("turf", ["turf", "lawn", "grass"]),
           ("water", ["water body", "pond", "pool"]), ("hardscape", ["hard", "paving", "paved", "pathway", "walkway", "road", "driveway", "deck"]),
           ("softscape", ["soft", "landscape", "plant", "garden", "veg", "shrub", "green", "ground cover"])]
LS_HINTS = {"softscape": ["softscape", "vegetation", "landscape"], "turf": ["turf", "lawn"], "hardscape": ["hardscape"], "paver": ["paver", "open-grid"], "water": ["water body"]}
TREE_W, SHRUB_W = ["tree", "palm", "neem", "peepal", "mango", "ashoka"], ["shrub", "bush", "hedge"]
WIN_W = ["window", "win", "glaz", "vent", "ventilator", "fixed glass", "casement", "sliding"]
WIN_CODE = re.compile(r"^(?:W|V|FW|CW|SW|GW|KW|WD|WIN)[\-\s]?\d{1,2}[A-Z]?$", re.I)
SCHED_RX = re.compile(r"\b((?:W|V|FW|CW|SW|GW|KW|WD|WIN)[\-\s]?\d{1,2}[A-Z]?)\b.*?(\d{3,4})\s*(?:mm)?\s*[xX×*]\s*(?:mm)?\s*(\d{3,4})", re.I)
LIGHT_W = ["light", "lum", "led", "lamp", "downlight", "down light", "panel", "tube", "batten", "spot", "fixture", "fitting", "bulkhead", "pole"]
PLUMB = [("WC", ["wc", "toilet", "commode", "ewc", "iwc", "water closet"]), ("Urinal", ["urinal"]), ("Wash basin", ["basin", "lavatory", "wash hand"]),
         ("Sink", ["sink"]), ("Shower", ["shower"]), ("Health faucet", ["health faucet", "jet spray"]), ("Tap / faucet", ["tap", "faucet", "bib", "pillar cock"])]


def _has(s, words):
    s = s.lower().replace("_", " ")
    return any(w in s for w in words)


def detect_purposes(label, texts, layer_names, block_names):
    """Score each purpose from file name (strong), title-block text and layer / block names."""
    name = os.path.basename(label).lower().replace("_", " ")
    big = " ".join(t["text"].lower() for t in sorted(texts, key=lambda t: -t.get("h", 0))[:60])
    lays = " ".join(l.lower() for l in layer_names) + " " + " ".join(b.lower() for b in block_names)
    score = {}
    for p, (_, words) in PURPOSES.items():
        s = 4 * sum(w in name for w in words) + 2 * sum(w in big for w in words) + 0.5 * sum(h in lays for h in LAYER_HINTS[p])
        if s:
            score[p] = s
    if not score:
        return []
    top = max(score.values())
    return [p for p, s in sorted(score.items(), key=lambda x: -x[1]) if s >= max(2, 0.6 * top)]


def _dist_to_poly(pt, poly):
    x, y = pt
    best = None
    for i in range(len(poly)):
        x1, y1 = poly[i][0], poly[i][1]
        x2, y2 = poly[(i + 1) % len(poly)][0], poly[(i + 1) % len(poly)][1]
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / ((dx * dx + dy * dy) or 1e-12)))
        d = ((x - x1 - t * dx) ** 2 + (y - y1 - t * dy) ** 2) ** 0.5
        best = d if best is None or d < best else best
    return best or 0.0


def _room_of(pt, rooms, tol):
    rooms = [r for r in rooms if r.get("pts")]
    inside = [r for r in rooms if r["bbox"][0] <= pt[0] <= r["bbox"][2] and r["bbox"][1] <= pt[1] <= r["bbox"][3] and _inside(pt, r["pts"])]
    if inside:
        return min(inside, key=lambda r: r["area"])
    near = [(d, r) for r in rooms for d in [_dist_to_poly(pt, r["pts"])] if d <= tol]
    return min(near, key=lambda x: x[0])[1] if near else None


def _layer_area(ctx, pick):
    """Area per layer for layers chosen by pick(layer). A layer with hatches uses the hatch area; otherwise its closed outlines."""
    out = {}
    lays = {l for l in list(ctx["hatch"]) + [p["layer"] for p in ctx["polys"]] if pick(l)}
    for l in lays:
        if l in ctx["hatch"]:
            out[l] = (ctx["hatch"][l][0], ctx["hatch"][l][1], "hatch")
        else:
            ps = [p for p in ctx["polys"] if p["layer"] == l]
            out[l] = (sum(p["area"] for p in ps), len(ps), "outline")
    return out


def _field(res, key, label, value, unit, quote, hints):
    res["fields"].append({"key": "cad:" + key, "label": label, "unit": unit, "value": str(value), "quote": quote, "source": "drawing", "hints": hints})


ROOM_WORDS = ["office", "room", "toilet", "lobby", "refuge", "meeting", "cabin", "conference", "pantry", "store", "kitchen", "bed", "living",
              "dining", "utility", "corridor", "passage", "stair", "lift", "shaft", "electrical", "server", "reception", "waiting", "hall", "bath",
              "wc", "balcony", "terrace", "parking", "workstation", "work station", "cafeteria", "canteen", "gym", "library", "lab", "class",
              "ward", "icu", "ot ", "lounge", "foyer", "atrium", "retail", "shop", "showroom", "warehouse", "storage", "dock", "plant", "ahu",
              "mep", "dg ", "stp", "pump", "security", "guard", "drive", "ramp", "duct", "locker", "changing", "prayer", "creche", "medical",
              "first aid", "service", "restaurant", "food court", "auditorium", "studio", "puja", "dress", "study", "family", "master", "guest", "maid"]
NOT_ROOM_LAYERS = ["border", "frame", "sheet", "title", "viewport", "vport", "glass", "glaz", "wall", "hatch", "elevation", "comment", "struct",
                   "column", "dim", "furniture", "door", "window", "grid", "beam", "slab", "section", "detail", "landscape", "tree", "light", "elec", "plumb"]
ROOM_LAYERS = ["room", "area", "space", "carpet", "rera", "zone", "a-area", "unit"]
AREA_STMT_WORDS = re.compile(r"(area statement|plot area|site area|built[\s\-]*up area|super built|ground coverage|\bfsi\b|\bfar\b|total area|net plot)", re.I)
AREA_RX = re.compile(r"(\d{1,3}(?:,\d{2,3})+(?:\.\d+)?|\d+(?:\.\d+)?)\s*(sq\.?\s*m(?:t|tr|eter|etre)?s?\.?|sqm|m2|m²|sq\.?\s*ft\.?|sft)", re.I)


def tag_area(text):
    """Area written in a room tag, in m2 (prefers the square-metre figure; converts square feet)."""
    ms = list(AREA_RX.finditer(text))
    for m in ms:
        if not re.search(r"ft|sft", m.group(2), re.I):
            return float(m.group(1).replace(",", ""))
    for m in ms:
        return round(float(m.group(1).replace(",", "")) * 0.092903, 2)
    return None


def room_name(text):
    t = AREA_RX.sub(" ", text)
    t = re.sub(r"\b(c\.?a\.?|carpet area|b\.?u\.?a\.?)(?=[\s:\-]|$)[\s:\-]*", " ", t, flags=re.I)
    t = re.sub(r"[\-:=]+\s*$", "", " ".join(t.split())).strip(" -:.,")
    return t[:50] or text[:50]


def is_room_tag(t):
    s = t["text"].lower()
    if WIN_CODE.match(t["text"].strip()) or _has(t["layer"], ["border", "title", "dim", "grid", "note", "comment"]) or AREA_STMT_WORDS.search(t["text"]):
        return False
    if len(s) > 120:
        return False
    return bool(re.search(r"[a-z]{3,}", s)) and (any(w in s + " " for w in ROOM_WORDS) or bool(AREA_RX.search(t["text"])))


def _rooms(ctx):
    """Rooms from tags. A tag that states its area is matched to the outline closest to that area (within 30%),
    otherwise its stated area is used; a tag without area takes the smallest plausible outline around it."""
    if "rooms" in ctx:
        return ctx["rooms"]
    rooms = []
    polys = [p for p in ctx["polys"] if 0.8 <= p["area"] <= 20000 and not _has(p["layer"], NOT_ROOM_LAYERS)]
    for tx in ctx["texts"]:
        if not is_room_tag(tx):
            continue
        cand = [p for p in polys if p["bbox"][0] <= tx["pt"][0] <= p["bbox"][2] and p["bbox"][1] <= tx["pt"][1] <= p["bbox"][3] and _inside(tx["pt"], p["pts"])]
        stated = tag_area(tx["text"])
        p, src = None, ""
        if stated:
            close = [c for c in cand if abs(c["area"] - stated) <= 0.3 * stated]
            if close:
                p = min(close, key=lambda c: abs(c["area"] - stated))
                src = "outline"
            else:
                src = "tag"
        else:
            roomish = [c for c in cand if _has(c["layer"], ROOM_LAYERS)]
            pool = roomish or [c for c in cand if c["area"] <= 1000]
            if pool:
                p = min(pool, key=lambda c: c["area"])
                src = "outline"
        if not p and not stated:
            continue
        if p and any(r.get("handle") == p["handle"] for r in rooms):
            continue
        area = stated if stated else round(p["area"], 2)  # the architect's stated figure wins; the outline is the check
        src = ("tag (outline %.2f)" % p["area"]) if (p and stated) else ("tag" if stated else "outline")
        r = {"name": room_name(tx["text"]), "tag": tx["text"][:80], "area": area, "stated": stated, "src": src, "outline": round(p["area"], 2) if p else None, "layer": p["layer"] if p else tx["layer"],
             "handle": p["handle"] if p else "tag%d" % len(rooms), "pts": p["pts"] if p else [], "bbox": p["bbox"] if p else (tx["pt"][0], tx["pt"][1], tx["pt"][0], tx["pt"][1])}
        rooms.append(r)
        if p and stated and abs(p["area"] - stated) > max(0.5, 0.03 * stated):
            ctx["checks"].append("Room '%s': tag says %.2f m2, outline measures %.2f m2 (%+.0f%%; walls or carpet vs built-up?) – handle %s" % (
                r["name"], stated, p["area"], 100 * (p["area"] - stated) / stated, p["handle"]))
    ctx["rooms"] = rooms
    return rooms


def p_landscape(ctx, res):
    def cat(l):
        for c, words in LS_CATS:
            if _has(l, words):
                return c
        return None
    la = _layer_area(ctx, lambda l: cat(l) is not None)
    tot = {}
    rows = []
    for l, (a, n, how) in sorted(la.items()):
        c = cat(l)
        tot[c] = tot.get(c, 0) + a
        rows.append([c, l, round(a, 2), n, how])
    for c, a in tot.items():
        _field(res, "ls:" + c, "Landscape – %s area (%s)" % (c, c if c != "softscape" else "softscape"), round(a, 2), "m2",
               "%s: %s layers %s" % (ctx["label"], c, ", ".join(r[1] for r in rows if r[0] == c)), LS_HINTS.get(c, []))
    trees, shrubs = {}, {}
    for i in ctx["ins"]:
        if _has(i["name"], TREE_W) or (_has(i["layer"], ["tree"]) and not _has(i["name"], SHRUB_W)):
            trees[i["name"]] = trees.get(i["name"], 0) + 1
        elif _has(i["name"], SHRUB_W) or _has(i["layer"], ["shrub"]):
            shrubs[i["name"]] = shrubs.get(i["name"], 0) + 1
    if trees:
        _field(res, "ls:trees", "Trees – count (trees)", sum(trees.values()), "nos", "%s: tree blocks %s" % (ctx["label"], ", ".join("%s × %d" % kv for kv in trees.items())), ["tree"])
    if shrubs:
        _field(res, "ls:shrubs", "Shrubs – count (shrubs)", sum(shrubs.values()), "nos", "%s: shrub blocks %s" % (ctx["label"], ", ".join("%s × %d" % kv for kv in shrubs.items())), ["shrub"])
    res["tables"].append({"title": "Landscape take-off", "headers": ["Category", "Layer", "Area (m2)", "Objects", "Measured from"], "rows": rows})
    res["tables"].append({"title": "Trees and shrubs", "headers": ["Block", "Type", "Count"], "rows": [[k, "Tree", v] for k, v in trees.items()] + [[k, "Shrub", v] for k, v in shrubs.items()]})
    if not rows:
        res["notes"].append("No landscape layers recognised (looked for soft, turf, lawn, hard, paver, landscape...). Rename the layers or enter areas by hand.")


def p_site(ctx, res):
    rows = []
    site = [p for p in ctx["polys"] if _has(p["layer"], ["site", "plot", "boundary", "property"])]
    if site:
        a = max(p["area"] for p in site)
        rows.append(["Site area", round(a, 2), "largest outline on " + ", ".join(sorted({p["layer"] for p in site}))])
        _field(res, "site:area", "Site area (site)", round(a, 2), "m2", "%s: largest closed outline on site / plot layer" % ctx["label"], ["site area"])
    fp = _layer_area(ctx, lambda l: _has(l, ["footprint", "bldg outline", "building outline", "plinth"]))
    if fp:
        a = sum(v[0] for v in fp.values())
        rows.append(["Building footprint", round(a, 2), ", ".join(fp)])
        _field(res, "site:footprint", "Building footprint (footprint)", round(a, 2), "m2", "%s: layers %s" % (ctx["label"], ", ".join(fp)), ["footprint"])
    hs = _layer_area(ctx, lambda l: _has(l, ["road", "paving", "paved", "hardscape", "driveway", "pathway"]))
    if hs:
        rows.append(["Roads and paving", round(sum(v[0] for v in hs.values()), 2), ", ".join(hs)])
    counts = {}
    for i in ctx["ins"]:
        for lab, words in (("Car parking", ["car", "4w", "parking", "ecs"]), ("Two-wheeler parking", ["2w", "two wheeler", "scooter", "bike"]),
                           ("Bicycle stands", ["cycle", "bicycle"]), ("EV chargers", ["ev ", "ev_", "evc", "charger", "charging"])):
            if _has(i["name"] + " ", words) or _has(i["layer"] + " ", words):
                counts[lab] = counts.get(lab, 0) + 1
                break
    for lab, n in counts.items():
        rows.append([lab, n, "block count"])
        hint = {"Car parking": ["four-wheeler"], "Two-wheeler parking": ["two-wheeler"], "Bicycle stands": ["bicycle", "cycle"], "EV chargers": ["ev", "charging"]}[lab]
        _field(res, "site:" + lab, "%s – count (%s)" % (lab, {"Car parking": "car_parking", "Two-wheeler parking": "two_wheeler", "Bicycle stands": "bicycle", "EV chargers": "ev_charger"}[lab]),
               n, "nos", "%s: block count" % ctx["label"], hint)
    res["tables"].append({"title": "Site take-off", "headers": ["Item", "Value", "Measured from"], "rows": rows})


def _schedule(ctx):
    """Window schedule {code: (w_mm, h_mm)} from text rows, MTEXT lines and table blocks."""
    sched, used = {}, set()
    texts = ctx["texts"] + ctx["table_texts"]
    hs = sorted(t.get("h", 0) for t in texts if t.get("h"))
    tol = (hs[len(hs) // 2] * 0.6) if hs else 0.3 / ctx["k"]
    rows = {}
    for i, t in enumerate(texts):
        rows.setdefault(round(t["pt"][1] / (tol or 1)), []).append((t["pt"][0], i, t["text"]))
    cands = [" ".join(x[2] for x in sorted(r)) for r in rows.values()] + [l for t in texts for l in t["text"].split("\n")]
    for row in cands:
        for m in SCHED_RX.finditer(row):
            code = re.sub(r"[\-\s]", "", m.group(1).upper())
            w, h = int(m.group(2)), int(m.group(3))
            if 200 <= w <= 6000 and 200 <= h <= 6000:
                sched.setdefault(code, (w, h))
    for r in rows.values():
        line = " ".join(x[2] for x in sorted(r))
        if SCHED_RX.search(line):
            used.update(x[1] for x in r)
    return sched, used


def _windows(ctx):
    sched, used = _schedule(ctx)
    inst = []
    for i in ctx["ins"]:
        if _has(i["name"], WIN_W) or _has(i["layer"], ["window", "glaz"]):
            code = next((c for c in sched if re.search(r"(^|[^A-Z0-9])%s([^0-9]|$)" % re.escape(c), i["name"].upper().replace("-", ""))), None)
            inst.append({"code": code or i["name"], "pt": i["pt"], "src": "block"})
    if not inst:
        for k, t in enumerate(ctx["texts"]):
            if k not in used and WIN_CODE.match(t["text"].strip()):
                inst.append({"code": re.sub(r"[\-\s]", "", t["text"].strip().upper()), "pt": t["pt"], "src": "tag"})
    return sched, inst


def p_floor_plan(ctx, res):
    rooms = _rooms(ctx)
    sched, inst = _windows(ctx)
    tol = 1.0 / ctx["k"]
    per = {}
    for w in inst:
        r = _room_of(w["pt"], rooms, tol)
        key = r["handle"] if r else None
        size = sched.get(w["code"])
        a = size[0] * size[1] / 1e6 if size else 0.0
        e = per.setdefault(key, {"n": 0, "a": 0.0, "nosize": 0, "types": {}})
        e["n"] += 1
        e["a"] += a
        e["nosize"] += 0 if size else 1
        e["types"][w["code"]] = e["types"].get(w["code"], 0) + 1
    rows = []
    for r in rooms:
        e = per.get(r["handle"], {"n": 0, "a": 0.0, "nosize": 0, "types": {}})
        rows.append([r["name"], r["area"], r["src"], e["n"], ", ".join("%s × %d" % kv for kv in e["types"].items()), round(e["a"], 2),
                     ("%.1f%%" % (100 * e["a"] / r["area"])) if r["area"] and e["a"] else "", "size missing for %d" % e["nosize"] if e["nosize"] else ""])
    if None in per:
        e = per[None]
        rows.append(["(not inside a room)", "", "", e["n"], ", ".join("%s × %d" % kv for kv in e["types"].items()), round(e["a"], 2), "", ""])
    res["tables"].append({"title": "Rooms and windows", "headers": ["Room", "Floor area (m2)", "Area from", "Windows", "Types", "Window area (m2)", "Window / floor", "Note"], "rows": rows})
    if sched:
        res["tables"].append({"title": "Window schedule read from the drawing", "headers": ["Type", "Width (mm)", "Height (mm)", "Area each (m2)", "Count on plan"],
                          "rows": [[c, w, h, round(w * h / 1e6, 3), sum(1 for x in inst if x["code"] == c)] for c, (w, h) in sorted(sched.items())]})
    if inst and not sched:
        res["notes"].append("Windows found (%d) but no window schedule with sizes was recognised, so window areas are not calculated." % len(inst))
    if not rooms:
        res["notes"].append("No room outlines with room names inside them were found; room areas need closed outlines with the room name placed inside.")
    if sched and inst:
        ta = sum(x[5] for x in rows if isinstance(x[5], float))
        _field(res, "plan:window_area", "Window area on this plan", round(ta, 2), "m2", "%s: %d windows, schedule types %s" % (ctx["label"], len(inst), ", ".join(sched)), ["window area", "glazing area"])


def p_elevation(ctx, res):
    glaz = _layer_area(ctx, lambda l: _has(l, ["glaz", "glass", "window", "curtain", "fenestr", "vent"]))
    walls = [p for p in ctx["polys"] if _has(p["layer"], ["outline", "facade", "elev", "wall", "profile"])]
    g = sum(v[0] for v in glaz.values())
    rows = []
    if walls:
        f = max(p["area"] for p in walls)
        rows.append(["Facade outline", round(f, 2), "largest outline on " + ", ".join(sorted({p["layer"] for p in walls}))])
    else:
        f = max((p["area"] for p in ctx["polys"]), default=0)
        if f:
            rows.append(["Facade outline (largest closed outline, no facade layer found)", round(f, 2), "check"])
    rows.append(["Glazing", round(g, 2), ", ".join(glaz) or "no glazing layer found"])
    if f and g:
        rows.append(["WWR (estimate)", "%.1f%%" % (100 * g / f), "glazing ÷ facade outline on this sheet"])
        _field(res, "elev:wwr", "WWR estimate from this elevation", round(g / f, 4), "", "%s: glazing %.1f m2 / facade %.1f m2" % (ctx["label"], g, f), ["wwr", "window-to-wall", "window to wall"])
    res["tables"].append({"title": "Elevation – window-to-wall", "headers": ["Item", "Value", "From"], "rows": rows})
    res["notes"].append("WWR from one elevation is an estimate; add all elevations and check against the energy model before using it.")


def _watts(ctx):
    """Wattage per fitting type from block attributes, block names (LED_36W) or legend rows (L1 ... 36 W)."""
    legend = {}
    for t in ctx["texts"] + ctx["table_texts"]:
        m = re.search(r"\b([A-Z]{1,3}[\-]?\d{1,2}[A-Z]?)\b.*?(\d{1,3}(?:\.\d)?)\s*W\b", t["text"])
        if m:
            legend.setdefault(m.group(1).replace("-", "").upper(), float(m.group(2)))
    return legend


def p_lighting(ctx, res):
    rooms = _rooms(ctx)
    legend = _watts(ctx)
    tol = 0.5 / ctx["k"]
    per, types = {}, {}
    for i in ctx["ins"]:
        if not (_has(i["name"], LIGHT_W) or _has(i["layer"], ["light", "lgt", "lum", "e-lt"])):
            continue
        w = None
        for s in [i["name"]] + i["attribs"]:
            m = re.search(r"(\d{1,3}(?:\.\d)?)\s*W\b", s, re.I)
            if m:
                w = float(m.group(1))
                break
        if w is None:
            code = next((c for c in legend if re.search(r"(^|[^A-Z0-9])%s([^0-9]|$)" % re.escape(c), i["name"].upper().replace("-", ""))), None)
            w = legend.get(code) if code else None
        types.setdefault(i["name"], [0, w])[0] += 1
        r = _room_of(i["pt"], rooms, tol)
        e = per.setdefault(r["handle"] if r else None, {"n": 0, "w": 0.0, "unknown": 0, "t": {}})
        e["n"] += 1
        e["w"] += w or 0
        e["unknown"] += 0 if w else 1
        e["t"][i["name"]] = e["t"].get(i["name"], 0) + 1
    rows, ta, tw = [], 0.0, 0.0
    for r in rooms:
        e = per.get(r["handle"])
        if not e:
            continue
        lpd = e["w"] / r["area"] if r["area"] and not e["unknown"] else None
        if lpd is not None:
            ta += r["area"]
            tw += e["w"]
        rows.append([r["name"], r["area"], e["n"], ", ".join("%s × %d" % kv for kv in e["t"].items()), round(e["w"], 1), round(lpd, 2) if lpd is not None else "",
                     "wattage unknown for %d" % e["unknown"] if e["unknown"] else ""])
    if None in per:
        rows.append(["(outside room outlines)", "", per[None]["n"], ", ".join("%s × %d" % kv for kv in per[None]["t"].items()), round(per[None]["w"], 1), "", ""])
    res["tables"].append({"title": "Lighting by room", "headers": ["Room", "Area (m2)", "Fittings", "Types", "Watts", "LPD (W/m2)", "Note"], "rows": rows})
    res["tables"].append({"title": "Fitting types", "headers": ["Block", "Count", "Watts each"], "rows": [[k, v[0], v[1] if v[1] else "not found"] for k, v in types.items()]})
    if ta:
        _field(res, "light:lpd", "LPD from lighting layout (rooms with known wattage)", round(tw / ta, 2), "W/m2", "%s: %.0f W over %.1f m2 of rooms" % (ctx["label"], tw, ta), ["lpd", "lighting power"])
    if types and not ta:
        res["notes"].append("Light fittings counted, but wattage or room outlines were missing, so LPD was not worked out. Put the wattage in the block name or attribute (LED_36W), or a legend line such as 'L1 LED panel 36 W'.")


def p_plumbing(ctx, res):
    rooms = _rooms(ctx)
    tol = 0.5 / ctx["k"]
    per, tot = {}, {}
    for i in ctx["ins"]:
        typ = next((lab for lab, words in PLUMB if _has(i["name"], words)), None)
        if not typ:
            continue
        tot[typ] = tot.get(typ, 0) + 1
        r = _room_of(i["pt"], rooms, tol)
        e = per.setdefault((r["name"], r["area"]) if r else ("(outside room outlines)", ""), {})
        e[typ] = e.get(typ, 0) + 1
    res["tables"].append({"title": "Plumbing fixtures by room", "headers": ["Room", "Area (m2)"] + [p[0] for p in PLUMB],
                          "rows": [[k[0], k[1]] + [v.get(p[0], "") for p in PLUMB] for k, v in per.items()]})
    for typ, n in tot.items():
        _field(res, "plumb:" + typ, "%s – count" % typ, n, "nos", "%s: %s blocks" % (ctx["label"], typ), [typ.lower()])


PROFILES = {"landscape": p_landscape, "site": p_site, "floor_plan": p_floor_plan, "elevation": p_elevation, "lighting": p_lighting, "plumbing": p_plumbing}


CAD_VER = "3"   # bump when the drawing reader changes, so drawings already read are read again
FRAME_L = ["border", "frame", "sheet", "title", "tb", "a0", "a1", "a2", "a3", "viewport", "vport", "layout", "format"]
TITLE_RX = re.compile(r"\b(plan|elevation|section|layout|schedule|details?|site|landscape|lighting|plumbing|toilet|facade|façade)\b", re.I)
ORD_WORDS = {"ground": 0, "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10,
             "eleventh": 11, "twelfth": 12, "thirteenth": 13, "fourteenth": 14, "fifteenth": 15, "sixteenth": 16, "seventeenth": 17, "eighteenth": 18,
             "nineteenth": 19, "twentieth": 20}
AREA_STMT = re.compile(r"(plot area|site area|built[\s\-]*up area|\bbua\b|carpet area|super built|ground coverage|footprint|green area|landscape area|"
                       r"open space|fsi|far\b|parking area|total area|net plot|road widening|amenity)", re.I)


def _floors(title):
    """How many floors a sheet stands for: '5TH TO 10TH FLOOR' = 6, '(X6 FLOORS)' = 6, otherwise 1."""
    t = title.lower()
    for w, n in ORD_WORDS.items():
        t = re.sub(r"\b%s\b" % w, str(n), t)
    m = re.search(r"(\d{1,2})\s*(?:st|nd|rd|th)?\s*(?:floor)?\s*(?:to|-|–|till|upto|up to)\s*(\d{1,2})\s*(?:st|nd|rd|th)?", t)
    if m and "floor" in t and int(m.group(2)) > int(m.group(1)):
        return int(m.group(2)) - int(m.group(1)) + 1, "floors %s to %s" % (m.group(1), m.group(2))
    m = re.search(r"(?:x|×)\s*(\d{1,2})\s*(?:nos\.?)?\s*floors?|(\d{1,2})\s*(?:nos\.?\s*)?(?:typical\s*)?floors", t)
    if m:
        return int(m.group(1) or m.group(2)), "%s floors stated" % (m.group(1) or m.group(2))
    if "typical" in t:
        return 1, "typical floor – number of floors not stated, counted once"
    return 1, ""


def _calibrate(ctx):
    """Check the drawing units against room tags that state their area. If most tags fit a different unit, use it."""
    pairs = []
    for tx in ctx["texts"]:
        a = tag_area(tx["text"]) if is_room_tag(tx) else None
        if not a:
            continue
        raw = [p["raw"] for p in ctx["polys"] if p["bbox"][0] <= tx["pt"][0] <= p["bbox"][2] and p["bbox"][1] <= tx["pt"][1] <= p["bbox"][3] and _inside(tx["pt"], p["pts"])]
        if raw:
            pairs.append((a, raw))
        if len(pairs) >= 200:
            break
    if len(pairs) < 2:
        return None
    best = None
    for name, kk in (("mm", 0.001), ("cm", 0.01), ("m", 1.0), ("inch", 0.0254), ("feet", 0.3048)):
        hits = sum(1 for a, raws in pairs if any(abs(r * kk * kk - a) <= 0.1 * a for r in raws))
        if best is None or hits > best[2]:
            best = (name, kk, hits)
    cur = sum(1 for a, raws in pairs if any(abs(r * ctx["k2"] - a) <= 0.1 * a for r in raws))
    if best and best[2] >= max(2, 0.3 * len(pairs)) and best[2] > cur and abs(best[1] - ctx["k"]) > 1e-9:
        return best
    return None


def _split_sheets(ctx):
    """Many Indian DWGs hold every floor plan, elevation and section side by side in model space, each in its own
    sheet border. Find those borders so each sheet is read on its own, with its own title and purpose."""
    def rect(p):
        bw, bh = p["bbox"][2] - p["bbox"][0], p["bbox"][3] - p["bbox"][1]
        return len(p["pts"]) <= 8 and bw * bh > 0 and p["area"] / (bw * bh * ctx["k2"]) > 0.95
    frames = [p for p in ctx["polys"] if _has(p["layer"], FRAME_L) and rect(p)]
    frames.sort(key=lambda p: -p["area"])
    outer = []
    for f in frames:
        if not any(o["bbox"][0] <= f["bbox"][0] and o["bbox"][1] <= f["bbox"][1] and o["bbox"][2] >= f["bbox"][2] and o["bbox"][3] >= f["bbox"][3] for o in outer):
            outer.append(f)

    def inside(pt, b):
        return b[0] <= pt[0] <= b[2] and b[1] <= pt[1] <= b[3]
    sheets = []
    for f in outer:
        b = f["bbox"]
        txt = [t for t in ctx["texts"] if inside(t["pt"], b)]
        geo = sum(1 for p in ctx["polys"] if p is not f and inside(((p["bbox"][0] + p["bbox"][2]) / 2, (p["bbox"][1] + p["bbox"][3]) / 2), b))
        if not txt and geo < 3:
            continue
        sheets.append({"bbox": b, "frame": f["handle"]})
    if len(sheets) < 2:
        return [{"bbox": None, "frame": ""}]
    return sheets


def _sub(ctx, b):
    def inside(pt):
        return b is None or (b[0] <= pt[0] <= b[2] and b[1] <= pt[1] <= b[3])

    def cen(bb):
        return ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)
    s = dict(ctx)
    s["polys"] = [p for p in ctx["polys"] if inside(cen(p["bbox"])) and (b is None or p["area"] < 0.9 * (b[2] - b[0]) * (b[3] - b[1]) * ctx["k2"])]
    s["texts"] = [t for t in ctx["texts"] if inside(t["pt"])]
    s["ins"] = [i for i in ctx["ins"] if inside(i["pt"])]
    hl = [h for h in ctx["hatch_list"] if inside(h["c"])]
    s["hatch"] = {}
    for h in hl:
        e = s["hatch"].setdefault(h["layer"], [0.0, 0])
        e[0] += h["area"]
        e[1] += 1
    s["checks"] = []
    s.pop("rooms", None)
    return s


def _title(s):
    cands = [t for t in s["texts"] if TITLE_RX.search(t["text"]) and len(t["text"]) < 120 and not _has(t["layer"], ["dim"])]
    pool = cands or s["texts"]
    if not pool:
        return ""
    best = max(pool, key=lambda t: (t.get("h", 0), len(t["text"]) < 80))
    return " ".join(best["text"].split())[:100]


def _area_statement(s, conv):
    rows = []
    for t in s["texts"]:
        for line in t["text"].split("\n"):
            if AREA_STMT.search(line) and AREA_RX.search(line) and len(line) < 160:
                rows.append([" ".join(line.split()), tag_area(line)])
    seen, out = set(), []
    for r in rows:
        if r[0] not in seen:
            seen.add(r[0])
            out.append(r)
    return out[:80]


def analyse(dxf_path, label, purpose=None):
    """Read a DXF once; split it into its sheets; decide each sheet's purpose from its title and layers; take off only
    what that purpose needs; relate fittings and windows to the room they are in."""
    import ezdxf
    from ezdxf import path as epath
    notes = []
    large = os.path.getsize(dxf_path) > LARGE_MB * 1024 * 1024
    if large:
        from ezdxf.addons import iterdxf
        code, ext = _header_scan(dxf_path)
        it = iterdxf.opendxf(dxf_path)
        msp, doc = it.modelspace(), None
        notes.append("Large drawing (%d MB): read entity by entity to save memory" % (os.path.getsize(dxf_path) // 1048576))
    else:
        doc = ezdxf.readfile(dxf_path)
        msp = doc.modelspace()
        code, ext = doc.header.get("$INSUNITS", 0), doc.header.get("$EXTMAX", (0, 0, 0))
    u = UNITS.get(code)
    guessed = u is None
    if u is None:
        span = max(abs(ext[0]), abs(ext[1]))
        u = ("mm", 0.001) if span > 5000 else ("m", 1.0)
    unit, k = u
    ctx = {"label": label, "k": k, "k2": k * k, "unit": unit, "polys": [], "hatch_list": [], "texts": [], "ins": [], "dims": [], "table_texts": [], "checks": []}
    n_ent = n_proxy = 0
    raw_polys = []
    for e in msp:
        n_ent += 1
        t = e.dxftype()
        lay = e.dxf.get("layer", "0")
        try:
            if t == "ACAD_PROXY_ENTITY" or t.startswith("AEC"):
                n_proxy += 1
            elif t in ("LWPOLYLINE", "POLYLINE") and e.is_closed:
                pts = [(v.x, v.y) for v in epath.make_path(e).flattening(abs(ext[0] or 1) * 1e-6 + 1e-3)]
                if len(pts) >= 3:
                    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                    raw_polys.append({"layer": lay, "pts": pts, "raw": _area(pts), "handle": e.dxf.handle, "bbox": (min(xs), min(ys), max(xs), max(ys))})
            elif t == "HATCH":
                bounds = [[(v.x, v.y) for v in p.flattening(abs(ext[0] or 1) * 1e-6 + 1e-3)] for p in epath.from_hatch(e)]
                areas = sorted((_area(b) for b in bounds if len(b) >= 3), reverse=True)
                if areas:
                    a = (areas[0] - sum(areas[1:])) if len(areas) > 1 else areas[0]
                    xs = [p[0] for b in bounds for p in b]
                    ys = [p[1] for b in bounds for p in b]
                    ctx["hatch_list"].append({"layer": lay, "raw": max(a, 0), "c": ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)})
            elif t in ("TEXT", "MTEXT"):
                s = e.plain_text() if t == "MTEXT" else e.dxf.text
                s = str(s).strip()
                if s:
                    p = e.dxf.insert
                    ctx["texts"].append({"text": " ".join(s.split()) if t == "TEXT" else s, "layer": lay, "pt": (p.x, p.y),
                                         "h": e.dxf.get("height", 0) if t == "TEXT" else e.dxf.get("char_height", 0)})
            elif t == "INSERT":
                n = e.dxf.name
                atts = []
                try:
                    atts = [a.dxf.text.strip() for a in e.attribs if a.dxf.text.strip()]
                except Exception:
                    pass
                if not n.startswith("*"):
                    ctx["ins"].append({"name": n, "layer": lay, "pt": (e.dxf.insert.x, e.dxf.insert.y), "attribs": atts})
            elif t == "DIMENSION":
                try:
                    m = e.get_measurement()
                    m = float(m) if not hasattr(m, "magnitude") else float(m.magnitude)
                except Exception:
                    m = None
                ctx["dims"].append({"layer": lay, "measured": m, "override": e.dxf.get("text", ""), "handle": e.dxf.handle})
        except Exception:
            continue
    layer_names, layout_names = [], []
    if not large:
        try:
            n_proxy += len(doc.objects.query("ACAD_PROXY_OBJECT"))
        except Exception:
            pass
        for blk in doc.blocks:
            if blk.name.upper().startswith("*T"):
                for e in blk:
                    if e.dxftype() in ("TEXT", "MTEXT"):
                        s = e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
                        ctx["table_texts"].append({"text": str(s), "layer": "table", "pt": (e.dxf.insert.x, e.dxf.insert.y), "h": 0})
        layer_names = [l.dxf.name for l in doc.layers]
        layout_names = doc.layout_names()
    else:
        it.close()

    def apply_units():
        for p in raw_polys:
            p["area"] = p["raw"] * ctx["k2"]
        ctx["polys"] = [p for p in raw_polys if p["area"] >= 0.05]
        for h in ctx["hatch_list"]:
            h["area"] = h["raw"] * ctx["k2"]
    for p in raw_polys:
        p["area"] = p["raw"]
    ctx["polys"] = raw_polys
    cal = _calibrate(ctx)
    if cal:
        notes.append("Units corrected: the file says %s, but %d room tags only fit if the drawing is in %s; %s used." % (
            "nothing" if guessed else unit, cal[2], cal[0], cal[0]))
        ctx["unit"], ctx["k"], ctx["k2"] = cal[0], cal[1], cal[1] * cal[1]
        unit, k = cal[0], cal[1]
    elif guessed:
        notes.append("Drawing units not set in the file; assumed %s from the drawing size. Check before using any area." % unit)
    apply_units()
    if not large:
        layer_names = layer_names or sorted({p["layer"] for p in ctx["polys"]})
    if n_proxy:
        notes.append("%d custom AutoCAD object(s) (AutoCAD Architecture / Civil 3D / MEP proxies) could not be read, so anything drawn only "
                     "with them is missing from the take-off. Run EXPORTTOAUTOCAD in AutoCAD and save that copy in the folder." % n_proxy)
    sheets = _split_sheets(ctx)
    res = {"fields": [], "tables": [], "notes": []}
    sheet_rows, all_purposes, building_rooms = [], [], {}
    for i, sh in enumerate(sheets, 1):
        s = _sub(ctx, sh["bbox"])
        title = _title(s) if sh["bbox"] else ""
        lab = title or os.path.basename(label)
        s["label"] = "%s – %s" % (os.path.basename(label), title) if title else label
        lays = sorted({p["layer"] for p in s["polys"]} | set(s["hatch"]) | {i_["layer"] for i_ in s["ins"]})
        if purpose in PROFILES:
            ps = [purpose]
        else:
            ps = detect_purposes(lab if title else label, s["texts"], lays, {i_["name"] for i_ in s["ins"]})
        floors, why = _floors(title) if title else (1, "")
        sub = {"fields": [], "tables": [], "notes": []}
        for p in ps:
            PROFILES[p](s, sub)
        prefix = ("Sheet %d: %s – " % (i, title)) if len(sheets) > 1 else ""
        for tb in sub["tables"]:
            tb["title"] = prefix + tb["title"]
            if floors > 1 and tb["title"].endswith("Rooms and windows"):
                tb["title"] += " (× %d floors: %s)" % (floors, why)
        for f in sub["fields"]:
            if prefix:
                f["label"] = "%s%s" % (prefix, f["label"])
                f["key"] += ":s%d" % i
        res["tables"] += sub["tables"]
        res["fields"] += sub["fields"]
        res["notes"] += [(prefix + n) for n in sub["notes"]]
        ctx["checks"] += s["checks"]
        stmt = _area_statement(s, k)
        if stmt:
            res["tables"].append({"title": prefix + "Area statement on the drawing", "headers": ["Line as written", "Area (m2)"], "rows": stmt})
        if "floor_plan" in ps:
            for r in s.get("rooms", []):
                nm = re.sub(r"\s*\d+$", "", r["name"]).upper()
                e = building_rooms.setdefault(nm, [0, 0.0])
                e[0] += floors
                e[1] += (r["area"] or 0) * floors
        all_purposes += [p for p in ps if p not in all_purposes]
        sheet_rows.append([i, title or "(whole drawing)", ", ".join(PURPOSES[p][0] for p in ps) or "not recognised – skipped",
                           floors if floors > 1 else "", why, len(s.get("rooms", []))])
    if len(sheets) > 1:
        res["tables"].insert(0, {"title": "Sheets in this drawing", "headers": ["Sheet", "Title", "Read as", "Floors", "Floor note", "Rooms"], "rows": sheet_rows})
    if building_rooms:
        res["tables"].insert(1 if len(sheets) > 1 else 0, {"title": "Room schedule – whole drawing (typical floors multiplied)", "headers": ["Room type", "Count", "Total area (m2)"],
                                                           "rows": [[k_, v[0], round(v[1], 2)] for k_, v in sorted(building_rooms.items())]})
    if not all_purposes:
        res["notes"].append("Drawing type not recognised from its name, sheet titles or layers, so nothing was taken off. Choose the type on the review page to read it.")
    if len(sheets) > 1:
        notes.insert(0, "%d sheets found in model space; each was read on its own (see 'Sheets in this drawing')." % len(sheets))
    over = []
    for d in ctx["dims"]:
        ov = d["override"]
        if ov and ov != "<>" and d["measured"] is not None:
            nums = re.findall(r"\d+(?:\.\d+)?", ov.replace(",", ""))
            if nums and abs(float(nums[0]) - d["measured"]) > max(1e-6, 0.01 * abs(d["measured"])):
                over.append("Dimension text '%s' overrides the measured value %s %s (layer %s, handle %s)" % (
                    ov, ("{:,.0f}" if abs(d["measured"]) >= 100 else "{:.3f}").format(d["measured"]), unit, d["layer"], d["handle"]))
    checks = ctx["checks"]
    if len(checks) > 12:
        checks = checks[:12] + ["… and %d more room tag differences (all listed in the take-off)" % (len(checks) - 12)]
        res["tables"].append({"title": "Room tag checks", "headers": ["Check"], "rows": [[c] for c in ctx["checks"]]})
    if over:
        checks += over[:5] + (["… and %d more overridden dimensions" % (len(over) - 5)] if len(over) > 5 else [])
    title_t = sorted(ctx["texts"], key=lambda t: -t.get("h", 0))[:40]
    keyt = [t for t in ctx["texts"] if re.search(r"drawing|drg|dwg|title|rev|scale|sheet|project", t["text"], re.I)][:60]
    lines = ["DRAWING: %s" % label, "Purpose: %s" % (", ".join(PURPOSES[p][0] for p in all_purposes) or "not recognised"), "Units: %s" % unit,
             "Layouts: %s" % ", ".join(layout_names), "Layers: " + ", ".join(sorted(layer_names)[:400])]
    lines += ["TEXT: " + t["text"] for t in title_t + keyt]
    for tb in res["tables"]:
        lines.append("TABLE: " + tb["title"])
        lines += [" | ".join(str(c) for c in r) for r in tb["rows"][:300]]
    summary = "%s%s, in %s. %s" % (("%d sheets: " % len(sheets)) if len(sheets) > 1 else "", ", ".join(PURPOSES[p][0] for p in all_purposes) or "Drawing type not recognised",
                                   unit, "%d table(s), %d value(s) for review" % (len(res["tables"]), len(res["fields"])))
    rooms_all = []
    return {"text": "\n".join(lines), "fields": res["fields"], "notes": notes + res["notes"], "checks": checks, "summary": summary,
            "rooms": rooms_all, "unit": unit, "tables": res["tables"], "purposes": all_purposes, "large": large, "n_entities": n_ent,
            "layers": {}, "hatches": {}, "blocks": {}}


def _header_scan(path):
    """$INSUNITS and $EXTMAX from the header without loading the drawing."""
    code, ext = 0, [0.0, 0.0, 0.0]
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        lines = []
        for i, l in enumerate(f):
            lines.append(l.strip())
            if l.strip() == "ENDSEC" or i > 40000:
                break
    for i, l in enumerate(lines):
        try:
            if l == "$INSUNITS":
                code = int(lines[i + 2])
            elif l == "$EXTMAX":
                ext = [float(lines[i + 2]), float(lines[i + 4]), 0.0]
        except (ValueError, IndexError):
            pass
    return code, ext


def render_pdf(dxf_path, pdf_path, stamp):
    """Model space plus each paper-space layout, one page each, stamped with the source file."""
    try:
        import ezdxf
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_pdf import PdfPages
        from ezdxf.addons.drawing import RenderContext, Frontend
        from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
        doc = ezdxf.readfile(dxf_path)
        layouts = [doc.modelspace()] + [doc.paperspace(n) for n in doc.layout_names() if n.lower() != "model"]
        with PdfPages(pdf_path) as pdf:
            for lay in layouts:
                if not len(lay):
                    continue
                fig = plt.figure(figsize=(16.54, 11.69))
                ax = fig.add_axes([0.02, 0.06, 0.96, 0.92])
                try:
                    from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
                    cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK)
                    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(lay, finalize=True)
                except ImportError:
                    Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(lay, finalize=True)
                fig.text(0.02, 0.03, "\n".join(textwrap.wrap(stamp, 170)), fontsize=8, family="serif")
                fig.text(0.85, 0.015, "Layout: %s" % lay.name, fontsize=8, family="serif")
                pdf.savefig(fig)
                plt.close(fig)
        return True, ""
    except Exception as e:
        return False, "PDF render failed (%s: %s)" % (type(e).__name__, str(e)[:80])


def process(src, rel, workdir, sha1, purpose=None):
    """Full drawing pipeline for one .dwg/.dxf file. Returns the same shape as extract.read_any plus CAD extras."""
    out = os.path.join(workdir, "cad", re.sub(r"[^A-Za-z0-9_.-]+", "_", os.path.splitext(rel)[0])[-80:])
    os.makedirs(out, exist_ok=True)
    notes = []
    if src.lower().endswith(".dwg"):
        dxf, note = convert_dwg(src, out)
        notes.append(note)
        if not dxf:
            return {"text": "", "pages": 0, "notes": notes, "kind": "drawing", "cad": None}
    else:
        dxf = src
    info = analyse(dxf, rel, purpose)
    pdf, ok = "", False
    if info["large"] or info["n_entities"] > RENDER_MAX_ENTITIES or os.environ.get("DESK_LOW_MEMORY"):
        notes.append("Reference PDF not drawn (drawing too large at %d entities, or memory low). Take-offs are complete; open the original in AutoCAD to view it." % info["n_entities"])
    else:
        stamp = "Reference copy generated from %s (SHA-1 %s) on %s. The original drawing remains the source." % (rel, sha1[:12], datetime.date.today().isoformat())
        pdf = os.path.join(out, os.path.splitext(os.path.basename(rel))[0] + "__from_CAD.pdf")
        ok, msg = render_pdf(dxf, pdf, stamp)
        if not ok:
            notes.append(msg)
    with open(os.path.join(out, "source.json"), "w", encoding="utf-8") as f:
        json.dump({"original": rel, "sha1": sha1, "converted": datetime.datetime.now().isoformat(timespec="seconds"),
                   "dxf": os.path.basename(dxf) if dxf != src else None, "pdf": os.path.basename(pdf) if ok else None,
                   "units": info["unit"], "layers_area_m2": info["layers"], "hatch_area_m2": info["hatches"], "blocks": info["blocks"],
                   "purposes": info["purposes"], "tables": info["tables"], "checks": info["checks"]}, f, indent=1)
    return {"text": info["text"], "pages": 0, "notes": notes + info["notes"] + info["checks"], "kind": "drawing",
            "cad": {"summary": info["summary"], "fields": info["fields"], "pdf": pdf if ok else "", "dxf": dxf, "dir": out, "rooms": info["rooms"],
                    "tables": info["tables"], "purposes": info["purposes"]}}


if __name__ == "__main__":
    # run as its own short-lived process so a big drawing's memory goes back to Windows as soon as it is done
    import sys
    res = process(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[6] if len(sys.argv) > 6 else None)
    out = sys.argv[5]
    with open(out, "w", encoding="utf-8") as f:
        json.dump(res, f)
