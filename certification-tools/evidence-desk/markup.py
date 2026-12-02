"""Green building markup of drawings, made by the consultant instead of asking the client to highlight anything.

For every current drawing (DWG / DXF / PDF) the desk writes <name>_MARKUP.pdf:
  page 1    – what was found for the loaded rating, what is drawn but not labelled (the consultant marks it on this
              markup, no client action), areas measured from the drawing, and what the author still has to add;
  next page – the drawing itself with each credit item coloured (DWG / DXF), or the original PDF with the words
              that matter highlighted and a note on each (PDF).

Finding things in a drawing:
  DWG / DXF – layer names, block names and text (e.g. layer SOFTSCAPE, block TREE_NEEM, layer P-FIXT, block EV_CHARGER).
  PDF       – words on the page (vector PDFs exported from CAD keep their text). Image-only pages are listed as
              'not read automatically'; mark those by hand.

'Drawn but not labelled' means the item is in the drawing data (a layer, block or outline) but no text on the drawing
says what it is, or an area is drawn but not written. These are the items a client is usually asked to re-issue a
drawing for; the markup labels them instead, and only real gaps go to the client.
"""
import os, re

# key, label, colour, words in layer / block names, words in drawing text, measure area?, tracker words for the credit link
CATS = [
    ("soft", "Softscape / vegetation", "#2e9b47", ["soft", "softscape", "turf", "lawn", "grass", "planting", "plantation", "shrub", "groundcover", "veg", "green", "landscape"],
     ["softscape", "landscape", "lawn", "turf", "planting", "green area", "grass", "shrub"], True, ["landscape", "vegetation", "softscape", "turf"]),
    ("hard", "Hardscape / paving", "#a0763c", ["hard", "hardscape", "paving", "paved", "paver", "road", "driveway", "pathway", "walkway", "kerb"],
     ["hardscape", "paving", "paver", "road", "driveway", "pathway"], True, ["hardscape", "sri", "heat island", "paver", "non-roof"]),
    ("tree", "Trees", "#0b5d1e", ["tree", "trees", "palm", "neem", "sapling"], ["tree", "sapling"], False, ["tree", "sapling", "canopy", "shade"]),
    ("roof", "Roof / terrace / podium", "#d98c1f", ["roof", "terrace", "podium"], ["roof", "terrace", "podium"], True, ["roof"]),
    ("water", "Rainwater harvesting / stormwater", "#1f6fd9", ["rwh", "recharge", "pit", "swale", "pond", "storm", "rainwater", "sump"],
     ["rwh", "rain water", "rainwater", "recharge", "swale", "storm water", "stormwater"], False, ["rainwater", "run-off", "runoff", "storm"]),
    ("stp", "STP / water treatment", "#5b8fd9", ["stp", "wtp", "etp", "treatment"], ["stp", "sewage treatment", "treatment plant"], False, ["wastewater", "treatment", "stp"]),
    ("ev", "EV charging", "#8e24aa", ["ev", "evc", "charger", "evse"], ["ev ", "ev charg", "electric vehicle", "charger", "charging"], False, ["ev", "charging", "electric vehicle"]),
    ("cycle", "Bicycle parking", "#c2185b", ["cycle", "bicycle", "bike"], ["cycle", "bicycle"], False, ["bicycle", "cycle"]),
    ("park", "Car / two-wheeler parking", "#757575", ["parking", "carpark", "car", "2w", "4w"], ["parking", "car park"], False, ["parking"]),
    ("access", "Accessible features", "#e65100", ["accessible", "disabled", "handicap", "ramp", "wheelchair", "pwd", "divyang"],
     ["accessible", "disabled", "ramp", "wheelchair", "differently abled"], False, ["accessible", "differently abled", "ramp", "disabled"]),
    ("solar", "Solar PV / solar hot water", "#f9a825", ["solar", "pv", "swh", "photovoltaic"], ["solar", "pv ", "photovoltaic", "kwp"], False, ["renewable", "solar"]),
    ("light", "Light fittings", "#fbc02d", ["light", "lighting", "lum", "luminaire", "lgt", "led", "downlight", "panel"], ["led", "luminaire", "downlight", "light"], False, ["lighting", "lpd"]),
    ("plumb", "Plumbing fixtures", "#00838f", ["wc", "ewc", "urinal", "basin", "tap", "faucet", "shower", "fixt", "sink"],
     ["wc", "urinal", "basin", "tap", "faucet", "shower"], False, ["fixture", "flow", "flush"]),
    ("glaz", "Glazing / windows", "#4fc3f7", ["glaz", "glazing", "glass", "window", "curtain"], ["window", "glazing", "glass"], True, ["glazing", "wwr", "daylight", "window", "view"]),
    ("waste", "Waste segregation / OWC", "#6d4c41", ["waste", "bin", "garbage", "owc", "compost", "biogas"], ["waste", "garbage", "owc", "compost", "segregation"], False, ["waste", "segregation", "organic"]),
    ("meter", "Meters", "#455a64", ["meter", "em", "wm"], ["meter"], False, ["meter", "metering"]),
]
SKIP_LAYERS = ("border", "title", "dim", "grid", "frame", "defpoints", "viewport")


