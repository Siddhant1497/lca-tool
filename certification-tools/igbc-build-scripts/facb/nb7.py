"""Factory V2.0 stage 7: Innovation and Design, scorecard definition, Guideline Log, README."""
from common import *
import lib
from lib import *

EX_ROWS = [("SSP CR3 – Natural topography or vegetation", "Ex_SSP3", "More than 40% natural topography / landscape on the ground"),
           ("SSP CR4 – Urban heat island mitigation", "Ex_SSP4", "UHI measures on 95% of the roof"),
           ("WC CR1 – Landscape design", "Ex_WC1", "More than 75% drought-tolerant / native species, or fruit / vegetable plants on 10% of the landscape"),
           ("WC CR3 – Enhanced rainwater harvesting", "Ex_WC3", "Case A 14 / 11 / 8%; Case B 10 / 8 / 6% by band"),
           ("WC CR5 – Water metering", "Ex_WC5", "Online monitoring with a dashboard"),
           ("WC CR6 – Enhanced water efficiency", "Ex_WC6", "35% or more below the baseline"),
           ("WC CR7 – Alternative water sources", "Ex_WC7", "Water performance ratio more than 75%"),
           ("EE CR1 – Refrigerant management", "Ex_EE1", "Average refrigerant GWP below 500"),
           ("EE CR2 – Enhanced energy performance", "Ex_EE2", "Simulation: more than 35% (new) / 26% (existing)"),
           ("EE CR5 – Energy monitoring", "Ex_EE5", "Energy monitoring with dashboards"),
           ("MR CR4 – Recycled content", "Ex_MR4", "30% or more"),
           ("MR CR6 – Salvaged materials", "Ex_MR6", "10% or more"),
           ("IEQ CR6 – Daylighting", "Ex_IEQ6", "More than 60% of regularly occupied area")]


def id_sheet():
    sh = new_credit("ID", "ID Credits 1 and 2 – Innovation in Design and Operation (5 new / 4 existing); IGBC Accredited Professional (1)", "", "ID")
    requirement(sh, [
        "CR1 (up to 5 points new / 4 existing): innovation in a category not addressed by the rating (quantified, significantly better than standard practice, voluntary), or exemplary performance as listed in the guide. [Factory V2.0]",
        "CR2 (1 point): at least one principal participant of the project team is an IGBC Accredited Professional. [Factory V2.0]",
    ])
    sh.section("2. Exemplary performance eligibility (from the credit tabs)")
    sh.header(["Base credit", "Eligible by calculation?", "Threshold"])
    f = sh.r
    for lab, nm, th in EX_ROWS:
        r = sh.r
        sh.cell("B%d" % r, lab, border=True)
        sh.cell("C%d" % r, '=IF(%s="","Enter data",%s)' % (nm, nm), "calc", align="center")
        sh.ws.merge_cells("D%d:H%d" % (r, r))
        sh.cell("D%d" % r, th, border=True)
        sh.r += 1
    l = sh.r - 1
    add_name("EX_NAME", sh.title, "B%d:B%d" % (f, l))
    add_name("EX_FLAG", sh.title, "C%d:C%d" % (f, l))
    sh.cf_status("C%d:C%d" % (f, l))
    sh.section("3. ID CR1 – claims")
    sh.sub("3.1 Innovation (1 point each)")
    sh.header(["Innovation strategy (short name)", "Claimed?", "Intent and measured benefit (one line)"])
    f1 = sh.r
    for i in range(5):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.ws.merge_cells("D%d:I%d" % (r, r))
        sh.cell("D%d" % r, None, "in")
        sh.r += 1
    l1 = sh.r - 1
    sh.dv_list("C%d:C%d" % (f1, l1), "L_YesNo")
    sh.sub("3.2 Exemplary performance (1 point each)")
    sh.header(["Base credit claimed for exemplary performance", "Claimed?", "Eligible by calculation?"])
    f2 = sh.r
    for i in range(5):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.cell("D%d" % r, '=IF(B%d="","",IFERROR(INDEX(EX_FLAG,MATCH(B%d,EX_NAME,0)),"Enter data"))' % (r, r), "calc", align="center")
        sh.r += 1
    l2 = sh.r - 1
    sh.dv_list("B%d:B%d" % (f2, l2), "EX_NAME")
    sh.dv_list("C%d:C%d" % (f2, l2), "L_YesNo")
    sh.kv("Innovation points", '=COUNTIF(C%d:C%d,"Yes")' % (f1, l1), "calc", "0", name="ID1_PA")
    sh.kv("Exemplary performance points", '=COUNTIFS(C%d:C%d,"Yes",D%d:D%d,"Yes")' % (f2, l2, f2, l2), "calc", "0", name="ID1_PB")
    sh.kv("Maximum for this factory", "=IF(Is_Existing=1,GV_ID1_MAX_EXIST,GV_ID1_MAX_NEW)", "calc", "0", name="ID1_Max")
    result(sh, "ID_1", pts="=MIN(ID1_Max,ID1_PA+ID1_PB)", maxpts="5 new / 4 existing", stat='=IF(ID1_PA+ID1_PB>0,"Compliant","N/A – not claimed")', heading="Result – ID CR1")
    sh.section("4. ID CR2 – IGBC Accredited Professional")
    nm = sh.kv("Principal participant who is an IGBC AP (name)", None, "in", span=3)
    no = sh.kv("IGBC AP certificate number", None, "in", span=3)
    result(sh, "ID_2", pts='=IF(AND(%s<>"",%s<>""),1,0)' % (nm, no), maxpts=1, stat='=IF(%s="","Enter data","Compliant")' % nm, heading="Result – ID CR2")
    docs(sh, [("CR1: innovation narrative with baseline and design calculation; exemplary performance calculations", "Both"),
              ("CR2: IGBC AP certificate", "Precert")], "5. Documents to submit")
    return sh


