"""LPW V1.0 stage 3: Park Planning and Design credit tabs."""
from common import *
import lib
from lib import *
from whmax import mx, cap, na, mr_na, stat

V = "[LPW V1.0]"


def ppd_mr():
    sh = new_credit("PPD MR1-2", "PPD Mandatory Requirements 1 and 2 – Regulatory Compliance; Erosion and Sedimentation Control",
                    "Mandatory checklists. MR2 does not apply to interior fit-outs.", "PPD")
    requirement(sh, [
        "MR1: approved master / site plan and warehouse / building plans; NOC from the fire department; occupancy certificate, or completion status / certificate signed by the architect. Environmental clearance or EIA where the MoEF&CC notification requires it. " + V,
        "MR2: erosion control before, during and after construction to NBC 2016 Part 10 Section 1 Chapter 11; fertile topsoil (10-20 cm) stockpiled for reuse or donation (new projects); desilting chambers / sediment traps after occupancy; oil and grease traps at fuel stations and similar. Not applicable to interior fit-outs. " + V,
    ], "1. Guideline requirement")
    f, l = yn(sh, ["Approved master / site plan and warehouse / building plans", "NOC from the fire department",
                   "Occupancy certificate, or completion certificate signed by the architect (certification)", "Environmental clearance / EIA where the MoEF&CC notification requires it (N/A otherwise)"], "Requirement")
    result(sh, "PPD_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – PPD MR1")
    sh.section("2. PPD MR2 – Erosion and Sedimentation Control")
    f, l = yn(sh, ["Erosion control before and during construction per NBC 2016 Part 10 Section 1 Chapter 11 (N/A for existing)", "Fertile topsoil stockpiled for reuse or donation, or justification (N/A for existing)",
                   "Post-occupancy measures: desilting chambers, sediment traps", "Oil and grease traps at fuel stations and similar (N/A if none)"], "Measure")
    result(sh, "PPD_MR2", mr='IF(%s,"N/A",%s)' % (mr_na("PPD MR2"), all_yes(rng(sh, f, l))), heading="Result – PPD MR2")
    docs(sh, [
        ("MR1: approved drawings; fire NOC; EC / EIA where applicable", "Both"),
        ("MR1: occupancy or completion certificate", "Certification"),
        ("MR2: erosion control plan and drawings; topsoil stockpile or donation letter; photographs", "Both"),
    ], "3. Documents to submit")
    return sh