def _tokens(name):
    return [t for t in re.split(r"[^a-z0-9]+", str(name).lower()) if t]


def _hit(name, words):
    toks = _tokens(name)
    low = str(name).lower()
    for w in words:
        if len(w) <= 3:
            if w in toks:
                return True
        elif w in low:
            return True
    return False


def credit_tabs(tracker_docs, words):
    out = []
    for tab, doc in tracker_docs or []:
        d = doc.lower()
        if any(re.search(r"(?<![a-z])%s" % re.escape(w), d) for w in words) and tab not in out:
            out.append(tab)
    return out


# ---------- DWG / DXF ----------
def _poly_area(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i][:2]
        x2, y2 = pts[(i + 1) % len(pts)][:2]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def _units(doc, msp):
    code = doc.header.get("$INSUNITS", 0)
    k = {1: 0.0254, 2: 0.3048, 4: 0.001, 5: 0.01, 6: 1.0}.get(code)
    if k is None:
        ext = doc.header.get("$EXTMAX", (0, 0, 0))
        k = 0.001 if max(abs(ext[0]), abs(ext[1])) > 5000 else 1.0
    return k


def dxf_findings(dxf_path):
    """Items per category from layers, blocks and text; areas in m2."""
    import ezdxf
    from ezdxf import path as epath
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()
    k = _units(doc, msp)
    texts = []
    found = {c[0]: {"shapes": [], "blocks": [], "texts": [], "area": 0.0, "names": set()} for c in CATS}
    for e in msp:
        t = e.dxftype()
        lay = e.dxf.get("layer", "0")
        if any(s in lay.lower() for s in SKIP_LAYERS):
            if t in ("TEXT", "MTEXT"):
                texts.append((e.dxf.text if t == "TEXT" else e.plain_text(), None))
            continue
        if t in ("TEXT", "MTEXT"):
            s = e.dxf.text if t == "TEXT" else e.plain_text()
            texts.append((s, e))
            continue
        cands = [lay]
        if t == "INSERT":
            cands = [e.dxf.name, lay]
        hit = None
        for name in cands:
            hit = next((c for c in CATS if _hit(name, c[3])), None)
            if hit:
                break
        for key, lab, col, lw, tw, area, rel in ([hit] if hit else []):
            f = found[key]
            f["names"].add(e.dxf.name if t == "INSERT" else lay)
            if t == "INSERT":
                f["blocks"].append((e.dxf.insert.x, e.dxf.insert.y))
            elif t in ("LWPOLYLINE", "POLYLINE") and e.closed:
                pts = [p[:2] for p in (e.get_points("xy") if t == "LWPOLYLINE" else [v.dxf.location for v in e.vertices])]
                if len(pts) >= 3:
                    f["shapes"].append(pts)
                    f["area"] += _poly_area(pts) * k * k
            elif t == "HATCH":
                for bp in e.paths:
                    try:
                        pts = [(v.x, v.y) for v in epath.from_hatch_boundary_path(bp).flattening(0.01 / k if k < 1 else 0.01)]
                    except Exception:
                        continue
                    if len(pts) >= 3:
                        f["shapes"].append(pts)
                        f["area"] += _poly_area(pts) * k * k
            elif t == "CIRCLE":
                f["blocks"].append((e.dxf.center.x, e.dxf.center.y))
            break
    alltext = " ".join(s for s, _ in texts).lower()
    for key, lab, col, lw, tw, area, rel in CATS:
        f = found[key]
        f["labelled"] = any(w in alltext for w in tw)
        f["area_written"] = bool(re.search(r"(%s)[^\n]{0,40}\d[\d,\.]*\s*(sq\.?\s*m|sqm|m2|m²|sq\.?\s*ft)" % "|".join(re.escape(w) for w in tw), alltext))
        for s, e in texts:
            if e is not None and any(w in s.lower() for w in tw):
                f["texts"].append((e.dxf.insert.x, e.dxf.insert.y))
    return doc, msp, found, k


