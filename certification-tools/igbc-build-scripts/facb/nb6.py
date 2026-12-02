"""Factory V2.0 stage 6: Materials and Resources; Indoor Environmental Quality credit tabs."""
from common import *
import lib
from lib import *

STREAMS = ["Concrete and masonry debris", "Steel and metal scrap", "Wood", "Glass", "Plastics and packaging", "Tiles and ceramics", "Gypsum / plaster", "Other"]
NEW_ONLY = '"N/A – new factories only"'


def mr_waste():
    sh = new_credit("MR MR1 & CR2", "MR Mandatory Requirement 1 and Credit 2 – Waste Management; Organic Waste Management (2 points)", "", "MR")
    requirement(sh, [
        "MR1: waste management policy; separate bins for every waste type (organic, dry / recyclable, hazardous, e-waste, batteries, lamps, medical); hazardous waste handled per MoEF guidelines. [Factory V2.0]",
        "CR2 (2 points): on-site treatment of at least 75% of food waste = 1, and at least 25% of garden waste = 1; manure or biogas reused. [Factory V2.0]",
    ])
    f, l = yn(sh, ["Waste management policy adopted", "Separate bins for organic and dry / recyclable waste", "Separate bins for hazardous waste, e-waste, batteries and lamps",
                   "Separate bins for medical waste (N/A if none)", "Hazardous waste handled per MoEF guidelines (authorised recyclers / TSDF)"], "Requirement")
    result(sh, "MR_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – MR MR1")
    sh.section("2. MR CR2 – organic waste")
    fg = sh.kv("Food waste generated (kg/day)", None, "in", FMT_NUM, note="From canteen records or a design estimate; state the basis.")
    ft = sh.kv("Food waste treated on site (kg/day)", None, "in", FMT_NUM)
    sh.kv("Food waste share treated", '=IF(N(%s)>0,MIN(1,N(%s)/%s),"")' % (fg, ft, fg), "res", FMT_PCT, name="MR2_Food")
    gg = sh.kv("Garden waste generated (kg/day)", None, "in", FMT_NUM)
    gt = sh.kv("Garden waste treated on site (kg/day)", None, "in", FMT_NUM)
    sh.kv("Garden waste share treated", '=IF(N(%s)>0,MIN(1,N(%s)/%s),"")' % (gg, gt, gg), "res", FMT_PCT, name="MR2_Garden")
    result(sh, "MR_2", pts="=IF(N(MR2_Food)>=GV_MR2_FOOD,1,0)+IF(N(MR2_Garden)>=GV_MR2_GARDEN,1,0)", maxpts=2,
           stat='=IF(AND(NOT(ISNUMBER(MR2_Food)),NOT(ISNUMBER(MR2_Garden))),"Enter data",IF(R_MR_2_PTS>0,"Compliant","Not compliant"))', heading="Result – MR CR2")
    docs(sh, [("MR1: waste management policy; bin layout; hazardous waste authorisation and recycler agreements; photographs", "Both"),
              ("CR2: organic waste quantities; composter / biogas plant specification and capacity; photographs", "Both")], "3. Documents to submit")
    return sh


