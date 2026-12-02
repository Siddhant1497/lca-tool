"""Service Buildings (Pilot) stage 6: Green Measures, Innovation and Performance, scorecard definition, Guideline Log, README."""
from common import *
import lib
from lib import *

V = "[SVC Pilot]"
EX_ROWS = [("SPD CR2 – Sustainable landscape", "Ex_SPD2", "More than 17.5% of site vegetated"),
           ("SPD CR3 – Heat island", "Ex_SPD3", "95% of non-roof treated, or 95% of roof vegetated"),
           ("WC CR1 – Rainwater harvesting, roof", "Ex_WC1", "Tables 7 / 8 by band, case and building age"),
           ("WC CR2 – Plumbing fixtures", "Ex_WC2", "35% below the baseline"),
           ("EE CR2 – Enhanced energy efficiency", "Ex_EE2", "Simulation more than 34% (new) / 30% (existing); or LPD 50%"),
           ("EE CR3 – On-site renewable energy", "Ex_EE3", "14% of total annual energy"),
           ("BMR CR4 – Alternate wood", "Ex_BMR4", "More than 75% of wood cost")]
BEYOND = ["Rainwater harvesting at a public building (100% of roof run-off)", "Sewage treatment plant at a public building (maintained 1 year)",
          "Water body adopted and maintained 3 years (area at least the project BUA)", "Public park / avenue adopted and maintained 3 years (at least twice the project BUA)",
          "Mass plantation: 10,000 saplings a year for 3 years", "Renewable energy at a public building (at least its annual consumption)",
          "Three basic facilities at a government school / village, maintained 1 year", "Other measure approved by IGBC"]


