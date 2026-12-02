"""Stage 6: Materials & Resources credit tabs."""
from common import *
import lib
from lib import *

N_MM = 300


def mr1():
    sh = new_credit("MR MR1 & CR1", "MR Mandatory Requirement 1 – Separation of Household Waste; MR Credit 1 – Green Procurement Policy (1 point)",
                    "MR1 is required. CR1 earns 1 point with a signed policy.", "MR")
    requirement(sh, [
        "MR1: separate dry (paper, plastics, metals, glass) and wet (organic) bins in every dwelling unit and in common areas; a community-level facility with separate bins for dry waste, wet waste, batteries, e-waste and lamps. [Base]",
        "CR1: policy and procurement guidelines signed by the managing director or head of the organisation to buy eco-labelled, lower-impact products (recycled content, energy efficiency, reduced water use, fewer toxic emissions, certified green products). [Base]",
    ])
    sh.section("2. Checklists")
    sh.sub("2.1 MR1")
    f1, l1 = yn(sh, ["Separate dry and wet waste bins in every dwelling unit", "Separate bins in common areas, as applicable",
                     "Community facility with separate bins: dry waste, wet waste, batteries, e-waste, lamps", "Common facility is easily accessible (shown on plan)",
                     "E-waste contract with hauler, as applicable"], "MR1 measure")
    sh.blank()
    sh.sub("2.2 CR1")
    f2, l2 = yn(sh, ["Green procurement policy signed by managing director / head of organisation", "Policy covers recycled content, energy efficiency, water use, toxic emissions and certified green products"], "CR1 measure", opts="L_YesNo")
    result(sh, "MR_MR1", stat=all_yes(rng(sh, f1, l1)), mr=all_yes(rng(sh, f1, l1)), heading="3. Result – MR1")
    result(sh, "MR_1", pts='=IF(COUNTIF(%s,"Yes")=ROWS(%s),1,0)' % (rng(sh, f2, l2), rng(sh, f2, l2)), stat=all_yes(rng(sh, f2, l2)), maxpts=1, heading="4. Result – CR1")
    docs(sh, [
        ("MR1: narrative on collection of segregated waste at household and common level; strategies for batteries, e-waste and lamps", "Both"),
        ("MR1: plans showing bin locations and the common facility; e-waste contract with hauler", "Both"),
        ("MR1: on-site photographs of the common facility and bins; purchase invoices", "Certification"),
        ("CR1: green procurement policy signed by the managing director or head of the organisation", "Both"),
    ], "5. Documents to submit")
    return sh


def mr2():
    sh = new_credit("MR CR2", "MR Credit 2 – Optimisation of Structural Design (1 point)",
                    "Saving of at least 2.5% by weight of steel and cement against a defined baseline.", "MR")
    requirement(sh, [
        "Demonstrate a saving of at least 2.5% by weight of steel and cement. The project team defines the baseline with supporting calculations. [Base]",
        "Alternative technologies such as monolithic construction: the structural optimisation report must show the overall saving of cement and steel for both structural and non-structural elements against conventional RCC. [Clarification Nov 2025; SOP]",
        "The guide does not say whether 2.5% applies to steel and cement together or each. The calculation below uses the combined weight and also shows each material. [Template note]",
    ])
    sh.section("2. Inputs and calculation")
    sh.header(["Material", "Baseline (tonnes)", "Proposed (tonnes)", "Saving (tonnes)", "Saving (%)"])
    r1 = sh.r
    sh.cell("B%d" % r1, "Steel", border=True)
    sh.cell("B%d" % (r1 + 1), "Cement", border=True)
    for r in (r1, r1 + 1):
        sh.cell("C%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("D%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("E%d" % r, '=IF(AND(ISNUMBER(C%d),ISNUMBER(D%d)),C%d-D%d,"")' % (r, r, r, r), "calc", FMT_NUM, align="center")
        sh.cell("F%d" % r, '=IF(AND(ISNUMBER(E%d),N(C%d)>0),E%d/C%d,"")' % (r, r, r, r), "calc", FMT_PCT, align="center")
    sh.r += 2
    tb = sh.kv("Baseline total (tonnes)", "=N(C%d)+N(C%d)" % (r1, r1 + 1), "calc", FMT_NUM)
    tp = sh.kv("Proposed total (tonnes)", "=N(D%d)+N(D%d)" % (r1, r1 + 1), "calc", FMT_NUM)
    sv = sh.kv("Combined saving by weight", '=IF(AND(%s>0,%s>0),1-%s/%s,"")' % (tb, tp, tp, tb), "res", FMT_PCT, bold=True)
    add_name("MR2_Save", sh.title, sv)
    sh.kv("Baseline basis (describe: conventional RCC, national / international practice)", None, "in", key="mr2_basis")
    result(sh, "MR_2", pts='=IF(ISNUMBER(%s),IF(%s>=GV_MR2_SAVE,1,0),0)' % (sv, sv), maxpts=1,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=GV_MR2_SAVE,"Compliant","Not compliant"))' % (sv, sv), heading="3. Result")
    docs(sh, [
        ("Letter from structural engineer stating the resources optimised (cement and steel) with calculation", "Both"),
        ("List of building materials used to build the structure; manufacturer brochures", "Both"),
        ("Mix design report for concrete, as applicable", "Certification"),
        ("Photographs (long and close shots) of the materials sourced", "Certification"),
    ], "4. Documents to submit")
    return sh


