"""NB V3 stage 6: Building Materials and Resources; Indoor Environmental Quality credit tabs."""
from common import *
import lib
from lib import *

STREAMS = ["Concrete and masonry debris", "Steel and metal scrap", "Wood", "Glass", "Plastics and packaging", "Tiles and ceramics", "Gypsum / plaster", "Other"]


def bmr_waste():
    sh = new_credit("BMR MR1 & CR2", "BMR Mandatory Requirement 1 and Credit 2 – Segregation of Waste; Organic Waste Management, Post-occupancy (2 points)", "", "BMR")
    requirement(sh, [
        "MR1: separate dry and wet bins on all floors and common areas, diverted to a centralised facility that also has separate bins for batteries, e-waste, lamps and medical waste (if any); MoEF hazardous waste guidelines followed. [V3.0]",
        "CR2: on-site treatment of at least 50% of organic (kitchen) waste = 1, 95% = 2 (including tenant areas); manure or biogas used. Food waste 0.1 kg per person per day (or the bye-law if stricter). An OWC in an enclosed room needs exhaust, a self-closing door and a deck-to-deck partition. [V3.0]",
    ])
    f, l = yn(sh, ["Separate dry and wet waste bins on all floors and common areas", "Centralised waste facility, easily accessible for hauling", "Separate bins at the central facility: batteries",
                   "Separate bins: e-waste", "Separate bins: lamps", "Separate bins: medical waste (N/A if none)", "MoEF hazardous waste guidelines followed"], "Requirement")
    result(sh, "BMR_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – BMR MR1")
    sh.section("2. BMR CR2 – organic waste")
    sh.kv("Occupants including visitors (Project Inputs)", "=FTE_Total", "calc", FMT_INT)
    rate = sh.kv("Food waste rate (kg per person per day)", "=GV_BMR_FOOD", "in", FMT_NUM, note="0.1 by default; use the bye-law rate if it is stricter.")
    sh.kv("Organic waste generated (kg/day)", "=N(FTE_Total)*N(%s)" % rate, "res", FMT_NUM, name="BMR_Org")
    cap = sh.kv("On-site treatment capacity (kg/day)", None, "in", FMT_NUM)
    sh.kv("Share treated on site", '=IF(N(BMR_Org)>0,MIN(1,N(%s)/BMR_Org),"")' % cap, "res", FMT_PCT, name="BMR_OrgPct")
    rm = sh.kv("OWC in an enclosed room: exhaust, self-closing door, deck-to-deck partition provided?", None, "in", dv="L_YesNoNA")
    result(sh, "BMR_2", pts='=IF(%s="No",0,%s)' % (rm, ladder_pts("BMR_OrgPct", "LAD_BMR2_T", "LAD_BMR2_P")), maxpts=2,
           stat='=IF(NOT(ISNUMBER(BMR_OrgPct)),"Enter data",IF(R_BMR_2_PTS>0,"Compliant","Not compliant"))', heading="Result – BMR CR2")
    docs(sh, [("MR1: waste management plan; bin layout on typical floors; central facility drawing; photographs", "Both"),
              ("CR2: organic waste calculation; OWC specification and capacity; room ventilation details; photographs", "Both")], "3. Documents to submit")
    return sh


