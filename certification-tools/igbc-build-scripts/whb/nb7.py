"""LPW V1.0 stage 7: Resource Management; Health and Well-being credit tabs."""
from common import *
import lib
from lib import *
from whmax import mx, cap, na, stat

V = "[LPW V1.0]"
STREAMS = ["Concrete and masonry debris", "Steel and metal scrap", "Wood", "Glass", "Plastics and packaging", "Tiles and ceramics", "Gypsum / plaster", "Other"]


def rm_waste():
    sh = new_credit("RM MR1 & CR4", "RM Mandatory Requirement 1 and Credit 4 – Segregation of Waste; Organic Waste Management, Post-occupancy (3; fit-outs 2)", "", "RM")
    requirement(sh, [
        "MR1: separate dry and wet bins (owner-occupied: all floors and common areas; tenant-occupied: common areas, wet waste from all warehouses; fit-outs: dry, wet and hazardous waste from the warehouse), a centralised facility with bins for plastic, batteries, e-waste, lamps and medical waste, handed to authorised vendors; Hazardous Waste Management Rules 2016. " + V,
        "CR4: on-site treatment of organic waste – parks and warehouses: food waste at least 50% = 1, more than 95% = 2; garden waste more than 25% = 1. Fit-outs: food waste more than 50% = 1, more than 95% = 2. Food waste 0.25 kg per person per day with a kitchen, otherwise 0.1 kg (or the bye-law if stricter); garden waste 0.2 kg/m2/day. " + V,
    ])
    f, l = yn(sh, ["Separate dry and wet waste bins as required for this scheme", "Centralised waste facility accessible for hauling", "Separate bins: plastic, batteries, e-waste, lamps",
                   "Separate bins: medical waste (N/A if none)", "Waste handed to identified / authorised vendors; Hazardous Waste Management Rules 2016 followed"], "Requirement")
    result(sh, "RM_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – RM MR1")
    sh.section("2. RM CR4 – Organic Waste")
    kit = sh.kv("Kitchen on site?", None, "in", dv="L_YesNo", name="RM4_Kitchen")
    sh.kv("Occupants (FTE, Project Inputs)", "=FTE_Total", "calc", FMT_NUM)
    rate = sh.kv("Food waste rate (kg per person per day)", '=IF(RM4_Kitchen="Yes",GV_RM4_FOOD_KIT,GV_RM4_FOOD)', "in", FMT_NUM, note="Use the bye-law rate if it is stricter.")
    sh.kv("Food waste generated (kg/day)", "=N(FTE_Total)*N(%s)" % rate, "calc", FMT_NUM, name="RM4_Food")
    sh.kv("Food waste treatment capacity on site (kg/day)", None, "in", FMT_NUM, name="RM4_FoodCap")
    sh.kv("Food waste share treated", '=IF(N(RM4_Food)>0,MIN(1,N(RM4_FoodCap)/RM4_Food),"")', "res", FMT_PCT, name="RM4_FoodPct")
    sh.kv("Garden waste generated (kg/day)", "=N(Landscape_Area)*GV_RM4_GARDEN_RATE", "calc", FMT_NUM, name="RM4_Garden")
    sh.kv("Garden waste treatment capacity on site (kg/day)", None, "in", FMT_NUM, name="RM4_GardenCap")
    sh.kv("Garden waste share treated", '=IF(N(RM4_Garden)>0,MIN(1,N(RM4_GardenCap)/RM4_Garden),"")', "res", FMT_PCT, name="RM4_GardenPct")
    raw = 'IF(Is_FitOut=1,%s,%s+IF(N(RM4_GardenPct)>GV_RM4_GARDEN,1,0))' % (ladder_pts("RM4_FoodPct", "LAD_RM4_FOODF_T", "LAD_RM4_FOODF_P"), ladder_pts("RM4_FoodPct", "LAD_RM4_FOOD_T", "LAD_RM4_FOOD_P"))
    result(sh, "RM_4", pts="=" + cap("RM CR4", raw), maxpts="3 (fit-outs 2)", stat=stat("RM CR4", "R_RM_4_PTS>0", "ISNUMBER(RM4_FoodPct)"), heading="Result – RM CR4")
    docs(sh, [("MR1: waste management plan; bin layout and central facility; vendor agreements; photographs", "Both"),
              ("CR4: organic waste calculation; composter / biogas plant specifications and capacity; tenant lease clauses where in tenant scope", "Both")], "3. Documents to submit")
    return sh