def master():
    widths = {"A": 2, "B": 6, "C": 40, "D": 26, "E": 24, "F": 11, "G": 9, "H": 12, "I": 15, "J": 15, "K": 15, "L": 12, "M": 20, "N": 14, "O": 10, "P": 12, "Q": 26, "R": 12, "S": 12, "T": 28}
    sh = S("Material Master", tab="7F6000", widths=widths, standard=False)
    sh.span_end = "T"
    sh.cpl = 260
    sh.head("Material Master Sheet – feeds MR Credits 3, 4, 5 and 6",
            "List every construction material in civil and architectural works (description, quantity, unit, rate, total cost) as the SOP requires. "
            "Material cost = total cost - (labour + installation); if labour and installation are not known, 60% of total cost is used. "
            "MEP equipment, movable furniture and temporary works are excluded. Yellow columns are inputs.")
    sh.header(["No.", "Material / product description", "Category", "Supplier / manufacturer", "Quantity", "Unit", "Rate (Rs per unit)", "Total cost (Rs)", "Labour + installation cost (Rs, if known)",
               "Material cost counted (Rs)", "Eco-label / green certified?", "Certification name / number", "Manufacturing distance (km)", "Within 400 km?", "Wood-based product?",
               "Wood type", "Eco-friendly wood?", "Alternative construction material?", "Alternative material type"], height=62)
    f = sh.r
    for i in range(N_MM):
        r = sh.r
        sh.cell("B%d" % r, '=IF(C%d="","",ROW()-%d)' % (r, f - 1), "calc", align="center")
        sh.cell("C%d" % r, None, "in")
        sh.cell("D%d" % r, None, "in")
        sh.cell("E%d" % r, None, "in")
        sh.cell("F%d" % r, None, "in", "#,##0.00", align="center")
        sh.cell("G%d" % r, None, "in", align="center")
        sh.cell("H%d" % r, None, "in", FMT_RS, align="center")
        sh.cell("I%d" % r, '=IF(AND(ISNUMBER(F%d),ISNUMBER(H%d)),F%d*H%d,0)' % (r, r, r, r), "calc", "#,##0;-#,##0;", align="center")
        sh.cell("J%d" % r, None, "in", FMT_RS, align="center")
        sh.cell("K%d" % r, '=IF(OR(I%d=0,D%d=""),0,IF(ISNUMBER(SEARCH("excluded",D%d)),0,IF(ISNUMBER(J%d),MAX(0,I%d-J%d),I%d*GV_MR_DEFAULT_MAT)))' % (r, r, r, r, r, r, r), "calc", "#,##0;-#,##0;", align="center")
        sh.cell("L%d" % r, None, "in", align="center")
        sh.cell("M%d" % r, None, "in")
        sh.cell("N%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("O%d" % r, '=IF(ISNUMBER(N%d),IF(N%d<=GV_MR4_DIST,"Yes","No"),"")' % (r, r), "calc", align="center")
        sh.cell("P%d" % r, None, "in", align="center")
        sh.cell("Q%d" % r, None, "in")
        sh.cell("R%d" % r, '=IF(P%d="Yes",IF(OR(Q%d="Rapidly renewable",Q%d="Composite / agri-based / recycled",Q%d="FSC / PEFC certified"),"Yes","No"),"")' % (r, r, r, r), "calc", align="center")
        sh.cell("S%d" % r, None, "in", align="center")
        sh.cell("T%d" % r, None, "in")
        sh.r += 1
    l = sh.r - 1
    sh.dv_list("D%d:D%d" % (f, l), "L_MatCat")
    sh.dv_list("L%d:L%d" % (f, l), "L_YesNo")
    sh.dv_list("P%d:P%d" % (f, l), "L_YesNo")
    sh.dv_list("Q%d:Q%d" % (f, l), "L_WoodType")
    sh.dv_list("S%d:S%d" % (f, l), "L_YesNo")
    sh.dv_list("T%d:T%d" % (f, l), "L_AltMat")
    for nm, col in (("MM_CAT", "D"), ("MM_TOTAL", "I"), ("MM_MAT", "K"), ("MM_GREEN", "L"), ("MM_LOCAL", "O"), ("MM_WOOD", "P"), ("MM_ECOWOOD", "R"), ("MM_ALT", "S"), ("MM_ALTTYPE", "T")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, f, col, l))
    REG["mm_rows"] = (f, l)
    # totals row above (row 4 after title/sub/header?) -> place summary under the table
    sh.r += 1
    sh.cell("C%d" % sh.r, "Totals", "hdr")
    sh.cell("I%d" % sh.r, "=SUM(I%d:I%d)" % (f, l), "res", FMT_RS, align="center")
    sh.cell("K%d" % sh.r, "=SUM(K%d:K%d)" % (f, l), "res", FMT_RS, align="center")
    sh.freeze("D%d" % f)
    return sh