SC = [
    ("Site Selection and Planning", [
        ("SSP MR1", "Local Building Regulations", None, None, None, "R_SSP_MR1_MR"),
        ("SSP MR2", "Soil Erosion Control", None, None, None, "R_SSP_MR2_MR"),
        ("SSP CR1", "Proximity to Public Transport", 1, 1, "R_SSP_1", None),
        ("SSP CR2", "Basic Amenities", 2, 2, "R_SSP_2", None),
        ("SSP CR3", "Natural Topography or Vegetation", 2, 2, "R_SSP_3", None),
        ("SSP CR4", "Urban Heat Island Mitigation", 4, 4, "R_SSP_4", None),
        ("SSP CR5", "Green Transportation", 3, 3, "R_SSP_5", None),
        ("SSP CR6", "Universal Design", 2, 2, "R_SSP_6", None),
        ("SSP CR7", "Light Pollution Reduction", 1, 1, "R_SSP_7", None),
        ("SSP CR8", "Green Education and Awareness", 1, 1, "R_SSP_8", None)]),
    ("Water Conservation", [
        ("WC MR1", "Rainwater Harvesting", None, None, None, "R_WC_MR1_MR"),
        ("WC MR2", "Water Efficient Plumbing Fixtures", None, None, None, "R_WC_MR2_MR"),
        ("WC CR1", "Landscape Design", 3, 3, "R_WC_1", None),
        ("WC CR2", "Efficient Irrigation", 2, 2, "R_WC_2", None),
        ("WC CR3", "Enhanced Rainwater Harvesting", 4, 4, "R_WC_3", None),
        ("WC CR4", "Wastewater Treatment", 1, 1, "R_WC_4", None),
        ("WC CR5", "Water Metering", 2, 2, "R_WC_5", None),
        ("WC CR6", "Enhanced Water Efficiency", 4, 4, "R_WC_6", None),
        ("WC CR7", "Alternative Water Sources", 4, 4, "R_WC_7", None)]),
    ("Energy Efficiency", [
        ("EE MR1", "Ozone Depleting Substances", None, None, None, "R_EE_MR1_MR"),
        ("EE MR2", "Minimum Energy Performance", None, None, None, "R_EE_MR2_MR"),
        ("EE MR3", "Commissioning Plan (new factory)", None, None, None, "R_EE_MR3_MR"),
        ("EE CR1", "Refrigerant Management", 1, 1, "R_EE_1", None),
        ("EE CR2", "Enhanced Energy Performance", 12, 12, "R_EE_2", None),
        ("EE CR3", "Green Power", 8, 8, "R_EE_3", None),
        ("EE CR4", "Captive Power Generation", 1, 1, "R_EE_4", None),
        ("EE CR5", "Energy Monitoring", 2, 2, "R_EE_5", None)]),
    ("Materials and Resources", [
        ("MR MR1", "Waste Management", None, None, None, "R_MR_MR1_MR"),
        ("MR CR1", "Sustainable Procurement", 2, 1, "R_MR_1", None),
        ("MR CR2", "Organic Waste Management", 2, 2, "R_MR_2", None),
        ("MR CR3", "Construction Waste Management", 2, 0, "R_MR_3", None),
        ("MR CR4", "Recycled Content", 3, 0, "R_MR_4", None),
        ("MR CR5", "Local Materials", 3, 0, "R_MR_5", None),
        ("MR CR6", "Salvaged Materials", 2, 0, "R_MR_6", None),
        ("MR CR7", "Eco-friendly Wood", 2, 0, "R_MR_7", None)]),
    ("Indoor Environmental Quality", [
        ("IEQ MR1", "Tobacco Smoke Control", None, None, None, "R_IEQ_MR1_MR"),
        ("IEQ MR2", "Minimum Fresh Air Ventilation", None, None, None, "R_IEQ_MR2_MR"),
        ("IEQ MR3", "Asbestos-free Materials", None, None, None, "R_IEQ_MR3_MR"),
        ("IEQ CR1", "Enhanced Fresh Air Ventilation", 4, 4, "R_IEQ_1", None),
        ("IEQ CR2", "Building Flush-out", 1, 0, "R_IEQ_2", None),
        ("IEQ CR3", "Low-emitting Materials", 2, 2, "R_IEQ_3", None),
        ("IEQ CR4", "Eco-friendly Housekeeping Chemicals", 2, 2, "R_IEQ_4", None),
        ("IEQ CR5", "Indoor Air Quality Monitoring", 2, 2, "R_IEQ_5", None),
        ("IEQ CR6", "Daylighting", 5, 5, "R_IEQ_6", None),
        ("IEQ CR7", "Occupant Well-being", 2, 2, "R_IEQ_7", None)]),
    ("Innovation in Design and Operation", [
        ("ID CR1", "Innovation in Design and Operation", 5, 4, "R_ID_1", None),
        ("ID CR2", "IGBC Accredited Professional", 1, 1, "R_ID_2", None)]),
]