def dxf_markup(dxf_path, out_pdf, title, summary_rows):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import Polygon, Patch
    from matplotlib.lines import Line2D
    doc, msp, found, k = dxf_findings(dxf_path)
    with PdfPages(out_pdf) as pdf:
        _cover(pdf, plt, title, summary_rows)
        fig = plt.figure(figsize=(16.5, 11.7))
        ax = fig.add_axes([0.03, 0.22, 0.94, 0.72])
        try:
            from ezdxf.addons.drawing import RenderContext, Frontend
            from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
            try:
                from ezdxf.addons.drawing.config import Configuration, ColorPolicy, BackgroundPolicy, HatchPolicy
                cfg = Configuration(color_policy=ColorPolicy.BLACK, background_policy=BackgroundPolicy.WHITE, hatch_policy=HatchPolicy.SHOW_OUTLINE)
                Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(msp, finalize=True)
            except ImportError:
                Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(msp, finalize=True)
        except Exception:
            ax.set_aspect("equal")
        handles = []
        for key, lab, col, lw, tw, area, rel in CATS:
            f = found[key]
            if not (f["shapes"] or f["blocks"]):
                continue
            for pts in f["shapes"]:
                ax.add_patch(Polygon(pts, closed=True, facecolor=col, edgecolor=col, alpha=0.35, lw=1.5, zorder=50))
            if f["blocks"]:
                xs, ys = zip(*f["blocks"])
                ax.scatter(xs, ys, s=140, facecolors="none", edgecolors=col, linewidths=2.2, zorder=60)
                for i, (x, y) in enumerate(f["blocks"], 1):
                    ax.annotate(str(i), (x, y), color=col, fontsize=7, fontweight="bold", zorder=61, xytext=(4, 4), textcoords="offset points")
            q = []
            if f["shapes"]:
                q.append("%.1f m2" % f["area"])
            if f["blocks"]:
                q.append("%d no." % len(f["blocks"]))
            txt = "%s – %s" % (lab, ", ".join(q))
            if not f["labelled"]:
                txt += " (not labelled on drawing – marked here)"
            handles.append(Patch(facecolor=col, alpha=0.5, label=txt) if f["shapes"] else Line2D([], [], marker="o", ls="", markerfacecolor="none", markeredgecolor=col, label=txt))
        if handles:
            fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.03, 0.01), ncol=1, fontsize=9, frameon=False)
        ax.autoscale()
        ax.set_aspect("equal")
        ax.axis("off")
        fig.suptitle("Green building markup by consultant – %s" % title, fontsize=12, fontweight="bold", x=0.02, ha="left", family="serif")
        pdf.savefig(fig)
        plt.close(fig)
    return found