def mr3456():
    sh = new_credit("MR CR3-6", "MR Credits 3 to 6 – Certified Green Products (5), Local Materials (2), Eco-friendly Wood (2), Alternative Construction Materials (2)",
                    "All four read the 'Material Master' tab. Fill that sheet first.", "MR")
    requirement(sh, [
        "CR3: green-certified (GreenPro or other eco-label) products at 5% / 10% / 15% / 20% / 25% of material cost = 1 to 5 points. The guide's text note says 'at least 10%' but the points table starts at 5%; the table is used. [Base]",
        "CR4: materials manufactured within 400 km: more than 50% of material cost = 1 point, more than 75% = 2 points. Manufacturing means final assembly into the product, not on-site assembly. Temporary materials excluded. [Base]",
        "CR5: wood-based products that are rapidly renewable, composite / agri-based / recycled waste wood, or FSC / PEFC certified: more than 50% of wood cost = 1 point, more than 75% = 2 points. [Base]",
        "CR6: alternative construction materials (materials that replace natural materials with lower-impact ones): at least 5% of construction cost = 1 point, at least 10% = 2 points. Recycled-content materials such as fly ash and ready-mix concrete do not count; curing compounds, GGBS, artificial sand / aggregate and gypsum plaster can. [Base; 1st Addendum 2021]",
        "Material cost = total cost - (labour + installation); default 60% of component cost. Cost of electrical, mechanical and plumbing equipment, systems, appliances and movable furniture is not counted. [Base]",
        "Exemplary: CR3 30%; CR4 95%; CR5 95%; CR6 15%. [Base]",
    ])
    sh.section("2. Common figures")
    tm = sh.kv("Total material cost counted (Rs)", "=SUM(MM_MAT)", "calc", FMT_RS)
    tc = sh.kv("Total cost of civil and interior construction (Rs)", '=SUMIFS(MM_TOTAL,MM_CAT,"Civil")+SUMIFS(MM_TOTAL,MM_CAT,"Architectural / interior")', "calc", FMT_RS)
    sh.section("3. MR Credit 3 – certified green products")
    g = sh.kv("Green-certified material cost (Rs)", '=SUMIFS(MM_MAT,MM_GREEN,"Yes")', "calc", FMT_RS)
    pg = sh.kv("Share of material cost", '=IF(%s>0,%s/%s,"")' % (tm, g, tm), "calc", FMT_PCT)
    add_name("MR3_Pct", sh.title, pg)
    p3 = sh.kv("Points", "=" + ladder_pts(pg, "LAD_MR3_T", "LAD_MR3_P"), "res", "0", name="R_MR_3_PTS")
    s3 = sh.kv("Status", '=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>0,"Compliant","Not compliant"))' % (pg, p3), "res", name="R_MR_3_STAT")
    sh.cf_status(s3)
    sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(%s),IF(%s>=GV_MR3_EX,"Yes","No"),"")' % (pg, pg), "calc", name="Ex_MR3")
    sh.section("4. MR Credit 4 – local materials")
    lo = sh.kv("Locally manufactured material cost (Rs)", '=SUMIFS(MM_MAT,MM_LOCAL,"Yes")', "calc", FMT_RS)
    pl = sh.kv("Share of material cost", '=IF(%s>0,%s/%s,"")' % (tm, lo, tm), "calc", FMT_PCT)
    add_name("MR4_Pct", sh.title, pl)
    p4 = sh.kv("Points", "=" + ladder_pts(pl, "LAD_MR4_T", "LAD_MR4_P"), "res", "0", name="R_MR_4_PTS")
    s4 = sh.kv("Status", '=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>0,"Compliant","Not compliant"))' % (pl, p4), "res", name="R_MR_4_STAT")
    sh.cf_status(s4)
    sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(%s),IF(%s>GV_MR4_EX,"Yes","No"),"")' % (pl, pl), "calc", name="Ex_MR4")
    sh.section("5. MR Credit 5 – eco-friendly wood-based materials")
    wt = sh.kv("Total wood-based product cost counted (Rs)", '=SUMIFS(MM_MAT,MM_WOOD,"Yes")', "calc", FMT_RS)
    we = sh.kv("Eco-friendly wood cost (Rs)", '=SUMIFS(MM_MAT,MM_ECOWOOD,"Yes")', "calc", FMT_RS)
    pw = sh.kv("Share of wood-based product cost", '=IF(%s>0,%s/%s,"")' % (wt, we, wt), "calc", FMT_PCT)
    add_name("MR5_Pct", sh.title, pw)
    p5 = sh.kv("Points", "=" + ladder_pts(pw, "LAD_MR5_T", "LAD_MR5_P"), "res", "0", name="R_MR_5_PTS")
    s5 = sh.kv("Status", '=IF(NOT(ISNUMBER(%s)),"Enter data – flag wood-based rows on Material Master",IF(%s>0,"Compliant","Not compliant"))' % (pw, p5), "res", name="R_MR_5_STAT")
    sh.cf_status(s5)
    sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(%s),IF(%s>GV_MR5_EX,"Yes","No"),"")' % (pw, pw), "calc", name="Ex_MR5")
    sh.section("6. MR Credit 6 – alternative construction materials")
    at = sh.kv("Cost of alternative construction materials (Rs)", '=SUMIFS(MM_TOTAL,MM_ALT,"Yes",MM_CAT,"Civil")+SUMIFS(MM_TOTAL,MM_ALT,"Yes",MM_CAT,"Architectural / interior")', "calc", FMT_RS)
    pa = sh.kv("Share of civil and interior construction cost", '=IF(%s>0,%s/%s,"")' % (tc, at, tc), "calc", FMT_PCT, note="Total cost basis, as the guide uses 'Total Cost of the Construction (Civil & Interiors)'.")
    add_name("MR6_Pct", sh.title, pa)
    sh.kv("Rows marked 'Other alternative material' (verify none is recycled content)", '=COUNTIFS(MM_ALTTYPE,"Other alternative material")', "calc", FMT_INT)
    p6 = sh.kv("Points", "=" + ladder_pts(pa, "LAD_MR6_T", "LAD_MR6_P"), "res", "0", name="R_MR_6_PTS")
    s6 = sh.kv("Status", '=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>0,"Compliant","Not compliant"))' % (pa, p6), "res", name="R_MR_6_STAT")
    sh.cf_status(s6)
    sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(%s),IF(%s>=GV_MR6_EX,"Yes","No"),"")' % (pa, pa), "calc", name="Ex_MR6")
    docs(sh, [
        ("Narrative for each credit; Master Material Sheet in Excel with formulae (this workbook)", "Both"),
        ("CR3: green-product certification / eco-label documents; manufacturer brochures", "Both"),
        ("CR4: tentative plant locations with distance from site; manufacturer letters stating distance", "Both"),
        ("CR5: list of wood applications; FSC / PEFC certificate with chain-of-custody number, or cut-sheet for rapidly renewable / composite wood", "Both"),
        ("CR6: cut-sheets for alternative materials; vendor list; calculation against industry benchmarks", "Both"),
        ("Purchase invoices showing quantities and costs", "Certification"),
    ], "7. Documents to submit")
    return sh


