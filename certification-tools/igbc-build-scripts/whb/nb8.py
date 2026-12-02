"""LPW V1.0 stage 8: Innovation in Design and Operation, scorecard definition, Guideline Log, README."""
from common import *
import lib
from lib import *
from whmax import MX, mx, cap, stat

V = "[LPW V1.0]"
EX_ROWS = [("PPD CR1 – Green cover", "Ex_PPD1", "More than 17.5% of site with natural topography / green cover"),
           ("PPD CR2 – Heat island effect", "Ex_PPD2", "Roof more than 95% (not fit-outs), uncovered parking more than 60%, or roads more than 50%"),
           ("PPD CR5 – Docking facilities", "Ex_PPD5", "Dock levellers in 50% of bays (owner, fit-out) / 25% (tenant)"),
           ("TE CR4 – Service vehicles", "Ex_TE4", "At least 10% cleaner fuel"),
           ("EE CR1 – Enhanced energy performance", "Ex_EE1", "LPD, VRF / chiller, simulation or SEC thresholds for the scheme"),
           ("EE CR2 – Renewable energy", "Ex_EE2", "On-site 30% / 150% (tenant); off-site 200% / 300% (tenant)"),
           ("EE CR3 – Energy metering", "Ex_EE3", "EMS integrated with data loggers"),
           ("WC CR1 – Rainwater harvesting", "Ex_WC1", "Case A 45% roof or 60% non-roof; Case B 30% / 40%"),
           ("WC CR2 – Plumbing fixtures", "Ex_WC2", "More than 30% below the baseline"),
           ("WC CR4 – Wastewater reuse", "Ex_WC4", "At least 75% of the demand"),
           ("RM CR1 – Green packaging", "Ex_RM1", "At least 15% reduction or certified packaging"),
           ("HWB CR2 – Daylighting", "Ex_HWB2", "More than 95% (fit-outs 75%)")]
BEYOND = ["Rainwater harvesting at a public building (roof 2,000 m2 or more, 100% capture)", "Sewage treatment plant at a public building (10 KLD or more, maintained 1 year)",
          "Water body adopted and maintained 3 years (1,500 m3 or more)", "Public park / avenue adopted and maintained 3 years (1 acre or more)",
          "Mass plantation: 10,000 saplings a year for 3 years", "Renewable energy for street lighting / public building (15,000 units a year or more)",
          "Four basic facilities at a public building, maintained 1 year", "Other measure approved by IGBC"]