def rm_other():
    sh = new_credit("RM CR1-3 & CR5", "RM Credits 1-3 and 5 – Green Packaging (existing 2 / new 1); Green Procurement Policy (1); Eco-labelled Materials (existing 1 / new 3); Construction Waste (1, new)", "", "RM")
    requirement(sh, [
        "CR1 (not tenant-occupied): green packaging or procurement policy with short (1-3 years) and long-term targets. Existing: Case A – at least 10% reduction in tertiary packaging intensity in the last year = 1; Case B – certified, rapidly renewable, recycled-content or biodegradable (ASTM D6868) packaging for at least 10% of packaging cost = 1. New: policy = 1. Exemplary: 15%. " + V,
        "CR2: green procurement policy (recycled, local, energy- and water-efficient, eco-friendly refrigerants, low toxicity, no single-use plastic, alternative wood), valid 3 years or more = 1. " + V,
        "CR3: existing – policy mandating GreenPro / Type I eco-labelled products for retrofits = 1; new – eco-labelled products in at least 3 applications and 5% of product cost = 1, 4 and 10% = 2, 5 and 15% = 3. " + V,
        "CR5 (new parks and warehouses): more than 75% of construction and demolition waste diverted from landfill by weight or volume. " + V,
    ])
    sh.section("2. RM CR1 – Green Packaging")
    sh.kv("Green packaging / procurement policy with short and long-term targets?", None, "in", dv="L_YesNo", name="RM1_Policy")
    p0 = sh.kv("Existing: tertiary packaging intensity, previous year", None, "in", "#,##0.000")
    p1 = sh.kv("Existing: tertiary packaging intensity, reporting year", None, "in", "#,##0.000")
    sh.kv("Existing: reduction in packaging intensity", '=IF(N(%s)>0,1-N(%s)/%s,"")' % (p0, p1, p0), "res", FMT_PCT, name="RM1_Red")
    sh.kv("Existing: certified / renewable / recycled / biodegradable share of packaging cost", None, "in", FMT_PCT, name="RM1_Cert")
    raw = 'IF(RM1_Policy<>"Yes",0,IF(Is_Existing=1,IF(N(RM1_Red)>=GV_RM1_RED,1,0)+IF(N(RM1_Cert)>=GV_RM1_CERT,1,0),1))'
    sh.kv("Exemplary performance eligible?", '=IF(AND(Is_Existing=1,OR(N(RM1_Red)>=GV_RM1_EX,N(RM1_Cert)>=GV_RM1_EX)),"Yes","No")', "calc", name="Ex_RM1")
    result(sh, "RM_1", pts="=" + cap("RM CR1", raw), maxpts="existing 2 / new 1", stat=stat("RM CR1", "R_RM_1_PTS>0", 'RM1_Policy<>""'), heading="Result – RM CR1")
    sh.section("3. RM CR2 – Green Procurement Policy")
    sh.kv("Green procurement policy covering the listed aspects?", None, "in", dv="L_YesNo", name="RM2_Policy")
    sh.kv("Policy validity remaining at submission (years)", None, "in", FMT_NUM, name="RM2_Years")
    result(sh, "RM_2", pts='=IF(AND(RM2_Policy="Yes",N(RM2_Years)>=3),1,0)', maxpts=1, stat=stat("RM CR2", "R_RM_2_PTS>0", 'RM2_Policy<>""'), heading="Result – RM CR2")
    sh.section("4. RM CR3 – Eco-labelled Materials, Products and Equipment")
    sh.kv("Existing: organisational policy mandating eco-labelled products for retrofits?", None, "in", dv="L_YesNo", name="RM3_Policy")
    f, l = grid(sh, ["Application (one product per application)", "Product (make and model)", "Eco-label (GreenPro / Type I)", "Cost (Rs)", "Counts?"], 12, [
        dict(kind="in"), dict(kind="in"), dict(kind="in"), dict(kind="in", fmt=FMT_RS),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IF(AND(B%d<>"",D%d<>""),1,0)' % (r, r)),
    ])
    sh.kv("New: applications with eco-labelled products", "=SUM(%s)" % colrng(sh, f, l, "F"), "calc", "0", name="RM3_Apps")
    sh.kv("New: total cost of products, materials and equipment (Rs)", None, "in", FMT_RS, name="RM3_Total")
    sh.kv("New: eco-labelled share of cost", '=IF(N(RM3_Total)>0,SUMIFS(%s,%s,1)/RM3_Total,"")' % (colrng(sh, f, l, "E"), colrng(sh, f, l, "F")), "res", FMT_PCT, name="RM3_Share")
    newp = 'IF(AND(RM3_Apps>=INDEX(RM3_N,3),N(RM3_Share)>=INDEX(RM3_S,3)),3,IF(AND(RM3_Apps>=INDEX(RM3_N,2),N(RM3_Share)>=INDEX(RM3_S,2)),2,IF(AND(RM3_Apps>=INDEX(RM3_N,1),N(RM3_Share)>=INDEX(RM3_S,1)),1,0)))'
    result(sh, "RM_3", pts="=" + cap("RM CR3", 'IF(Is_Existing=1,IF(RM3_Policy="Yes",1,0),%s)' % newp), maxpts="existing 1 / new 3",
           stat=stat("RM CR3", "R_RM_3_PTS>0", 'OR(RM3_Policy<>"",RM3_Apps>0)'), heading="Result – RM CR3")
    sh.section("5. RM CR5 – Construction and Demolition Waste (new projects)")
    f2, l2 = grid(sh, ["Waste stream", "Generated (t or m3)", "Reused on site", "Sent for recycling", "Diverted"], len(STREAMS), [
        dict(kind="label", v=lambda r, i: STREAMS[i]), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: "=MIN(N(C%d),N(D%d)+N(E%d))" % (r, r, r)),
    ])
    sh.kv("Share diverted", '=IF(SUM(%s)>0,SUM(%s)/SUM(%s),"")' % (colrng(sh, f2, l2, "C"), colrng(sh, f2, l2, "F"), colrng(sh, f2, l2, "C")), "res", FMT_PCT, name="RM5_Div")
    result(sh, "RM_5", pts="=" + cap("RM CR5", 'IF(N(RM5_Div)>GV_RM5_DIV,1,0)'), maxpts=1, stat=stat("RM CR5", "R_RM_5_PTS>0", "ISNUMBER(RM5_Div)"), heading="Result – RM CR5")
    docs(sh, [("CR1: packaging policy; packaging intensity records for both years; certificates and invoices for certified packaging", "Both"),
              ("CR2: green procurement policy with date and validity", "Both"),
              ("CR3: eco-label certificates and invoices with application list and cost share; or the organisational policy (existing)", "Both"),
              ("CR5: construction waste log with recycler receipts", "Both")], "6. Documents to submit")
    return sh


