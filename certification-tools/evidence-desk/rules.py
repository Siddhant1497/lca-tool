"""Document types, field patterns and matching rules for the IGBC Evidence Desk.

Everything here is plain keyword and pattern matching. Nothing is accepted automatically:
each proposal goes to the review page and only approved items are written to the workbook.
"""
import os
import re
import datetime

# id: (label, words that point to this type in the text or file name, words that point to it in a Document Tracker line)
DOC_TYPES = {
    "invoice": ("Purchase invoice / PO / challan", ["tax invoice", "invoice no", "invoice number", "gstin", "bill to", "purchase order", "delivery challan", "proforma"], ["invoice", "purchase", "bill"]),
    "datasheet": ("Technical datasheet / cut-sheet", ["technical data", "datasheet", "data sheet", "specification", "model no", "catalogue", "product range", "technical specification"], ["cut-sheet", "cut sheet", "datasheet", "data sheet", "brochure", "technical", "specification", "manufacturer"]),
    "test_report": ("Test report (NABL / lab)", ["test report", "tested as per", "nabl", "laboratory", "test certificate", "sample tested"], ["test report", "nabl", "testing", "test"]),
    "ecolabel": ("GreenPro / eco-label certificate", ["greenpro", "green product", "ecomark", "eco-label", "ecolabel", "griha product", "green label"], ["greenpro", "eco-label", "eco-labelled", "ecolabel", "certified product"]),
    "bee": ("BEE star label / rating", ["bureau of energy efficiency", "bee star", "star rating", "star label", "energy label"], ["bee", "star"]),
    "epd": ("EPD / LCA report", ["environmental product declaration", "iso 14025", "en 15804", "epd", "life cycle assessment", "global warming potential"], ["epd", "lca", "life cycle", "embodied"]),
    "drawing": ("Drawing / layout", ["drawing no", "drg no", "dwg no", "scale 1:", "site plan", "floor plan", "elevation", "section", "layout", "key plan", "north"], ["drawing", "plan", "layout", "elevation", "section", "site"]),
    "sri": ("SRI / reflectance data", ["solar reflectance index", "sri value", "astm e1980", "astm c1549", "emissivity", "solar reflectance"], ["sri", "reflectance", "roof", "hardscape", "cool roof"]),
    "voc": ("VOC / low-emitting material data", ["voc content", "volatile organic", "g/l", "low voc", "zero voc", "formaldehyde"], ["voc", "paint", "adhesive", "sealant", "low-emitting", "coating"]),
    "fixture": ("Plumbing fixture data", ["lpm", "lpf", "litres per minute", "liters per minute", "flow rate", "dual flush", "aerator", "urinal", "faucet", "flush valve"], ["fixture", "flow", "plumbing", "faucet", "flush"]),
    "lighting": ("Lighting data / layout", ["luminaire", "lumen", "lux", "lighting power density", "led", "photometric", "cct"], ["lighting", "lpd", "luminaire", "photometric", "light"]),
    "hvac": ("HVAC equipment data", ["chiller", "vrf", "vrv", "ahu", "iplv", "cop", "eer", "air conditioner", "cooling capacity", "tonnage"], ["hvac", "chiller", "air-conditioning", "air conditioning", "equipment", "ac "]),
    "refrigerant": ("Refrigerant / ODP / GWP data", ["refrigerant", "r32", "r-32", "r410a", "r-410a", "r134a", "hfc", "hcfc", "cfc", "odp", "gwp"], ["refrigerant", "cfc", "odp", "gwp", "halon"]),
    "energy_sim": ("Energy simulation report", ["energyplus", "designbuilder", "equest", "baseline", "proposed case", "ashrae 90.1", "ecbc", "ecsbc", "annual energy", "simulation"], ["simulation", "energy model", "ecsbc", "ecbc", "baseline", "performance"]),
    "daylight": ("Daylight / glare study", ["daylight", "daylight factor", "sda", "udi", "radiance", "glare", "illuminance"], ["daylight", "lux", "udi", "view"]),
    "solar": ("Renewable energy (solar PV / thermal)", ["kwp", "photovoltaic", "solar pv", "solar panel", "inverter", "solar water heater", "renewable"], ["renewable", "solar", "pv", "on-site", "off-site"]),
    "meter": ("Metering / BMS", ["energy meter", "sub-meter", "submeter", "bms", "building management", "metering", "water meter"], ["meter", "metering", "bms", "monitoring"]),
    "commissioning": ("Commissioning / TAB report", ["commissioning", "functional performance test", "test and balance", "tab report", "pre-functional", "cx plan", "cxa"], ["commissioning", "cx", "functional", "tab"]),
    "stp": ("STP / wastewater / treated water", ["sewage treatment", "stp", "mbbr", "wastewater", "waste water", "treated water", "kld", "effluent", "cetp"], ["stp", "wastewater", "treated", "sewage", "effluent", "reuse"]),
    "rwh": ("Rainwater harvesting", ["rainwater", "rain water", "recharge pit", "harvesting", "storage tank", "percolation"], ["rainwater", "harvesting", "recharge", "percolation", "run-off", "runoff"]),
    "water_data": ("Water consumption / balance data", ["water balance", "water consumption", "water demand", "litres per day", "kl/day"], ["water balance", "water demand", "water consumption"]),
    "landscape": ("Landscape / tree / species data", ["landscape", "planting", "species", "native", "tree", "shrub", "turf", "sapling", "canopy"], ["landscape", "species", "tree", "native", "vegetation", "turf", "planting"]),
    "waste": ("Waste management / recycler record", ["construction waste", "debris", "recycler", "waste manifest", "diverted", "landfill", "segregation", "organic waste", "composter"], ["waste", "recycler", "diversion", "segregation", "debris", "composting"]),
    "material": ("Material content (recycled / regional)", ["recycled content", "regional", "fly ash", "ggbs", "manufactured at", "extracted", "salvaged", "reused", "aac block"], ["recycled", "regional", "local", "material", "salvaged", "reuse"]),
    "wood": ("Certified wood (FSC / PEFC)", ["fsc", "pefc", "certified wood", "chain of custody", "plantation timber"], ["wood", "fsc", "timber"]),
    "envelope": ("Envelope / glazing / insulation", ["u-value", "u value", "shgc", "vlt", "thermal conductivity", "insulation", "glazing", "double glazed", "low-e"], ["envelope", "glazing", "u-value", "roof", "wall", "insulation", "fenestration", "wwr"]),
    "approval": ("Statutory approval / certificate", ["occupancy certificate", "sanction", "building permit", "noc", "environmental clearance", "consent to establish", "consent to operate", "completion certificate", "commencement certificate", "fire noc"], ["approval", "sanction", "noc", "consent", "clearance", "occupancy certificate", "commencement", "statutory"]),
    "erosion": ("Erosion / sedimentation control", ["erosion", "sedimentation", "silt fence", "topsoil", "sediment"], ["erosion", "sediment", "topsoil", "soil"]),
    "iaq": ("Indoor air quality / fresh air", ["co2", "pm2.5", "pm 2.5", "pm10", "indoor air", "iaq", "tvoc", "flush out", "flush-out", "fresh air", "air quality"], ["iaq", "air quality", "co2", "flush", "fresh air", "ventilation", "monitoring"]),
    "policy": ("Policy / declaration / letter", ["policy", "undertaking", "declaration", "we hereby", "commitment", "to whomsoever", "letter"], ["policy", "declaration", "letter", "undertaking", "commitment"]),
    "training": ("Training / awareness record", ["training", "awareness", "workshop", "attendance", "participants", "session"], ["training", "education", "awareness", "workshop"]),
    "om": ("O&M / maintenance / AMC", ["operation and maintenance", "o&m", "amc", "maintenance schedule", "service contract"], ["o&m", "maintenance", "operation"]),
    "transport": ("Transport / EV / cycling", ["ev charging", "electric vehicle", "charger", "bicycle", "cycle stand", "shuttle", "bus stop", "metro"], ["ev", "charging", "transport", "bicycle", "cycle", "shuttle", "transit"]),
    "accessibility": ("Universal design / accessibility", ["ramp", "braille", "differently abled", "accessible toilet", "wheelchair", "tactile"], ["differently abled", "accessible", "universal", "ramp", "braille"]),
    "photo": ("Photograph", [], ["photograph", "photo", "geotagged"]),
    "narrative": ("Existing credit narrative", ["narrative", "intent of the credit", "compliance approach", "the project has", "the project complies"], ["narrative"]),
    "calculation": ("Calculation / data sheet", ["calculation", "total", "summary"], ["calculation", "data"]),
}