def _cover(pdf, plt, title, rows):
    """A text page listing findings; rows: [(section, item, detail)]."""
    per = 34
    chunks = [rows[i:i + per] for i in range(0, max(len(rows), 1), per)] or [[]]
    for n, chunk in enumerate(chunks):
        fig = plt.figure(figsize=(11.7, 8.3))
        fig.text(0.04, 0.95, "Green building markup – %s%s" % (title, " (continued)" if n else ""), fontsize=14, fontweight="bold", family="serif")
        if not n:
            fig.text(0.04, 0.915, "Prepared by the consultant from the drawing as issued. Coloured items are marked by us; only the items under "
                                  "'Author to add or correct' need a revised drawing.", fontsize=9, family="serif", style="italic")
        y = 0.87
        sec = None
        for s, item, det in chunk:
            if s != sec:
                y -= 0.012
                fig.text(0.04, y, s, fontsize=10.5, fontweight="bold", family="serif", color="#1f5c3d")
                y -= 0.026
                sec = s
            fig.text(0.06, y, "• " + item, fontsize=9, family="serif")
            fig.text(0.40, y, (det or "")[:120], fontsize=9, family="serif", color="#333333")
            y -= 0.022
        pdf.savefig(fig)
        plt.close(fig)


# ---------- PDF ----------
def pdf_findings(pdf_path, max_pages=60):
    """Words per category with their boxes, page by page; pages without text are listed."""
    import pdfplumber
    hits, no_text = [], []
    with pdfplumber.open(pdf_path) as pdf:
        for pno, page in enumerate(pdf.pages[:max_pages]):
            words = page.extract_words(keep_blank_chars=False, use_text_flow=True)
            if not words:
                no_text.append(pno + 1)
                continue
            H = float(page.height)
            ox, oy = float(page.bbox[0]), float(page.bbox[1])
            for i, w in enumerate(words):
                txt = w["text"].lower()
                two = (txt + " " + words[i + 1]["text"].lower()) if i + 1 < len(words) else txt
                for key, lab, col, lw, tw, area, rel in CATS:
                    if any((len(x.strip()) <= 3 and re.fullmatch(r"%s\W*" % re.escape(x.strip()), txt)) or (len(x.strip()) > 3 and (x.strip() in txt or x.strip() in two and " " in x.strip()))
                           for x in tw):
                        hits.append({"page": pno, "cat": key, "text": w["text"], "x0": w["x0"] + ox, "x1": w["x1"] + ox,
                                     "y0": H - w["bottom"] + oy, "y1": H - w["top"] + oy})
                        break
    return hits, no_text


def pdf_markup(pdf_path, out_pdf, title, summary_rows, cat_credits):
    from pypdf import PdfReader, PdfWriter
    from pypdf.annotations import Highlight, Text
    from pypdf.generic import ArrayObject, FloatObject
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    hits, no_text = pdf_findings(pdf_path)
    tmp = out_pdf + ".cover.pdf"
    rows = list(summary_rows)
    if no_text:
        rows.append(("Not read automatically", "Pages without text (images or scans)", ", ".join(map(str, no_text[:40])) + (" ..." if len(no_text) > 40 else "")))
    with PdfPages(tmp) as pdf:
        _cover(pdf, plt, title, rows)
    w = PdfWriter()
    for p in PdfReader(tmp).pages:
        w.add_page(p)
    n_cover = len(w.pages)
    src = PdfReader(pdf_path)
    for p in src.pages:
        w.add_page(p)
    col = {c[0]: c[2].lstrip("#") for c in CATS}
    lab = {c[0]: c[1] for c in CATS}
    noted = set()
    for h in hits:
        pg = n_cover + h["page"]
        x0, x1, y0, y1 = h["x0"] - 1, h["x1"] + 1, h["y0"] - 1, h["y1"] + 1
        quad = ArrayObject([FloatObject(v) for v in (x0, y1, x1, y1, x0, y0, x1, y0)])
        w.add_annotation(pg, Highlight(rect=(x0, y0, x1, y1), quad_points=quad, highlight_color=col[h["cat"]]))
        if (h["page"], h["cat"]) not in noted:
            noted.add((h["page"], h["cat"]))
            note = "%s – %s" % (lab[h["cat"]], ", ".join(cat_credits.get(h["cat"], [])) or "check credit")
            w.add_annotation(pg, Text(text=note, rect=(x1 + 2, y1, x1 + 22, y1 + 20), open=False))
    with open(out_pdf, "wb") as f:
        w.write(f)
    os.remove(tmp)
    found = {}
    for h in hits:
        found.setdefault(h["cat"], set()).add(h["page"] + 1)
    return found, no_text


