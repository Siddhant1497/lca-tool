"""Service Buildings (Pilot) stage 5: Building Materials and Resources; Health and Well-being credit tabs."""
from common import *
import lib
from lib import *

V = "[SVC Pilot]"
NEW_ONLY = '"N/A – new buildings only"'
EXIST_ONLY = '"N/A – existing buildings only"'
STREAMS = ["Concrete and masonry debris", "Steel and metal scrap", "Wood", "Glass", "Plastics and packaging", "Tiles and ceramics", "Other"]


def bmr():
    sh = new_credit("BMR MR1 & CR1-5", "BMR Mandatory Requirement 1 and Credits 1-5 – Waste Segregation; Procurement Policy (existing 1); Eco-labelled Products (3); Alternative Technologies and Materials (3); Alternate Wood (1); Construction Waste (1)",
                    "Credits 2-5 apply to new buildings; Credit 1 to existing buildings.", "BMR")
    requirement(sh, [
        "MR1: separate dry and wet bins on all floors and common areas, a central facility, and separate bins for plastic, batteries, e-waste, lamps and medical waste; Hazardous Waste Management Rules 2016. " + V,
        "CR1 (existing): green procurement policy covering recycled content, energy and water efficiency, refrigerants, low-toxicity materials, no single-use plastic and alternate wood, valid 3 years or more = 1. CR2 (new): eco-labelled products (GreenPro or other eco-labels) – 1 product = 1, 2 = 2, 3 = 3. " + V,
        "CR3 (new): alternative construction technologies (precast, GFRG, panel systems, filler slabs, other) = 2; alternative materials (GGBS, fly ash cement / concrete / blocks, fibre-reinforced concrete, slag sand, stabilised earth blocks, other) = 1. CR4 (new): salvaged, recycled / composite (no added urea formaldehyde), rapidly renewable or certified wood for at least 50% of wood cost = 1; exemplary more than 75%. CR5 (new): at least 75% of construction waste diverted = 1. " + V,
    ])
    f, l = yn(sh, ["Separate dry and wet bins on all floors and common areas", "Centralised facility accessible for hauling", "Separate bins: plastic, batteries, e-waste, lamps",
                   "Separate bins: medical waste (N/A if none)", "Hazardous Waste Management Rules 2016 followed"], "Requirement")
    result(sh, "BMR_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – BMR MR1")
    sh.section("2. BMR CR1 – Green Procurement Policy (existing buildings)")
    sh.kv("Policy covering the listed aspects?", None, "in", dv="L_YesNo", name="BMR1_Policy")
    sh.kv("Policy validity remaining (years)", None, "in", FMT_NUM, name="BMR1_Years")
    result(sh, "BMR_1", pts='=IF(AND(Is_Existing=1,BMR1_Policy="Yes",N(BMR1_Years)>=GV_BMR1_YEARS),1,0)', maxpts=1,
           stat='=IF(Is_Existing=0,%s,IF(BMR1_Policy="","Enter data",IF(R_BMR_1_PTS>0,"Compliant","Not compliant")))' % EXIST_ONLY, heading="Result – BMR CR1")
    sh.section("3. BMR CR2 – Eco-labelled Products (new buildings)")
    f2, l2 = grid(sh, ["Product (make and model)", "Application", "Eco-label (GreenPro / other)", "Certificate reference", "Counts?"], 8, [
        dict(kind="in"), dict(kind="in"), dict(kind="in"), dict(kind="in"),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IF(AND(B%d<>"",D%d<>""),1,0)' % (r, r)),
    ])
    sh.kv("Eco-labelled products counted", "=SUM(%s)" % colrng(sh, f2, l2, "F"), "calc", "0", name="BMR2_N")
    result(sh, "BMR_2", pts="=IF(Is_Existing=1,0,MIN(3,BMR2_N))", maxpts=3, stat='=IF(Is_Existing=1,%s,IF(BMR2_N=0,"Enter data","Compliant"))' % NEW_ONLY, heading="Result – BMR CR2")
    sh.section("4. BMR CR3 – Alternative Construction Technologies and Materials (new buildings)")
    sh.kv("Alternative construction technology used (describe in the narrative)?", None, "in", dv="L_YesNo", name="BMR3_Tech")
    sh.kv("Alternative construction material used?", None, "in", dv="L_YesNo", name="BMR3_Mat")
    result(sh, "BMR_3", pts='=IF(Is_Existing=1,0,IF(BMR3_Tech="Yes",GV_BMR3_TECH,0)+IF(BMR3_Mat="Yes",GV_BMR3_MAT,0))', maxpts=3,
           stat='=IF(Is_Existing=1,%s,IF(BMR3_Tech&BMR3_Mat="","Enter data",IF(R_BMR_3_PTS>0,"Compliant","Not compliant")))' % NEW_ONLY, heading="Result – BMR CR3")
    sh.section("5. BMR CR4 – Alternate Wood-based Materials (new buildings)")
    wt = sh.kv("Total cost of hard and composite wood, including furniture (Rs)", None, "in", FMT_RS)
    wa = sh.kv("Of which salvaged / recycled-composite / rapidly renewable / certified (Rs)", None, "in", FMT_RS)
    sh.kv("Alternate wood share", '=IF(N(%s)>0,N(%s)/%s,"")' % (wt, wa, wt), "res", FMT_PCT, name="BMR4_Pct")
    sh.kv("Exemplary performance eligible?", '=IF(AND(Is_Existing=0,N(BMR4_Pct)>GV_BMR4_EX),"Yes","No")', "calc", name="Ex_BMR4")
    result(sh, "BMR_4", pts="=IF(Is_Existing=1,0,IF(N(BMR4_Pct)>=GV_BMR4_WOOD,1,0))", maxpts=1,
           stat='=IF(Is_Existing=1,%s,IF(NOT(ISNUMBER(BMR4_Pct)),"Enter data",IF(R_BMR_4_PTS>0,"Compliant","Not compliant")))' % NEW_ONLY, heading="Result – BMR CR4")
    sh.section("6. BMR CR5 – Construction Waste (new buildings)")
    f3, l3 = grid(sh, ["Waste stream", "Generated (t or m3)", "Reused on site", "Sent for recycling", "Diverted"], len(STREAMS), [
        dict(kind="label", v=lambda r, i: STREAMS[i]), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: "=MIN(N(C%d),N(D%d)+N(E%d))" % (r, r, r)),
    ])
    sh.kv("Share diverted", '=IF(SUM(%s)>0,SUM(%s)/SUM(%s),"")' % (colrng(sh, f3, l3, "C"), colrng(sh, f3, l3, "F"), colrng(sh, f3, l3, "C")), "res", FMT_PCT, name="BMR5_Div")
    result(sh, "BMR_5", pts="=IF(Is_Existing=1,0,IF(N(BMR5_Div)>=GV_BMR5_DIV,1,0))", maxpts=1,
           stat='=IF(Is_Existing=1,%s,IF(NOT(ISNUMBER(BMR5_Div)),"Enter data",IF(R_BMR_5_PTS>0,"Compliant","Not compliant")))' % NEW_ONLY, heading="Result – BMR CR5")
    docs(sh, [("MR1: waste plan, bin layout and photographs", "Both"), ("CR1: procurement policy", "Both"), ("CR2: eco-label certificates and invoices", "Both"),
              ("CR3: drawings and specifications of the technologies and materials", "Both"), ("CR4: wood cost calculation with certificates and invoices", "Both"),
              ("CR5: construction waste log with recycler receipts", "Both")], "7. Documents to submit")
    return sh


