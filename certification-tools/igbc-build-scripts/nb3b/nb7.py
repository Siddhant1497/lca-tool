"""NB V3 stage 7: Innovation and Development, scorecard definition, Guideline Log, README."""
from common import *
import lib
from lib import *

EX_ROWS = [("SSP CR4 – Natural topography or vegetation", "Ex_SSP4", "At least 25% of site undisturbed (Option 1) or 50% restored (Option 2)"),
           ("SSP CR6 – Heat island, non-roof", "Ex_SSP6", "At least 95% of non-roof treated, or 95% of parking covered"),
           ("SSP CR7 – Heat island, roof", "Ex_SSP7", "At least 95% of exposed roof vegetated"),
           ("WC CR1 – Landscape design", "Ex_WC1", "No turf and at least 60% drought-tolerant species"),
           ("WC CR3 – Rainwater harvesting", "Ex_WC3", "Case A 21 / 17.5 / 14 / 10.5 / 7%; Case B 15 / 12.5 / 10 / 7.5 / 5% by band"),
           ("WC CR4 – Plumbing fixtures", "Ex_WC4", "At least 28% below the baseline"),
           ("WC CR5 – Wastewater reuse", "Ex_WC5", "At least 95% reuse"),
           ("EE CR2 – Enhanced energy efficiency", "Ex_EE2", "More than 36% (owner) / 34% (tenant, major renovation)"),
           ("EE CR3 – On-site renewable energy", "Ex_EE3", "At least 6% (owner) / 9% of lighting energy (tenant)"),
           ("EE CR4 – Off-site renewable energy", "Ex_EE4", "RECs for at least 75%"),
           ("BMR CR1 – Sustainable building materials", "Ex_BMR1", "Reuse 75% / 50%; salvaged 7.5%; recycled 30%; local 40%; wood 95%"),
           ("BMR CR3 – Construction waste", "Ex_BMR3", "At least 95% diverted"),
           ("IEQ CR3 – Outdoor views", "Ex_IEQ3", "At least 95% of regularly occupied spaces")]


