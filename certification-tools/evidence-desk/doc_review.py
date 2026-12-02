"""Detailed review of one document, the way a junior reviewer would check it before it goes to the senior.

1. Decide what kind of document it is (architectural drawing, landscape, plumbing, lighting / electrical, HVAC,
   datasheet, invoice, test report, certificate, photo, calculation, policy / declaration, energy model report).
2. Take every review parameter for that kind (what such a document is expected to show).
3. Keep only the parameters the loaded rating actually asks for: a parameter is relevant when its keywords appear
   in that rating's Document Tracker (so IGBC, LEED and EDGE each get their own checklist from the same library).
   General quality checks (drawing number, date, signature...) always apply.
4. Check each parameter in the document's text (and drawing take-off): Found (with the value and the words it was
   found in), Missing, or Check (found but outside the expected range).
Nothing here decides compliance on its own: the result is a checklist for review, with missing items phrased as
requests to the document's author.
"""
import re

AREA = r"(\d{1,3}(?:,\d{2,3})+(?:\.\d+)?|\d+(?:\.\d+)?)\s*(?:sq\.?\s*m(?:t|tr|eter|etre)?s?\.?|sqm|m2|m²)"
NUM = r"(\d{1,3}(?:,\d{2,3})+(?:\.\d+)?|\d+(?:\.\d+)?)"

KINDS = {
    "architectural": ["floor plan", "site plan", "elevation", "section", "architect", "working drawing", "master plan", "layout plan", "ground floor", "typical floor"],
    "landscape": ["landscape", "softscape", "hardscape", "planting", "species", "turf", "tree", "shrub"],
    "plumbing": ["plumbing", "sanitary", "water supply", "drainage", "stp", "rainwater", "fixture schedule", "public health"],
    "lighting": ["lighting", "luminaire", "electrical", "lux", "light fixture", "db schedule", "single line"],
    "hvac": ["hvac", "chiller", "ahu", "vrf", "vrv", "duct", "air conditioning", "cfm", "fresh air", "tfa"],
    "datasheet": ["datasheet", "data sheet", "technical data", "specification", "catalogue", "product range", "model no"],
    "invoice": ["tax invoice", "invoice no", "gstin", "bill to", "purchase order", "delivery challan"],
    "test_report": ["test report", "nabl", "laboratory", "tested as per", "test certificate"],
    "certificate": ["certificate", "certified", "greenpro", "ecomark", "valid till", "validity", "epd"],
    "calculation": ["calculation", "total", "formula", "baseline", "proposed", "percentage", "summary"],
    "policy": ["policy", "declaration", "undertaking", "we hereby", "commitment", "letter"],
    "energy_model": ["energyplus", "designbuilder", "equest", "appendix g", "baseline building", "proposed building", "unmet hours", "pci"],
}
# desk document types -> review kinds
TYPE_KIND = {"drawing": None, "invoice": "invoice", "datasheet": "datasheet", "test_report": "test_report", "ecolabel": "certificate", "epd": "certificate",
             "bee": "certificate", "sri": "datasheet", "voc": "datasheet", "fixture": "datasheet", "lighting": "lighting", "hvac": "hvac", "refrigerant": "hvac",
             "energy_sim": "energy_model", "daylight": "calculation", "solar": "datasheet", "stp": "plumbing", "rwh": "plumbing", "landscape": "landscape",
             "photo": "photo", "calculation": "calculation", "policy": "policy", "narrative": "policy", "approval": "certificate", "water_data": "calculation"}