def gm_ip():
    sh = new_credit("GM & IP", "GM Credit 1 and IP Credits 1-4 – Green Measures Beyond the Fence (4); Innovation (4); Water and Energy Performance (1, existing); Cost Analysis (1, new); IGBC AP (1)", "", "IP")
    requirement(sh, [
        "GM CR1 (4 points): at least one listed green measure within 250 km of the site, implemented in the last 3 years. " + V,
        "IP CR1: innovation (Table 13 examples), 1 point each, maximum 2; exemplary performance (Table 14), 1 point each, maximum 2. IP CR2 (existing): 3-year energy and water improvement plan and a 3-year data commitment = 1. IP CR3 (new): green features cost matrix = 1. IP CR4: an IGBC AP on the project team = 1. " + V,
    ])
    sh.section("2. GM CR1 – Green Measures Beyond the Fence")
    f3, l3 = yn(sh, BEYOND, "Measure (within 250 km, last 3 years)", opts="L_YesNo")
    sh.kv("Measures implemented", '=COUNTIF(%s,"Yes")' % rng(sh, f3, l3), "calc", "0", name="GM1_N")
    result(sh, "GM_1", pts="=IF(GM1_N>0,4,0)", maxpts=4, stat='=IF(GM1_N>0,"Compliant","N/A – not claimed")', heading="Result – GM CR1")
    sh.section("3. Exemplary performance eligibility (from the credit tabs)")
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
    sh.section("4. IP CR1 – claims")
    sh.header(["Innovation strategy (short name)", "Claimed?", "Intent and measured benefit (one line)"])
    f1 = sh.r
    for i in range(3):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.ws.merge_cells("D%d:I%d" % (r, r))
        sh.cell("D%d" % r, None, "in")
        sh.r += 1
    l1 = sh.r - 1
    sh.dv_list("C%d:C%d" % (f1, l1), "L_YesNo")
    sh.header(["Base credit claimed for exemplary performance", "Claimed?", "Eligible by calculation?"])
    f2 = sh.r
    for i in range(3):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.cell("D%d" % r, '=IF(B%d="","",IFERROR(INDEX(EX_FLAG,MATCH(B%d,EX_NAME,0)),"Enter data"))' % (r, r), "calc", align="center")
        sh.r += 1
    l2 = sh.r - 1
    sh.dv_list("B%d:B%d" % (f2, l2), "EX_NAME")
    sh.dv_list("C%d:C%d" % (f2, l2), "L_YesNo")
    sh.kv("Innovation points (maximum 2)", '=MIN(GV_IP1_INNOV,COUNTIF(C%d:C%d,"Yes"))' % (f1, l1), "calc", "0", name="IP1_PA")
    sh.kv("Exemplary performance points (maximum 2)", '=MIN(GV_IP1_EXEMP,COUNTIFS(C%d:C%d,"Yes",D%d:D%d,"Yes"))' % (f2, l2, f2, l2), "calc", "0", name="IP1_PB")
    result(sh, "IP_1", pts="=IP1_PA+IP1_PB", maxpts=4, stat='=IF(IP1_PA+IP1_PB>0,"Compliant","N/A – not claimed")', heading="Result – IP CR1")
    sh.section("5. IP CR2-4")
    sh.kv("IP CR2 (existing): 3-year energy and water improvement plan?", None, "in", dv="L_YesNo", name="IP2_Plan")
    sh.kv("IP CR2 (existing): commitment to share annual data with IGBC for 3 years?", None, "in", dv="L_YesNo", name="IP2_Commit")
    result(sh, "IP_2", pts='=IF(AND(Is_Existing=1,IP2_Plan="Yes",IP2_Commit="Yes"),1,0)', maxpts=1,
           stat='=IF(Is_Existing=0,"N/A – existing buildings only",IF(IP2_Plan="","Enter data",IF(R_IP_2_PTS>0,"Compliant","Not compliant")))', heading="Result – IP CR2")
    sh.kv("IP CR3 (new): green features cost matrix prepared?", None, "in", dv="L_YesNo", name="IP3_Matrix")
    result(sh, "IP_3", pts='=IF(AND(Is_Existing=0,IP3_Matrix="Yes"),1,0)', maxpts=1,
           stat='=IF(Is_Existing=1,"N/A – new buildings only",IF(IP3_Matrix="","Enter data",IF(R_IP_3_PTS>0,"Compliant","Not compliant")))', heading="Result – IP CR3")
    sh.kv("IP CR4: IGBC AP on the project team (name and certificate number)", None, "in", span=3, name="IP4_AP")
    result(sh, "IP_4", pts='=IF(IP4_AP<>"",1,0)', maxpts=1, stat='=IF(IP4_AP="","Enter data","Compliant")', heading="Result – IP CR4")
    docs(sh, [("GM CR1: agreements, records and photographs for the measure", "Both"), ("IP CR1: innovation narrative and calculations", "Both"),
              ("IP CR2: improvement plan and commitment letter", "Both"), ("IP CR3: cost matrix", "Both"), ("IP CR4: IGBC AP certificate", "Both")], "6. Documents to submit")
    return sh