def mr1_3():
    sh = new_credit("MR CR1 & CR3", "MR Credits 1 and 3 – Sustainable Procurement (2 new / 1 existing); Construction Waste Management (2, new only)", "", "MR")
    requirement(sh, [
        "CR1 new factory: sustainable procurement policy, and eco-labelled products (GreenPro or equivalent) for more than 10% of total construction cost = 1, 20% = 2. Existing factory: sustainable procurement policy = 1. [Factory V2.0]",
        "CR3 (new factory only): divert at least 75% of construction waste from landfill = 1, 95% = 2, by weight or volume used consistently. [Factory V2.0]",
    ])
    sh.section("2. MR CR1 – Sustainable Procurement")
    pol = sh.kv("Sustainable procurement policy adopted?", None, "in", dv="L_YesNo", name="MR1_Policy")
    sh.kv("Total construction cost (Material Register)", "=MT_Constr", "calc", FMT_RS)
    sh.kv("Eco-labelled products (Material Register)", "=MT_EcoTot", "calc", FMT_RS)
    sh.kv("Eco-labelled share of construction cost", '=IF(N(MT_Constr)>0,MT_EcoTot/MT_Constr,"")', "res", FMT_PCT, name="MR1_Eco")
    result(sh, "MR_1", pts='=IF(MR1_Policy<>"Yes",0,IF(Is_Existing=1,1,%s))' % ladder_pts("MR1_Eco", "LAD_MR1_T", "LAD_MR1_P"), maxpts="2 new / 1 existing",
           stat='=IF(MR1_Policy="","Enter data",IF(R_MR_1_PTS>0,"Compliant","Not compliant"))', heading="Result – MR CR1")
    sh.section("3. MR CR3 – Construction Waste Management (new factory only)")
    f, l = grid(sh, ["Waste stream", "Generated (t or m3)", "Reused on site", "Sent for recycling", "Diverted"], len(STREAMS), [
        dict(kind="label", v=lambda r, i: STREAMS[i]), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: "=MIN(N(C%d),N(D%d)+N(E%d))" % (r, r, r)),
    ])
    sh.kv("Share diverted", '=IF(SUM(%s)>0,SUM(%s)/SUM(%s),"")' % (colrng(sh, f, l, "C"), colrng(sh, f, l, "F"), colrng(sh, f, l, "C")), "res", FMT_PCT, name="MR3_Div")
    result(sh, "MR_3", pts="=IF(Is_Existing=1,0,%s)" % ladder_pts("MR3_Div", "LAD_MR3_T", "LAD_MR3_P"), maxpts=2,
           stat='=IF(Is_Existing=1,%s,IF(NOT(ISNUMBER(MR3_Div)),"Enter data",IF(R_MR_3_PTS>0,"Compliant","Not compliant")))' % NEW_ONLY, heading="Result – MR CR3")
    docs(sh, [("CR1: sustainable procurement policy; eco-label certificates and invoices with cost share calculation", "Both"),
              ("CR3: construction waste management plan; waste log with recycler receipts", "Both")], "4. Documents to submit")
    return sh


def mr4_7():
    sh = new_credit("MR CR4-7", "MR Credits 4-7 – Recycled Content (3); Local Materials (3); Salvaged Materials (2); Eco-friendly Wood (2) – new factories only", "Reads the Material Register.", "MR")
    requirement(sh, [
        "CR4: recycled content at least 5% = 1, 15% = 2, 25% = 3 of total material cost. Exemplary: 30% or more. [Factory V2.0]",
        "CR5: materials manufactured within 400 km for at least 25% = 1, 50% = 2, 75% = 3 of total material cost. [Factory V2.0]",
        "CR6: salvaged / refurbished materials at least 2.5% = 1, 5% = 2 of total material cost. Exemplary: 10%. [Factory V2.0]",
        "CR7: eco-friendly wood (rapidly renewable, FSC / PEFC, composite / agro-based / recycled wood) for at least 75% = 1, 95% = 2 of wood-based materials; salvaged wood excluded. [Factory V2.0]",
        "Material cost = total cost minus labour and installation, or 60% of total cost where these are unknown; equipment, systems, fixtures and furniture excluded. [Factory V2.0]",
    ])
    sh.section("2. Shares from the Material Register")
    sh.kv("Total material cost (Rs)", "=MT_Total", "calc", FMT_RS)
    sh.kv("Recycled content share", '=IF(MT_Total>0,MT_RecTot/MT_Total,"")', "res", FMT_PCT, name="MR4_Pct")
    sh.kv("Local share", '=IF(MT_Total>0,MT_LocTot/MT_Total,"")', "res", FMT_PCT, name="MR5_Pct")
    sh.kv("Salvaged share", '=IF(MT_Total>0,MT_SalvTot/MT_Total,"")', "res", FMT_PCT, name="MR6_Pct")
    sh.kv("Eco-friendly share of wood-based materials", '=IF(MT_WoodTot>0,MT_WoodCert/MT_WoodTot,"")', "res", FMT_PCT, name="MR7_Pct")
    sh.kv("MR CR4 exemplary eligible?", '=IF(AND(Is_Existing=0,N(MR4_Pct)>=GV_MR4_EX),"Yes","No")', "calc", name="Ex_MR4")
    sh.kv("MR CR6 exemplary eligible?", '=IF(AND(Is_Existing=0,N(MR6_Pct)>=GV_MR6_EX),"Yes","No")', "calc", name="Ex_MR6")
    for cid, nm, lad, mx, lab in (("MR_4", "MR4_Pct", "LAD_MR4", 3, "MR CR4"), ("MR_5", "MR5_Pct", "LAD_MR5", 3, "MR CR5"), ("MR_6", "MR6_Pct", "LAD_MR6", 2, "MR CR6"), ("MR_7", "MR7_Pct", "LAD_MR7", 2, "MR CR7")):
        result(sh, cid, pts="=IF(Is_Existing=1,0,%s)" % ladder_pts(nm, lad + "_T", lad + "_P"), maxpts=mx,
               stat='=IF(Is_Existing=1,%s,IF(NOT(ISNUMBER(%s)),"Enter data",IF(R_%s_PTS>0,"Compliant","Not compliant")))' % (NEW_ONLY, nm, cid), heading="Result – " + lab)
    docs(sh, [("Material cost calculation (Material Register); invoices; recycled-content declarations; manufacturer location letters; salvage records; FSC / PEFC / eco-wood certificates", "Both")], "3. Documents to submit")
    return sh