def id_sheet():
    sh = new_credit("IDO", "IDO Credits 1-5 – Innovation in Design Process (4; fit-outs 3); Green Measures Beyond the Fence (4); Water and Energy Performance (existing 2 / new 1); Cost Analysis (2); Accredited Professionals (2)", "", "IDO")
    requirement(sh, [
        "CR1: Case A innovation, 1 point each, maximum 2; Case B exemplary performance (Table 7), 1 point each, maximum 2. Not for measures documented only through declarations or lease agreements. " + V,
        "CR2: green measures within 50 km of the site (implemented in the last 3 years), 2 points each, maximum 4. " + V,
        "CR3 existing: third-party energy and water audit plan = 1; at least 5% reduction in energy and water from the previous year plus a 3-5 year data commitment = 1 (needs the audit plan). New: audit plan for the next 3-5 years and data commitment = 1. " + V,
        "CR4: cost matrix of green features (conventional cost, incremental / decremental cost, savings, return on investment) = 2. CR5: IGBC AP = 1; CII Institute of Logistics supply chain or warehousing professional = 1. " + V,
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
    sh.section("3. IDO CR1 – claims")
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
    sh.kv("Innovation points (maximum 2)", '=MIN(GV_IDO1_INNOV,COUNTIF(C%d:C%d,"Yes"))' % (f1, l1), "calc", "0", name="IDO1_PA")
    sh.kv("Exemplary performance points (maximum 2)", '=MIN(GV_IDO1_EXEMP,COUNTIFS(C%d:C%d,"Yes",D%d:D%d,"Yes"))' % (f2, l2, f2, l2), "calc", "0", name="IDO1_PB")
    result(sh, "IDO_1", pts="=" + cap("IDO CR1", "IDO1_PA+IDO1_PB"), maxpts="4 (fit-outs 3)", stat='=IF(IDO1_PA+IDO1_PB>0,"Compliant","N/A – not claimed")', heading="Result – IDO CR1")
    sh.section("4. IDO CR2 – Green Measures Beyond the Fence")
    f3, l3 = yn(sh, BEYOND, "Measure (within 50 km, last 3 years)", opts="L_YesNo")
    sh.kv("Measures implemented", '=COUNTIF(%s,"Yes")' % rng(sh, f3, l3), "calc", "0", name="IDO2_N")
    result(sh, "IDO_2", pts="=MIN(4,2*IDO2_N)", maxpts=4, stat='=IF(IDO2_N>0,"Compliant","N/A – not claimed")', heading="Result – IDO CR2")
    sh.section("5. IDO CR3 – Water and Energy Performance")
    sh.kv("Audit plan by a third-party / BEE certified auditor (existing) or 3-5 year audit plan (new)?", None, "in", dv="L_YesNo", name="IDO3_Plan")
    sh.kv("Commitment to share annual water and energy data with IGBC for 3-5 years?", None, "in", dv="L_YesNo", name="IDO3_Commit")
    sh.kv("Existing: reduction in energy and water use from the previous year (lower of the two)", None, "in", FMT_PCT, name="IDO3_Red")
    raw = 'IF(Is_Existing=1,IF(IDO3_Plan="Yes",1,0)+IF(AND(IDO3_Plan="Yes",IDO3_Commit="Yes",N(IDO3_Red)>=GV_IDO3_RED),1,0),IF(AND(IDO3_Plan="Yes",IDO3_Commit="Yes"),1,0))'
    result(sh, "IDO_3", pts="=" + cap("IDO CR3", raw), maxpts="existing 2 / new 1", stat=stat("IDO CR3", "R_IDO_3_PTS>0", 'IDO3_Plan<>""'), heading="Result – IDO CR3")
    sh.section("6. IDO CR4 – Green Measures Cost Analysis")
    sh.kv("Cost matrix prepared (conventional cost, incremental / decremental cost, savings, ROI) for on-site green features?", None, "in", dv="L_YesNo", name="IDO4_Matrix")
    result(sh, "IDO_4", pts='=IF(IDO4_Matrix="Yes",2,0)', maxpts=2, stat=stat("IDO CR4", "R_IDO_4_PTS>0", 'IDO4_Matrix<>""'), heading="Result – IDO CR4")
    sh.section("7. IDO CR5 – Accredited Professionals")
    a1 = sh.kv("Principal participant who is an IGBC AP (name and certificate number)", None, "in", span=3, name="IDO5_AP")
    a2 = sh.kv("Principal participant with CII-IL supply chain / warehousing management certification (name and number)", None, "in", span=3, name="IDO5_IL")
    result(sh, "IDO_5", pts='=IF(IDO5_AP<>"",1,0)+IF(IDO5_IL<>"",1,0)', maxpts=2, stat='=IF(R_IDO_5_PTS>0,"Compliant","Enter data")', heading="Result – IDO CR5")
    docs(sh, [("CR1: innovation narrative and calculations; exemplary performance calculations", "Both"),
              ("CR2: agreements, photographs and records for each measure beyond the fence", "Both"),
              ("CR3: audit plan, auditor credentials, consumption records, commitment letter", "Both"),
              ("CR4: green features cost matrix", "Both"), ("CR5: IGBC AP and CII-IL certificates", "Both")], "8. Documents to submit")
    return sh


def _r(cid, name):
    t = MX[cid]
    pref = "R_" + cid.replace(" CR", "_")
    return (cid, name, "=CHOOSE(WH_Cat,%d,%d,%d)" % (t[1], t[3], t[5]), "=CHOOSE(WH_Cat,%d,%d,%d)" % (t[0], t[2], t[4]), pref, None)


SC = [
    ("Park Planning and Design", [
        ("PPD MR1", "Regulatory Compliance", None, None, None, "R_PPD_MR1_MR"),
        ("PPD MR2", "Erosion and Sedimentation Control", None, None, None, "R_PPD_MR2_MR"),
        _r("PPD CR1", "Green Cover"), _r("PPD CR2", "Heat Island Effect"), _r("PPD CR3", "Access to Public Transport"), _r("PPD CR4", "Pedestrian Network"),
        _r("PPD CR5", "Docking Facilities at Warehouses")]),
    ("Park Facilities and Operations", [
        _r("PFO CR1", "Certified Green Warehouses"), _r("PFO CR2", "Tenancy in Green Logistics Park or Warehouses"), _r("PFO CR3", "Security Facilities"),
        _r("PFO CR4", "Electric Vehicles and E-charging Stations"), _r("PFO CR5", "Warehouse Management System"), _r("PFO CR6", "GHG Inventory and Mitigation"),
        _r("PFO CR7", "Green Education")]),
    ("Transport Efficiency", [
        _r("TE CR1", "Access to Multi-modal Transportation"), _r("TE CR2", "Transport Modal Mix"), _r("TE CR3", "Vehicular Routing"),
        _r("TE CR4", "Efficiency and Maintenance of Service Vehicles"), _r("TE CR5", "Parking for Service Vehicles")]),
    ("Energy Efficiency", [
        ("EE MR1", "Minimum Energy Performance", None, None, None, "R_EE_MR1_MR"),
        ("EE MR2", "Commissioning of Building Equipment and Systems", None, None, None, "R_EE_MR2_MR"),
        _r("EE CR1", "Enhanced Energy Performance"), _r("EE CR2", "Renewable Energy"), _r("EE CR3", "Energy Metering and Management")]),
    ("Water Conservation", [
        ("WC MR1", "Rainwater Harvesting", None, None, None, "R_WC_MR1_MR"),
        ("WC MR2", "Water Efficient Plumbing Fixtures", None, None, None, "R_WC_MR2_MR"),
        _r("WC CR1", "Rainwater Harvesting"), _r("WC CR2", "Water Efficient Plumbing Fixtures"), _r("WC CR3", "Water Efficient Irrigation Systems"),
        _r("WC CR4", "Wastewater Treatment and Reuse"), _r("WC CR5", "Water Metering")]),
    ("Resource Management", [
        ("RM MR1", "Segregation of Waste, Post-occupancy", None, None, None, "R_RM_MR1_MR"),
        _r("RM CR1", "Green Packaging"), _r("RM CR2", "Green Procurement Policy"), _r("RM CR3", "Eco-labelled Materials, Products and Equipment"),
        _r("RM CR4", "Organic Waste Management, Post-occupancy"), _r("RM CR5", "Handling of Waste Materials, During Construction")]),
    ("Health and Well-being", [
        ("HWB MR1", "No Smoking Premises", None, None, None, "R_HWB_MR1_MR"),
        ("HWB MR2", "Minimum Fresh Air Ventilation", None, None, None, "R_HWB_MR2_MR"),
        _r("HWB CR1", "Enhanced Fresh Air Ventilation"), _r("HWB CR2", "Daylighting"), _r("HWB CR3", "Basic Amenities for Staff and Drivers"),
        _r("HWB CR4", "Basic Facilities for Construction Workforce")]),
    ("Innovation in Design and Operation", [
        _r("IDO CR1", "Innovation in Design Process"), _r("IDO CR2", "Green Measures Beyond the Fence"), _r("IDO CR3", "Water and Energy Performance"),
        _r("IDO CR4", "Green Measures Cost Analysis"), _r("IDO CR5", "Accredited Professionals")]),
]


LOG_SOURCES = [
    ("IGBC Green Logistics Parks and Warehouses Rating System, Version 1.0, Abridged Reference Guide (October 2020 text, current download from igbc.in)", "Oct 2020", "Every credit, threshold and table", "LPW V1.0"),
    ("IGBC Green Logistics Parks and Warehouses Rating System, Pilot Version (October 2020)", "Oct 2020", "Cross-check: the V1.0 file carries the same credit text and numbers; only the cover, headers and IGBC / CII pages differ", "Pilot"),
    ("igbc.in rating system page, checked 23 October 2026", "Oct 2026", "Applicability note", "Website"),
]

LOG_ROWS = [
    ("General", "Version", "The V1.0 download repeats the pilot credit text word for word; the body still says 'Pilot version' in places.", "Built from the shared text; cited as LPW V1.0.", "Resolved"),
    ("General", "Threshold symbols", "Plain-text copies lose underlines. Page images show plain > (more than) in most tables and underlined > (at least) in some steps: exterior LPD, HVLS fans, the first on-site RE step (owner, tenant), step 4 for fit-outs, the first two tenant off-site steps, the first food-waste step and fit-out daylight.", "Each ladder records the comparison per step on Guideline Values. Verified on the Verification sheet.", "Resolved"),
    ("Scorecard", "Six checklist columns", "Owner, tenant and fit-out checklists, each new and existing, with N/A credits.", "The Scorecard shows the maximum for the chosen scheme; credit results are capped at it.", "Resolved"),
    ("PPD CR1", "Exemplary threshold", "The credit says 'more than 17.5%'; Table 7 prints 'at least 17.5%'.", "Uses the credit text (more than).", "OPEN – low risk"),
    ("PPD CR1", "Turf in green cover", "Case A counts native / adaptive vegetation; grass pavers and medians are disturbance; turf is not mentioned.", "Turf excluded by default; an input allows native turf to be added.", "OPEN – low risk"),
    ("PPD CR4", "Points", "Shading and lighting are joined by AND; no partial scale.", "Both met = 2 points.", "Resolved"),
    ("PFO CR7", "Points", "Committee, two activities and guidelines are all required; no partial scale.", "All met = 2 points.", "Resolved"),
    ("EE CR1", "Envelope maximum", "Envelope measures add up to 6 (1 + 1 + 2 + 2) but the heading and summary table give 5.", "Envelope points capped at 5.", "OPEN – low risk"),
    ("EE CR1", "Envelope applicability", "Envelope measures apply to naturally ventilated parks / warehouses; Appendix II says naturally and mechanically ventilated.", "Applied where less than 50% of BUA is air-conditioned (not fit-outs).", "OPEN – low risk"),
    ("EE CR1", "SEC table", "The Option 3 table has a tenant column, but the notes say SEC does not apply to tenant-occupied projects.", "SEC route limited to existing owner-occupied projects and fit-outs.", "Resolved"),
    ("EE CR2", "Fit-out on-site column order", "The on-site table for fit-outs prints two columns (1-3 and 1-5) with garbled headings.", "Follows the checklist: existing fit-outs 3 points, new fit-outs 5.", "OPEN – low risk"),
    ("HWB CR3", "Points", "Amenity points add up to 6 but the credit maximum is 3.", "Capped at 3.", "Resolved"),
    ("WC CR1", "Case B", "Case B (high water table) has its own lower capture thresholds for points.", "Case selector on the tab picks the thresholds.", "Resolved"),
    ("RM CR4", "Food waste rate", "'0.25 kg/day' with a kitchen, else 0.1 kg/day; the unit is per person.", "Per FTE occupant.", "Resolved"),
]


def expand_ids(cr):
    import re
    m = re.match(r"^(PPD|PFO|TE|EE|WC|RM|HWB|IDO) (.*)$", cr)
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
    ("Project Inputs", "Category, occupancy, new / existing, areas, docking, parking, FTE and site surfaces – fill this first"),
    ("Space Register", "Space-by-space data for ventilation and daylight (110-2,200 lux)"),
    ("Simulation Import", "Paste daylight and energy-cost simulation results"),
    ("PPD MR1-2", "Regulatory compliance; erosion control"), ("PPD CR1-2", "Green cover; heat island"), ("PPD CR3-5", "Public transport; pedestrian network; docking"),
    ("PFO CR1-2", "Certified green warehouses; tenancy"), ("PFO CR3-5", "Security; EVs; WMS"), ("PFO CR6-7", "GHG inventory; green education"),
    ("TE CR1-3", "Multi-modal access; modal mix; routing"), ("TE CR4-5", "Service vehicles; service parking"),
    ("EE MR1 & CR1", "Minimum and enhanced energy performance"), ("EE MR2", "Commissioning"), ("EE CR2-3", "Renewable energy; energy metering"),
    ("WC MR1 & CR1", "Rainwater harvesting"), ("WC MR2 & CR2", "Plumbing fixtures"), ("WC CR3-5", "Irrigation; wastewater; water metering"),
    ("RM MR1 & CR4", "Waste segregation; organic waste"), ("RM CR1-3 & CR5", "Packaging; procurement; eco-labels; construction waste"),
    ("HWB MR1-2 & CR1", "No smoking; fresh air"), ("HWB CR2-4", "Daylighting; amenities; construction workforce"),
    ("IDO", "Innovation, beyond the fence, water and energy performance, cost analysis, accredited professionals"),
    ("Narrative Drafts", "Full first-submission narratives rebuilt live from your data"),
    ("Guideline Values", "Every threshold and baseline (editable), with the comparison used for each step"), ("Guideline Log", "Sources, changes and open points"),
    ("Verification", "Points logic tested against values typed from the guide (last run)"), ("Lists", "Drop-down lists"),
]


def readme():
    sh = S("README", tab="375623", widths={"A": 2, "B": 30, "C": 100}, standard=False)
    sh.span_end = "C"
    sh.cpl = 125
    sh.head("IGBC Green Logistics Parks and Warehouses V1.0 – Calculation Workbook",
            "One workbook for every Green Logistics Parks and Warehouses V1.0 calculation: logistics parks, warehouses and interior fit-outs, owner- or tenant-occupied, new or existing. Built 23 October 2026.")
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
        "Project category, occupancy and new / existing on Project Inputs pick one of six checklist columns. The Scorecard shows the maximum for the chosen scheme; credits that do not apply show N/A and 0.",
        "Levels: owner-occupied (of 100) Certified 40, Silver 50, Gold 60, Platinum 75; tenant-occupied (of 90) 36 / 45 / 54 / 63; interior fit-outs (of 75) 30 / 37 / 45 / 56.",
        "The share of BUA air-conditioned decides whether AC measures (10% or more), the simulation route and EE MR2 commissioning (50% or more) apply.",
        "The guide mixes 'at least' and 'more than' from step to step. Each ladder on Guideline Values shows the comparison used for every step, read from the page images.",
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