def id_sheet():
    sh = new_credit("ID", "ID Credits 1-4 – Innovation in Design Process (4); Optimisation in Structural Design (1); Water Use Reduction for Construction (1); IGBC Accredited Professional (1)",
                    "Credits 2 and 3 are developmental credits.", "ID")
    requirement(sh, [
        "CR1 (1-4 points): Option 1 innovation in a category not addressed by the rating (quantified baseline against design, significantly better than standard practice, voluntary, applied in interior and common areas); Option 2 exemplary performance as listed in Exhibit B (generally doubling the requirement or reaching the next increment). [V3.0]",
        "CR2 (1 point): structural design that saves at least 5% of steel and cement by weight against a baseline defined by the team with calculations. [V3.0]",
        "CR3 (1 point): reduce potable water for construction (mixing, plastering, curing) by at least 10% using treated wastewater (IS 456 Table 1 or CPCB / SPCB quality), admixtures, curing compounds or other measures. [V3.0]",
        "CR4 (1 point): at least one principal participant of the project team is an IGBC Accredited Professional. [V3.0]",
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
    sh.sub("3.1 Option 1 – innovation (1 point each)")
    sh.header(["Innovation strategy (short name)", "Claimed?", "Intent and measured benefit (one line)"])
    f1 = sh.r
    for i in range(4):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.ws.merge_cells("D%d:I%d" % (r, r))
        sh.cell("D%d" % r, None, "in")
        sh.r += 1
    l1 = sh.r - 1
    sh.dv_list("C%d:C%d" % (f1, l1), "L_YesNo")
    sh.sub("3.2 Option 2 – exemplary performance (1 point each)")
    sh.header(["Base credit claimed for exemplary performance", "Claimed?", "Eligible by calculation?"])
    f2 = sh.r
    for i in range(4):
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
    result(sh, "ID_1", pts="=MIN(GV_ID1_MAX,ID1_PA+ID1_PB)", maxpts=4, stat='=IF(ID1_PA+ID1_PB>0,"Compliant","N/A – not claimed")', heading="Result – ID CR1")
    sh.section("4. ID CR2 – Optimisation in Structural Design")
    bs = sh.kv("Baseline steel (t)", None, "in", FMT_NUM)
    ps = sh.kv("Design steel (t)", None, "in", FMT_NUM)
    bc = sh.kv("Baseline cement (t)", None, "in", FMT_NUM)
    pc = sh.kv("Design cement (t)", None, "in", FMT_NUM)
    sh.kv("Steel saving", '=IF(N(%s)>0,1-N(%s)/%s,"")' % (bs, ps, bs), "calc", FMT_PCT, name="ID2_Steel")
    sh.kv("Cement saving", '=IF(N(%s)>0,1-N(%s)/%s,"")' % (bc, pc, bc), "calc", FMT_PCT, name="ID2_Cement")
    result(sh, "ID_2", pts='=IF(AND(N(ID2_Steel)>=GV_ID2_PCT,N(ID2_Cement)>=GV_ID2_PCT),1,0)', maxpts=1,
           stat='=IF(NOT(ISNUMBER(ID2_Steel)),"Enter data",IF(R_ID_2_PTS>0,"Compliant","Not compliant"))', heading="Result – ID CR2")
    sh.note_row("The guide says 'at least 5% by weight of steel and cement'; the workbook requires 5% for each material. See Guideline Log.")
    sh.section("5. ID CR3 – Water Use Reduction for Construction")
    bw = sh.kv("Baseline potable water for construction (kL)", None, "in", FMT_NUM)
    pw = sh.kv("Potable water used (kL)", None, "in", FMT_NUM)
    sh.kv("Reduction", '=IF(N(%s)>0,1-N(%s)/%s,"")' % (bw, pw, bw), "res", FMT_PCT, name="ID3_Pct")
    q = sh.kv("Treated wastewater quality meets IS 456 Table 1 or CPCB / SPCB (N/A if none used)?", None, "in", dv="L_YesNoNA")
    result(sh, "ID_3", pts='=IF(AND(N(ID3_Pct)>=GV_ID3_PCT,%s<>"No"),1,0)' % q, maxpts=1, stat='=IF(NOT(ISNUMBER(ID3_Pct)),"Enter data",IF(R_ID_3_PTS>0,"Compliant","Not compliant"))', heading="Result – ID CR3")
    sh.section("6. ID CR4 – IGBC Accredited Professional")
    nm = sh.kv("Principal participant who is an IGBC AP (name)", None, "in", span=3)
    no = sh.kv("IGBC AP certificate number", None, "in", span=3)
    result(sh, "ID_4", pts='=IF(AND(%s<>"",%s<>""),1,0)' % (nm, no), maxpts=1, stat='=IF(%s="","Enter data","Compliant")' % nm, heading="Result – ID CR4")
    docs(sh, [("CR1: innovation narrative with baseline and design calculation; exemplary performance calculations", "Both"),
              ("CR2: structural baseline and design quantities with calculations", "Both"),
              ("CR3: construction water baseline and actual use; treated water test reports", "Both"),
              ("CR4: IGBC AP certificate", "Precert")], "7. Documents to submit")
    return sh


SC = [
    ("Sustainable Architecture and Design", [
        ("SA CR1", "Integrated Design Approach", 1, 1, "R_SA_1", None),
        ("SA CR2", "Site Preservation", 2, 2, "R_SA_2", None),
        ("SA CR3", "Passive Architecture", 2, 2, "R_SA_3", None)]),
    ("Site Selection and Planning", [
        ("SSP MR1", "Local Building Regulations", None, None, None, "R_SSP_MR1_MR"),
        ("SSP MR2", "Soil Erosion Control", None, None, None, "R_SSP_MR2_MR"),
        ("SSP CR1", "Basic Amenities", 1, 1, "R_SSP_1", None),
        ("SSP CR2", "Proximity to Public Transport", 1, 1, "R_SSP_2", None),
        ("SSP CR3", "Low-emitting Vehicles", 1, 1, "R_SSP_3", None),
        ("SSP CR4", "Natural Topography or Vegetation", 2, 2, "R_SSP_4", None),
        ("SSP CR5", "Preservation or Transplantation of Trees", 1, 1, "R_SSP_5", None),
        ("SSP CR6", "Heat Island Reduction, Non-roof", 2, 2, "R_SSP_6", None),
        ("SSP CR7", "Heat Island Reduction, Roof", 2, 2, "R_SSP_7", None),
        ("SSP CR8", "Outdoor Light Pollution Reduction", 1, 1, "R_SSP_8", None),
        ("SSP CR9", "Universal Design", 1, 1, "R_SSP_9", None),
        ("SSP CR10", "Basic Facilities for Construction Workforce", 1, 1, "R_SSP_10", None),
        ("SSP CR11", "Green Building Guidelines", 1, 1, "R_SSP_11", None)]),
    ("Water Conservation", [
        ("WC MR1", "Rainwater Harvesting, Roof and Non-roof", None, None, None, "R_WC_MR1_MR"),
        ("WC MR2", "Water Efficient Plumbing Fixtures", None, None, None, "R_WC_MR2_MR"),
        ("WC CR1", "Landscape Design", 2, 2, "R_WC_1", None),
        ("WC CR2", "Management of Irrigation Systems", 1, 1, "R_WC_2", None),
        ("WC CR3", "Rainwater Harvesting, Roof and Non-roof", 4, 4, "R_WC_3", None),
        ("WC CR4", "Water Efficient Plumbing Fixtures", 5, 5, "R_WC_4", None),
        ("WC CR5", "Wastewater Treatment and Reuse", 5, 5, "R_WC_5", None),
        ("WC CR6", "Water Metering", 1, 2, "R_WC_6", None)]),
    ("Energy Efficiency", [
        ("EE MR1", "Ozone Depleting Substances", None, None, None, "R_EE_MR1_MR"),
        ("EE MR2", "Minimum Energy Efficiency", None, None, None, "R_EE_MR2_MR"),
        ("EE MR3", "Commissioning Plan for Building Equipment and Systems", None, None, None, "R_EE_MR3_MR"),
        ("EE CR1", "Eco-friendly Refrigerants", 1, 1, "R_EE_1", None),
        ("EE CR2", "Enhanced Energy Efficiency", 15, 15, "R_EE_2", None),
        ("EE CR3", "On-site Renewable Energy", 6, 8, "R_EE_3", None),
        ("EE CR4", "Off-site Renewable Energy", 2, 2, "R_EE_4", None),
        ("EE CR5", "Commissioning, Post-installation of Equipment and Systems", 2, 2, "R_EE_5", None),
        ("EE CR6", "Energy Metering and Management", 2, 2, "R_EE_6", None)]),
    ("Building Materials and Resources", [
        ("BMR MR1", "Segregation of Waste, Post-occupancy", None, None, None, "R_BMR_MR1_MR"),
        ("BMR CR1", "Sustainable Building Materials", 8, 8, "R_BMR_1", None),
        ("BMR CR2", "Organic Waste Management, Post-occupancy", 2, 2, "R_BMR_2", None),
        ("BMR CR3", "Handling of Waste Materials, During Construction", 1, 1, "R_BMR_3", None),
        ("BMR CR4", "Use of Certified Green Building Materials, Products and Equipment", 5, 5, "R_BMR_4", None)]),
    ("Indoor Environmental Quality", [
        ("IEQ MR1", "Minimum Fresh Air Ventilation", None, None, None, "R_IEQ_MR1_MR"),
        ("IEQ MR2", "Tobacco Smoke Control", None, None, None, "R_IEQ_MR2_MR"),
        ("IEQ CR1", "CO2 Monitoring", 1, 1, "R_IEQ_1", None),
        ("IEQ CR2", "Daylighting", 2, 2, "R_IEQ_2", None),
        ("IEQ CR3", "Outdoor Views", 1, 1, "R_IEQ_3", None),
        ("IEQ CR4", "Minimise Indoor and Outdoor Pollutants", 1, 1, "R_IEQ_4", None),
        ("IEQ CR5", "Low-emitting Materials", 3, 3, "R_IEQ_5", None),
        ("IEQ CR6", "Occupant Well-being Facilities", 1, 0, "R_IEQ_6", None),
        ("IEQ CR7", "Indoor Air Quality Testing, After Construction and Before Occupancy", 2, 0, "R_IEQ_7", None),
        ("IEQ CR8", "Indoor Air Quality Management, During Construction", 1, 1, "R_IEQ_8", None)]),
    ("Innovation and Development", [
        ("ID CR1", "Innovation in Design Process", 4, 4, "R_ID_1", None),
        ("ID CR2", "Optimisation in Structural Design", 1, 1, "R_ID_2", None),
        ("ID CR3", "Water Use Reduction for Construction", 1, 1, "R_ID_3", None),
        ("ID CR4", "IGBC Accredited Professional", 1, 1, "R_ID_4", None)]),
]


LOG_SOURCES = [
    ("IGBC Green New Buildings Rating System Version 3.0, Abridged Reference Guide with Fifth Addendum (September 2016)", "Sep 2016", "Every credit, threshold and table", "V3.0"),
    ("IGBC-ISHRAE Committee: Guidelines for Simulating Base Case (March 2018)", "Mar 2018", "Background for EE MR2 / CR2 simulation (V3 projects simulate to ASHRAE 90.1-2010 App G)", "ISHRAE 2018"),
    ("IGBC: Precertified Projects Renewal Process (w.e.f. 1 September 2020)", "Sep 2020", "Snapshots & Timeline validity and six-monthly update rules", "Renewal"),
    ("igbc.in rating system page, checked 23 October 2026: registration under V3.0 closed on 30 April 2026; projects already registered continue under V3.0 and may move to V4.0", "Oct 2026", "Applicability note", "Website"),
]

LOG_ROWS = [
    ("General", "Threshold symbols", "Plain-text copies of the guide lose the underline on the '>' signs. The page images show an underlined > (at least) in every points table and in Exhibit B.", "All ladders use 'at least'. The only strict values are site area above 1 acre (SSP CR5), roof slope above 2:12 and WWR above 40%. Verified on the Verification sheet.", "Resolved"),
    ("General", "Registration status", "V3.0 closed to new registrations on 30 April 2026.", "Workbook is for projects already registered under V3.0.", "Resolved"),
    ("SA CR3", "Option 1 or Option 2", "Simulation route and prescriptive route are alternatives.", "Points = the higher of the two options.", "Resolved"),
    ("SSP CR5", "Case A and Case B", "Case A and Case B are joined by 'AND', but the notes say projects that cannot meet Case A can comply through Case B.", "The point follows Case B; Case A status is shown for the narrative.", "OPEN – low risk"),
    ("WC MR1 / CR3", "Case B (high water table)", "MR1 Case B asks only for a justification; CR3 has a separate lower capture table for high water table sites.", "MR1 Case B passes on the justification check; CR3 uses the Case B columns when Case B is chosen.", "Resolved"),
    ("WC MR2 / CR4", "Showerhead uses", "Table 5 gives 0.1 shower uses per FTE with no residential-type exception.", "0.1 for all occupants by default (GV_WC_SHOWER_RES can be changed).", "Resolved"),
    ("WC CR4", "Table without symbols", "The CR4 table prints plain percentages (8% ... 24%).", "Read as 'at least'.", "Resolved"),
    ("WC CR5", "Rainwater in reuse", "Captured rainwater counts towards the reuse share; bore, wells and municipal water count as potable.", "Rainwater used is entered separately and added to treated water.", "Resolved"),
    ("Surface table", "Vegetation, hilly slope", "Table 4 prints 'Vegetation, Hilly (1-3% slope)'.", "Read as 3-10%, as for turf.", "Resolved"),
    ("EE CR1", "Weighted refrigerant limit", "LCGWP + LCODP x 10^5 at most 13 (underlined <), weighted by capacity; units under 0.25 kg refrigerant excluded.", "Calculated per equipment row and weighted by counted capacity.", "Resolved"),
    ("EE MR2 / CR2", "Energy cost basis", "Points are on energy cost savings against ASHRAE 90.1-2010 Appendix G.", "The energy tab and Simulation Import take annual energy cost (Rs/yr).", "Resolved"),
    ("EE CR2", "Exemplary threshold", "Credit text: 'more than 36%' (owner) / 34%; Exhibit B prints an underlined > (at least).", "Uses the credit text (more than).", "OPEN – low risk"),
    ("EE CR2", "Annexure III glazing column", "Annexure III labels the glazing columns 'WWW < 40%' / 'WWW > 40%'.", "Read as WWR.", "Resolved"),
    ("EE CR6", "BMS functions", "Case B lists six BMS functions but does not state how many are needed.", "Every applicable function must be Yes (or N/A).", "OPEN – low risk"),
    ("BMR CR1", "Recycled content basis", "Recycled content is 'at least 10% of the total cost of building materials'.", "Recycled value = material cost x recycled-content share (by value).", "Resolved"),
    ("IEQ CR5", "HVAC duct insulation adhesive", "V3 prints 850 g/L; V4.0 prints 350 g/L.", "Uses the V3 value (850).", "Resolved"),
    ("ID CR2", "Steel and cement", "'At least 5% by weight of steel and cement'.", "Requires 5% for each material.", "OPEN – low risk"),
]


def expand_ids(cr):
    import re
    m = re.match(r"^(SA|SSP|WC|EE|BMR|IEQ|ID) (.*)$", cr)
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
    ("Snapshots & Timeline", "Precertification and certification snapshots with change flags; validity and six-monthly update dates"),
    ("Project Inputs", "Project, classification switches, areas, parking, FTE occupancy and site surface schedule – fill this first"),
    ("Space Register", "Space-by-space data for ventilation, daylight (110-2,200 lux) and views"),
    ("Simulation Import", "Paste daylight and energy-cost simulation results; feeds the register and energy tab"),
    ("Material Register", "Certified green products and civil / interior material costs"),
    ("SA CR1-3", "Integrated design; site preservation; passive architecture"),
    ("SSP MR1-2", "Local regulations; soil erosion control"), ("SSP CR1-3", "Amenities; public transport; low-emitting vehicles"),
    ("SSP CR4-5", "Natural topography or vegetation; trees"), ("SSP CR6-7", "Heat island, non-roof and roof"),
    ("SSP CR8-11", "Light pollution; universal design; construction workforce; green building guidelines"),
    ("WC MR1 & CR3", "Rainwater harvesting"), ("WC MR2 & CR4", "Water efficient plumbing fixtures"), ("WC CR1-2", "Landscape design; irrigation systems"),
    ("WC CR5", "Wastewater treatment and reuse"), ("WC CR6", "Water metering"),
    ("EE MR1 & CR1", "Ozone depleting substances; eco-friendly refrigerants"), ("EE MR2 & CR2", "Minimum and enhanced energy efficiency"),
    ("EE MR3 & CR5", "Commissioning plan; post-installation commissioning"), ("EE CR3-4", "On-site and off-site renewable energy"), ("EE CR6", "Energy metering and management"),
    ("BMR MR1 & CR2", "Waste segregation; organic waste"), ("BMR CR1", "Sustainable building materials"), ("BMR CR3-4", "Construction waste; certified green products"),
    ("IEQ MR1-2", "Fresh air; tobacco smoke"), ("IEQ CR1-4", "CO2; daylighting; views; pollutants"), ("IEQ CR5", "Low-emitting materials"),
    ("IEQ CR6-8", "Well-being; IAQ testing; construction IAQ"),
    ("ID", "Innovation, structural optimisation, construction water, accredited professional"),
    ("Narrative Drafts", "Full first-submission narratives rebuilt live from your data"),
    ("Guideline Values", "Every threshold and baseline (editable)"), ("Guideline Log", "Sources, changes and open points"),
    ("Verification", "Points logic tested against values typed from the guide (last run)"), ("Lists", "Drop-down lists"),
]


def readme():
    sh = S("README", tab="375623", widths={"A": 2, "B": 30, "C": 100}, standard=False)
    sh.span_end = "C"
    sh.cpl = 125
    sh.head("IGBC Green New Buildings V3.0 – Calculation Workbook",
            "One workbook for every Green New Buildings V3.0 calculation (Abridged Reference Guide with Fifth Addendum, September 2016). Built 23 October 2026. V3.0 closed to new registrations on 30 April 2026; use this for projects already registered under V3.0.")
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
        "Owner- or tenant-occupied (at least 50% of built-up area): changes the EE CR2 and EE CR3 tables, WC CR6 (tenant metering point), IEQ CR6 and CR7 (owner only) and the maxima on the Scorecard (WC 18 / 19, EE 28 / 30, IEQ 12 / 9).",
        "New building or major renovation: changes the EE CR2 table and enables BMR CR1.1 building reuse.",
        "Air-conditioned or not: decides whether EE MR2 / CR2 use Case A (simulation, energy cost) or Case B (prescriptive, owner-occupied only).",
        "Certification levels: Certified 40-49, Silver 50-59, Gold 60-74, Platinum 75-100.",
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