GENERIC = {"invoice", "datasheet", "test_report", "drawing", "policy", "photo", "calculation", "approval"}

STOP = set("""a an and are as at be by for from has have if in into is it its of on or per that the this to was were will with
not any all each other than then case option only below above more less both stage project owner narrative declaration
mr cr no yes etc e.g eg i.e ie use used using showing show list""".split())


def words(s):
    return [w for w in re.findall(r"[a-z0-9][a-z0-9\-\.]*[a-z0-9]|[a-z0-9]", s.lower()) if w not in STOP and len(w) > 1]


def classify(text, filename):
    """Score every document type. Returns [(type_id, score)] best first."""
    t = (text[:40000] + " " + filename.replace("_", " ").replace("-", " ")).lower()
    out = []
    for tid, (_, kws, _) in DOC_TYPES.items():
        s = 0.0
        for k in kws:
            n = t.count(k)
            if n:
                s += 1.0 + min(n, 5) * 0.3
        out.append((tid, s))
    out.sort(key=lambda x: -x[1])
    return out


# ---------- field patterns ----------
NUM = r"(\d{1,3}(?:,\d{2,3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
D1 = r"(\d{1,2})[\/\-\.](\d{1,2})[\/\-\.](\d{2,4})"
D2 = r"(\d{4})-(\d{1,2})-(\d{1,2})"
D3 = r"(\d{1,2})(?:st|nd|rd|th)?[\s\-]+(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*[\s\-,]+(\d{4})"
D4 = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\s+(\d{1,2}),?\s+(\d{4})"
ANYDATE = "(?:%s|%s|%s|%s)" % (D2, D1, D3, D4)