SC = [
    ("Site Planning and Design", [
        ("SPD MR1", "Local Building Regulations", None, None, None, "R_SPD_MR1_MR"),
        ("SPD CR1", "Erosion and Sedimentation Control", 1, 1, "R_SPD_1", None), ("SPD CR2", "Sustainable Landscape", 3, 3, "R_SPD_2", None),
        ("SPD CR3", "Heat Island Reduction, Non-roof and Roof", 2, 2, "R_SPD_3", None), ("SPD CR4", "Green Education", 1, 1, "R_SPD_4", None)]),
    ("Water Conservation", [
        ("WC MR1", "Rainwater Harvesting, Roof", None, None, None, "R_WC_MR1_MR"), ("WC MR2", "Water Efficient Plumbing Fixtures", None, None, None, "R_WC_MR2_MR"),
        ("WC CR1", "Rainwater Harvesting, Roof", 4, 3, "R_WC_1", None), ("WC CR2", "Water Efficient Plumbing Fixtures", 3, 3, "R_WC_2", None), ("WC CR3", "Water Metering", 1, 1, "R_WC_3", None)]),
    ("Energy Efficiency", [
        ("EE MR1", "Minimum Energy Efficiency", None, None, None, "R_EE_MR1_MR"),
        ("EE CR1", "Passive Architecture", 3, 3, "R_EE_1", None), ("EE CR2", "Enhanced Energy Efficiency", 10, 10, "R_EE_2", None),
        ("EE CR3", "On-site Renewable Energy", 5, 5, "R_EE_3", None), ("EE CR4", "Energy Saving Appliances", 1, 1, "R_EE_4", None), ("EE CR5", "Energy Metering", 1, 1, "R_EE_5", None)]),
    ("Building Materials and Resources", [
        ("BMR MR1", "Segregation of Waste, Post-occupancy", None, None, None, "R_BMR_MR1_MR"),
        ("BMR CR1", "Green Procurement Policy", 0, 1, "R_BMR_1", None), ("BMR CR2", "Use of Eco-labelled Building Materials, Products and Equipment", 3, 0, "R_BMR_2", None),
        ("BMR CR3", "Alternative Construction Technologies and Materials", 3, 0, "R_BMR_3", None), ("BMR CR4", "Alternate Wood-based Materials", 1, 0, "R_BMR_4", None),
        ("BMR CR5", "Handling of Waste Materials, During Construction", 1, 0, "R_BMR_5", None)]),
    ("Health and Well-being", [
        ("HWB MR1", "Minimum Fresh Air Ventilation", None, None, None, "R_HWB_MR1_MR"), ("HWB MR2", "No Smoking Premises", None, None, None, "R_HWB_MR2_MR"),
        ("HWB CR1", "Daylighting", 2, 2, "R_HWB_1", None), ("HWB CR2", "Low-emitting Materials", 1, 0, "R_HWB_2", None), ("HWB CR3", "Eco-friendly Housekeeping Chemicals", 1, 1, "R_HWB_3", None),
        ("HWB CR4", "Access to Quality Drinking Water", 1, 1, "R_HWB_4", None), ("HWB CR5", "Eco-friendly Refrigerants", 1, 0, "R_HWB_5", None), ("HWB CR6", "Universal Design", 1, 1, "R_HWB_6", None)]),
    ("Green Measures Beyond the Fence", [("GM CR1", "Green Measures Beyond the Fence", 4, 4, "R_GM_1", None)]),
    ("Innovation and Performance", [
        ("IP CR1", "Innovation in Design Process", 4, 4, "R_IP_1", None), ("IP CR2", "Water and Energy Performance", 0, 1, "R_IP_2", None),
        ("IP CR3", "Green Measures Cost Analysis", 1, 0, "R_IP_3", None), ("IP CR4", "IGBC Accredited Professional", 1, 1, "R_IP_4", None)]),
]


LOG_SOURCES = [
    ("IGBC Green Service Buildings Rating System (Including Small Office Buildings), Pilot Version, Abridged Reference Guide (May 2020)", "May 2020", "Every credit, threshold and table", "SVC Pilot"),
    ("igbc.in rating system page, checked 23 October 2026: the pilot version is the current download", "Oct 2026", "Applicability note", "Website"),
]