# (kind or "*", key, label, presence regex, value regex or None, relevance keywords for the rating's tracker lines, request to the author if missing)
P = [
    # general quality checks for every drawing
    ("drawing", "dwgno", "Drawing number", r"(drawing|drg|dwg)\s*(no|number)", r"(?:drawing|drg|dwg)\s*(?:no|number)\.?\s*[:\-]?\s*([A-Z0-9][A-Z0-9\-/_.]{2,20})", None, "Add the drawing number in the title block."),
    ("drawing", "rev", "Revision and date", r"\brev(ision)?\b", r"\brev(?:ision)?\.?\s*[:\-]?\s*([A-Z0-9]{1,3})\b", None, "Show the revision and its date in the title block."),
    ("drawing", "scale", "Scale", r"scale\s*[:\-]?\s*1\s*:\s*\d+|\bnts\b", r"scale\s*[:\-]?\s*(1\s*:\s*\d+)", None, "State the drawing scale."),
    ("drawing", "north", "North arrow", r"\bnorth\b|\bN\s*↑", None, ["north", "orientation", "sun path"], "Add a north arrow (needed for orientation, WWR by facade and shading)."),
    ("drawing", "project", "Project name in the title block", r"project\s*(name|title)?\s*[:\-]", None, None, "Put the project name in the title block."),
    # architectural
    ("architectural", "site_area", "Site / plot area", r"(site|plot)\s*area", r"(?:site|plot)\s*area[^0-9]{0,30}" + AREA, ["site area", "area statement", "site plan"], "Show the site / plot area in the area statement."),
    ("architectural", "bua", "Built-up / gross floor area", r"built[\s\-]*up\s*area|\bbua\b|gross\s*floor\s*area|\bgfa\b", r"(?:built[\s\-]*up\s*area|bua|gross\s*floor\s*area|gfa)[^0-9]{0,30}" + AREA, ["built-up", "bua", "floor area", "area statement", "gross"], "Show built-up / gross floor area per floor and in total."),
    ("architectural", "coverage", "Ground coverage / footprint", r"ground\s*coverage|footprint", r"(?:ground\s*coverage|footprint)[^0-9]{0,30}" + AREA, ["footprint", "coverage", "heat island", "open space"], "Show the building footprint / ground coverage."),
    ("architectural", "floors", "Number of floors", r"\b(g\s*\+\s*\d+|\d+\s*(floors|storeys|stories))\b", r"\b(g\s*\+\s*\d+)", ["floors", "storey"], "State the number of floors (e.g. G+12)."),
    ("architectural", "parking", "Car parking count", r"(car|4w|four[\s\-]*wheeler)\s*park|\becs\b|parking\s*(provided|required)", r"(?:car|4w|four[\s\-]*wheeler)\s*park\w*[^0-9]{0,25}" + NUM, ["parking"], "Give the car parking count (provided vs required) in the parking statement."),
    ("architectural", "park2w", "Two-wheeler parking", r"(2w|two[\s\-]*wheeler|scooter)", r"(?:2w|two[\s\-]*wheeler)\w*[^0-9]{0,25}" + NUM, ["two-wheeler", "2w", "parking"], "Give the two-wheeler parking count."),
    ("architectural", "ev", "EV charging / EV-ready spaces", r"\bev\b|electric\s*vehicle|charging", r"\b(?:ev|electric\s*vehicle)\b\w*[^0-9]{0,25}" + NUM, ["ev", "electric vehicle", "charging"], "Mark EV charging and EV-ready spaces on the parking plan."),
    ("architectural", "bicycle", "Bicycle parking", r"bicycle|cycle\s*(stand|park)", r"\b(?:bicycle|cycle)\s*\w*[^0-9]{0,25}" + NUM, ["bicycle", "cycle"], "Show bicycle parking with its count."),
    ("architectural", "showers", "Showers / changing rooms for cyclists", r"shower|changing\s*room", None, ["bicycle"], "Show showers and changing facilities for cyclists."),
    ("architectural", "access_park", "Accessible parking", r"(accessible|differently[\s\-]*abled|disabled|handicap)\w*\s*park", None, ["accessible", "differently abled", "universal"], "Mark accessible parking spaces near the entrance."),
    ("architectural", "ramp", "Ramp with slope", r"\bramp\b", r"(1\s*:\s*1[0-9])", ["ramp", "universal", "differently abled", "accessible"], "Show ramps with their slope (e.g. 1:12) in plan and section."),
    ("architectural", "access_wc", "Accessible toilet", r"(accessible|differently[\s\-]*abled|disabled|handicap)\w*\s*(toilet|wc)", None, ["accessible toilet", "universal", "differently abled"], "Show the accessible toilet with its dimensions."),
    ("architectural", "lift", "Lift", r"\blift\b|elevator", None, ["lift", "universal", "accessible"], "Show lifts (and their accessibility features if claimed)."),
    ("architectural", "windows", "Window schedule / sizes", r"window\s*schedule|\bW\d+\b.*\d{3,4}\s*[x×]\s*\d{3,4}", None, ["window", "wwr", "glazing", "daylight", "fenestration"], "Add a window schedule with sizes (needed for WWR, daylight and ventilation)."),
    ("architectural", "wwr", "Window-to-wall ratio", r"\bwwr\b|window[\s\-]*to[\s\-]*wall", r"wwr[^0-9]{0,15}" + NUM + r"\s*%", ["wwr", "window-to-wall", "window to wall", "fenestration"], "Give the WWR per facade (glazing area / gross wall area)."),
    ("architectural", "rooms", "Room names with areas", r"(office|bed|living|toilet|room|lobby|cabin)[^\n]{0,30}" + AREA, None, ["regularly occupied", "room", "space", "daylight", "ventilation", "fresh air"], "Write each room's name and area in plan (needed for daylight, ventilation and occupancy)."),
    ("architectural", "roof", "Roof finish / roof plan", r"roof\s*(plan|finish)|terrace", None, ["roof", "sri", "heat island", "terrace"], "Show the roof plan with the finish (and its SRI) and any roof garden."),
    ("architectural", "solar_area", "Solar PV / solar water heater area on roof", r"solar|\bpv\b|photovoltaic", None, ["solar", "renewable", "pv"], "Mark the solar PV / solar hot water area on the roof plan."),
    ("architectural", "wall_section", "Wall / roof sections with build-up", r"(wall|roof)\s*section|section\s*through|build[\s\-]*up", None, ["section", "u-value", "insulation", "envelope", "wall", "roof"], "Add wall and roof sections showing the build-up (layers, insulation, thickness)."),
    ("architectural", "waste", "Waste / recyclables storage area", r"(garbage|waste|refuse|recycl)\w*\s*(room|area|storage|collection)", None, ["waste", "recycl", "segregation"], "Show the waste segregation / recyclables storage area."),
    ("architectural", "smoking", "Designated smoking area / no-smoking signage", r"smoking", None, ["smoking", "tobacco"], "Mark the designated smoking area (with distance from entries) or no-smoking signage."),
    # landscape
    ("landscape", "softscape", "Softscape / vegetated area", r"soft\s*scape|landscape\s*area|green\s*area|lawn", r"(?:soft\s*scape|landscape\s*area|green\s*area)[^0-9]{0,30}" + AREA, ["landscape", "vegetation", "softscape", "open space"], "State the softscape area (and the share on natural ground)."),
    ("landscape", "hardscape", "Hardscape area", r"hard\s*scape|paving|paved", r"(?:hard\s*scape|paving)[^0-9]{0,30}" + AREA, ["hardscape", "heat island", "paving"], "State the hardscape area and its treatment (shade, pavers, SRI)."),
    ("landscape", "species", "Plant species list", r"species|botanical|plant(ing)? (list|schedule|palette)|softscape palette", None, ["species", "native", "adaptive", "plant"], "Add the plant species list with botanical names and quantities."),
    ("landscape", "native", "Native / adaptive / drought-tolerant marking", r"\bnative\b|\badaptive\b|drought[- ]tolerant|indigenous", None, ["native", "adaptive", "drought"], "Mark each species as native, adaptive or drought tolerant, with the source used."),
    ("landscape", "trees", "Tree count / canopy", r"\btree", r"(\d+)\s*(?:nos\.?\s*)?trees?", ["tree", "canopy", "shade"], "Give the number of trees and their canopy diameter at maturity."),
    ("landscape", "turf", "Turf / lawn area", r"turf|lawn", r"(?:turf|lawn)[^0-9]{0,30}" + AREA, ["turf", "lawn"], "State the turf area (it is limited by many water credits)."),
    ("landscape", "irrigation", "Irrigation system (drip / sprinkler, controls)", r"irrigation|drip|sprinkler", None, ["irrigation"], "Show the irrigation system type and its controls."),
    ("landscape", "pavers", "Open-grid / grass pavers", r"paver|open[\s\-]*grid|grass\s*paver", None, ["paver", "open-grid", "heat island"], "Mark open-grid pavers with their area."),
    # plumbing
    ("plumbing", "fixtures", "Fixture schedule with flow / flush rates", r"lpm|lpf|l/min|litres?\s*per\s*(minute|flush)|flow\s*rate", r"(\d+(?:\.\d+)?)\s*(?:lpm|lpf|l/min)", ["fixture", "flow", "flush", "plumbing", "water use"], "Add the fixture schedule with make, model and flow / flush rate at the stated pressure."),
    ("plumbing", "stp", "STP capacity and treated water reuse", r"\bstp\b|sewage\s*treatment|treated\s*water", r"(\d+(?:\.\d+)?)\s*kld", ["stp", "treated", "wastewater", "reuse", "sewage"], "Show the STP capacity (KLD) and where treated water is reused (flushing, irrigation)."),
    ("plumbing", "rwh", "Rainwater harvesting tank / recharge", r"rain\s*water|recharge|harvest", r"(\d+(?:\.\d+)?)\s*(?:kl|m3|cum|litres)", ["rainwater", "harvesting", "recharge", "runoff"], "Show the rainwater harvesting tank / recharge pits with capacities."),
    ("plumbing", "dual", "Dual plumbing for recycled water", r"dual\s*plumb|flushing\s*line|recycled\s*water\s*line", None, ["dual", "flushing", "recycled"], "Show separate (dual) plumbing lines for treated water."),
    ("plumbing", "meters", "Water meters", r"water\s*meter|meter", None, ["meter", "metering"], "Mark water meters for the main supply and each sub-system claimed."),
    ("plumbing", "hotwater", "Solar / efficient hot water", r"solar\s*water|heat\s*pump|hot\s*water", None, ["hot water", "solar water", "heat pump"], "Show the hot water system (solar / heat pump) with capacity."),
    # lighting / electrical
    ("lighting", "luminaires", "Luminaire schedule with wattage", r"\d+\s*w\b.*(led|lamp|luminaire|fixture)|(led|luminaire|fixture).*\d+\s*w\b", r"(\d{1,3}(?:\.\d)?)\s*w\b", ["lighting", "lpd", "luminaire", "fixture"], "Add the luminaire schedule with wattage and lumens (for LPD and efficacy)."),
    ("lighting", "lpd", "Lighting power density", r"\blpd\b|w\s*/\s*(m2|sqm|sq\.?\s*m)", r"(\d+(?:\.\d+)?)\s*w\s*/\s*(?:m2|sqm)", ["lpd", "lighting power"], "State the LPD per space type against the code limit."),
    ("lighting", "controls", "Lighting controls (occupancy / daylight sensors, timers)", r"sensor|occupancy|daylight\s*control|timer|dimm", None, ["control", "sensor"], "Show lighting controls (occupancy / daylight sensors, timers) and the zones they serve."),
    ("lighting", "exterior", "Exterior lighting (cut-off, BUG)", r"exterior|external|street|facade|bollard", None, ["exterior", "light pollution", "external"], "Show exterior luminaires with full cut-off / BUG ratings."),
    ("lighting", "meters", "Energy meters / sub-meters", r"energy\s*meter|sub[\s\-]*meter|\bem\b|bms", None, ["meter", "metering", "monitoring", "bms"], "Mark energy meters and sub-meters for each end use claimed."),
    ("lighting", "pv", "Solar PV capacity", r"solar|pv|photovoltaic|kwp", r"(\d+(?:\.\d+)?)\s*kwp", ["solar", "renewable", "pv"], "Give the solar PV capacity (kWp) and its single-line connection."),
    ("lighting", "ev", "EV chargers", r"\bev\b|charger|charging", None, ["ev", "charging", "electric vehicle"], "Show EV chargers with their rating."),
    # HVAC
    ("hvac", "equipment", "Equipment schedule with efficiency (COP / EER / ikW/TR)", r"\bcop\b|\beer\b|ikw|iplv|efficiency", r"(?:cop|eer|iseer)[^0-9]{0,10}" + NUM, ["hvac", "efficiency", "cop", "chiller", "air conditioning", "cooling"], "Add the HVAC equipment schedule with rated efficiency at standard conditions."),
    ("hvac", "refrigerant", "Refrigerant type", r"\br[\-\s]?(32|410a|134a|407c|22|290|1234|513a|454b|717)\b|refrigerant", r"\b(r[\-\s]?(?:32|410a|134a|407c|22|290|1234yf|1234ze|513a|454b|717))\b", ["refrigerant", "cfc", "hcfc", "gwp", "odp"], "State the refrigerant of each system (and its GWP / ODP)."),
    ("hvac", "fresh_air", "Fresh air quantities (CFM / l/s per zone)", r"fresh\s*air|outdoor\s*air|\bcfm\b|l/s|tfa", None, ["fresh air", "ventilation", "outdoor air", "62.1"], "Give fresh air quantities per zone against ASHRAE 62.1 / NBC."),
    ("hvac", "co2", "CO2 sensors / demand-controlled ventilation", r"co2|carbon\s*dioxide|demand\s*control", None, ["co2", "monitoring", "demand control"], "Show CO2 sensors / demand-controlled ventilation where claimed."),
    ("hvac", "filters", "Filtration (MERV / EN rating)", r"merv|filter|epa|hepa", None, ["filter", "merv", "filtration"], "State filter ratings (e.g. MERV 13) for outdoor and return air."),
    ("hvac", "vfd", "Variable speed drives", r"vfd|vsd|variable\s*(speed|frequency)", None, ["vfd", "variable speed"], "Mark VFDs on pumps, fans and chillers where claimed."),
    # datasheets
    ("datasheet", "make", "Manufacturer and model", r"model|make|manufacturer|brand", None, None, "Provide the datasheet for the exact make and model installed."),
    ("datasheet", "perf", "Performance value the credit needs", r"lpm|lpf|sri|g\s*/\s*l|u[\s\-]?value|shgc|vlt|cop|eer|star|lumen|w\b|kwp|reflectance|voc", None, None, "Highlight the value the credit needs (flow rate, SRI, VOC, U-value, efficiency...)."),
    ("datasheet", "standard", "Test standard / condition", r"astm|iso|en\s*\d|is\s*\d|ashrae|at\s*\d\s*bar|tested", None, None, "Show the test standard and conditions (e.g. flow at 3 bar, ASTM E1980)."),
    # invoices
    ("invoice", "inv_no", "Invoice number and date", r"invoice\s*(no|number)", None, None, "Provide the invoice with its number and date."),
    ("invoice", "gst", "Supplier GSTIN", r"\d{2}[A-Z]{5}\d{4}[A-Z][A-Z\d]Z[A-Z\d]", None, None, "Use a tax invoice showing the supplier's GSTIN."),
    ("invoice", "consignee", "Consignee / site address is this project", r"consignee|ship\s*to|site\s*address|delivery\s*(address|at)|bill\s*to", None, None, "The invoice must show delivery to this project site."),
    ("invoice", "item", "Item description matching the product claimed", r"description|item|particulars", None, None, "The item description must match the product on the datasheet / certificate."),
    ("invoice", "qty", "Quantity and unit", r"\b\d+(\.\d+)?\s*(nos|sqm|m2|m3|cum|bags|kg|mt|ltr|litres|rmt|sets)\b", None, None, "Show quantities with units (they are added up for material credits)."),
    # test reports
    ("test_report", "lab", "Laboratory and NABL / ISO 17025 accreditation", r"nabl|17025|accredit", None, ["nabl", "test report", "laboratory"], "Use a report from an accredited (NABL / ISO 17025) laboratory."),
    ("test_report", "sample", "Sample description (product, batch)", r"sample", None, None, "Identify the sample tested (product, batch)."),
    ("test_report", "method", "Test method / standard", r"astm|iso|en\s*\d|is\s*\d|method", None, None, "State the test method / standard."),
    ("test_report", "result", "Result value", r"result|value|observed", None, None, "State the measured result against the limit."),
    ("test_report", "signed", "Date and authorised signature", r"signature|authori[sz]ed|signatory", None, None, "The report must be dated and signed by the authorised signatory."),
    # certificates
    ("certificate", "cert_no", "Certificate number", r"certificate\s*(no|number)|reg(istration)?\s*no", None, None, "Show the certificate number."),
    ("certificate", "validity", "Validity date (valid at purchase / submission)", r"valid\s*(till|until|upto|up to)|expiry|validity", None, None, "Show the validity; it must cover the purchase date and submission."),
    ("certificate", "product", "Product / company covered", r"awarded\s*to|issued\s*to|product|company", None, None, "The certificate must name the product / company actually supplied."),
    # calculations
    ("calculation", "inputs", "Inputs with sources", r"input|source|as\s*per|reference", None, None, "List the inputs and where each comes from (drawing number, datasheet)."),
    ("calculation", "method", "Method / standard used", r"ashrae|nbc|ecbc|ecsbc|igbc|leed|edge|method|formula|equation", None, None, "State the method or standard the calculation follows."),
    ("calculation", "result", "Result against the requirement", r"%|result|total|achieved|complies|compliance", None, None, "Show the result against the credit threshold."),
    # policies / declarations
    ("policy", "signed", "Signed by the owner / authorised person", r"sign|authori[sz]ed|director|owner", None, None, "Have the declaration signed by the owner or an authorised signatory."),
    ("policy", "letterhead", "On letterhead with date", r"date|dated|\d{1,2}[/.\-]\d{1,2}[/.\-]\d{2,4}", None, None, "Issue it on letterhead with a date."),
    ("policy", "scope", "Scope covers the credit requirement", r"policy|shall|will|commit", None, None, "Make the commitment cover every element the credit asks for."),
    # energy model
    ("energy_model", "baseline", "Baseline and proposed results", r"baseline", None, ["simulation", "energy model", "baseline"], "Show baseline and proposed annual energy (and cost / GHG)."),
    ("energy_model", "unmet", "Unmet load hours", r"unmet", r"unmet[^0-9]{0,30}" + NUM, ["simulation", "unmet", "energy model"], "Report unmet load hours (limit: 300 for most systems)."),
    ("energy_model", "eem", "Energy efficiency measures listed", r"measure|eem|ecm|improvement", None, None, "List the efficiency measures modelled."),
]