def hwb_mr():
    sh = new_credit("HWB MR1-2 & CR1", "HWB Mandatory Requirements 1 and 2 and Credit 1 – No Smoking Premises; Minimum and Enhanced Fresh Air Ventilation (2)", "", "HWB")
    requirement(sh, [
        "MR1: smoking prohibited on the premises, or outdoor smoking areas at least 7.6 m from air intakes, entrances, docking bays and openings (Ministry of Health & Family Welfare rules). " + V,
        "MR2: naturally ventilated – openings of at least 4% of floor area spread across facades (2 m clear of louvers), or at least 3 air changes per hour; mechanically ventilated – ASHRAE 62.1-2013 Section 6.2 rates, or at least 3 air changes per hour. " + V,
        "CR1 (2 points): naturally ventilated – openings of at least 8% of floor area or at least 6 air changes per hour; mechanically ventilated – 10% above ASHRAE 62.1-2013 or at least 6 air changes per hour. " + V,
    ])
    f, l = yn(sh, ["Smoking prohibited on the premises – or N/A where outdoor smoking areas are used", "Outdoor smoking areas at least 7.6 m from air intakes, entrances, docking bays and openings (N/A if none)"], "Option")
    result(sh, "HWB_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – HWB MR1")
    sh.section("2. Ventilation – lowest value across regularly occupied warehouse and office spaces")
    sh.kv("Naturally ventilated spaces: openings as share of floor area (blank if none)", None, "in", FMT_PCT, name="HWB_NVOpen")
    sh.kv("Naturally ventilated spaces: air changes per hour (blank if not used)", None, "in", FMT_NUM, name="HWB_NVACH")
    sh.kv("Mechanically ventilated spaces: fresh air above ASHRAE 62.1-2013 (0% = at the standard; blank if none)", None, "in", FMT_PCT, name="HWB_MVFresh")
    sh.kv("Mechanically ventilated spaces: air changes per hour (blank if not used)", None, "in", FMT_NUM, name="HWB_MVACH")
    nv_mr = 'OR(N(HWB_NVOpen)>=GV_IEQ1_NV_SMALL,N(HWB_NVACH)>=GV_HWB_MR_ACH)'
    mv_mr = 'OR(AND(ISNUMBER(HWB_MVFresh),HWB_MVFresh>=0),N(HWB_MVACH)>=GV_HWB_MR_ACH)'
    nv_cr = 'OR(N(HWB_NVOpen)>=GV_HWB1_NV,N(HWB_NVACH)>=GV_HWB1_ACH)'
    mv_cr = 'OR(N(HWB_MVFresh)>=GV_HWB1_MV,N(HWB_MVACH)>=GV_HWB1_ACH)'
    hasnv = 'COUNT(HWB_NVOpen,HWB_NVACH)>0'
    hasmv = 'COUNT(HWB_MVFresh,HWB_MVACH)>0'
    result(sh, "HWB_MR2", mr='IF(NOT(OR(%s,%s)),"Enter data",IF(AND(OR(NOT(%s),%s),OR(NOT(%s),%s)),"Compliant","Not compliant"))' % (hasnv, hasmv, hasnv, nv_mr, hasmv, mv_mr), heading="Result – HWB MR2")
    result(sh, "HWB_1", pts='=IF(AND(OR(%s,%s),OR(NOT(%s),%s),OR(NOT(%s),%s)),2,0)' % (hasnv, hasmv, hasnv, nv_cr, hasmv, mv_cr), maxpts=2,
           stat=stat("HWB CR1", "R_HWB_1_PTS>0", "OR(%s,%s)" % (hasnv, hasmv)), heading="Result – HWB CR1")
    docs(sh, [("MR1: no-smoking policy and signage; smoking area drawings with distances", "Both"),
              ("MR2 / CR1: opening-to-floor-area calculation by space, ACH calculation (prescriptive or CFD) or ASHRAE 62.1-2013 fresh-air calculation; ventilation drawings; tenant lease clauses where in tenant scope", "Both")], "3. Documents to submit")
    return sh