LOG_ROWS = [
    ("General", "Threshold symbols", "Page images show an underlined > (at least) in every points table.", "All ladders use 'at least'; exemplary thresholds follow the credit text ('more than' where printed).", "Resolved"),
    ("General", "Pilot version", "The guide is a pilot (May 2020); IGBC may revise it.", "Check igbc.in before each submission.", "OPEN – low risk"),
    ("SPD CR2", "Turf limit", "Turf is limited to 25% of the vegetated area.", "Turf counted up to 25% of the vegetated area.", "Resolved"),
    ("EE CR2", "Envelope points", "'At least three of the following ... meet the baseline (1 point for each measure)'.", "Envelope points awarded only when at least three measures meet; then 1 per measure, maximum 3.", "OPEN – low risk"),
    ("EE CR2", "Appendix II glazing U table", "The glazing U-value table is headed 'Maximum SHGC Value'.", "Read as maximum U-value (W/m2K).", "Resolved"),
    ("EE CR2", "Fans", "5-star fans for 75% = 1; DC motors for 75% = 2.", "The higher of the two applies (maximum 2).", "Resolved"),
    ("EE MR1", "Unitary AC fresh air", "Prescriptive notes refer to 'IEQ Mandatory Requirement 1'; the rating uses HWB MR1.", "Read as HWB MR1.", "Resolved"),
    ("HWB MR1", "Case reference", "Case A note refers to 'EE MR 2, Case 2' for non-AC criteria.", "Read as HWB MR1 Case B.", "Resolved"),
    ("WC CR1", "Existing buildings", "The 4-point column does not apply to existing buildings.", "Existing buildings top out at 3 points.", "Resolved"),
]


def expand_ids(cr):
    import re
    m = re.match(r"^(SPD|WC|EE|BMR|HWB|GM|IP) (.*)$", cr)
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
    ("Document Tracker", "Every document for every credit, with overdue flags"),
    ("Data Request", "What to ask each consultant; turns Yes when the data is in the workbook"),
    ("Snapshots & Timeline", "Submission snapshots with change flags"),
    ("Project Inputs", "Building type, new / existing, areas, FTE and site surfaces – fill this first"),
    ("Space Register", "Space-by-space data for ventilation and daylight (110-2,200 lux)"),
    ("Simulation Import", "Paste daylight and energy-cost simulation results"),
    ("SPD MR1 & CR1-2", "Regulations; erosion control; sustainable landscape"), ("SPD CR3-4", "Heat island; green education"),
    ("WC MR1 & CR1", "Rainwater harvesting, roof"), ("WC MR2 & CR2", "Plumbing fixtures"), ("WC CR3", "Water metering"),
    ("EE MR1 & CR2", "Minimum and enhanced energy efficiency"), ("EE CR1", "Passive architecture"), ("EE CR3-5", "On-site RE; appliances; energy metering"),
    ("BMR MR1 & CR1-5", "Waste, procurement, eco-labels, alternative technologies, wood, construction waste"),
    ("HWB MR1-2 & CR1", "Fresh air; no smoking; daylighting"), ("HWB CR2-6", "Low-emitting materials; housekeeping; drinking water; refrigerants; universal design"),
    ("GM & IP", "Beyond the fence; innovation; performance; cost analysis; IGBC AP"),
    ("Narrative Drafts", "Full first-submission narratives rebuilt live from your data"),
    ("Guideline Values", "Every threshold and baseline (editable)"), ("Guideline Log", "Sources, changes and open points"),
    ("Verification", "Points logic tested against values typed from the guide (last run)"), ("Lists", "Drop-down lists"),
]


def readme():
    sh = S("README", tab="375623", widths={"A": 2, "B": 30, "C": 100}, standard=False)
    sh.span_end = "C"
    sh.cpl = 125
    sh.head("IGBC Green Service Buildings (Pilot) – Calculation Workbook",
            "One workbook for every Green Service Buildings (Pilot Version, May 2020) calculation: petro, police, sub, bus and fire stations below 2,500 m2 and offices, banks, OPD healthcare and retail below 1,500 m2, new or existing. Built 23 October 2026.")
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
        "New or existing: new buildings are rated out of 60 (Certified 30, Silver 36, Gold 42, Platinum 51); existing out of 50 (25 / 30 / 35 / 43). BMR CR2-CR5, HWB CR2, HWB CR5 and IP CR3 apply to new buildings; BMR CR1 and IP CR2 to existing; WC CR1 tops out at 3 points for existing buildings.",
        "Building type: service buildings (stations) may use the prescriptive energy route whatever their AC share; other buildings with AC on more than 25% of regularly occupied area must simulate.",
        "Every points table in this guide prints an underlined > (at least).",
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