def _rel(kw):
    """Whole-word match for short keywords (ev, wc, stp); prefix match for longer ones (recycl, insulat)."""
    return re.compile(r"(?<![a-z])" + re.escape(kw) + (r"(?![a-z])" if len(kw) <= 5 else ""))


def kind_of(doc_type, text, filename, cad_purposes=()):
    if cad_purposes:
        m = {"landscape": "landscape", "site": "architectural", "floor_plan": "architectural", "elevation": "architectural", "lighting": "lighting", "plumbing": "plumbing"}
        return m.get(cad_purposes[0], "architectural")
    k = TYPE_KIND.get(doc_type)
    if k:
        return k
    low = (filename + " " + text[:20000]).lower()
    scores = {kk: sum(low.count(w) for w in ws) for kk, ws in KINDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "calculation"


def review(text, filename, doc_type, tracker_docs, cad_purposes=(), cad_text=""):
    """tracker_docs: list of (tab, document line) from the loaded workbook. Returns (kind, rows)."""
    kind = kind_of(doc_type, text, filename, cad_purposes)
    drawing = kind in ("architectural", "landscape", "plumbing", "lighting", "hvac") or doc_type == "drawing" or bool(cad_purposes)
    body = text + "\n" + cad_text
    low_lines = [(t, d.lower()) for t, d in tracker_docs]
    rows = []
    for k, key, label, pres, val, rel, ask in P:
        if not (k == kind or (k == "drawing" and drawing)):
            continue
        tabs = []
        if rel:
            rx = [_rel(r_) for r_ in rel]
            tabs = sorted({t for t, d in low_lines if any(x.search(d) for x in rx)})
            if not tabs:
                continue  # this rating does not ask for it
        m = re.search(pres, body, re.I)
        value, quote = "", ""
        if m:
            a, b = max(0, m.start() - 60), min(len(body), m.end() + 60)
            quote = " ".join(body[a:b].split())
            if val:
                v = re.search(val, body, re.I)
                value = v.group(1) if v else ""
        rows.append({"param": label, "status": "Found" if m else "Missing", "value": value, "quote": quote,
                     "credits": ", ".join(tabs) if tabs else "general check", "request": "" if m else ask, "key": key})
    return kind, rows


def summary(rows):
    f = sum(1 for r in rows if r["status"] == "Found")
    return "%d of %d checks found, %d missing" % (f, len(rows), len(rows) - f)