def hwb_mr():
    sh = new_credit("HWB MR1-2 & CR1", "HWB Mandatory Requirements 1 and 2 and Credit 1 – Minimum Fresh Air Ventilation; No Smoking Premises; Daylighting (2)", "", "HWB")
    requirement(sh, [
        "MR1 Case A (mechanically ventilated): ASHRAE 62.1-2013 rates in all regularly occupied areas (spaces up to 50 m2 may use AC synced with inline fans; larger spaces need treated fresh air; unitary AC below 25% of regularly occupied area may use Case B). Case B (non-AC): openable area of at least 8% (spaces below 100 m2) or 12% (100 m2 and above) of carpet area, unobstructed for 2 m. " + V,
        "MR2: smoking prohibited (Ministry of Health & Family Welfare rules), with no-smoking signage at entries, common areas and parking. " + V,
        "CR1: regularly occupied area at 110-2,200 lux (clear sky, 21 September, 12 noon; or measured 9 am / 12 noon / 3 pm on a 10-foot grid): at least 75% = 1, 95% = 2. Each building independently. " + V,
    ])
    sh.section("2. HWB MR1 – from the Space Register")
    sh.kv("Mechanically ventilated regularly occupied area", "=SR_MV_Area", "calc", FMT_AREA)
    sh.kv("Naturally ventilated regularly occupied area", "=SR_NV_Area", "calc", FMT_AREA)
    sh.kv("Naturally ventilated area meeting the openable-area limit", "=SR_NVOK_Area", "calc", FMT_AREA)
    f, l = yn(sh, ["Fresh-air calculation to ASHRAE 62.1-2013 for mechanically ventilated spaces (N/A if none)", "Spaces above 50 m2 served with treated fresh air (N/A if none)"], "Case A check")
    mr = 'IF(RO_Area=0,"Enter data",IF(AND(OR(SR_MV_Area=0,{a}="Compliant"),SR_NV_Area-SR_NVOK_Area<=0.0001),"Compliant","Not compliant"))'.format(a=all_yes(rng(sh, f, l)))
    result(sh, "HWB_MR1", mr=mr, heading="Result – HWB MR1")
    sh.section("3. HWB MR2 – No Smoking Premises")
    f, l = yn(sh, ["Smoking prohibited on the premises", "No-smoking signage at entries, common areas, exterior areas and parking"], "Requirement")
    result(sh, "HWB_MR2", mr=all_yes(rng(sh, f, l)), heading="Result – HWB MR2")
    sh.section("4. HWB CR1 – Daylighting (from the Space Register)")
    sh.kv("Share used (lowest building, or aggregate per Project Inputs)", '=IF(IEQ_Basis="Whole project (aggregate)",IF(RO_Area>0,SR_UDI_Area/RO_Area,""),PB_UDI_MIN)', "res", FMT_PCT, name="HWB1_Pct")
    result(sh, "HWB_1", pts="=" + ladder_pts("HWB1_Pct", "LAD_HWB1_T", "LAD_HWB1_P"), maxpts=2, stat='=IF(NOT(ISNUMBER(HWB1_Pct)),"Enter data",IF(R_HWB_1_PTS>0,"Compliant","Not compliant"))', heading="Result – HWB CR1")
    docs(sh, [("MR1: fresh-air calculation or openable-area calculation by space; drawings", "Both"), ("MR2: no-smoking policy and signage photographs", "Both"),
              ("CR1: daylight simulation or measurement report by space", "Both")], "5. Documents to submit")
    return sh


