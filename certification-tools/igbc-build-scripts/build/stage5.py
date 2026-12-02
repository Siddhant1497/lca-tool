"""Stage 5: Energy Efficiency credit tabs."""
from common import *
import lib
from lib import *

WALL_LIMIT = ('IF(Climate_Zone="Composite",GV_EE_WALL_COMP,IF(Climate_Zone="Hot-Dry",GV_EE_WALL_HOTDRY,IF(Climate_Zone="Warm-Humid",GV_EE_WALL_WARMHUMID,'
              'IF(Climate_Zone="Temperate",GV_EE_WALL_TEMPERATE,IF(Climate_Zone="Cold",GV_EE_WALL_COLD,"")))))')
ROOF_LIMIT = 'IF(Climate_Zone="Cold",GV_EE_ROOF_U_COLD,GV_EE_ROOF_U)'


def ee_mr1():
    sh = new_credit("EE MR1", "EE Mandatory Requirement 1 – HCFC-Free Equipment",
                    "Required. Mark each measure Yes / No / N/A.", "EE")
    requirement(sh, [
        "Zero use of HCFC refrigerants in HVAC equipment and unitary air-conditioners installed in the building(s). [Base]",
        "Use halon-free fire suppression equipment. [Base]",
        "Tenant guidelines (draft at precertification, final at certification) must state the use of HCFC-free refrigerants and halon-free fire suppression. [Base; SOP Nov 2025]",
    ])
    sh.section("2. Checklist")
    f, l = yn(sh, ["All HVAC and unitary air-conditioners in developer scope use HCFC-free refrigerant (state the refrigerant)", "Fire suppression equipment is halon-free",
                   "Declaration letter signed by owner / developer listing HVAC and fire suppression systems with refrigerant type",
                   "Tenant guidelines mandating HCFC-free refrigerants and halon-free fire suppression", "List of HVAC systems with make and model and manufacturer cut-sheet showing refrigerant"], "Measure")
    result(sh, "EE_MR1", stat=all_yes(rng(sh, f, l)), mr=all_yes(rng(sh, f, l)), heading="3. Result")
    docs(sh, [
        ("Declaration letter signed by owner / developer with HVAC and fire suppression details and refrigerant", "Both"),
        ("Copy of draft (precertification) / final (certification) tenant guidelines", "Both"),
        ("List of HVAC systems with make and model; manufacturer cut-sheet showing refrigerant", "Both"),
        ("Purchase invoices and photographs of installed equipment", "Certification"),
    ], "4. Documents to submit")
    return sh