def ieq_mr():
    sh = new_credit("IEQ MR1-3", "IEQ Mandatory Requirements 1-3 – Tobacco Smoke Control; Minimum Fresh Air Ventilation; Asbestos-free Materials", "", "IEQ")
    requirement(sh, [
        "MR1: no smoking in the building; or outdoor smoking areas at least 7.6 m from entrances, intakes and openable windows; or sealed smoking rooms with exhaust and 5 Pa negative pressure. [Factory V2.0]",
        "MR2: air-conditioned spaces – fresh air to ASHRAE 62.1-2016; mechanically ventilated spaces – NBC 2016 rates; non-air-conditioned spaces – openable area at least 2% of carpet area, unobstructed for 2 m (rolling shutters open in working hours count). Ceiling height for volume capped at 4.25 m. [Factory V2.0]",
        "MR3: no asbestos-containing materials. Existing factory: phase-out plan. [Factory V2.0]",
    ])
    f, l = yn(sh, ["Smoking prohibited in the building (policy and signage) – or N/A where outdoor areas / rooms are used", "Outdoor smoking areas at least 7.6 m from entrances, intakes and openable windows (N/A if none)",
                   "Smoking rooms sealed, exhausted, 5 Pa negative pressure (N/A if none)"], "Option")
    result(sh, "IEQ_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – IEQ MR1")
    sh.section("2. IEQ MR2 – from the Space Register")
    sh.kv("Air-conditioned regularly occupied area", "=SR_MV_Area", "calc", FMT_AREA)
    sh.kv("Mechanically ventilated (non-AC) regularly occupied area", '=SUMIFS(SR_AREA,SR_USE,"Regularly occupied",SR_MODE,"Mechanical (non-AC)")', "calc", FMT_AREA, name="SR_MNV_Area")
    sh.kv("Naturally ventilated regularly occupied area", "=SR_NV_Area", "calc", FMT_AREA)
    sh.kv("Naturally ventilated area meeting 2% openable area", "=SR_NVOK_Area", "calc", FMT_AREA)
    f, l = yn(sh, ["Fresh-air calculation to ASHRAE 62.1-2016 for AC spaces (N/A if none)", "Ventilation rates to NBC 2016 for mechanically ventilated non-AC spaces (N/A if none)"], "Check")
    mr2 = 'IF(RO_Area=0,"Enter data",IF(AND({a}="Compliant",SR_NV_Area-SR_NVOK_Area<=0.0001),"Compliant","Not compliant"))'.format(a=all_yes(rng(sh, f, l)))
    result(sh, "IEQ_MR2", mr=mr2, heading="Result – IEQ MR2")
    sh.section("3. IEQ MR3 – Asbestos-free Materials")
    f, l = yn(sh, ["No asbestos-containing materials used (existing factory: phase-out plan for any in place)"], "Requirement")
    result(sh, "IEQ_MR3", mr=all_yes(rng(sh, f, l)), heading="Result – IEQ MR3")
    docs(sh, [("MR1: no-smoking policy and signage; smoking area / room drawings with distances", "Both"),
              ("MR2: fresh-air calculation (ASHRAE 62.1-2016) or NBC ventilation calculation; openable-area calculation by space; drawings", "Both"),
              ("MR3: declaration and material specifications (no asbestos); existing factory: phase-out plan", "Both")], "4. Documents to submit")
    return sh