LOG_SOURCES = [
    ("IGBC Green Factory Building Rating System Version 2.0, Abridged Reference Guide, consolidated with the First Addendum (April 2025)", "Apr 2025", "Every credit, threshold and table", "Factory V2.0"),
    ("IGBC Green Factory Building V2.0 – First Addendum note (April 2025)", "Apr 2025", "Changes adopted: EE MR2 fans / pumps / motors removed; WC CR4 CETP route; projects registered from 1 May 2025 follow V2.0 with the addendum", "Addendum 1"),
    ("ISHRAE 10001-2019 Indoor Environmental Quality Standard (Annexure II of the guide)", "2019", "IEQ CR5 Class C limits", "ISHRAE"),
    ("igbc.in rating system page, checked 23 October 2026", "Oct 2026", "Applicability note", "Website"),
]

LOG_ROWS = [
    ("General", "Threshold symbols", "Plain-text copies of the guide lose the underline on the '>' signs. The page images show an underlined > (at least) in every points table except SSP CR4, which prints a plain > (more than).", "All ladders use 'at least' except SSP CR4 roof and non-roof (strictly more than). Verified on the Verification sheet.", "Resolved"),
    ("General", "New and existing factories", "Existing factories are rated out of 85; MR CR3-CR7 and IEQ CR2 do not apply; EE MR3 does not apply; ID CR1 maximum is 4.", "'Factory type' on Project Inputs switches the level thresholds, maxima and applicability.", "Resolved"),
    ("SSP CR3", "Option 1 basis", "Option 1 counts natural topography / landscape on the ground.", "Defaults to retained landscape plus ground vegetation (not turf); overwrite if needed.", "Resolved"),
    ("SSP CR4", "Roof measures", "The roof table counts high-reflective roof; the exemplary text refers to 'UHI measures' on 95% of roof.", "High-SRI and vegetated roof are added together for the roof share.", "OPEN – low risk"),
    ("SSP CR6", "Points", "The credit lists five universal design provisions for 2 points and gives no partial scale.", "All five provisions (or N/A) earn 2 points.", "OPEN – low risk"),
    ("WC MR1", "Case B wording", "The Case B condition about the water table is printed ambiguously ('below 8 m').", "Case B passes on a documented justification.", "OPEN – low risk"),
    ("Surface table", "Run-off coefficients", "Factory Table 3 prints 0.95 for a roof garden under 100 mm, 0.2 for steep vegetation (below hilly) and 1-3% for hilly vegetation, and has no water-body rows.", "Values kept as printed; water-body rows use the NB values; editable on 'Lists'.", "OPEN – low risk"),
    ("WC CR1", "Turf points", "Turf at most 30% = 1, at most 20% = 2 (underlined <); native at least 30% = 1.", "Turf points 0 / 1 / 2 plus native point, maximum 3.", "Resolved"),
    ("WC CR7", "Table without symbols", "The WPR table prints plain percentages (40 ... 70).", "Read as 'at least'.", "Resolved"),
    ("EE MR2 / CR2", "One route", "Prescriptive and simulation are alternatives for both MR2 and CR2.", "One route selector drives both; the tab shows both calculations.", "Resolved"),
    ("EE CR2", "Low-energy cooling", "The credit lists six systems and awards 2 points without saying whether one is enough.", "Any one system earns 2 points.", "OPEN – low risk"),
    ("EE CR2", "Space types", "Envelope limits are given for air-conditioned and other spaces.", "A measure earns its point only if every space type present meets it.", "Resolved"),
    ("EE CR4", "Applicability", "The credit applies only where DG sets cater to at least 50% of the total load.", "Shows N/A and 0 points below 50%.", "Resolved"),
    ("IEQ CR1", "Several space types", "Separate ladders for AC, naturally ventilated and mechanically ventilated spaces; the guide does not say how to combine them.", "The lowest result of the space types present is used.", "OPEN – low risk"),
    ("IEQ CR6", "Intro text", "The introduction mentions 'at least 15%' while the tables are by building type.", "Uses the building-type tables.", "Resolved"),
]