def mr7():
    sh = new_credit("MR CR7", "MR Credit 7 – Handling of Construction and Demolition Waste (2 points)",
                    "Share of construction waste, by weight, diverted from landfill.", "MR")
    requirement(sh, [
        "Avoid at least 50% of construction waste (by weight or volume) from landfill. More than 50% = 1 point; more than 95% = 2 points. [Base]",
        "Excavated earth and stones are not counted; temporary materials (formwork, scaffolding) are not counted. A declaration from scrap vendors or haulers is not acceptable; submit gate passes, challans or receipts. [Base]",
        "SOP: calculate by weight. [SOP Nov 2025]",
    ])
    sh.section("2. Inputs and calculation")
    sh.header(["Waste stream", "Generated (tonnes)", "Reused on site", "Reused off site (sold / donated)", "Recycled", "Sent to landfill (calc)", "Diverted (%)"])
    f = sh.r
    streams = ["Concrete and masonry", "Metals", "Wood", "Plastics", "Glass", "Paper and cardboard", "Gypsum / plasterboard", "Other"]
    for s_ in streams:
        r = sh.r
        sh.cell("B%d" % r, s_, "in")
        for c in "CDEF":
            sh.cell("%s%d" % (c, r), None, "in", FMT_NUM, align="center")
        sh.cell("G%d" % r, '=IF(ISNUMBER(C%d),MAX(0,C%d-N(D%d)-N(E%d)-N(F%d)),"")' % (r, r, r, r, r), "calc", FMT_NUM, align="center")
        sh.cell("H%d" % r, '=IF(N(C%d)>0,(N(D%d)+N(E%d)+N(F%d))/C%d,"")' % (r, r, r, r, r), "calc", FMT_PCT, align="center")
        sh.r += 1
    l = sh.r - 1
    r = sh.r
    sh.cell("B%d" % r, "Total", "hdr")
    for c in "CDEFG":
        sh.cell("%s%d" % (c, r), "=SUM(%s%d:%s%d)" % (c, f, c, l), "res", FMT_NUM, align="center")
    sh.r += 1
    dv = sh.kv("Share of construction waste diverted from landfill (by weight)", '=IF(C%d>0,(D%d+E%d+F%d)/C%d,"")' % (r, r, r, r, r), "res", FMT_PCT, bold=True)
    add_name("MR7_Div", sh.title, dv)
    sh.kv("Haulers / recyclers contracted", None, "in", key="mr7_haulers")
    result(sh, "MR_7", pts="=" + ladder_pts(dv, "LAD_MR7_T", "LAD_MR7_P"), maxpts=2,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=INDEX(LAD_MR7_T,2),"Compliant","Not compliant"))' % (dv, dv), heading="3. Result")
    docs(sh, [
        ("Narrative: waste streams generated and diverted; applications of reused waste; list of haulers", "Both"),
        ("Site plan showing the construction waste management yard", "Both"),
        ("Calculation of waste generated, reused, recycled and landfilled by weight (this tab)", "Both"),
        ("Gate passes, challans and receipts; geotagged photographs during construction phases", "Certification"),
    ], "4. Documents to submit")
    return sh