def ee_main():
    sh = new_credit("EE MR2 & CR1", "EE Mandatory Requirement 2 and Credit 1 – Minimum and Enhanced Energy Performance (10 points)",
                    "Choose the prescriptive or the simulation approach. Mixed-use projects must use the simulation approach and add residential and commercial savings together.", "EE")
    sh.ws.column_dimensions["B"].width = 50
    requirement(sh, [
        "Prescriptive mandatory: glazing U-value 5.7 W/m2K or less; equivalent SHGC 0.5 or less; roof U-value 1.5 or less; wall U-value 1.8 (Composite, Hot-Dry), 2.0 (Warm-Humid), 2.2 (Temperate); RETV calculation submitted; lighting power density at or below baseline for interior, exterior, common and parking areas (developer scope); unitary AC at least BEE 3-star, centralised AC at ECBC 2017 baseline (applies only if 25% or more of regularly occupied spaces are air-conditioned). [Base; 1st Addendum 2021; Clarification Nov 2025]",
        "Projects with standard monolithic (Mivan / RCC wall) construction have wall U-value above 2.8 W/m2K and must use the simulation approach. [Clarification Nov 2025; SOP]",
        "Weighted-average RETV for several buildings: RETV(avg) = sum(RETV x envelope area) / total envelope area (ENS 2021 section 6.4.2). Use the IGBC RETV template for each tower. [Clarification Nov 2025]",
        "Prescriptive credit (max 10): envelope up to 7 points (RETV 15 / 14.5 / 14 / 13.5 / 13 W/m2 = 1 to 5 points; roof U 1.2 = 1 point, 1.0 = 2 points); lighting 2 points (25% / 30% below baseline); air-conditioning 2 points (unitary BEE 4-star = 1, BEE 5-star or inverter = 2; centralised 10% / 20% better than baseline); lighting controls 1 point; space heating 1 point (only if HDD18 above 150). [Base]",
        "Simulation credit: energy cost saving of 2.5% = 1 point up to 25% = 10 points. Simulation mandatory: at least 1% overall saving over the base case. Baseline per Annexure 6 (average of the building rotated 0, 90, 180 and 270 degrees). [Base; Annexure 6; SOP Nov 2025]",
        "On-site renewable generation may be subtracted from the proposed case. Alternate hot water systems are not modelled (EE CR2). Note: Annexure 6 says renewable energy should not be modelled; the Nov 2025 clarification and SOP allow the offset and are newer. [Clarification Nov 2025; SOP]",
        "Mixed-use: simulate residential and commercial separately; commercial follows IGBC New Buildings V3.0 EE MR1 baselines, residential follows Green Homes baselines; the cumulative saving is evaluated. [Mixed-use Addendum Jun 2025]",
        "Exemplary: prescriptive RETV 12.0 W/m2, roof U 0.8, 40% LPD saving; or simulation 30% improvement. [Base]",
    ])
    sh.section("2. Approach")
    ch = sh.kv("Approach chosen by the project", None, "in", dv="L_Approach", key="ee_approach")
    ap = sh.kv("Approach applied", '=IF(Mixed_Use="Yes","Simulation",IF(%s="","",%s))' % (ch, ch), "calc", name="EE_Approach",
               note="Mixed-use projects are forced to the simulation approach.")
    sh.kv("Climate zone", "=Climate_Zone", "calc")
    sh.kv("Wall U-value limit for the zone (W/m2K)", "=" + WALL_LIMIT, "calc", FMT_NUM)
    sh.kv("Roof U-value limit for the zone (W/m2K)", "=" + ROOF_LIMIT, "calc", FMT_NUM)

    # ----- Prescriptive -----
    sh.section("3. Prescriptive approach")
    sh.sub("3.1 Building envelope – one row per building / typology")
    sh.header(["Building / typology", "Glazing U (W/m2K)", "Equivalent SHGC", "Wall U (W/m2K)", "Roof U (W/m2K)", "RETV (W/m2)", "Envelope area (m2)", "U-value and SHGC checks"])
    f = sh.r
    for i in range(10):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        for c, fm in zip("CDEFGH", [FMT_NUM, FMT_NUM, FMT_NUM, FMT_NUM, FMT_NUM, FMT_AREA]):
            sh.cell("%s%d" % (c, r), None, "in", fm, align="center")
        sh.cell("I%d" % r, '=IF(COUNT(C%d:F%d)<4,"",IF(AND(C%d<=GV_EE_GLASS_U,D%d<=GV_EE_SHGC,E%d<=%s,F%d<=%s),"Meets","Not compliant"))' % (r, r, r, r, r, WALL_LIMIT, r, ROOF_LIMIT), "calc", align="center")
        sh.r += 1
    l = sh.r - 1
    sh.cf_status("I%d:I%d" % (f, l))
    rt = sh.kv("Weighted-average RETV (W/m2)", '=IF(SUM(H%d:H%d)>0,SUMPRODUCT(G%d:G%d,H%d:H%d)/SUM(H%d:H%d),"")' % (f, l, f, l, f, l, f, l), "calc", FMT_NUM,
               note="Per Clarification Nov 2025. Calculate each tower in the IGBC RETV template, then enter its result here.")
    add_name("EE_RETV", sh.title, rt)
    ru = sh.kv("Highest roof U-value (W/m2K)", '=IF(COUNT(F%d:F%d)=0,"",MAX(F%d:F%d))' % (f, l, f, l), "calc", FMT_NUM)
    nb = sh.kv("Buildings entered", "=COUNT(C%d:C%d)" % (f, l), "calc", FMT_INT)
    bad = sh.kv("Buildings failing U-value / SHGC checks", '=COUNTIF(I%d:I%d,"Not compliant")' % (f, l), "calc", FMT_INT)
    env_mr = sh.kv("Envelope mandatory", '=IF(%s=0,"Enter data",IF(AND(%s=0,ISNUMBER(%s)),IF(%s<=GV_EE_RETV_MAX,"Compliant","Not compliant"),"Not compliant"))' % (nb, bad, rt, rt), "calc")
    sh.cf_status(env_mr)
    sh.blank()
    sh.sub("3.2 Lighting power density (developer / owner scope only)")
    sh.header(["Area", "Area (m2)", "Baseline LPD (W/m2)", "Proposed connected load (W)", "Proposed LPD (W/m2)", "Reduction from baseline", "At or below baseline?"])
    areas = [("Interior – dwelling units", "Area_DU_Int", "GV_EE_LPD_RES"), ("Interior – non-residential", "Area_NonRes_Int", "GV_EE_LPD_NONRES"),
             ("Exterior", "Area_Ext", "GV_EE_LPD_EXT"), ("Common areas (excluding parking)", "Area_Common", "GV_EE_LPD_COMMON"), ("Parking", "Area_Parking", "GV_EE_LPD_PARK")]
    fl = sh.r
    for lab, nm, gvn in areas:
        r = sh.r
        sh.cell("B%d" % r, lab, border=True)
        sh.cell("C%d" % r, "=N(%s)" % nm, "calc", FMT_AREA, align="center")
        sh.cell("D%d" % r, "=%s" % gvn, "calc", FMT_NUM, align="center")
        sh.cell("E%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("F%d" % r, '=IF(AND(C%d>0,ISNUMBER(E%d)),E%d/C%d,"")' % (r, r, r, r), "calc", "0.00", align="center")
        sh.cell("G%d" % r, '=IF(ISNUMBER(F%d),1-F%d/D%d,"")' % (r, r, r), "calc", FMT_PCT, align="center")
        sh.cell("H%d" % r, '=IF(C%d>0,IF(ISNUMBER(F%d),IF(F%d<=D%d,"Meets","Not compliant"),"Enter data"),"N/A")' % (r, r, r, r), "calc", align="center")
        sh.r += 1
    ll = sh.r - 1
    sh.cf_status("H%d:H%d" % (fl, ll))
    lmr = sh.kv("Lighting mandatory", '=IF(COUNTIF(H%d:H%d,"Enter data")>0,"Enter data",IF(COUNTIF(H%d:H%d,"Not compliant")>0,"Not compliant",IF(COUNTIF(H%d:H%d,"Meets")=0,"N/A","Compliant")))' % (fl, ll, fl, ll, fl, ll), "calc")
    sh.cf_status(lmr)
    lred = sh.kv("Lowest reduction across areas in scope", '=IF(COUNT(G%d:G%d)=0,"",MIN(G%d:G%d))' % (fl, ll, fl, ll), "calc", FMT_PCT, name="EE1_LPDRed")
    lpts = sh.kv("Lighting credit points", "=" + ladder_pts(lred, "LAD_EE_LPD_T", "LAD_EE_LPD_P"), "calc", "0", name="EE1_LPDPts")
    sh.blank()
    sh.sub("3.3 Air-conditioning")
    acs = sh.kv("Share of regularly occupied spaces that are air-conditioned (excl. kitchen, bathroom)", None, "in", FMT_PCT, key="ee_acshare")
    act = sh.kv("AC system type", None, "in", dv="L_ACType", key="ee_actype")
    star = sh.kv("Unitary AC: BEE star rating", None, "in", dv="L_Stars", key="ee_star")
    imp = sh.kv("Centralised AC: efficiency improvement over ECBC 2017 baseline", None, "in", FMT_PCT, key="ee_acimp", note="0% = meets baseline.")
    apl = sh.kv("AC rules applicable?", '=IF(ISNUMBER(%s),IF(%s>=GV_EE_AC_APPL,"Yes","No"),"")' % (acs, acs), "calc")
    acm = sh.kv("AC mandatory", '=IF(%s="","Enter data",IF(%s="No","N/A",IF(%s="Unitary",IF(%s="","Enter data",IF(VALUE(LEFT(%s&"",1))>=GV_EE_AC_MIN_STAR,"Compliant","Not compliant")),IF(%s="Centralised",IF(ISNUMBER(%s),IF(%s>=0,"Compliant","Not compliant"),"Enter data"),"Enter data"))))' % (apl, apl, act, star, star, act, imp, imp), "calc")
    sh.cf_status(acm)
    acp = sh.kv("AC credit points (maximum 2)", '=IF(%s<>"Yes",0,IF(%s="Unitary",IF(LEFT(%s&"",1)="4",1,IF(LEFT(%s&"",1)="5",2,0)),IF(%s="Centralised",%s,0)))' % (apl, act, star, star, act, ladder_pts(imp, "LAD_EE_CENT_T", "LAD_EE_CENT_P")), "calc", "0")
    sh.blank()
    sh.sub("3.4 Other prescriptive measures")
    lc = sh.kv("Lighting controls (daylight sensor, occupancy sensor or timer) on non-emergency exterior and common lighting?", None, "in", dv="L_YesNo", key="ee_lc")
    sheat = sh.kv("Space heating meets requirement (unitary heat pump per ECBC, or non-electric at least 70% efficient)?", None, "in", dv="L_YesNoNA", key="ee_heat",
                  note="Counts only where HDD18 is above 150 (Project Inputs).")
    sh.blank()
    sh.sub("3.5 Prescriptive result")
    rpts = sh.kv("Envelope points – RETV (maximum 5)", '=IF(ISNUMBER(%s),MIN(5,COUNTIF(LAD_EE_RETV_T,">="&%s)),0)' % (rt, rt), "calc", "0")
    roofp = sh.kv("Envelope points – roof U-value (maximum 2)", '=IF(ISNUMBER(%s),MIN(2,COUNTIF(LAD_EE_ROOF_T,">="&%s)),0)' % (ru, ru), "calc", "0")
    hp = sh.kv("Space heating point", '=IF(AND(HDD_Over150="Yes",%s="Yes"),1,0)' % sheat, "calc", "0")
    cp = sh.kv("Lighting controls point", '=IF(%s="Yes",1,0)' % lc, "calc", "0")
    ptot = sh.kv("Prescriptive credit points before mandatory check (cap 10)", "=MIN(10,%s+%s+%s+%s+%s+%s)" % (rpts, roofp, lpts, acp, cp, hp), "calc", "0")
    pmr = sh.kv("Prescriptive mandatory status", '=IF(%s="Enter data","Enter data",IF(OR(%s="Not compliant",%s="Not compliant",%s="Not compliant"),"Not compliant",IF(OR(%s="Enter data",%s="Enter data"),"Enter data","Compliant")))' % (env_mr, env_mr, lmr, acm, lmr, acm), "calc")
    sh.cf_status(pmr)
    pex = sh.kv("Prescriptive exemplary eligible?", '=IF(AND(ISNUMBER(%s),ISNUMBER(%s),ISNUMBER(%s)),IF(AND(%s<=GV_EE_EX_RETV,%s<=GV_EE_EX_ROOF,%s>=GV_EE_EX_LPD),"Yes","No"),"")' % (rt, ru, lred, rt, ru, lred), "calc")

    # ----- Simulation -----
    sh.section("4. Simulation approach")
    sh.text(["Enter annual energy use (kWh) from the simulation report. The baseline is the average of four orientations (0, 90, 180, 270 degrees). One row per typology or use; for mixed-use use at least one residential and one commercial row."], bullet=False, italic=True)
    sh.header(["Typology / use", "Baseline 0 deg (kWh)", "Baseline 90 deg (kWh)", "Baseline 180 deg (kWh)", "Baseline 270 deg (kWh)", "Baseline average (kWh)", "Tariff (Rs/kWh)", "Proposed energy (kWh)"])
    fs = sh.r
    for i in range(4):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        for c in "CDEF":
            sh.cell("%s%d" % (c, r), None, "in", FMT_INT, align="center")
        sh.cell("G%d" % r, '=IF(COUNT(C%d:F%d)=0,IF(B%d="","",IFERROR(INDEX(IMPH_BAVG,MATCH(B%d,IMPH_TYP,0)),"")),AVERAGE(C%d:F%d))' % (r, r, r, r, r, r), "calc", FMT_INT, align="center")
        sh.cell("J%d" % r, '=IF(ISNUMBER(I%d),I%d,IF(B%d="","",IFERROR(INDEX(IMPH_PROP,MATCH(B%d,IMPH_TYP,0)),"")))' % (r, r, r, r), "calc", FMT_INT, align="center")
        sh.cell("H%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("I%d" % r, None, "in", FMT_INT, align="left")
        sh.r += 1
    ls_ = sh.r - 1
    sh.cell("I%d" % (fs - 1), "Proposed energy (kWh)", "hdr", align="center")
    sh.cell("H%d" % (fs - 1), "Tariff (Rs/kWh)", "hdr", align="center")
    sh.cell("G%d" % (fs - 1), "Baseline average (kWh)", "hdr", align="center")
    sh.cell("J%d" % (fs - 1), "Proposed used (typed or imported)", "hdr", align="center")
    sh.ws.column_dimensions["J"].width = 14
    sh.blank()
    sh.header(["Typology / use", "Baseline cost (Rs)", "On-site renewable offset (kWh)", "Proposed cost after offset (Rs)", "Saving", "Meets 1% minimum?"])
    fc = sh.r
    for i in range(4):
        r = sh.r
        rs = fs + i
        sh.cell("B%d" % r, '=IF(B%d="","",B%d)' % (rs, rs), "calc")
        sh.cell("C%d" % r, '=IF(AND(ISNUMBER(G%d),ISNUMBER(H%d)),G%d*H%d,"")' % (rs, rs, rs, rs), "calc", FMT_RS, align="center")
        sh.cell("D%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("E%d" % r, '=IF(AND(ISNUMBER(J%d),ISNUMBER(H%d)),MAX(0,J%d-N(D%d))*H%d,"")' % (rs, rs, rs, r, rs), "calc", FMT_RS, align="center")
        sh.cell("F%d" % r, '=IF(AND(ISNUMBER(C%d),ISNUMBER(E%d),N(C%d)>0),1-E%d/C%d,"")' % (r, r, r, r, r), "calc", FMT_PCT, align="center")
        sh.cell("G%d" % r, '=IF(ISNUMBER(F%d),IF(F%d>=GV_EE_SIM_MR,"Yes","No"),"")' % (r, r), "calc", align="center")
        sh.r += 1
    lc_ = sh.r - 1
    ov = sh.kv("Overall energy cost saving (all rows)", '=IF(SUM(C%d:C%d)>0,1-SUM(E%d:E%d)/SUM(C%d:C%d),"")' % (fc, lc_, fc, lc_, fc, lc_), "res", FMT_PCT, name="EE_SimSaving", bold=True)
    sh.kv("Total on-site renewable generation offset (kWh)", "=SUM(D%d:D%d)" % (fc, lc_), "calc", FMT_INT, note="Keep consistent with EE CR3 and the narrative; avoid double counting.")
    smr = sh.kv("Simulation mandatory status", '=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s<GV_EE_SIM_MR,"Not compliant",IF(AND(Mixed_Use<>"Yes",COUNTIF(G%d:G%d,"No")>0),"Not compliant – a typology is below 1%%","Compliant")))' % (ov, ov, fc, lc_), "calc")
    sh.cf_status(smr)
    spts = sh.kv("Simulation credit points (maximum 10)", '=IF(LEFT(%s,9)="Compliant",%s,0)' % (smr, ladder_pts(ov, "LAD_EE_SIM_T", "LAD_EE_SIM_P")), "calc", "0")
    sex = sh.kv("Simulation exemplary eligible?", '=IF(ISNUMBER(%s),IF(%s>=GV_EE_EX_SIM,"Yes","No"),"")' % (ov, ov), "calc")
    sh.kv("Exemplary performance eligible (applied approach)", '=IF(%s="Simulation",%s,IF(%s="Prescriptive",%s,""))' % (ap, sex, ap, pex), "calc", name="Ex_EE1")

    # ----- Result -----
    mr = '=IF(%s="","Enter data – choose an approach",IF(%s="Simulation",%s,IF(Mixed_Use="Yes","Not compliant – mixed-use needs simulation",%s)))' % (ap, ap, smr, pmr)
    pts = '=IF(%s="Simulation",%s,IF(AND(%s="Prescriptive",%s="Compliant"),%s,0))' % (ap, spts, ap, pmr, ptot)
    result(sh, "EE_1", pts=pts, mr=mr, maxpts=10, stat='=IF(%s="","Enter data",IF(LEFT(R_EE_1_MR,9)<>"Compliant","Not compliant",IF(R_EE_1_PTS>0,"Compliant","Compliant – mandatory only")))' % ap, heading="5. Result")
    docs(sh, [
        ("Narrative stating the climate zone and the list of Energy Conservation Measures (ECMs)", "Both"),
        ("Comparison of baseline and proposed parameters (envelope, roof, LPD, air-conditioning)", "Both"),
        ("Prescriptive: RETV calculation for every building (IGBC RETV template) and weighted-average RETV", "Both"),
        ("Glazing details with manufacturers, SHGC, U-value, VLT and window-to-wall ratio for each building", "Both"),
        ("Wall and roof construction details with overall U-values; sectional drawings", "Both"),
        ("LPD calculations for interior, exterior, common and parking areas in developer scope (Excel); lighting layouts", "Both"),
        ("Air-conditioning details with COP / EER or BEE star rating, make and model", "Both"),
        ("Simulation: detailed energy simulation report as per Annexure 6 (or complete model files for customisable tools)", "Both"),
        ("Mixed-use: separate residential and commercial simulations and cumulative saving", "Both"),
        ("Manufacturer brochures / cut-sheets for glazing, insulation, lighting, air-conditioning; tax invoices; geotagged photographs of wall and roof construction", "Certification"),
    ], "6. Documents to submit")
    return sh


def ee2():
    sh = new_credit("EE CR2", "EE Credit 2 – Alternate Water Heating Systems (3 points)",
                    "Share of hot-water demand met by solar, heat pump (COP 3.2 or more) or natural gas / LPG.", "EE")
    requirement(sh, [
        "Provide any one or a combination of natural gas / LPG, heat pump with COP of at least 3.2, or solar water heating for at least 50% of hot-water requirement. 50% = 1 point, 75% = 2, 95% = 3. [Base]",
        "Hot-water demand for domestic use: 20 litres per person per day at 35-40 deg C. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    oc = sh.kv("Residential occupants", "=Occ_Res", "calc", FMT_INT)
    ex = sh.kv("Additional hot-water demand, for example clubhouse (L/day)", None, "in", FMT_INT, key="ee2_extra")
    dm = sh.kv("Hot-water demand (L/day)", "=N(%s)*GV_EE2_LPD+N(%s)" % (oc, ex), "calc", FMT_INT)
    sh.header(["System", "Type", "Capacity (L/day)", "COP (heat pump)", "Counted capacity (L/day)"])
    f = sh.r
    for i in range(6):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.cell("D%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("E%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("F%d" % r, '=IF(C%d="Heat pump",IF(N(E%d)>=GV_EE2_COP,N(D%d),0),IF(C%d="","",N(D%d)))' % (r, r, r, r, r), "calc", FMT_INT, align="center")
        sh.r += 1
    l = sh.r - 1
    sh.dv_list("C%d:C%d" % (f, l), "L_WHSys")
    cap = sh.kv("Total counted capacity (L/day)", "=SUM(F%d:F%d)" % (f, l), "calc", FMT_INT)
    pc = sh.kv("Share of hot-water demand met", '=IF(%s>0,MIN(1,%s/%s),"")' % (dm, cap, dm), "calc", FMT_PCT, name="EE2_Pct")
    result(sh, "EE_2", pts="=" + ladder_pts(pc, "LAD_EE2_T", "LAD_EE2_P"), maxpts=3,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=INDEX(LAD_EE2_T,2),"Compliant","Not compliant"))' % (pc, pc), heading="3. Result")
    docs(sh, [
        ("Narrative on the alternate water heating systems with make, model and specifications", "Both"),
        ("Calculation of total hot-water requirement (L/day) and capacity of the alternate systems", "Both"),
        ("Drawings showing system locations; technical details", "Both"),
        ("Purchase invoices, photographs and schematic of the hot-water plumbing", "Certification"),
    ], "4. Documents to submit")
    return sh


def ee3():
    sh = new_credit("EE CR3", "EE Credit 3 – On-site Renewable Energy for Common Area Lighting (4 points)",
                    "Renewable generation as a share of annual common area lighting energy.", "EE")
    requirement(sh, [
        "Renewable energy systems for at least 25% of annual common area lighting requirement. 25% = 1 point, 50% = 2, 75% = 3, 95% = 4. [Base]",
        "Common area lighting includes corridors, basements, parking, clubhouse, landscaping and other common areas under developer scope. Solar hot water cannot count as power generation. [Base]",
        "Generation should follow the NREL-based estimate and stay consistent with EE MR2. [SOP Nov 2025]",
    ])
    sh.section("2. Inputs and calculation")
    ld = sh.kv("Common area lighting connected load (kW)", None, "in", FMT_NUM, key="ee3_load")
    hr = sh.kv("Annual operating hours", None, "in", FMT_INT, key="ee3_hours")
    dr = sh.kv("Or enter annual common lighting energy directly (kWh)", None, "in", FMT_INT, key="ee3_direct")
    an = sh.kv("Annual common area lighting energy (kWh)", '=IF(ISNUMBER(%s),%s,IF(AND(ISNUMBER(%s),ISNUMBER(%s)),%s*%s,""))' % (dr, dr, ld, hr, ld, hr), "calc", FMT_INT)
    pv = sh.kv("PV capacity (kWp)", None, "in", FMT_NUM, key="ee3_kwp")
    yl = sh.kv("Specific yield (kWh per kWp per year)", None, "in", FMT_INT, key="ee3_yield", note="From NREL PVWatts or the feasibility report.")
    gd = sh.kv("Or enter annual generation directly (kWh)", None, "in", FMT_INT, key="ee3_gen")
    ge = sh.kv("Annual renewable generation (kWh)", '=IF(ISNUMBER(%s),%s,IF(AND(ISNUMBER(%s),ISNUMBER(%s)),%s*%s,""))' % (gd, gd, pv, yl, pv, yl), "calc", FMT_INT)
    pc = sh.kv("Renewable share of common area lighting energy", '=IF(AND(ISNUMBER(%s),ISNUMBER(%s),N(%s)>0),%s/%s,"")' % (an, ge, an, ge, an), "calc", FMT_PCT, name="EE3_Pct")
    sh.kv("Roof area available for PV (m2)", None, "in", FMT_AREA, key="ee3_roof", note="For the roof layout drawing.")
    result(sh, "EE_3", pts="=" + ladder_pts(pc, "LAD_EE3_T", "LAD_EE3_P"), maxpts=4,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=INDEX(LAD_EE3_T,2),"Compliant","Not compliant"))' % (pc, pc), heading="3. Result")
    docs(sh, [
        ("Narrative on the renewable energy systems with manufacturer details", "Both"),
        ("Calculations: annual energy use (kWh), system capacity (kW) and generation (kWh), in line with the NREL report and EE MR2", "Both"),
        ("Drawing showing system location with roof area details; feasibility study report", "Both"),
        ("Technical details, purchase invoices and photographs of the installed system", "Certification"),
    ], "4. Documents to submit")
    return sh


def ee4():
    sh = new_credit("EE CR4", "EE Credit 4 – Energy Efficiency in Common Area Equipment (1 point)",
                    "Any two of three measures.", "EE")
    requirement(sh, [
        "Pumps: BEE 4-star rated, or at least 70% efficiency for pumps above 3 HP and ISI-certified pumps for others. [Base]",
        "Motors: BEE 4-star rated or IE3 international efficiency class; or at least 85% efficiency for motors above 3 HP and ISI-certified motors for others. [Base; 1st Addendum 2021]",
        "Efficient vertical transport: regenerative lifts, double-deck elevators, gearless traction elevators or machine-room-less traction elevators. [Base]",
    ])
    sh.section("2. Checklist")
    f, l = yn(sh, ["Pumps: BEE 4-star (or >70% efficiency above 3 HP, ISI-certified below)", "Motors: BEE 4-star or IE3 (or >85% efficiency above 3 HP, ISI-certified below)",
                   "Lifts: regenerative, double-deck, gearless traction or machine-room-less traction"], "Measure", opts="L_YesNo")
    cnt = sh.kv("Measures provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", FMT_INT)
    result(sh, "EE_4", pts="=IF(%s>=GV_EE4_MIN,1,0)" % cnt, maxpts=1,
           stat='=IF(COUNTBLANK(%s)=ROWS(%s),"Enter data",IF(%s>=GV_EE4_MIN,"Compliant","Not compliant"))' % (rng(sh, f, l), rng(sh, f, l), cnt), heading="3. Result")
    docs(sh, [
        ("List of energy-efficient equipment with efficiency parameters; narrative on efficient vertical systems", "Both"),
        ("Manufacturer cut-sheets / brochures of pumps, motors and lifts", "Both"),
        ("Purchase invoices and photographs of installed equipment", "Certification"),
    ], "4. Documents to submit")
    return sh


def ee5():
    sh = new_credit("EE CR5", "EE Credit 5 – Integrated Energy Monitoring System (2 points)",
                    "Choose Case A (energy meters) or Case B (building management system); the better case counts.", "EE")
    requirement(sh, [
        "Case A: energy meters for any four of the listed items = 1 point; eight = 2 points (maximum 2). [Base]",
        "Case B: building management system integrating the listed systems; every two measures = 1 point, maximum 2. [Base]",
    ])
    sh.section("2. Checklists")
    sh.sub("2.1 Case A – energy meters")
    fa, la = yn(sh, ["Common area lighting", "Exterior area lighting", "Lifts", "STP", "Pumps and motors", "Clubhouse", "DG set", "Renewable energy generation",
                     "Air-conditioning", "Treated wastewater pumping", "Power backup systems", "Any other energy-consuming equipment or system"], "Meter", opts="L_YesNo")
    ca = sh.kv("Meters provided", '=COUNTIF(%s,"Yes")' % rng(sh, fa, la), "calc", FMT_INT)
    pa = sh.kv("Case A points", "=MIN(2,INT(%s/GV_EE5_A_PER_PT))" % ca, "calc", "0")
    sh.blank()
    sh.sub("2.2 Case B – building management system")
    fb, lb = yn(sh, ["Air-conditioning management system", "Lighting management system", "Elevator management system", "Renewable energy management system", "CCTV",
                     "Overhead water level indicators", "Water metering (dwelling-unit level)"], "BMS-integrated measure", opts="L_YesNo")
    cb = sh.kv("Measures integrated", '=COUNTIF(%s,"Yes")' % rng(sh, fb, lb), "calc", FMT_INT)
    pb = sh.kv("Case B points", "=MIN(2,INT(%s/GV_EE5_B_PER_PT))" % cb, "calc", "0")
    result(sh, "EE_5", pts="=MAX(%s,%s)" % (pa, pb), maxpts=2,
           stat='=IF(AND(COUNTBLANK(%s)=ROWS(%s),COUNTBLANK(%s)=ROWS(%s)),"Enter data",IF(MAX(%s,%s)>0,"Compliant","Not compliant"))' % (rng(sh, fa, la), rng(sh, fa, la), rng(sh, fb, lb), rng(sh, fb, lb), pa, pb), heading="3. Result")
    docs(sh, [
        ("Narrative listing the energy meters or the BMS", "Both"),
        ("Single-line diagram of the metering system or BMS", "Both"),
        ("Purchase invoices, manufacturer cut-sheets and photographs with proper signage", "Certification"),
    ], "4. Documents to submit")
    return sh