def expand_ids(cr):
    import re
    m = re.match(r"^(SSP|WC|EE|MR|IEQ|ID) (.*)$", cr)
    if not m:
        return cr
    cat, rest = m.groups()
    parts = [p.strip() for p in re.split(r"/|,|&", rest) if p.strip()]
    if all(re.match(r"^(MR|CR)\d+$", p) for p in parts):
        return ", ".join("%s %s" % (cat, p) for p in parts)
    return cr


def log_sheet():
    sh = S("Guideline Log", tab="7F7F7F", widths={"A": 2, "B": 20, "C": 26, "D": 70, "E": 52, "F": 24}, standard=False)
    sh.span_end = "F"
    sh.cpl = 190
    sh.head("Guideline Log – sources, changes and open points",
            "What this workbook is built from, where the guide is unclear or inconsistent, and which points still need a decision. Checked against igbc.in on 23 October 2026.")
    sh.section("1. Source documents used")
    sh.header(["Short name", "Date / version", "Document", "Used for", ""])
    for doc, dt, use, short in LOG_SOURCES:
        r = sh.r
        sh.cell("B%d" % r, short, border=True, bold=True)
        sh.cell("C%d" % r, dt, border=True)
        sh.cell("D%d" % r, doc, border=True)
        sh.cell("E%d" % r, use, border=True)
        sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(doc) / 70), math.ceil(len(use) / 52))
        sh.r += 1
    sh.section("2. Changes, conflicts and open points")
    sh.header(["Credit", "Topic", "What the documents say", "What the template does", "Status"])
    first = sh.r
    for cr, tp, say, does, st in LOG_ROWS:
        r = sh.r
        sh.cell("B%d" % r, expand_ids(cr), border=True, bold=True)
        sh.cell("C%d" % r, tp, border=True)
        sh.cell("D%d" % r, say, border=True)
        sh.cell("E%d" % r, does, border=True)
        sh.cell("F%d" % r, st, border=True, bold=True)
        sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(say) / 70), math.ceil(len(does) / 52), math.ceil(len(tp) / 26))
        sh.r += 1
    add_name("LOG_CR", sh.title, "B%d:B%d" % (first, sh.r - 1))
    add_name("LOG_ST", sh.title, "F%d:F%d" % (first, sh.r - 1))
    sh.ws.conditional_formatting.add("F%d:F%d" % (first, sh.r - 1), FormulaRule(formula=['LEFT(F%d,4)="OPEN"' % first], **AMBER_CF))
    sh.ws.conditional_formatting.add("F%d:F%d" % (first, sh.r - 1), FormulaRule(formula=['LEFT(F%d,8)="Resolved"' % first], **GREEN_CF))
    sh.freeze("A4")
    return sh