def bmr1():
    sh = new_credit("BMR CR1", "BMR Credit 1 – Sustainable Building Materials (maximum 8 points)", "Reads the Material Register.", "BMR")
    requirement(sh, [
        "1.1 Building reuse (major renovation): structural elements retained at least 50% by area = 1; non-structural (interiors) at least 25% = 1. [V3.0]",
        "1.2 Salvaged / reused / refurbished: 2.5% = 1, 5% = 2 of total material cost. 1.3 Recycled content: 10% = 1, 20% = 2. 1.4 Local (manufactured within 400 km): 20% = 1, 30% = 2. 1.5 Rapidly renewable or FSC / PEFC wood: 50% = 1, 75% = 2 of new wood-based materials. [V3.0]",
        "Exemplary: reuse 75% structural / 50% non-structural; salvaged 7.5%; recycled 30%; local 40%; wood 95%. [V3.0]",
    ])
    sh.section("2. 1.1 Building reuse (major renovation only)")
    s = sh.kv("Structural elements retained (share by area)", None, "in", FMT_PCT, name="BMR1_S")
    n = sh.kv("Non-structural (interior) elements retained (share by area)", None, "in", FMT_PCT, name="BMR1_N")
    sh.kv("Building reuse points", '=IF(Is_Reno=1,IF(N(BMR1_S)>=GV_BMR1_REUSE_S,1,0)+IF(N(BMR1_N)>=GV_BMR1_REUSE_N,1,0),0)', "calc", "0", name="BMR1_P1")
    sh.section("3. 1.2-1.5 Materials (from the Material Register)")
    sh.kv("Total material cost (Rs)", "=MT_Total", "calc", FMT_RS)
    sh.kv("Salvaged share", '=IF(MT_Total>0,MT_SalvTot/MT_Total,"")', "res", FMT_PCT, name="BMR1_Salv")
    sh.kv("Recycled content share", '=IF(MT_Total>0,MT_RecTot/MT_Total,"")', "res", FMT_PCT, name="BMR1_Rec")
    sh.kv("Local share", '=IF(MT_Total>0,MT_LocTot/MT_Total,"")', "res", FMT_PCT, name="BMR1_Loc")
    sh.kv("Certified / rapidly renewable share of new wood", '=IF(MT_WoodTot>0,MT_WoodCert/MT_WoodTot,"")', "res", FMT_PCT, name="BMR1_Wood")
    sh.kv("1.2 points", "=" + ladder_pts("BMR1_Salv", "LAD_BMR1_SALV_T", "LAD_BMR1_SALV_P"), "calc", "0", name="BMR1_P2")
    sh.kv("1.3 points", "=" + ladder_pts("BMR1_Rec", "LAD_BMR1_REC_T", "LAD_BMR1_REC_P"), "calc", "0", name="BMR1_P3")
    sh.kv("1.4 points", "=" + ladder_pts("BMR1_Loc", "LAD_BMR1_LOC_T", "LAD_BMR1_LOC_P"), "calc", "0", name="BMR1_P4")
    sh.kv("1.5 points", "=" + ladder_pts("BMR1_Wood", "LAD_BMR1_WOOD_T", "LAD_BMR1_WOOD_P"), "calc", "0", name="BMR1_P5")
    sh.kv("Exemplary performance eligible?", '=IF(OR(AND(Is_Reno=1,OR(N(BMR1_S)>=GV_BMR1_EX_S,N(BMR1_N)>=GV_BMR1_EX_N)),N(BMR1_Salv)>=GV_BMR1_EX_SALV,N(BMR1_Rec)>=GV_BMR1_EX_REC,N(BMR1_Loc)>=GV_BMR1_EX_LOC,N(BMR1_Wood)>=GV_BMR1_EX_WOOD),"Yes","No")', "calc", name="Ex_BMR1")
    result(sh, "BMR_1", pts="=MIN(GV_BMR1_MAX,BMR1_P1+BMR1_P2+BMR1_P3+BMR1_P4+BMR1_P5)", maxpts=8,
           stat='=IF(AND(N(MT_Total)=0,Is_Reno=0),"Enter data",IF(R_BMR_1_PTS>0,"Compliant","Not compliant"))', heading="4. Result")
    docs(sh, [("Material cost calculation (Material Register); invoices; recycled-content declarations; manufacturer location letters; FSC / PEFC certificates", "Both"),
              ("Building reuse: drawings marking retained elements with area calculation", "Both")], "5. Documents to submit")
    return sh