def hwb26():
    sh = new_credit("HWB CR2-6", "HWB Credits 2-6 – Low-emitting Materials (1, new); Housekeeping Chemicals (1); Drinking Water (1); Eco-friendly Refrigerants (1, new); Universal Design (1)", "", "HWB")
    requirement(sh, [
        "CR2 (new): paints and coatings within the VOC limits on 95% of interior wall and ceiling area, and adhesives within the limits (HVAC duct insulation 350 g/L); a VOC budget may be used for small quantities. CR3: green housekeeping policy and plan, biodegradable / GreenPro / GS-37 chemicals, and an exhausted storage room (1 cfm/sq ft). CR4: water purifier meeting IS 10500-2012 for all occupants and visitors. " + V,
        "CR5 (new): HVAC refrigerants are HFC, or ODP 0 and GWP below 750 (units under 0.25 kg excluded). CR6: NBC 2016 universal design – preferred parking, easy access, non-slip ramps with handrails, braille / audio in lifts, uniform floor level, accessible restroom, adequate walkways, visual warning signage. " + V,
    ])
    sh.section("2. HWB CR2 – Low-emitting Materials (new buildings)")
    f, l = grid(sh, ["Product (make and model)", "Product type (VOC table)", "VOC (g/L, less water)", "Limit", "Within limit?", "Category"], 12, [
        dict(kind="in"), dict(kind="in", dv="VOC_NAME"), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IFERROR(INDEX(VOC_LIM,MATCH(C%d,VOC_NAME,0)),"")' % r),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(B%d="",NOT(ISNUMBER(D%d)),NOT(ISNUMBER(E%d))),"",IF(D%d<=E%d,"Yes","No"))' % (r, r, r, r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IFERROR(INDEX(VOC_CAT,MATCH(C%d,VOC_NAME,0)),"")' % r),
    ])
    sh.kv("Interior wall and ceiling area with compliant paints (share)", None, "in", FMT_PCT, name="HWB2_Paint")
    cat, okc = colrng(sh, f, l, "G"), colrng(sh, f, l, "F")
    ok = 'AND(COUNTIFS({c},"Paint",{o},"Yes")>0,COUNTIFS({c},"Paint",{o},"No")=0,N(HWB2_Paint)>=GV_HWB2_PAINT,COUNTIFS({c},"Adhesive",{o},"No")=0)'.format(c=cat, o=okc)
    result(sh, "HWB_2", pts="=IF(Is_Existing=1,0,IF(%s,1,0))" % ok, maxpts=1,
           stat='=IF(Is_Existing=1,%s,IF(COUNTA(%s)=0,"Enter data",IF(R_HWB_2_PTS>0,"Compliant","Not compliant")))' % (NEW_ONLY, colrng(sh, f, l, "B")), heading="Result – HWB CR2")
    sh.section("3. HWB CR3 – Eco-friendly Housekeeping Chemicals")
    f2, l2 = yn(sh, ["Green housekeeping policy and plan", "Biodegradable / GreenPro / GS-37 chemicals in regular use", "Chemical storage exhausted at 1 cfm/sq ft (ASHRAE 62.1-2013 Table 6.5)"], "Requirement")
    result(sh, "HWB_3", pts='=IF(%s="Compliant",1,0)' % all_yes(rng(sh, f2, l2)), maxpts=1, stat="=" + all_yes(rng(sh, f2, l2)), heading="Result – HWB CR3")
    sh.section("4. HWB CR4 – Access to Quality Drinking Water")
    sh.kv("Water purifier serving all occupants and visitors, tested to IS 10500-2012?", None, "in", dv="L_YesNo", name="HWB4_OK")
    result(sh, "HWB_4", pts='=IF(HWB4_OK="Yes",1,0)', maxpts=1, stat='=IF(HWB4_OK="","Enter data",IF(R_HWB_4_PTS>0,"Compliant","Not compliant"))', heading="Result – HWB CR4")
    sh.section("5. HWB CR5 – Eco-friendly Refrigerants (new buildings)")
    f3, l3 = grid(sh, ["Equipment", "Refrigerant", "Charge per unit (kg)", "HFC?", "ODP", "GWP", "Complies?"], 8, [
        dict(kind="in"), dict(kind="in"), dict(kind="in", fmt="0.00"), dict(kind="in", align="center", dv="L_YesNo"), dict(kind="in", fmt="0.000"), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(B%d="","",IF(N(D%d)<GV_HWB5_SMALL,"Excluded (small)",IF(OR(E%d="Yes",AND(ISNUMBER(F%d),F%d=0,ISNUMBER(G%d),G%d<GV_HWB5_GWP)),"Yes","No")))' % (r, r, r, r, r, r, r)),
    ])
    rr = colrng(sh, f3, l3, "H")
    result(sh, "HWB_5", pts='=IF(Is_Existing=1,0,IF(AND(COUNTIF(%s,"Yes")>0,COUNTIF(%s,"No")=0),1,0))' % (rr, rr), maxpts=1,
           stat='=IF(Is_Existing=1,%s,IF(COUNTA(%s)=0,"Enter data",IF(R_HWB_5_PTS>0,"Compliant","Not compliant")))' % (NEW_ONLY, colrng(sh, f3, l3, "B")), heading="Result – HWB CR5")
    sh.section("6. HWB CR6 – Universal Design")
    f4, l4 = yn(sh, ["Preferred car park space near the entrance / lift lobby", "Easy access to the main entrance", "Non-slip ramp with handrails (N/A if no level change)", "Braille and audio in lifts (N/A if no lift)",
                     "Uniform floor level in common and exterior areas", "Accessible restroom in common areas", "Adequate walkway width in exterior areas", "Visual warning signage"], "Provision (NBC 2016)")
    result(sh, "HWB_6", pts='=IF(%s="Compliant",1,0)' % all_yes(rng(sh, f4, l4)), maxpts=1, stat="=" + all_yes(rng(sh, f4, l4)), heading="Result – HWB CR6")
    docs(sh, [("CR2: VOC data sheets; painted area calculation", "Both"), ("CR3: policy, plan, chemical list and exhaust details", "Both"), ("CR4: purifier specification and IS 10500 test report", "Both"),
              ("CR5: HVAC schedule with refrigerant data", "Both"), ("CR6: drawings and photographs of each provision", "Both")], "7. Documents to submit")
    return sh