# ---------- one drawing ----------
def mark(path, rel, doc, tracker_docs, out_dir):
    """Read one drawing for the markup. Returns (render job or None, consultant rows, categories present)."""
    ext = os.path.splitext(path)[1].lower()
    rv = doc.get("review") or {}
    missing = [r for r in rv.get("rows", []) if r["status"] == "Missing" and r.get("request")]
    cat_credits = {c[0]: credit_tabs(tracker_docs, c[6]) for c in CATS}
    relevant = {c[0] for c in CATS if cat_credits[c[0]]}
    title = rel.replace("\\", "/")
    base = os.path.join(out_dir, re.sub(r"[^\w\-. ]+", "_", os.path.splitext(os.path.basename(rel))[0])[:80] + "_MARKUP.pdf")
    sched, summary, present = [], [], set()
    dxf = None
    if ext == ".dxf":
        dxf = path
    elif ext == ".dwg" and doc.get("cad_dxf") and os.path.exists(doc["cad_dxf"]):
        dxf = doc["cad_dxf"]
    try:
        if dxf:
            _, _, found, k = dxf_findings(dxf)
            for key, lab, col, lw, tw, area, rel_w in CATS:
                f = found[key]
                if not (f["shapes"] or f["blocks"]) or key not in relevant:
                    continue
                present.add(key)
                tabs = ", ".join(cat_credits[key])
                qty = ("%d no." % len(f["blocks"])) if f["blocks"] and not f["shapes"] else ("%.1f m2" % f["area"])
                summary.append(("Found in the drawing (coloured)", "%s: %s" % (lab, qty), "%s; from %s" % (tabs, ", ".join(sorted(f["names"]))[:70])))
                if not f["labelled"]:
                    sched.append([rel, "Consultant marks", lab, tabs, "Drawn (%s) but not labelled. Marked and labelled on our markup; no revised drawing needed." % ", ".join(sorted(f["names"]))[:120], "Consultant", "Low"])
                    summary.append(("Drawn but not labelled – marked by us", lab, "labelled on the markup page"))
                if area and f["shapes"] and not f["area_written"]:
                    sched.append([rel, "Check", lab + " area", tabs, "Area not written on the drawing; measured from the drawing as %.1f m2. Confirm with the author or accept as measured." % f["area"], "Consultant", "Medium"])
                    summary.append(("Areas measured by us", lab, "%.1f m2 (not written on the drawing)" % f["area"]))
            job = ("dxf", dxf, base, title, summary, cat_credits)
        elif ext == ".pdf":
            hits, no_text = pdf_findings(path)
            fpages = {}
            for h in hits:
                fpages.setdefault(h["cat"], set()).add(h["page"] + 1)
            for key, pages in fpages.items():
                if key not in relevant:
                    continue
                present.add(key)
                labn = next(c[1] for c in CATS if c[0] == key)
                summary.append(("Found in the drawing (highlighted)", labn, "%s; page(s) %s" % (", ".join(cat_credits[key]), ", ".join(map(str, sorted(pages)[:12])))))
            if no_text:
                sched.append([rel, "Consultant marks", "Image-only pages", "", "%d page(s) have no text layer (%s). Review and mark by hand, or ask for a CAD-exported PDF only if a value cannot be read." % (len(no_text), ", ".join(map(str, no_text[:15]))), "Consultant", "Medium"])
            job = ("pdf", path, base, title, summary, cat_credits)
        else:
            return None, [], set()
    except Exception as e:
        sched.append([rel, "Check", "Markup", "", "Markup could not be read: %s: %s" % (type(e).__name__, e), "Consultant", "Low"])
        return None, sched, present
    return job, sched, present