def parse_date(s):
    s = s.lower().strip()
    for pat, order in ((D2, "ymd"), (D1, "dmy"), (D3, "dMy"), (D4, "Mdy")):
        m = re.search(pat, s)
        if not m:
            continue
        g = m.groups()
        try:
            if order == "ymd":
                y, mo, d = int(g[0]), int(g[1]), int(g[2])
            elif order == "dmy":
                d, mo, y = int(g[0]), int(g[1]), int(g[2])
            elif order == "dMy":
                d, mo, y = int(g[0]), MONTHS.index(g[1][:3]) + 1, int(g[2])
            else:
                mo, d, y = MONTHS.index(g[0][:3]) + 1, int(g[1]), int(g[2])
            if y < 100:
                y += 2000
            return datetime.date(y, mo, d)
        except (ValueError, IndexError):
            return None
    return None


# key: (label, unit, regex, group index, words used to find a target input cell in the workbook)
FIELDS = [
    ("valid_until", "Valid until", "date", r"(?:valid\s*(?:till|until|upto|up to|thru|through)|expiry date|date of expiry|expires on|validity)\s*[:\-]?\s*" + ANYDATE, None, ["validity", "valid", "expiry"]),
    ("issue_date", "Issue / document date", "date", r"(?:date of issue|issue date|issued on|dated|invoice date|date)\s*[:\-]?\s*" + ANYDATE, None, []),
    ("cert_no", "Certificate number", "", r"(?:certificate|cert\.?)\s*(?:no|number|#)\.?\s*[:\-]?\s*([A-Z0-9][A-Z0-9\/\-]{3,})", 1, []),
    ("invoice_no", "Invoice number", "", r"invoice\s*(?:no|number|#)\.?\s*[:\-]?\s*([A-Z0-9][A-Z0-9\/\-]{2,})", 1, []),
    ("gstin", "GSTIN", "", r"\b(\d{2}[A-Z]{5}\d{4}[A-Z][A-Z\d]Z[A-Z\d])\b", 1, []),
    ("amount", "Invoice amount", "Rs", r"(?:grand total|total amount|invoice value|net amount|total)\s*[:\-]?\s*(?:rs\.?|inr|₹)?\s*" + NUM, 1, ["cost"]),
    ("sri", "SRI", "", r"\bsri\b\s*(?:value)?\s*(?:of|is|=|:|-)?\s*(\d{2,3})\b", 1, ["sri"]),
    ("voc", "VOC content", "g/L", NUM + r"\s*(?:g\s*\/\s*l|gpl|g\/litre|grams? per litre)", 1, ["voc"]),
    ("flow_lpm", "Flow rate", "L/min", NUM + r"\s*(?:lpm|l\/min|litres? per minute|liters? per minute)", 1, ["flow"]),
    ("flush_lpf", "Flush volume", "L/flush", NUM + r"\s*(?:lpf|l\/flush|litres? per flush|liters? per flush)", 1, ["flush", "flow"]),
    ("lpd", "Lighting power density", "W/m2", NUM + r"\s*w\s*\/\s*(?:m2|m²|sq\.?\s*m|sqm)", 1, ["lpd", "lighting power"]),
    ("u_value", "U-value", "W/m2K", r"u[\s\-]?value\s*(?:of|is|=|:|-)?\s*" + NUM, 1, ["u-value", "u value", "u-factor"]),
    ("shgc", "SHGC", "", r"shgc\s*(?:of|is|=|:|-)?\s*(0?\.\d+)", 1, ["shgc"]),
    ("vlt", "VLT", "%", r"(?:vlt|visible light transmi\w*)\s*(?:of|is|=|:|-)?\s*" + NUM, 1, ["vlt", "visible"]),
    ("kwp", "PV capacity", "kWp", NUM + r"\s*kwp\b", 1, ["kwp", "pv capacity", "solar"]),
    ("kwh", "Energy", "kWh", NUM + r"\s*kwh\b", 1, ["generation", "kwh"]),
    ("kld", "Water volume", "kL/day", NUM + r"\s*kld\b", 1, ["kl/day", "kld"]),
    ("star", "BEE star rating", "star", r"\b([1-5])\s*[\-\s]?star\b(?!\s*(?:hotel|resort|propert|categor|accommodation|amenit|entry|green roof))", 1, ["star"]),
    ("refrigerant", "Refrigerant", "", r"\b(r[\-\s]?(?:32|410a|134a|407c|22|290|600a|1234yf|1234ze|513a|454b|717|744))\b", 1, ["refrigerant"]),
    ("gwp", "GWP", "", r"\bgwp\b\s*(?:of|is|=|:|-)?\s*" + NUM, 1, ["gwp"]),
    ("odp", "ODP", "", r"\bodp\b\s*(?:of|is|=|:|-)?\s*" + NUM, 1, ["odp"]),
    ("area_m2", "Area", "m2", NUM + r"\s*(?:sq\.?\s*m(?:t|tr|eter|etre)?s?\b|sqm\b|m2\b|m²)", 1, []),
    ("area_sqft", "Area", "sq ft", NUM + r"\s*(?:sq\.?\s*ft|sft|square feet)", 1, []),
    ("recycled_pct", "Recycled content", "%", r"recycled content\s*(?:of|is|=|:|-)?\s*" + NUM + r"\s*%", 1, ["recycled"]),
    ("distance_km", "Distance", "km", NUM + r"\s*km\b", 1, ["km", "distance", "regional"]),
    ("cop", "COP / EER", "", r"\b(?:cop|eer|iseer|ikw\/tr)\b\s*(?:of|is|=|:|-)?\s*" + NUM, 1, ["cop", "eer", "efficiency"]),
    ("tr", "Cooling capacity", "TR", NUM + r"\s*tr\b", 1, ["tr", "capacity", "tonnage"]),
    ("lux", "Illuminance", "lux", NUM + r"\s*lux\b", 1, ["lux", "illuminance"]),
]
FIELD_LABEL = {f[0]: (f[1], f[2]) for f in FIELDS}
_COMPILED = [(k, lab, unit, re.compile(rx, re.I), g, hints) for k, lab, unit, rx, g, hints in FIELDS]