def mr8():
    sh = new_credit("MR CR8", "MR Credit 8 – Organic Waste Management, Post-occupancy (3 points)",
                    "On-site treatment of organic waste. Mixed-use projects: overall project, residential and commercial together.", "MR")
    requirement(sh, [
        "Install on-site treatment for at least 50% of organic waste. Output (manure, power, biogas) reused in-situ. More than 50% = 1 point, 75% = 2, 95% = 3. [Base]",
        "Organic waste includes household kitchen and garden waste. Default 0.25 kg per resident per day, or the local bye-law if more stringent; commercial default 0.1 kg per person per day. Calculate residential and commercial occupancy separately. [Base; Mixed-use Addendum Jun 2025]",
        "Manure may be used on site, donated or sold. If the organic waste converter is in an enclosed space, give a ventilation strategy. [Base; SOP]",
    ])
    sh.section("2. Inputs and calculation")
    sh.kv("Residential occupants", "=Occ_Res", "calc", FMT_INT)
    rr = sh.kv("Local bye-law rate, residential (kg/person/day) – leave blank to use default", None, "in", FMT_NUM, key="mr8_res_rate")
    sh.kv("Commercial FTE occupants (mixed-use only)", '=IF(Mixed_Use="Yes",N(Occ_Com),0)', "calc", FMT_NUM)
    cr = sh.kv("Local bye-law rate, commercial (kg/person/day) – leave blank to use default", None, "in", FMT_NUM, key="mr8_com_rate")
    rres = sh.kv("Residential rate used (kg/person/day)", "=IF(ISNUMBER(%s),MAX(%s,GV_MR8_RES),GV_MR8_RES)" % (rr, rr), "calc", FMT_NUM)
    rcom = sh.kv("Commercial rate used (kg/person/day)", "=IF(ISNUMBER(%s),MAX(%s,GV_MR8_COM),GV_MR8_COM)" % (cr, cr), "calc", FMT_NUM)
    gen = sh.kv("Organic waste generated (kg/day)", '=IF(N(Occ_Res)+N(Occ_Com)>0,N(Occ_Res)*%s+IF(Mixed_Use="Yes",N(Occ_Com)*%s,0),"")' % (rres, rcom), "calc", FMT_NUM)
    cap = sh.kv("Organic waste treatment capacity installed (kg/day)", None, "in", FMT_NUM, key="mr8_cap")
    tp = sh.kv("Share of organic waste treated", '=IF(AND(ISNUMBER(%s),N(%s)>0),MIN(1,%s/%s),"")' % (gen, gen, cap, gen), "calc", FMT_PCT)
    add_name("MR8_Treat", sh.title, tp)
    ru = sh.kv("Output (manure / biogas) reused in-situ, donated or sold?", None, "in", dv="L_YesNo", key="mr8_reuse")
    sh.kv("Garden waste handling strategy documented?", None, "in", dv="L_YesNoNA", key="mr8_garden")
    result(sh, "MR_8", pts='=IF(%s="Yes",%s,0)' % (ru, ladder_pts(tp, "LAD_MR8_T", "LAD_MR8_P")), maxpts=3,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(AND(%s="Yes",%s>=INDEX(LAD_MR8_T,2)),"Compliant","Not compliant"))' % (tp, ru, tp), heading="3. Result")
    docs(sh, [
        ("Narrative on the organic waste treatment system; garden waste strategy", "Both"),
        ("Calculation of organic waste generated and treated (residential and commercial separately for mixed-use)", "Both"),
        ("Site plan showing the location of the system; manufacturer brochure; ventilation strategy if enclosed", "Both"),
        ("Purchase invoice / payment receipts and photographs of the installed system", "Certification"),
    ], "4. Documents to submit")
    return sh