SECTIONS = ["Author to add or correct", "Found in the drawing (coloured)", "Found in the drawing (highlighted)", "Drawn but not labelled – marked by us",
            "Areas measured by us", "Not read automatically"]


def render(job, author_rows):
    """Draw the markup with this drawing's final list of changes on the cover. Returns the PDF path or ''."""
    kind, src, base, title, summary, cat_credits = job
    rows = [("Author to add or correct", r[2], r[4]) for r in author_rows] or [("Author to add or correct", "Nothing for this drawing", "")]
    rows = sorted(rows + summary, key=lambda r: SECTIONS.index(r[0]) if r[0] in SECTIONS else 99)
    try:
        if kind == "dxf":
            dxf_markup(src, base, title, rows)
        else:
            pdf_markup(src, base, title, rows, cat_credits)
        return base
    except Exception:
        import traceback
        traceback.print_exc()
        return ""


TITLE_KEYS = {"Drawing number": "drawing number", "Revision and date": "revision and date", "Scale": "scale",
              "Project name in the title block": "project name", "North arrow": "north arrow"}
# where each item belongs (words looked for in the drawing's file name and purpose); first word names a new drawing if none fits
TARGET = [
    (("site / plot area", "ground coverage", "car parking", "two-wheeler", "ev charging", "bicycle parking", "accessible parking"), ["site", "parking", "master", "layout plan", "landscape"]),
    (("built-up", "number of floors"), ["area statement", "site", "floor"]),
    (("showers", "accessible toilet", "lift", "room names", "waste", "smoking", "window schedule"), ["floor", "plan", "toilet"]),
    (("window-to-wall",), ["elevation", "facade"]),
    (("roof finish", "solar pv / solar water heater"), ["roof", "terrace"]),
    (("wall / roof sections",), ["section"]),
    (("softscape", "hardscape", "species", "native", "tree count", "turf", "irrigation", "pavers"), ["landscape", "planting", "softscape"]),
    (("fixture schedule", "stp", "rainwater", "dual plumbing", "water meters", "hot water"), ["plumbing", "phe", "toilet", "water", "drainage"]),
    (("luminaire", "lighting power", "lighting controls", "exterior lighting", "energy meters", "solar pv capacity", "ev chargers"), ["lighting", "electrical", "sld", "power"]),
    (("equipment schedule", "refrigerant", "fresh air", "co2", "filtration", "variable speed"), ["hvac", "mechanical", "ac ", "ventilation"]),
]
# items the consultant can mark or measure from what is drawn, when the matching thing is found in any drawing
MARKABLE = {"ev charging": "ev", "bicycle parking": "cycle", "accessible parking": "access", "ramp": "access", "accessible toilet": "access",
            "softscape": "soft", "hardscape": "hard", "tree count": "tree", "solar pv / solar water heater": "solar", "waste": "waste",
            "window-to-wall": "glaz", "water meters": "meter", "energy meters": "meter"}
KIND_OF = {}


def _kind_of(param):
    if not KIND_OF:
        import doc_review
        for t in doc_review.P:
            KIND_OF[t[2]] = t[0]
    return KIND_OF.get(param, "drawing")


