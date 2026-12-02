"""Checks across documents, the way an IGBC reviewer reads a submission.

* Photographs: GPS position and date from each photo. IGBC asks for geotagged photographs, so photos without a
  geotag are flagged, and so are photos taken far from where the rest were taken (likely another site).
* Project name: a 'Project:' line in a document that names a different project.
* Site area: the same figure from drawings, area statements and the workbook should agree within 2%.
* Certificates: a product bought after its GreenPro / eco-label certificate had expired.
"""
import os, re, math, difflib, datetime, statistics

GPS_IFD, EXIF_IFD = 0x8825, 0x8769


def photo_info(path):
    """{'lat','lon','date'} from EXIF, or {} when the photo has none."""
    try:
        from PIL import Image
        with Image.open(path) as im:
            ex = im.getexif()
            out = {}
            dt = ex.get_ifd(EXIF_IFD).get(0x9003) or ex.get(0x0132)
            if dt:
                out["date"] = str(dt)[:10].replace(":", "-")
            g = ex.get_ifd(GPS_IFD)
            if g and 2 in g and 4 in g:
                def deg(v):
                    d, m, s = [float(x) for x in v]
                    return d + m / 60 + s / 3600
                lat, lon = deg(g[2]), deg(g[4])
                if str(g.get(1, "N")).upper().startswith("S"):
                    lat = -lat
                if str(g.get(3, "E")).upper().startswith("W"):
                    lon = -lon
                if abs(lat) > 0.01 or abs(lon) > 0.01:
                    out["lat"], out["lon"] = round(lat, 6), round(lon, 6)
            return out
    except Exception:
        return {}


def km(a, b):
    r = 6371.0
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def photos(docs):
    """Rows for the Photos sheet, and flags on each photo doc."""
    ph = [d for d in docs if d.get("kind") == "image" and d.get("ext") in (".jpg", ".jpeg", ".tif", ".tiff")]
    pts = [(d["photo"]["lat"], d["photo"]["lon"]) for d in ph if (d.get("photo") or {}).get("lat") is not None]
    centre = (statistics.median(p[0] for p in pts), statistics.median(p[1] for p in pts)) if pts else None
    rows = []
    for d in ph:
        info = d.get("photo") or {}
        d["flags"] = [f for f in d.get("flags", []) if not f.startswith(("No geotag", "Photo taken"))]
        dist = round(km(centre, (info["lat"], info["lon"])), 2) if centre and info.get("lat") is not None else None
        if info.get("lat") is None:
            d["flags"].append("No geotag: IGBC asks for geotagged photographs; retake with location on, or use a geotag camera app")
        elif dist is not None and dist > 1.0:
            d["flags"].append("Photo taken %.1f km from where the other project photos were taken – check it is this site" % dist)
        rows.append([d["rel"], "Yes" if info.get("lat") is not None else "No", info.get("lat", ""), info.get("lon", ""), info.get("date", ""), dist if dist is not None else ""])
    return rows, centre


def _text(text_path, d):
    p = text_path(d["id"])
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def consistency(docs, text_path, project_name, site_area_wb):
    """Rows [check, file, detail] for the register and the Gaps tab."""
    out = []
    current = [d for d in docs if (d.get("version") or {}).get("role") != "superseded" and (d.get("decision") or {}).get("status") != "rejected"]
    # project name
    pn = (project_name or "").lower()
    pn_words = {w for w in re.findall(r"[a-z]{4,}", pn) if w not in ("sample", "data", "project", "building", "illustrative", "real", "test")}
    if pn_words:
        for d in current:
            t = _text(text_path, d)
            for m in re.finditer(r"\bproject\s*(?:name|title)?\s*[:\-]\s*([^\n|]{4,70})", t, re.I):
                v = m.group(1).strip().lower()
                vw = set(re.findall(r"[a-z]{4,}", v))
                if vw and not (vw & pn_words) and difflib.SequenceMatcher(None, v, pn).ratio() < 0.5:
                    out.append(["Project name differs", d["rel"], "Document says '%s'; workbook project is '%s'" % (m.group(1).strip()[:60], project_name)])
                    break
    # site area
    vals = []
    if isinstance(site_area_wb, (int, float)) and site_area_wb > 0:
        vals.append((float(site_area_wb), "workbook (Project Inputs)"))
    for d in current:
        for f in d.get("fields", []):
            if f["key"].startswith("cad:site:area"):
                try:
                    vals.append((float(f["value"]), d["rel"] + " (drawing outline)"))
                except ValueError:
                    pass
        for tb in d.get("cad_tables", []):
            if tb["title"].endswith("Area statement on the drawing"):
                for line, a in tb["rows"]:
                    if a and re.search(r"plot area|site area|net plot", line, re.I):
                        vals.append((float(a), "%s (area statement: %s)" % (d["rel"], line[:50])))
    if len(vals) >= 2:
        med = statistics.median(v for v, _ in vals)
        odd = [(v, s) for v, s in vals if med and abs(v - med) > 0.02 * med]
        if odd:
            out.append(["Site area differs between sources", "", "; ".join("%.2f m2 – %s" % vs for vs in vals)])
    # bought after the certificate expired
    certs = []
    for d in current:
        if d.get("type") in ("ecolabel", "test_report", "bee", "epd") and d.get("valid_until"):
            m = re.search(r"(?:awarded to|issued to|certifies that|manufacturer)\s*[:\-]?\s*(?:m/s\.?\s*)?([A-Z][A-Za-z0-9&.\- ]{3,50}?)(?:\s+for\b|,|\n|$)", _text(text_path, d))
            if m:
                certs.append((m.group(1).strip(), d))
    if certs:
        for d in current:
            if d.get("type") != "invoice":
                continue
            t = _text(text_path, d).lower()
            inv_date = next((f["value"] for f in d.get("fields", []) if f["key"] == "issue_date"), "")
            for comp, cd in certs:
                if comp.lower() in t and inv_date and inv_date > cd["valid_until"]:
                    out.append(["Bought after certificate expired", d["rel"], "Invoice dated %s; %s certificate (%s) valid only until %s" % (inv_date, comp, cd["rel"], cd["valid_until"])])
    return out


def other_project(text, project_name):
    """The project a document names, when it is clearly not this one; else ''."""
    pn = (project_name or "").lower()
    pn_words = {w for w in re.findall(r"[a-z]{4,}", pn) if w not in ("sample", "data", "project", "building", "illustrative", "real", "test")}
    if not pn_words:
        return ""
    for m in re.finditer(r"\bproject\s*(?:name|title)?\s*[:\-]\s*([^\n|]{4,70})", text, re.I):
        v = m.group(1).strip().lower()
        vw = set(re.findall(r"[a-z]{4,}", v))
        if vw and not (vw & pn_words) and difflib.SequenceMatcher(None, v, pn).ratio() < 0.5:
            return m.group(1).strip()[:60]
    return ""