def ppd12():
    sh = new_credit("PPD CR1-2", "PPD Credits 1 and 2 – Green Cover (4); Heat Island Effect (4; fit-outs 2)", "", "PPD")
    requirement(sh, [
        "CR1 Case A (2 points): natural topography and / or green cover (native / adaptive vegetation, vertical landscaping; not creepers, potted plants, grass pavers or medians) on more than 12.5% of site = 1, more than 15% = 2. " + V,
        "CR1 Case B (1 point): 25 tree saplings per acre (existing and transplanted trees count), or preserve / transplant 75% of existing grown trees where there are at least 15 per acre. Case C (1 point): turf on at most 50% of the landscape. Cases B and C need at least 10% of the site landscaped. Exemplary: more than 17.5% green cover. Not applicable to fit-outs. " + V,
        "CR2 Case A roof (2 points): high-SRI material and / or vegetation on more than 50% of exposed roof = 1, more than 75% = 2 (fit-outs: more than 75% / 95%). Case B (1 point): more than 30% of uncovered parking shaded, open-grid, gravel or SRI 29-64. Case C (1 point): more than 25% of roads and pathways treated. Cases B and C not for fit-outs. Every step is a plain > (more than). " + V,
    ])
    sh.kv("Credit applicable to this scheme?", '=IF(%s,"No – not applicable","Yes")' % na("PPD CR1"), "calc", name="PPD1_App")
    sh.section("2. PPD CR1 – Green Cover")
    sh.kv("Case A: natural topography and green cover (Project Inputs)", "=Green_Cover", "calc", FMT_AREA)
    sh.kv("Case A share of site", '=IF(N(Site_Area)>0,Green_Cover/Site_Area,"")', "res", FMT_PCT, name="PPD1_Pct")
    sh.kv("Case A points", "=" + ladder_pts("PPD1_Pct", "LAD_PPD1_T", "LAD_PPD1_P"), "calc", "0", name="PPD1_PA")
    sh.kv("Landscaped share of site (Project Inputs)", "=Landscape_Pct", "calc", FMT_PCT)
    sh.kv("Case B: tree saplings in the ground (including existing and transplanted trees)", None, "in", FMT_INT, name="PPD1_Saplings")
    sh.kv("Case B: saplings required (25 per acre)", '=IF(N(Site_Area)>0,ROUNDUP(GV_PPD1_SAPLINGS*Site_Area/GV_ACRE,0),"")', "calc", FMT_INT, name="PPD1_Req")
    ex = sh.kv("Case B Option 2: existing grown trees on site", None, "in", FMT_INT)
    kp = sh.kv("Case B Option 2: preserved or transplanted", None, "in", FMT_INT)
    sh.kv("Case B Option 2: trees per acre", '=IF(N(Site_Area)>0,N(%s)/(Site_Area/GV_ACRE),"")' % ex, "calc", "0.0")
    sh.kv("Case B Option 2: share preserved", '=IF(N(%s)>0,N(%s)/%s,"")' % (ex, kp, ex), "calc", FMT_PCT, name="PPD1_Pres")
    sh.kv("Case B point", '=IF(N(Landscape_Pct)<GV_PPD1_LAND,0,IF(OR(AND(ISNUMBER(PPD1_Req),N(PPD1_Saplings)>=PPD1_Req),AND(N(%s)/MAX(1,N(Site_Area)/GV_ACRE)>=GV_PPD1_TREES_ACRE,N(PPD1_Pres)>=GV_PPD1_PRESERVE)),1,0))' % ex, "calc", "0", name="PPD1_PB")
    sh.kv("Case C: turf share of landscape", '=IF(N(Landscape_Area)>0,Sum_Turf/Landscape_Area,"")', "res", FMT_PCT, name="PPD1_Turf")
    sh.kv("Case C point", '=IF(AND(N(Landscape_Pct)>=GV_PPD1_LAND,ISNUMBER(PPD1_Turf),N(PPD1_Turf)<=GV_PPD1_TURF),1,0)', "calc", "0", name="PPD1_PC")
    sh.kv("Exemplary performance eligible?", '=IF(AND(PPD1_App="Yes",N(PPD1_Pct)>GV_PPD1_EX),"Yes","No")', "calc", name="Ex_PPD1")
    result(sh, "PPD_1", pts="=IF(PPD1_App<>\"Yes\",0,%s)" % cap("PPD CR1", "PPD1_PA+PPD1_PB+PPD1_PC"), maxpts=4,
           stat=stat("PPD CR1", "R_PPD_1_PTS>0", "N(Site_Area)>0"), heading="Result – PPD CR1")

    sh.section("3. PPD CR2 – Heat Island Effect, roof (Case A)")
    sh.kv("Exposed roof area including covered parking, docking and utility roofs (Project Inputs)", "=Roof_Exposed", "calc", FMT_AREA)
    f, l = grid(sh, ["Roof finish", "Slope", "Area (m2)", "SRI (test report)", "Meets SRI?"], 10, [
        dict(kind="in"), dict(kind="in", dv="L_Slope"), dict(kind="in", fmt=FMT_AREA), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(C%d="",NOT(ISNUMBER(E%d))),"",IF(LEFT(C%d,3)="Low",IF(E%d>=GV_PPD2_SRI_LOW,"Yes","No"),IF(AND(E%d>=GV_PPD2_SRI_STEEP_MIN,E%d<=GV_PPD2_SRI_STEEP_MAX),"Yes","No")))' % (r, r, r, r, r, r)),
    ])
    hi = sh.kv("High-SRI roof area", '=SUMIFS(%s,%s,"Yes")' % (colrng(sh, f, l, "D"), colrng(sh, f, l, "F")), "calc", FMT_AREA)
    vg = sh.kv("Vegetated roof area", "=Sum_GreenRoof", "in", FMT_AREA, note="Defaults to the green roof area on Project Inputs.")
    sh.kv("Roof share treated", '=IF(N(Roof_Exposed)>0,MIN(1,(%s+N(%s))/Roof_Exposed),"")' % (hi, vg), "res", FMT_PCT, name="PPD2_Roof")
    sh.kv("Roof points", '=IF(Is_FitOut=1,%s,%s)' % (ladder_pts("PPD2_Roof", "LAD_PPD2_RF_T", "LAD_PPD2_RF_P"), ladder_pts("PPD2_Roof", "LAD_PPD2_R_T", "LAD_PPD2_R_P")), "calc", "0", name="PPD2_PA")
    sh.section("4. PPD CR2 – uncovered parking and roads (Cases B and C, not fit-outs)")
    pa = sh.kv("Uncovered parking areas and driveways (m2)", None, "in", FMT_AREA)
    pt = sh.kv("Of which shaded (trees / buildings post noon), open-grid, gravel or SRI 29-64 (m2)", None, "in", FMT_AREA)
    sh.kv("Parking share treated", '=IF(N(%s)>0,MIN(1,N(%s)/%s),"")' % (pa, pt, pa), "res", FMT_PCT, name="PPD2_Park")
    ra = sh.kv("Roads and pathways (m2)", None, "in", FMT_AREA)
    rt = sh.kv("Of which shaded, open-grid / grass pavers or SRI 29-64 (m2)", None, "in", FMT_AREA)
    sh.kv("Roads and pathways share treated", '=IF(N(%s)>0,MIN(1,N(%s)/%s),"")' % (ra, rt, ra), "res", FMT_PCT, name="PPD2_Road")
    sh.kv("Parking point", '=IF(AND(Is_FitOut=0,N(PPD2_Park)>GV_PPD2_PARK),1,0)', "calc", "0", name="PPD2_PB")
    sh.kv("Roads point", '=IF(AND(Is_FitOut=0,N(PPD2_Road)>GV_PPD2_ROAD),1,0)', "calc", "0", name="PPD2_PC")
    sh.kv("Exemplary performance eligible?", '=IF(OR(AND(Is_FitOut=0,N(PPD2_Roof)>GV_PPD2_EX_ROOF),N(PPD2_Park)>GV_PPD2_EX_PARK,N(PPD2_Road)>GV_PPD2_EX_ROAD),"Yes","No")', "calc", name="Ex_PPD2")
    result(sh, "PPD_2", pts="=" + cap("PPD CR2", "PPD2_PA+PPD2_PB+PPD2_PC"), maxpts="4 (fit-outs 2)",
           stat=stat("PPD CR2", "R_PPD_2_PTS>0", "OR(N(Roof_Exposed)>0,N(%s)>0)" % pa), heading="Result – PPD CR2")
    docs(sh, [
        ("CR1: site plan marking natural topography and green cover with areas; species list; tree survey and sapling plan; landscape plan with turf area", "Both"),
        ("CR2: roof plan with exposed roof, finishes and vegetated areas; SRI test reports; site plan marking treated parking and roads; shading analysis (21 September, 3 pm) if building shade is used", "Both"),
        ("Photographs and purchase invoices", "Certification"),
    ], "5. Documents to submit")
    return sh