def aggregate(drawings, present_in):
    """One request per real gap across the drawing set, placed on the drawing it belongs on; title-block items
    as one line per drawing; items drawn somewhere but not written become consultant actions."""
    out, found_any, missing = [], set(), {}
    for d, mk in drawings:
        rv = d.get("review") or {}
        tb = []
        name = (d["rel"] + " " + " ".join(d.get("cad_purposes") or [])).lower()
        for r in rv.get("rows", []):
            if r["status"] == "Found":
                found_any.add(r["param"])
            elif r["status"] == "Missing" and r.get("request"):
                if r["param"] in TITLE_KEYS:
                    if r["param"] == "North arrow" and re.search(r"elevation|section|schedule|detail", name):
                        continue
                    tb.append(TITLE_KEYS[r["param"]])
                else:
                    missing.setdefault(r["param"], []).append((d, r, mk))
        if tb:
            out.append([d["rel"], "Author to update", "Title block", "general", "Add " + ", ".join(tb) + ".", WHO.get(rv.get("kind"), "Drawing author"), "Low", mk])
    for param, items in missing.items():
        if param in found_any or _kind_of(param) not in DRAWING_KINDS + ("drawing",):
            continue
        r0 = items[0][1]
        low = param.lower()
        cat = next((c for k, c in MARKABLE.items() if k in low), None)
        if cat and present_in.get(cat):
            out.append([", ".join(present_in[cat][:3]), "Consultant marks", param, r0.get("credits", ""),
                        "Drawn but not written on the drawing. Marked, counted or measured on our markup; confirm the figure with the author only if it is used in a calculation.", "Consultant", "Low", ""])
            continue
        hints = next((h for keys, h in TARGET if any(k in low for k in keys)), [])
        kind = _kind_of(param)
        best, score = None, 0
        for d, r, mk in items:
            nm = (d["rel"] + " " + " ".join(d.get("cad_purposes") or [])).lower()
            sc = sum(3 if h in os.path.basename(d["rel"]).lower() else (1 if h in nm else 0) for h in hints)
            if sc > score:
                best, score = (d, r, mk), sc
        who = WHO.get(kind, WHO.get((items[0][0].get("review") or {}).get("kind"), "Drawing author"))
        pri = "High" if any(x in low for x in ("area", "schedule", "species", "native", "irrigation", "capacity", "count", "parking")) else "Medium"
        if best:
            out.append([best[0]["rel"], "Author to update", param, r0.get("credits", ""), r0["request"], WHO.get((best[0].get("review") or {}).get("kind"), who), pri, best[2]])
        else:
            what = (hints[0] + " drawing") if hints else "drawing"
            out.append(["New %s needed" % what, "Author to update", param, r0.get("credits", ""), r0["request"] + " (no %s in the set yet)" % what, who, pri, ""])
    return out


WHO = {"architectural": "Architect", "landscape": "Landscape consultant", "plumbing": "Plumbing / PHE consultant", "lighting": "Electrical consultant",
       "hvac": "HVAC consultant"}
DRAWING_KINDS = ("architectural", "landscape", "plumbing", "lighting", "hvac")


def is_drawing(doc):
    rel = doc["rel"].lower()
    if rel.endswith((".dwg", ".dxf")):
        return True
    return rel.endswith(".pdf") and ((doc.get("review") or {}).get("kind") in DRAWING_KINDS or doc.get("type") in ("drawing", "landscape"))