INDEX = [
    ("Dashboard", "One-page status for client meetings, with chart and the portfolio summary row"),
    ("Scorecard", "Credit tracker: targets, points, cost per point, mandatory status, level, responsibility, progress, open queries"),
    ("Review Checks", "Automatic review: data consistency, results close to thresholds, credit-by-credit flags"),
    ("Next Points", "Gap to the next point for every ladder credit, ranked to find the easiest points"),
    ("IGBC Queries", "Reviewer comments, draft responses, status, due dates and points at stake"),
    ("Document Tracker", "Every document for every credit, filtered by submission stage, with overdue flags"),
    ("Data Request", "What to ask each consultant; turns Yes when the data is in the workbook"),
    ("Snapshots & Timeline", "Precertification and certification snapshots with change flags"),
    ("Project Inputs", "Project, factory type, AC status, areas, parking, FTE occupancy and site surface schedule – fill this first"),
    ("Space Register", "Space-by-space data for ventilation and daylight (UDI 100-2,000 lux)"),
    ("Simulation Import", "Paste daylight and energy-cost simulation results; feeds the register and energy tab"),
    ("Material Register", "Construction materials by cost: eco-labelled, recycled, local, salvaged, wood"),
    ("SSP MR1-2", "Local regulations; soil erosion control"), ("SSP CR1-2", "Public transport; basic amenities"),
    ("SSP CR3-4", "Natural topography; urban heat island"), ("SSP CR5-8", "Green transport; universal design; light pollution; awareness"),
    ("WC MR1 & CR3", "Rainwater harvesting"), ("WC MR2 & CR6", "Plumbing fixtures and enhanced water efficiency"), ("WC CR1-2", "Landscape design; efficient irrigation"),
    ("WC CR4-5", "Wastewater treatment; water metering"), ("WC CR7", "Alternative water sources (WPR)"),
    ("EE MR1 & CR1", "Ozone depleting substances; refrigerant management"), ("EE MR2 & CR2", "Minimum and enhanced energy performance"),
    ("EE MR3", "Commissioning plan"), ("EE CR3-5", "Green power; captive power; energy monitoring"),
    ("MR MR1 & CR2", "Waste management; organic waste"), ("MR CR1 & CR3", "Sustainable procurement; construction waste"), ("MR CR4-7", "Recycled, local, salvaged, wood"),
    ("IEQ MR1-3", "Tobacco smoke; fresh air; asbestos"), ("IEQ CR1-2", "Enhanced fresh air; flush-out"), ("IEQ CR3-5", "Low-emitting materials; housekeeping chemicals; IAQ"),
    ("IEQ CR6-7", "Daylighting; occupant well-being"),
    ("ID", "Innovation and exemplary performance; accredited professional"),
    ("Narrative Drafts", "Full first-submission narratives rebuilt live from your data"),
    ("Guideline Values", "Every threshold and baseline (editable)"), ("Guideline Log", "Sources, changes and open points"),
    ("Verification", "Points logic tested against values typed from the guide (last run)"), ("Lists", "Drop-down lists"),
]