def extract_fields(text, limit_each=6):
    """Every pattern hit with the sentence around it, so the reviewer sees where it came from."""
    out = []
    for key, lab, unit, rx, g, hints in _COMPILED:
        seen = set()
        for m in rx.finditer(text):
            # a star rating counts only next to energy-label wording (not "5-Star Hotel", "5-Star Pool Section")
            if key == "star" and not re.search(r"\bbee\b|bureau of energy|energy|label|rated|rating|efficien|appliance", text[max(0, m.start() - 100):m.end() + 100], re.I):
                continue
            if unit == "date":
                d = parse_date(m.group(0))
                if not d or not (1990 <= d.year <= 2100):
                    continue
                val = d.isoformat()
            else:
                val = m.group(g).strip()
                if key not in ("cert_no", "invoice_no", "gstin", "refrigerant"):
                    val = val.replace(",", "")
                    try:
                        float(val)
                    except ValueError:
                        continue
                else:
                    val = val.upper()
            if val in seen:
                continue
            seen.add(val)
            a, b = max(0, m.start() - 70), min(len(text), m.end() + 70)
            out.append({"key": key, "label": lab, "unit": "" if unit == "date" else unit, "value": val,
                        "quote": " ".join(text[a:b].split()), "source": "rule"})
            if len(seen) >= limit_each:
                break
    return out