def hwb24():
    sh = new_credit("HWB CR2-4", "HWB Credits 2-4 – Daylighting (2; fit-outs 1); Basic Amenities for Staff and Drivers (3); Basic Facilities for Construction Workforce (1, new)", "", "HWB")
    requirement(sh, [
        "CR2: regularly occupied area at 110-2,200 lux (simulation: clear sky, 21 September, 12 noon, work plane; or measurement at 9 am, 12 noon, 3 pm on a 10-foot grid): parks and warehouses more than 50% = 1, more than 75% = 2; fit-outs at least 50% = 1. Each warehouse / building independently. Exemplary: more than 95% (fit-outs 75%). " + V,
        "CR3 (maximum 3): medical room with first aid = 1; drinking water (IS 10500-2012) and canteen = 1; toilets and bathrooms, one bathroom, seat and urinal per 15 drivers = 2; dormitory / rest room, one resting space per 15 drivers = 2. Drivers = service parking spaces plus docking bays. " + V,
        "CR4 (new, not fit-outs): construction workforce facilities beyond the BOCW Act 1996: housing, sanitation (3 seats and 3 urinals for the first 100 workers, then 1 each per 100, separate for men and women), first aid, drinking water, PPE, dust suppression, illumination, emergency alarm, creche where more than 50 women work. " + V,
    ])
    sh.section("2. HWB CR2 – Daylighting (from the Space Register)")
    sh.kv("Regularly occupied area", "=RO_Area", "calc", FMT_AREA)
    sh.kv("Share used (lowest building, or aggregate per Project Inputs)", '=IF(IEQ_Basis="Whole project (aggregate)",IF(RO_Area>0,SR_UDI_Area/RO_Area,""),PB_UDI_MIN)', "res", FMT_PCT, name="HWB2_Pct")
    sh.kv("Exemplary performance eligible?", '=IF(N(HWB2_Pct)>IF(Is_FitOut=1,GV_HWB2_EX_FO,GV_HWB2_EX),"Yes","No")', "calc", name="Ex_HWB2")
    raw = 'IF(Is_FitOut=1,IF(N(HWB2_Pct)>=GV_HWB2_FO,1,0),%s)' % ladder_pts("HWB2_Pct", "LAD_HWB2_T", "LAD_HWB2_P")
    result(sh, "HWB_2", pts="=" + cap("HWB CR2", raw), maxpts="2 (fit-outs 1)", stat=stat("HWB CR2", "R_HWB_2_PTS>0", "ISNUMBER(HWB2_Pct)"), heading="Result – HWB CR2")
    sh.section("3. HWB CR3 – Basic Amenities for Staff and Drivers")
    sh.kv("Drivers to plan for (Project Inputs)", "=WH_Drivers", "calc", FMT_INT)
    sh.kv("Units needed at 1 per 15 drivers", '=IF(N(WH_Drivers)>0,ROUNDUP(WH_Drivers/GV_HWB3_DRIVERS,0),"")', "calc", FMT_INT, name="HWB3_Req")
    md = sh.kv("Medical room with first aid?", None, "in", dv="L_YesNo", name="HWB3_Med")
    dw = sh.kv("Drinking water (IS 10500-2012) for all occupants and visitors, and canteen?", None, "in", dv="L_YesNo", name="HWB3_Water")
    sh.kv("Driver bathrooms / toilet seats / urinals provided (lowest of the three)", None, "in", FMT_INT, name="HWB3_Toilets")
    sh.kv("Dormitory resting spaces for drivers", None, "in", FMT_INT, name="HWB3_Dorm")
    raw = 'MIN(GV_HWB3_MAX,IF(HWB3_Med="Yes",1,0)+IF(HWB3_Water="Yes",1,0)+IF(AND(ISNUMBER(HWB3_Req),N(HWB3_Toilets)>=HWB3_Req),2,0)+IF(AND(ISNUMBER(HWB3_Req),N(HWB3_Dorm)>=HWB3_Req),2,0))'
    result(sh, "HWB_3", pts="=" + raw, maxpts=3, stat=stat("HWB CR3", "R_HWB_3_PTS>0", 'OR(HWB3_Med<>"",HWB3_Water<>"")'), heading="Result – HWB CR3")
    sh.section("4. HWB CR4 – Construction Workforce (new projects)")
    w = sh.kv("Peak number of construction workers", None, "in", FMT_INT, name="HWB4_Workers")
    wf = sh.kv("Of which women", None, "in", FMT_INT)
    sh.kv("Toilet seats and urinals required (each)", '=IF(N(HWB4_Workers)<=0,"",GV_SSP10_SEATS+IF(HWB4_Workers>100,ROUNDUP((HWB4_Workers-100)/100,0),0))', "calc", FMT_INT, name="HWB4_Req")
    s1 = sh.kv("Toilet seats provided", None, "in", FMT_INT)
    s2 = sh.kv("Urinals provided", None, "in", FMT_INT)
    sh.kv("Creche needed?", '=IF(N(%s)>GV_SSP10_CRECHE,"Yes","No")' % wf, "calc")
    f, l = yn(sh, ["Housing per local / labour bye-law", "Separate sanitation for men and women", "First aid and emergency facilities", "Drinking water", "Personal protective equipment",
                   "Dust suppression", "Adequate illumination", "Site emergency alarm", "Creche (N/A if 50 or fewer women)"], "Facility")
    result(sh, "HWB_4", pts="=" + cap("HWB CR4", 'IF(AND(ISNUMBER(HWB4_Req),N(%s)>=HWB4_Req,N(%s)>=HWB4_Req,%s="Compliant"),1,0)' % (s1, s2, all_yes(rng(sh, f, l)))), maxpts=1,
           stat=stat("HWB CR4", "R_HWB_4_PTS>0", "ISNUMBER(HWB4_Workers)"), heading="Result – HWB CR4")
    docs(sh, [("CR2: daylight simulation or measurement report by space (110-2,200 lux)", "Both"),
              ("CR3: drawings and photographs of medical room, drinking water, canteen, driver toilets and dormitory; driver count calculation; water test report", "Both"),
              ("CR4: workforce facility plan, sanitary calculation and photographs", "Both")], "5. Documents to submit")
    return sh