def bmr34():
    sh = new_credit("BMR CR3-4", "BMR Credits 3 and 4 – Handling of Construction Waste (1); Certified Green Building Materials, Products and Equipment (5)", "", "BMR")
    requirement(sh, [
        "CR3: divert at least 75% of construction waste (owner / developer scope) from landfill for reuse or recycling, by weight or volume used consistently. Excavated earth, stones and temporary materials excluded. Exemplary: 95%. [V3.0]",
        "CR4: certified green products (GreenPro or a third party approved by IGBC), 1 point per product up to 5. [V3.0]",
    ])
    sh.section("2. BMR CR3 – construction waste")
    f, l = grid(sh, ["Waste stream", "Generated (t or m3)", "Reused on site", "Sent for recycling", "Diverted"], len(STREAMS), [
        dict(kind="label", v=lambda r, i: STREAMS[i]), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: "=MIN(N(C%d),N(D%d)+N(E%d))" % (r, r, r)),
    ])
    sh.kv("Share diverted", '=IF(SUM(%s)>0,SUM(%s)/SUM(%s),"")' % (colrng(sh, f, l, "C"), colrng(sh, f, l, "F"), colrng(sh, f, l, "C")), "res", FMT_PCT, name="BMR3_Div")
    sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(BMR3_Div),IF(BMR3_Div>=GV_BMR3_EX,"Yes","No"),"")', "calc", name="Ex_BMR3")
    result(sh, "BMR_3", pts='=IF(N(BMR3_Div)>=GV_BMR3_DIV,1,0)', maxpts=1, stat='=IF(NOT(ISNUMBER(BMR3_Div)),"Enter data",IF(R_BMR_3_PTS>0,"Compliant","Not compliant"))', heading="Result – BMR CR3")
    sh.section("3. BMR CR4 – certified green products (from the Material Register)")
    sh.kv("Certified products counted", "=PR_Count", "calc", "0")
    result(sh, "BMR_4", pts="=MIN(GV_BMR4_MAX,PR_Count)", maxpts=5, stat='=IF(PR_Count=0,"Enter data",IF(PR_Count>0,"Compliant","Not compliant"))', heading="Result – BMR CR4")
    docs(sh, [("CR3: construction waste management plan; waste log with recycler receipts", "Both"),
              ("CR4: GreenPro / third-party certificates for each product; invoices", "Both")], "4. Documents to submit")
    return sh


def ieq_mr():
    sh = new_credit("IEQ MR1-2", "IEQ Mandatory Requirements 1 and 2 – Minimum Fresh Air Ventilation; Tobacco Smoke Control", "", "IEQ")
    requirement(sh, [
        "MR1 Case A (mechanically ventilated): fresh air to ASHRAE 62.1-2010 in all regularly occupied areas (owner and tenant). Unitary AC serving under 10% of regularly occupied area, and residential parts of mixed-use buildings, may use Case B. Tenant AC in tenant scope: the lease mandates 62.1-2010 rates. [V3.0]",
        "MR1 Case B (non-air-conditioned, owner-occupied): openable windows / doors of at least 8% (spaces under 100 m2) or 12% (100 m2 and above) of carpet area, no obstruction within 2 m; sliding windows count the openable part only. [V3.0]",
        "MR2: Case A no smoking; and / or Case B outdoor smoking areas at least 7.6 m from intakes and openings; and / or Case C sealed smoking rooms with exhaust at least 7.6 m away and 5 Pa negative pressure. [V3.0]",
    ])
    sh.section("2. IEQ MR1 – from the Space Register")
    sh.kv("Mechanically ventilated regularly occupied area", "=SR_MV_Area", "calc", FMT_AREA)
    sh.kv("Naturally ventilated regularly occupied area", "=SR_NV_Area", "calc", FMT_AREA)
    sh.kv("Naturally ventilated area meeting the openable-area limit", "=SR_NVOK_Area", "calc", FMT_AREA)
    f, l = yn(sh, ["Fresh-air calculation to ASHRAE 62.1-2010 for all mechanically ventilated regularly occupied spaces (N/A if none)", "Tenant AC in tenant scope: lease mandates 62.1-2010 fresh air (N/A otherwise)"], "Case A check")
    mr1 = ('IF(RO_Area=0,"Enter data",IF(AND(OR(SR_MV_Area=0,{a}="Compliant"),SR_NV_Area-SR_NVOK_Area<=0.0001),"Compliant","Not compliant"))').format(a=all_yes(rng(sh, f, l)))
    result(sh, "IEQ_MR1", mr=mr1, heading="Result – IEQ MR1")
    sh.section("3. IEQ MR2 – Tobacco Smoke Control")
    f, l = yn(sh, ["Case A: smoking prohibited in the building (policy and signage) – or N/A where Case B / C is used", "Case B: outdoor smoking areas at least 7.6 m from intakes, entrances and openable windows (N/A if none)",
                   "Case C: smoking rooms sealed, exhausted at least 7.6 m away, 5 Pa negative pressure (N/A if none)"], "Case")
    result(sh, "IEQ_MR2", mr=all_yes(rng(sh, f, l)), heading="Result – IEQ MR2")
    docs(sh, [("MR1: fresh-air calculation (ASHRAE 62.1-2010); or openable-area calculation by space; drawings", "Both"),
              ("MR2: no-smoking policy and signage; smoking area / room drawings with distances", "Both")], "4. Documents to submit")
    return sh