def match_rows(text, filename, type_ids, rows, top=6):
    """Score each Document Tracker line against the document. rows: [{'row', 'tab', 'doc'}]"""
    low = (text[:40000] + " " + filename.replace("_", " ").replace("-", " ")).lower()
    toks = set(words(low))
    # subject types (SRI, VOC, solar...) say more about the credit than form types (invoice, datasheet, photo)
    hints = [(h, 1.0 if tid in GENERIC else (2.5 if i < 2 else 1.5)) for i, tid in enumerate(type_ids) for h in DOC_TYPES[tid][2]]
    fname = filename.lower()
    scored = []
    for r in rows:
        desc = r["doc"].lower()
        dw = set(words(desc))
        if not dw:
            continue
        overlap = len(dw & toks) / (len(dw) ** 0.6)
        hint = sum(w for h, w in hints if h in desc)
        tabref = r["tab"].lower().split()[0] if r["tab"] else ""
        tabhit = 1.0 if tabref and len(tabref) > 1 and re.search(r"\b%s\b" % re.escape(tabref), fname) else 0.0
        s = overlap + hint + tabhit
        if s > 0:
            scored.append((s, r["row"]))
    scored.sort(key=lambda x: -x[0])
    return [(row, round(s, 2)) for s, row in scored[:top]]


# values the automatic pass may write without a person choosing the cell; everything else waits for review
AUTO_KEYS = {"sri", "voc", "flow_lpm", "flush_lpf", "lpd", "u_value", "shgc", "vlt", "kwp", "kld", "star", "gwp", "odp", "recycled_pct", "cop"}
AUTO_CAD = ("site", "footprint", "softscape", "trees", "roof", "paver", "car_parking", "two_wheeler", "bicycle", "ev_charger")
AVOID_TARGET = re.compile(r"override|excluded|exemplary|existing|retained|if different|baseline", re.I)


# ---------- credit codes in folder and file names ----------
# A folder such as "EE MR 02 CR 01", "SSP Cr 05", "EAc2", "EQ Credit 7" or "EEM01" says which credit its files are for.
# Folder prefixes from other rating systems (SSP for site, IEQ for health, BMR for materials...) are mapped onto the
# workbook's own prefixes. Folders named after the credit ("Optimize Energy Performance") are matched by name.
CAT_GROUPS = [["SD", "SSP", "SPD", "SA", "PPD", "SS", "SITE"], ["WC", "WE", "WATER"], ["EE", "ENERGY", "EA"], ["MR", "BMR", "RM", "MRR", "MAT"],
              ["RHW", "RWH", "IEQ", "HWB", "HW", "IAQ", "EQ"], ["ID", "IDO", "IP", "GM", "IN", "INNOVATION"], ["PFO"], ["TE"], ["LT"], ["RP"]]