def build(state, folder, out_dir, conflicts=()):
    """Markups for every current drawing plus the Drawing Update Schedule (Excel) and the drawing update request (Word).
    Returns (n markups, schedule path, request path)."""
    from openpyxl import Workbook
    from workbook import _sheet
    os.makedirs(out_dir, exist_ok=True)
    tracker = [(r["tab"], r["doc"]) for r in state["map"]["rows"]]
    rows, n = [], 0
    drawings, present_in, jobs = [], {}, {}
    for d in state["docs"]:
        if not is_drawing(d) or (d.get("version") or {}).get("role") == "superseded" or (d.get("decision") or {}).get("status") == "rejected":
            continue
        path = os.path.join(folder, d["rel"])
        if d["rel"].lower().endswith(".dwg"):
            cdir = os.path.join(folder, "_evidence_desk", d.get("cad_dir", "")) if d.get("cad_dir") else ""
            if cdir and os.path.isdir(cdir):
                dx = [os.path.join(cdir, f) for f in os.listdir(cdir) if f.lower().endswith(".dxf")]
                if dx:
                    d = dict(d, cad_dxf=dx[0])
        job, sched, present = mark(path, d["rel"], d, tracker, out_dir)
        mk = os.path.basename(job[2]) if job else ""
        drawings.append((d, mk))
        jobs[d["rel"]] = job
        for c in present:
            present_in.setdefault(c, []).append(d["rel"])
        for r in sched:
            rows.append(r + [mk])
    rows += aggregate(drawings, present_in)
    for rel, job in jobs.items():
        if job:
            n += bool(render(job, [r for r in rows if r[0] == rel and r[1] == "Author to update"]))
    for c, f, det in conflicts:
        if any(f == d["rel"] or f in det for d, _ in drawings):
            rows.append([f, "Author to update", c, "", det, "Drawing author", "High", ""])
    order = {"Author to update": 0, "Check": 1, "Consultant marks": 2}
    rows.sort(key=lambda r: (order.get(r[1], 9), r[5], r[0]))
    sp = os.path.join(out_dir, "Drawing_Update_Schedule.xlsx")
    wb = Workbook()
    wb.remove(wb.active)
    _sheet(wb, "Drawing Updates", ["Drawing", "Action", "Item", "Credit tabs", "What to change / what we did", "Who", "Priority", "Markup file"], rows, [40, 18, 30, 18, 80, 22, 9, 34])
    summ = {}
    for r in rows:
        e = summ.setdefault(r[0], [0, 0, 0])
        e[order.get(r[1], 1) if order.get(r[1], 1) < 3 else 1] += 1
    _sheet(wb, "By Drawing", ["Drawing", "Changes the author must make", "Items to check", "Items marked by the consultant (no client action)"],
           [[k] + v for k, v in sorted(summ.items(), key=lambda kv: -kv[1][0])], [44, 18, 14, 24])
    wb.save(sp)
    rq = os.path.join(out_dir, "Drawing_Update_Request.docx")
    _request(rows, rq, state["map"].get("project") or state["map"]["title"])
    return n, sp, rq, sum(1 for r in rows if r[1] == "Author to update"), sum(1 for r in rows if r[1] == "Consultant marks")


def _request(rows, path, project):
    import narrative, letters
    doc = letters._new_doc()
    doc.add_paragraph("Drawing updates requested – %s" % project, style="Title")
    mine = sum(1 for r in rows if r[1] == "Consultant marks")
    letters._runs(doc.add_paragraph(), "We have reviewed the drawings and marked the green building items ourselves (%d item(s) marked on our markups, no action needed). "
                                       "Only the changes below need a revised drawing. Please issue each drawing once with all its changes." % mine)
    by = {}
    for r in rows:
        if r[1] == "Author to update":
            by.setdefault(r[5], {}).setdefault(r[0], []).append(r)
    if not by:
        letters._runs(doc.add_paragraph(), "No drawing changes are needed at this stage.")
    for who, drs in by.items():
        doc.add_heading(who, level=1)
        for drg, items in drs.items():
            doc.add_heading(drg, level=2)
            for r in items:
                letters._runs(narrative._bullet(doc), "%s: %s%s" % (r[2], r[4], (" (%s)" % r[3]) if r[3] else ""))
    doc.save(path)