def ieq12():
    sh = new_credit("IEQ CR1-2", "IEQ Credits 1 and 2 – Enhanced Fresh Air Ventilation (4); Building Flush-out (1, new only)", "", "IEQ")
    requirement(sh, [
        "CR1: air-conditioned spaces – fresh air above IEQ MR2 by at least 15% = 1, 20% = 2, 25% = 3, 30% = 4; naturally ventilated spaces – openable area of at least 3% = 1, 4% = 2, 5% = 3, 6% = 4 of carpet area; mechanically ventilated spaces – air changes above IEQ MR2 by 15 / 20 / 25 / 30%. Where several space types exist, the workbook uses the lowest. [Factory V2.0]",
        "CR2 (new factory only): flush-out before occupancy – natural ventilation with windows open for 10 days, or forced ventilation at 6 air changes per hour for 24 hours a day for 5 days. [Factory V2.0]",
    ])
    sh.section("2. IEQ CR1 – Enhanced Fresh Air Ventilation")
    sh.kv("Air-conditioned spaces: fresh air increase over MR2 (blank if none)", None, "in", FMT_PCT, name="IEQ1_AC")
    sh.kv("Naturally ventilated spaces: lowest openable area as share of carpet area (blank if none)", None, "in", FMT_PCT, name="IEQ1_NV")
    sh.kv("Mechanically ventilated spaces: air-change increase over MR2 (blank if none)", None, "in", FMT_PCT, name="IEQ1_MV")
    pa = 'IF(ISNUMBER(IEQ1_AC),%s,99)' % ladder_pts("IEQ1_AC", "LAD_IEQ1_AC_T", "LAD_IEQ1_AC_P")
    pn = 'IF(ISNUMBER(IEQ1_NV),%s,99)' % ladder_pts("IEQ1_NV", "LAD_IEQ1_NV_T", "LAD_IEQ1_NV_P")
    pm = 'IF(ISNUMBER(IEQ1_MV),%s,99)' % ladder_pts("IEQ1_MV", "LAD_IEQ1_MV_T", "LAD_IEQ1_MV_P")
    sh.kv("Points by space type (lowest used)", '=IF(COUNT(IEQ1_AC,IEQ1_NV,IEQ1_MV)=0,0,MIN(%s,%s,%s))' % (pa, pn, pm), "calc", "0", name="IEQ1_P")
    result(sh, "IEQ_1", pts="=IEQ1_P", maxpts=4, stat='=IF(COUNT(IEQ1_AC,IEQ1_NV,IEQ1_MV)=0,"Enter data",IF(R_IEQ_1_PTS>0,"Compliant","Not compliant"))', heading="Result – IEQ CR1")
    sh.section("3. IEQ CR2 – Building Flush-out (new factory only)")
    rt = sh.kv("Route", None, "in", dv='"Natural – windows open,Forced ventilation"')
    dn = sh.kv("Natural route: days with windows open", None, "in", FMT_INT)
    ach = sh.kv("Forced route: air changes per hour", None, "in", FMT_NUM)
    dfo = sh.kv("Forced route: days at 24 hours a day", None, "in", FMT_INT)
    ok = 'IF(%s="Natural – windows open",N(%s)>=GV_IEQ2_DAYS_NAT,AND(N(%s)>=GV_IEQ2_ACH,N(%s)>=GV_IEQ2_DAYS_FORCED))' % (rt, dn, ach, dfo)
    result(sh, "IEQ_2", pts='=IF(Is_Existing=1,0,IF(%s="",0,IF(%s,1,0)))' % (rt, ok), maxpts=1,
           stat='=IF(Is_Existing=1,%s,IF(%s="","Enter data",IF(R_IEQ_2_PTS>0,"Compliant","Not compliant")))' % (NEW_ONLY, rt), heading="Result – IEQ CR2")
    docs(sh, [("CR1: fresh-air / air-change calculation against MR2 by space type; openable-area calculation", "Both"),
              ("CR2: flush-out procedure, log with dates, air-change calculation and photographs", "Certification")], "4. Documents to submit")
    return sh