CODE_RX = re.compile(r"(?<![A-Za-z])(SSP|SD|SPD|SA|PPD|WC|WE|EE|MRR|BMR|MR|RM|RHW|RWH|IEQ|HWB|IDO|ID|IP|GM|PFO|TE)[\s_\-.]*((?:(?:MR|CR)[\s_\-.]*0?\d{1,2}[\s_\-&,.]*(?:and\s*)?)+)", re.I)
LEED_RX = re.compile(r"(?<![A-Za-z])(IP|LT|SS|WE|EA|MR|EQ|IN|RP)[\s_\-.]*(p|c|prereq\w*|credit)[\s_\-.]*0?(\d{1,2})(?![0-9])", re.I)
EDGE_RX = re.compile(r"(?<![A-Za-z])(EEM|WEM|MEM)[\s_\-.]*0?(\d{1,2})(?![0-9])", re.I)


def credit_id(text):
    """'EEM01 Windows-to-Wall Ratio' -> 'EEM01'; 'EA c2 Optimize...' -> 'EA C2'; 'SD CR1 ...' -> 'SD CR1'."""
    first = text.split()[0] if text.split() else ""
    if re.fullmatch(r"(EEM|WEM|MEM)\d{2}", first, re.I):
        return first.upper()
    return " ".join(text.split()[:2]).upper()


def credit_index(wmap):
    """{credit id: tab} and {credit id: credit name}."""
    idx, names = {}, {}
    for tab, items in wmap["credits"].items():
        for c in items:
            cid = credit_id(c)
            idx[cid] = tab
            names[cid] = c[len(cid):].strip() if c.upper().startswith(cid) else c
    return idx, names


def _name_hit(comp, names):
    w = set(re.findall(r"[a-z]{3,}", comp.lower())) - {"the", "and", "credit", "prerequisite", "for", "with"}
    if len(w) < 2:
        return []
    out = []
    for cid, nm in names.items():
        n = set(re.findall(r"[a-z]{3,}", nm.lower())) - {"the", "and", "for", "with"}
        if n and len(n & w) / len(n) >= 0.8 and len(n & w) >= 2:
            out.append(cid)
    return out


def folder_credits(rel, wmap):
    """Credit ids named by the deepest folder (or, failing that, the file name) that carries a credit code or name."""
    idx, names = credit_index(wmap)
    cats = {k.split()[0] for k in idx}
    parts = re.split(r"[\\/]", rel)
    for comp in list(reversed(parts[:-1])) + [os.path.splitext(parts[-1])[0]]:
        found = []
        for m in EDGE_RX.finditer(comp):
            cid = "%s%02d" % (m.group(1).upper(), int(m.group(2)))
            if cid in idx and cid not in found:
                found.append(cid)
        for m in LEED_RX.finditer(comp):
            kind = "P" if m.group(2).lower().startswith("p") else "C"
            cid = "%s %s%d" % (m.group(1).upper(), kind, int(m.group(3)))
            if cid in idx and cid not in found:
                found.append(cid)
        for m in CODE_RX.finditer(comp):
            cat = m.group(1).upper()
            group = next((g for g in CAT_GROUPS if cat in g), [cat])
            wcat = cat if cat in cats else next((c for c in group if c in cats), None)
            if not wcat:
                continue
            for k, n in re.findall(r"(MR|CR)[\s_\-.]*0?(\d{1,2})", m.group(2), re.I):
                cid = "%s %s%d" % (wcat, k.upper(), int(n))
                if cid in idx and cid not in found:
                    found.append(cid)
        if not found:
            found = _name_hit(comp, names)
        if found:
            return found, [idx[c] for c in found]
    return [], []