def ieq14():
    sh = new_credit("IEQ CR1-4", "IEQ Credits 1-4 – CO2 Monitoring (1); Daylighting (2); Outdoor Views (1); Minimise Indoor and Outdoor Pollutants (1)", "", "IEQ")
    requirement(sh, [
        "CR1: CO2 sensors (return air ducts) keeping the indoor-outdoor differential at most 530 ppm in all regularly occupied areas. Tenant-occupied: not applicable if sensors are outside the developer's scope. [V3.0]",
        "CR2: 110-2,200 lux (clear sky, 21 September, 12 noon, work plane) by simulation or measurement in at least 75% of regularly occupied spaces = 1, 95% = 2. Each building assessed independently. Measurement: after furniture, 9 am, 12 noon and 3 pm on a 3 m grid, averaged. [V3.0]",
        "CR3: direct line of sight to the outdoors between 0.9 m and 2.1 m above floor for at least 75% of regularly occupied spaces, with no obstruction within 8 m or a view of sky, flora or fauna. Exemplary: 95%. [V3.0]",
        "CR4: at least two of – entryway systems at least 2 m long; printer / chemical / janitor rooms isolated (5 Pa negative pressure; floor-mounted printers only); MERV 13 / EU7 filtration after flush-out; UV lamps in AHU coils. [V3.0]",
    ])
    sh.section("2. IEQ CR1 – CO2 monitoring")
    c = sh.kv("CO2 sensors in all regularly occupied areas, set to a differential of at most 530 ppm?", None, "in", dv="L_YesNo")
    result(sh, "IEQ_1", pts='=IF(AND(Is_Tenant=1,Dev_Scope_Cx="No"),0,IF(%s="Yes",1,0))' % c, maxpts=1, stat='=IF(%s="","Enter data",IF(R_IEQ_1_PTS>0,"Compliant","Not compliant"))' % c, heading="Result – IEQ CR1")
    sh.section("3. IEQ CR2 – Daylighting (from the Space Register)")
    sh.kv("Regularly occupied area", "=RO_Area", "calc", FMT_AREA)
    sh.kv("Daylit share – project aggregate", '=IF(RO_Area>0,SR_UDI_Area/RO_Area,"")', "calc", FMT_PCT)
    sh.kv("Share used (lowest building, or aggregate per Project Inputs)", '=IF(IEQ_Basis="Whole project (aggregate)",IF(RO_Area>0,SR_UDI_Area/RO_Area,""),PB_UDI_MIN)', "res", FMT_PCT, name="IEQ2_Pct")
    result(sh, "IEQ_2", pts="=" + ladder_pts("IEQ2_Pct", "LAD_IEQ2_T", "LAD_IEQ2_P"), maxpts=2, stat='=IF(NOT(ISNUMBER(IEQ2_Pct)),"Enter data",IF(R_IEQ_2_PTS>0,"Compliant","Not compliant"))', heading="Result – IEQ CR2")
    sh.section("4. IEQ CR3 – Outdoor Views (from the Space Register)")
    sh.kv("Share with views used (lowest building, or aggregate)", '=IF(IEQ_Basis="Whole project (aggregate)",IF(RO_Area>0,SR_View_Area/RO_Area,""),PB_VIEW_MIN)', "res", FMT_PCT, name="IEQ3_Pct")
    sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(IEQ3_Pct),IF(IEQ3_Pct>=GV_IEQ3_EX,"Yes","No"),"")', "calc", name="Ex_IEQ3")
    result(sh, "IEQ_3", pts='=IF(N(IEQ3_Pct)>=GV_IEQ3_VIEW,1,0)', maxpts=1, stat='=IF(NOT(ISNUMBER(IEQ3_Pct)),"Enter data",IF(R_IEQ_3_PTS>0,"Compliant","Not compliant"))', heading="Result – IEQ CR3")
    sh.section("5. IEQ CR4 – Minimise Indoor and Outdoor Pollutants")
    f, l = yn(sh, ["Entryway systems at least 2 m long at regularly used entrances", "Printer, chemical and janitor rooms isolated with 5 Pa negative pressure", "MERV 13 / EU7 filtration after flush-out",
                   "UV lamps in AHU cooling coils"], "Measure", opts="L_YesNo")
    sh.kv("Measures provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="IEQ4_N")
    result(sh, "IEQ_4", pts='=IF(IEQ4_N>=GV_IEQ4_MIN,1,0)', maxpts=1, stat='=IF(COUNTBLANK(%s)=ROWS(%s),"Enter data",IF(R_IEQ_4_PTS>0,"Compliant","Not compliant"))' % (rng(sh, f, l), rng(sh, f, l)), heading="Result – IEQ CR4")
    docs(sh, [("CR1: CO2 sensor layout and BMS set-points", "Both"), ("CR2: daylight simulation (or measurement) report by space with the 110-2,200 lux band", "Both"),
              ("CR3: floor plans with view lines and section showing 0.9-2.1 m sight lines", "Both"), ("CR4: entryway, room isolation, filter and UV lamp details", "Both")], "6. Documents to submit")
    return sh


def ieq5():
    sh = new_credit("IEQ CR5", "IEQ Credit 5 – Low-emitting Materials (3 points)", "Any three categories, one point each.", "IEQ")
    requirement(sh, [
        "Paints and coatings on 95% of interior wall and ceiling area within the VOC limits; adhesives and sealants within the limits; carpets with CRI Green Label Plus (at least 10% of carpet area); composite wood with no added urea-formaldehyde; "
        "new wood furniture (not for tenant-occupied) within the emission limits (systems furniture TVOC 0.5 mg/m3, formaldehyde 50 ppb, total aldehydes 100 ppb, 4-PCH 0.0065 mg/m3; seating 0.25, 25, 50, 0.325). [V3.0]",
    ])
    sh.section("2. Paints, coatings, adhesives and sealants")
    f, l = grid(sh, ["Product (make and model)", "Product type (VOC table)", "VOC (g/L, less water)", "Limit", "Within limit?", "Category"], 20, [
        dict(kind="in"), dict(kind="in", dv="VOC_NAME"), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IFERROR(INDEX(VOC_LIM,MATCH(C%d,VOC_NAME,0)),"")' % r),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(B%d="",NOT(ISNUMBER(D%d)),NOT(ISNUMBER(E%d))),"",IF(D%d<=E%d,"Yes","No"))' % (r, r, r, r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IFERROR(INDEX(VOC_CAT,MATCH(C%d,VOC_NAME,0)),"")' % r),
    ])
    pc = sh.kv("Interior wall and ceiling area painted with compliant products (share)", None, "in", FMT_PCT)
    cat, okc = colrng(sh, f, l, "G"), colrng(sh, f, l, "F")
    paint = 'AND(COUNTIFS({c},"Paint",{o},"Yes")>0,COUNTIFS({c},"Paint",{o},"No")=0,N({p})>=GV_IEQ5_PAINT)'.format(c=cat, o=okc, p=pc)
    adh = 'AND(COUNTIFS({c},"Adhesive",{o},"Yes")>0,COUNTIFS({c},"Adhesive",{o},"No")=0)'.format(c=cat, o=okc)
    sh.section("3. Other categories")
    cp = sh.kv("Carpets: CRI Green Label Plus (at least 10% of carpet area)?", None, "in", dv="L_YesNoNA")
    cw = sh.kv("Composite wood: no added urea-formaldehyde?", None, "in", dv="L_YesNoNA")
    fu = sh.kv("New wood furniture within the emission limits (owner-occupied only)?", None, "in", dv="L_YesNoNA")
    n = '(%s)+(%s)+(%s="Yes")+(%s="Yes")+AND(Is_Tenant=0,%s="Yes")' % (paint, adh, cp, cw, fu)
    sh.kv("Categories met", "=" + n, "calc", "0", name="IEQ5_N")
    result(sh, "IEQ_5", pts="=MIN(GV_IEQ5_MIN,IEQ5_N)", maxpts=3, stat='=IF(AND(COUNTA(%s)=0,%s=""),"Enter data",IF(R_IEQ_5_PTS>0,"Compliant","Not compliant"))' % (colrng(sh, f, l, "B"), cp), heading="4. Result")
    docs(sh, [("Product data sheets with VOC content; CRI Green Label Plus certificates; composite wood and furniture emission test reports", "Both")], "5. Documents to submit")
    return sh


def ieq678():
    sh = new_credit("IEQ CR6-8", "IEQ Credits 6-8 – Occupant Well-being Facilities (1); IAQ Testing Before Occupancy (2); IAQ Management During Construction (1)", "Credits 6 and 7 apply to owner-occupied buildings only.", "IEQ")
    requirement(sh, [
        "CR6 (owner-occupied): well-being facilities (gym, aerobics, yoga, meditation, indoor or outdoor games) for at least 5% of building occupants during the day. [V3.0]",
        "CR7 (owner-occupied): baseline IAQ test after construction and before occupancy: formaldehyde 27 ppb; PM10 50 ug/m3; TVOC 500 ug/m3; 4-PCH 6.5 ug/m3 (SBR latex carpet only); CO 9 ppm and at most 2 ppm above outdoor. At least one sampling point per 2,500 m2 per ventilation system or contiguous floor area, 1-2 m above floor, 4 hours minimum, finishes installed; retest after flush-out if needed. [V3.0]",
        "CR8: IAQ management plan during construction: scheduling, HVAC protection, housekeeping, isolation of clean areas, source control (NBC Part 7). [V3.0]",
    ])
    sh.section("2. IEQ CR6 – well-being facilities")
    cap = sh.kv("Occupants the facilities cater to at any time", None, "in", FMT_INT)
    sh.kv("Share of occupants", '=IF(N(FTE_Total)>0,N(%s)/FTE_Total,"")' % cap, "res", FMT_PCT, name="IEQ6_Pct")
    result(sh, "IEQ_6", pts='=IF(AND(Is_Tenant=0,N(IEQ6_Pct)>=GV_IEQ6_PCT),1,0)', maxpts=1,
           stat='=IF(Is_Tenant=1,"N/A – owner-occupied only",IF(NOT(ISNUMBER(IEQ6_Pct)),"Enter data",IF(R_IEQ_6_PTS>0,"Compliant","Not compliant")))', heading="Result – IEQ CR6")
    sh.section("3. IEQ CR7 – IAQ testing")
    pts_n = sh.kv("Sampling points tested", None, "in", FMT_INT)
    sh.kv("Sampling points needed (one per 2,500 m2 of regularly occupied area)", '=IF(RO_Area>0,ROUNDUP(RO_Area/GV_IEQ7_AREA,0),"")', "calc", FMT_INT, name="IEQ7_Req")
    rows = [("Formaldehyde (ppb)", "GV_IEQ7_HCHO"), ("PM10 (ug/m3)", "GV_IEQ7_PM10"), ("TVOC (ug/m3)", "GV_IEQ7_TVOC"), ("4-PCH (ug/m3) – SBR latex carpet only", "GV_IEQ7_PCH"), ("Carbon monoxide (ppm)", "GV_IEQ7_CO")]
    f, l = grid(sh, ["Parameter", "Highest measured value", "Limit", "Within limit?"], len(rows), [
        dict(kind="label", v=lambda r, i: rows[i][0]), dict(kind="in", fmt=FMT_NUM), dict(kind="calc", fmt=FMT_NUM, v=lambda r, i: "=" + rows[i][1]),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(NOT(ISNUMBER(C%d)),IF(%d=4,"N/A",""),IF(C%d<=D%d,"Yes","No"))' % (r, i + 1, r, r)),
    ])
    co = sh.kv("CO above outdoor (ppm)", None, "in", FMT_NUM)
    ok = 'AND(COUNTIF({r},"No")=0,COUNTBLANK({r})=0,N({c})<=GV_IEQ7_CO_OUT,N({p})>=N(IEQ7_Req))'.format(r=colrng(sh, f, l, "E"), c=co, p=pts_n)
    result(sh, "IEQ_7", pts='=IF(AND(Is_Tenant=0,%s),2,0)' % ok, maxpts=2,
           stat='=IF(Is_Tenant=1,"N/A – owner-occupied only",IF(NOT(ISNUMBER(%s)),"Enter data",IF(R_IEQ_7_PTS>0,"Compliant","Not compliant")))' % pts_n, heading="Result – IEQ CR7")
    sh.section("4. IEQ CR8 – IAQ management during construction")
    f, l = yn(sh, ["Scheduling of activities to limit contamination", "HVAC equipment protected during construction", "Housekeeping", "Isolation of clean areas", "Source control (NBC Part 7)"], "Plan element")
    result(sh, "IEQ_8", pts='=IF(%s="Compliant",1,0)' % all_yes(rng(sh, f, l)), maxpts=1, stat="=" + all_yes(rng(sh, f, l)), heading="Result – IEQ CR8")
    docs(sh, [("CR6: facility drawings and capacity calculation", "Both"), ("CR7: IAQ test report by an accredited laboratory with sampling locations", "Certification"),
              ("CR8: construction IAQ management plan and photographs", "Both")], "5. Documents to submit")
    return sh