def ppd35():
    sh = new_credit("PPD CR3-5", "PPD Credits 3-5 – Access to Public Transport (1); Pedestrian Network (2); Docking Facilities at Warehouses (2; fit-outs 1)", "", "PPD")
    requirement(sh, [
        "CR3 (1 point): within 1 km walking distance of an intra-city railway station, bus stop or other public transport (warehouses in a park may measure from the park entrance); or shuttle service for at least 50% of occupants. " + V,
        "CR4 (2 points, not fit-outs): pedestrian network between warehouses and amenities shaded by trees or structures and lit to 30-100 lux (NBC 2016 Part 8). " + V,
        "CR5 Case A docking bays (not fit-outs): owner-occupied 1 point by the formula bays = (trucks per year x hours per truck / work hours per year) x factor of safety (default 25%), or 1 bay per 12,000 sq ft of storage; tenant-occupied 1 bay per 12,000 sq ft = 1, per 10,000 sq ft = 2. Case B (1 point, not tenant-occupied): dock levellers to EN 1398:2009 in at least 25% of bays. Exemplary: levellers in 50% of bays (owner, fit-out) or 25% (tenant). " + V,
    ])
    sh.section("2. PPD CR3 – Access to Public Transport")
    sh.kv("Walking distance from the entrance to the nearest public transport stop (m)", None, "in", FMT_INT, name="PPD3_Dist")
    sh.kv("Shuttle service: share of occupants served", None, "in", FMT_PCT, name="PPD3_Shuttle")
    result(sh, "PPD_3", pts='=IF(OR(AND(ISNUMBER(PPD3_Dist),PPD3_Dist<=GV_PPD3_DIST),N(PPD3_Shuttle)>=GV_PPD3_SHUTTLE),1,0)', maxpts=1,
           stat=stat("PPD CR3", "R_PPD_3_PTS>0", "OR(ISNUMBER(PPD3_Dist),ISNUMBER(PPD3_Shuttle))"), heading="Result – PPD CR3")
    sh.section("3. PPD CR4 – Pedestrian Network")
    sh.kv("Lowest average illuminance on the pedestrian network (lux)", None, "in", FMT_INT, name="PPD4_Lux")
    sh.kv("Highest average illuminance on the pedestrian network (lux)", None, "in", FMT_INT, name="PPD4_LuxMax")
    sh.kv("Pedestrian network shaded by trees or structured cover (or building shade post noon)?", None, "in", dv="L_YesNo", name="PPD4_Shade")
    result(sh, "PPD_4", pts='=IF(%s,0,IF(AND(PPD4_Shade="Yes",N(PPD4_Lux)>=GV_PPD4_LUX_MIN,ISNUMBER(PPD4_LuxMax),N(PPD4_LuxMax)<=GV_PPD4_LUX_MAX),2,0))' % na("PPD CR4"), maxpts=2,
           stat=stat("PPD CR4", "R_PPD_4_PTS>0", 'PPD4_Shade<>""'), heading="Result – PPD CR4")
    sh.section("4. PPD CR5 – Docking Facilities")
    sh.kv("Storage area (Project Inputs, m2)", "=WH_Storage", "calc", FMT_AREA)
    sh.kv("Storage area (sq ft)", "=N(WH_Storage)*GV_SQFT", "calc", FMT_INT, name="PPD5_SqFt")
    sh.kv("Docking bays provided (Project Inputs)", "=WH_Docks", "calc", FMT_INT)
    sh.kv("Bays needed at 1 per 12,000 sq ft", '=IF(PPD5_SqFt>0,ROUNDUP(PPD5_SqFt/GV_PPD5_SQFT1,0),"")', "calc", FMT_INT, name="PPD5_Req1")
    sh.kv("Bays needed at 1 per 10,000 sq ft", '=IF(PPD5_SqFt>0,ROUNDUP(PPD5_SqFt/GV_PPD5_SQFT2,0),"")', "calc", FMT_INT, name="PPD5_Req2")
    t = sh.kv("Option 1 (owner): trucks serviced per year (T)", None, "in", FMT_INT)
    h = sh.kv("Option 1: hours to load / unload one truck (H)", None, "in", FMT_NUM)
    w = sh.kv("Option 1: work hours per year (W = days x hours per day)", None, "in", FMT_INT)
    fs = sh.kv("Option 1: factor of safety", "=GV_PPD5_FOS", "in", FMT_PCT, note="25% by default; justify any other value.")
    sh.kv("Option 1: bays needed", '=IF(N(%s)>0,ROUNDUP(N(%s)*N(%s)/%s*(1+N(%s)),0),"")' % (w, t, h, w, fs), "calc", FMT_INT, name="PPD5_ReqF")
    sh.kv("Case A points", '=IF(Is_FitOut=1,0,IF(Is_Tenant=1,IF(AND(ISNUMBER(PPD5_Req2),N(WH_Docks)>=PPD5_Req2),2,IF(AND(ISNUMBER(PPD5_Req1),N(WH_Docks)>=PPD5_Req1),1,0)),'
          'IF(OR(AND(ISNUMBER(PPD5_ReqF),N(WH_Docks)>=PPD5_ReqF),AND(ISNUMBER(PPD5_Req1),N(WH_Docks)>=PPD5_Req1)),1,0)))', "calc", "0", name="PPD5_PA")
    lv = sh.kv("Case B: docking bays with EN 1398 dock levellers", None, "in", FMT_INT)
    sh.kv("Case B: share of bays", '=IF(N(WH_Docks)>0,N(%s)/WH_Docks,"")' % lv, "res", FMT_PCT, name="PPD5_Lev")
    sh.kv("Case B point", '=IF(AND(Is_Tenant=0,N(PPD5_Lev)>=GV_PPD5_LEV),1,0)', "calc", "0", name="PPD5_PB")
    sh.kv("Exemplary performance eligible?", '=IF(N(PPD5_Lev)>=IF(Is_Tenant=1,GV_PPD5_EX_T,GV_PPD5_EX_O),"Yes","No")', "calc", name="Ex_PPD5")
    result(sh, "PPD_5", pts="=" + cap("PPD CR5", "PPD5_PA+PPD5_PB"), maxpts="2 (fit-outs 1)",
           stat=stat("PPD CR5", "R_PPD_5_PTS>0", "N(WH_Docks)>0"), heading="Result – PPD CR5")
    docs(sh, [
        ("CR3: vicinity map with walking route to public transport; or shuttle contract", "Both"),
        ("CR4: pedestrian network plan with shading and lighting layout; illuminance calculation", "Both"),
        ("CR5: storage area and docking bay calculation; dock leveller specifications to EN 1398", "Both"),
    ], "5. Documents to submit")
    return sh