def readme():
    sh = S("README", tab="375623", widths={"A": 2, "B": 30, "C": 100}, standard=False)
    sh.span_end = "C"
    sh.cpl = 125
    sh.head("IGBC Green Factory Building V2.0 – Calculation Workbook",
            "One workbook for every Green Factory Building V2.0 calculation, including the First Addendum (April 2025). Built 23 October 2026. Projects registered from 1 May 2025 follow V2.0 with the addendum.")
    sh.section("1. How to use it")
    sh.text([
        "Start of project: fill 'Project Inputs' (switches, areas, building list, parking, FTE, surface schedule) and send each consultant their list from 'Data Request'.",
        "As data arrives: fill the 'Space Register', the 'Material Register' and the yellow cells on each credit tab. Blue cells calculate; green cells show results.",
        "Targeting: on the 'Scorecard' set each credit to Yes, Maybe or No, assign a responsible person and an action status.",
        "Review: open 'Review Checks' before every submission. Track documents on the 'Document Tracker', reviewer comments on 'IGBC Queries' and submissions on 'Snapshots & Timeline'.",
        "Formula cells are locked; only yellow cells can be edited. Review > Unprotect Sheet (no password) to change the structure.",
        "Narratives: 'Narrative Drafts' rebuilds every narrative from your data; the Narrative Builder page and the Word merge use the same text.",
    ])
    sh.section("2. Colour code")
    for lab, kind, txt in (("Yellow", "in", "Input. Type a value or pick from the drop-down."), ("Blue", "calc", "Calculated. Do not overwrite."), ("Green", "res", "Result: points or compliance status that feeds the Scorecard.")):
        r = sh.r
        sh.cell("B%d" % r, lab, kind)
        sh.cell("C%d" % r, txt, border=True)
        sh.r += 1
    sh.section("3. What changes with the project type")
    sh.text([
        "New or existing factory: new factories are rated out of 100 (Certified 50, Silver 60, Gold 70, Platinum 80); existing factories out of 85 (Certified 43, Silver 51, Gold 59, Platinum 68). MR CR3-CR7, IEQ CR2 and EE MR3 apply to new factories only; MR CR1 is 1 point and ID CR1 is 4 points for existing factories.",
        "Air-conditioned, partly air-conditioned or not: decides which envelope limits apply in EE MR2 / CR2 (AC spaces, other spaces or both).",
        "Daylighting building type (single floor, combination, multi floor): picks the IEQ CR6 table.",
        "Thresholds live on 'Guideline Values'; edited values turn orange and are counted on 'Review Checks'. Open points are on 'Guideline Log'.",
    ])
    sh.section("4. Sheet index")
    sh.header(["Sheet", "What it does"])
    for name, desc in INDEX:
        r = sh.r
        c = sh.cell("B%d" % r, name, border=True)
        c.hyperlink = "#'%s'!A1" % name
        c.font = Font(name=FN, size=11, color="0563C1", underline="single")
        sh.cell("C%d" % r, desc, border=True)
        sh.r += 1
    return sh