def ieq35():
    sh = new_credit("IEQ CR3-5", "IEQ Credits 3-5 – Low-emitting Materials (2); Eco-friendly Housekeeping Chemicals (2); Indoor Air Quality Monitoring (2)", "", "IEQ")
    requirement(sh, [
        "CR3: paints and coatings within the VOC limits on 100% of interior wall area = 1 (non-flat 150, flat 50, anti-corrosive 250, varnish 350, lacquer 550, floor coating 100 g/L); adhesives within the limits = 1 (glazing 100, ceramic tile 65, drywall 50, wood substrate 30, wood flooring 100, HVAC duct insulation 400, carpet 50, multipurpose 70 g/L). [Factory V2.0]",
        "CR4: GreenPro / eco-labelled housekeeping chemicals; guidelines for disinfectants and sanitisers; guidelines for safe storage and handling. [Factory V2.0]",
        "CR5: Option 1 – CO2, PM2.5, CO and TVOC measured in all regularly occupied spaces at least once a year with at least 80% of measurements within ISHRAE 10001-2019 Class C (CO2 ambient + 700 ppm, PM2.5 below 25 ug/m3, CO below 9 ppm, TVOC below 500 ug/m3) = 1; Option 2 – CO2 sensors keeping the differential at most 530 ppm = 1. [Factory V2.0]",
    ])
    sh.section("2. IEQ CR3 – Low-emitting Materials")
    f, l = grid(sh, ["Product (make and model)", "Product type (VOC table)", "VOC (g/L, less water)", "Limit", "Within limit?", "Category"], 20, [
        dict(kind="in"), dict(kind="in", dv="VOC_NAME"), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IFERROR(INDEX(VOC_LIM,MATCH(C%d,VOC_NAME,0)),"")' % r),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(B%d="",NOT(ISNUMBER(D%d)),NOT(ISNUMBER(E%d))),"",IF(D%d<=E%d,"Yes","No"))' % (r, r, r, r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IFERROR(INDEX(VOC_CAT,MATCH(C%d,VOC_NAME,0)),"")' % r),
    ])
    pc = sh.kv("Interior wall area painted with compliant products (share)", None, "in", FMT_PCT, name="IEQ3_PaintPct")
    cat, okc = colrng(sh, f, l, "G"), colrng(sh, f, l, "F")
    sh.kv("Paints point", '=IF(AND(COUNTIFS({c},"Paint",{o},"Yes")>0,COUNTIFS({c},"Paint",{o},"No")=0,N(IEQ3_PaintPct)>=GV_IEQ3_PAINT),1,0)'.format(c=cat, o=okc), "calc", "0", name="IEQ3_P1")
    sh.kv("Adhesives point", '=IF(AND(COUNTIFS({c},"Adhesive",{o},"Yes")>0,COUNTIFS({c},"Adhesive",{o},"No")=0),1,0)'.format(c=cat, o=okc), "calc", "0", name="IEQ3_P2")
    result(sh, "IEQ_3", pts="=IEQ3_P1+IEQ3_P2", maxpts=2, stat='=IF(COUNTA(%s)=0,"Enter data",IF(R_IEQ_3_PTS>0,"Compliant","Not compliant"))' % colrng(sh, f, l, "B"), heading="Result – IEQ CR3")
    sh.section("3. IEQ CR4 – Eco-friendly Housekeeping Chemicals")
    f2, l2 = yn(sh, ["GreenPro / eco-labelled housekeeping chemicals in use", "Guidelines for disinfectants and sanitisers", "Guidelines for safe storage and handling of chemicals"], "Requirement")
    result(sh, "IEQ_4", pts='=IF(%s="Compliant",2,0)' % all_yes(rng(sh, f2, l2)), maxpts=2, stat="=" + all_yes(rng(sh, f2, l2)), heading="Result – IEQ CR4")
    sh.section("4. IEQ CR5 – Indoor Air Quality Monitoring")
    sh.kv("Option 1: measurements taken (all regularly occupied spaces, all four parameters)", None, "in", FMT_INT, name="IEQ5_N")
    sh.kv("Option 1: measurements within Class C", None, "in", FMT_INT, name="IEQ5_Ok")
    sh.kv("Option 1: share within Class C", '=IF(N(IEQ5_N)>0,N(IEQ5_Ok)/IEQ5_N,"")', "res", FMT_PCT, name="IEQ5_Pct")
    co2 = sh.kv("Option 2: CO2 sensors in regularly occupied spaces with a differential of at most 530 ppm?", None, "in", dv="L_YesNo")
    result(sh, "IEQ_5", pts='=IF(N(IEQ5_Pct)>=GV_IEQ5_SHARE,1,0)+IF(%s="Yes",1,0)' % co2, maxpts=2,
           stat='=IF(AND(NOT(ISNUMBER(IEQ5_Pct)),%s=""),"Enter data",IF(R_IEQ_5_PTS>0,"Compliant","Not compliant"))' % co2, heading="Result – IEQ CR5")
    docs(sh, [("CR3: product data sheets with VOC content; area calculation of painted walls", "Both"),
              ("CR4: housekeeping chemical list with eco-label certificates; guidelines for use, storage and handling", "Both"),
              ("CR5: IAQ test report (accredited laboratory) by space; CO2 sensor layout and set-points", "Both")], "5. Documents to submit")
    return sh


def ieq67():
    sh = new_credit("IEQ CR6-7", "IEQ Credits 6 and 7 – Daylighting (5); Occupant Well-being (2)", "", "IEQ")
    requirement(sh, [
        "CR6: regularly occupied area achieving UDI 100-2,000 lux for 50% of the potential daylit time (8 hours a day, 8 am-5 pm) by simulation or the ECBC 2017 daylight extent factor method – multi-floor 10 / 15 / 20 / 25 / 30%; combination 20 / 25 / 30 / 35 / 40%; single floor 30 / 35 / 40 / 45 / 50% = 1-5 points. Exemplary: more than 60%. [Factory V2.0]",
        "CR7: Option 1 – at least three indoor / outdoor games = 1; Option 2 – break-out spaces for 5% of regular employees per shift within 0.3 km of the shop floor = 1. [Factory V2.0]",
    ])
    sh.section("2. IEQ CR6 – Daylighting (from the Space Register)")
    sh.kv("Building type (Project Inputs)", "=Day_Type", "calc")
    sh.kv("Regularly occupied area", "=RO_Area", "calc", FMT_AREA)
    sh.kv("Share used (lowest building, or aggregate per Project Inputs)", '=IF(IEQ_Basis="Whole project (aggregate)",IF(RO_Area>0,SR_UDI_Area/RO_Area,""),PB_UDI_MIN)', "res", FMT_PCT, name="IEQ6_Pct")
    sh.kv("Exemplary performance eligible?", '=IF(N(IEQ6_Pct)>GV_IEQ6_EX,"Yes","No")', "calc", name="Ex_IEQ6")
    pts = 'IF(Day_Type="Multi floor",%s,IF(Day_Type="Combination",%s,%s))' % (ladder_pts("IEQ6_Pct", "LAD_IEQ6_MULTI_T", "LAD_IEQ6_MULTI_P"),
                                                                          ladder_pts("IEQ6_Pct", "LAD_IEQ6_COMBI_T", "LAD_IEQ6_COMBI_P"), ladder_pts("IEQ6_Pct", "LAD_IEQ6_SINGLE_T", "LAD_IEQ6_SINGLE_P"))
    result(sh, "IEQ_6", pts="=" + pts, maxpts=5, stat='=IF(NOT(ISNUMBER(IEQ6_Pct)),"Enter data",IF(R_IEQ_6_PTS>0,"Compliant","Not compliant"))', heading="Result – IEQ CR6")
    sh.section("3. IEQ CR7 – Occupant Well-being")
    sh.kv("Option 1: indoor / outdoor games provided", None, "in", FMT_INT, name="IEQ7_Games")
    sh.kv("Regular employees in the largest shift (Project Inputs)", "=Shift_Max", "calc", FMT_INT)
    sh.kv("Option 2: break-out capacity needed", '=IF(N(Shift_Max)>0,ROUNDUP(Shift_Max*GV_IEQ7_BREAK,0),"")', "calc", FMT_INT, name="IEQ7_Req")
    cap = sh.kv("Option 2: break-out space capacity (persons) within 0.3 km of the shop floor", None, "in", FMT_INT, name="IEQ7_Cap")
    result(sh, "IEQ_7", pts='=IF(N(IEQ7_Games)>=GV_IEQ7_GAMES,1,0)+IF(AND(ISNUMBER(IEQ7_Req),N(IEQ7_Cap)>=IEQ7_Req),1,0)', maxpts=2,
           stat='=IF(AND(NOT(ISNUMBER(IEQ7_Games)),NOT(ISNUMBER(IEQ7_Cap))),"Enter data",IF(R_IEQ_7_PTS>0,"Compliant","Not compliant"))', heading="Result – IEQ CR7")
    docs(sh, [("CR6: daylight simulation report (UDI 100-2,000 lux, 50% of daylit time) by space, or DEF calculation per ECBC 2017", "Both"),
              ("CR7: drawings and photographs of games facilities and break-out spaces with capacity and distance to the shop floor", "Both")], "4. Documents to submit")
    return sh
