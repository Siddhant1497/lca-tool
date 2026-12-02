"""Factory V2.0 stage 3: Site Selection and Planning credit tabs."""
from common import *
import lib
from lib import *

CAT1 = ["Grocery / retail store", "School", "Bank / ATM", "Restaurant", "Multipurpose hall", "Fire station", "Clinic / hospital / dental", "Pharmacy", "Courier / post office"]
CAT2 = ["First aid room", "Creche", "Lockers and showers", "Canteen", "Resting rooms", "Gymnasium"]


def ssp_mr():
    sh = new_credit("SSP MR1-2", "SSP Mandatory Requirements 1 and 2 – Local Building Regulations; Soil Erosion Control",
                    "Mandatory checklists. Each requirement must be met for certification.", "SSP")
    requirement(sh, [
        "MR1: approved site / building plan; all statutory approvals; consent to operate; occupancy certificate (certification); declaration that no approval is pending. [Factory V2.0]",
        "MR2, new factory: erosion and sedimentation control before and during construction per NBC 2016 Part 10 Section 1; topsoil (top 20 cm) stockpiled and reused or donated; post-occupancy erosion control; operation and maintenance plan. [Factory V2.0]",
        "MR2, existing factory: post-occupancy erosion control measures and an operation and maintenance plan. [Factory V2.0]",
    ], "1. Guideline requirement")
    f, l = yn(sh, ["Approved site plan and / or building plans", "All statutory approvals for the factory", "Consent to operate from the State Pollution Control Board",
                   "Occupancy certificate (certification stage)", "Declaration that no statutory approval is pending"], "Requirement")
    result(sh, "SSP_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – SSP MR1")
    sh.section("2. SSP MR2 – Soil Erosion Control")
    f, l = yn(sh, ["New factory: erosion and sedimentation control plan before and during construction per NBC 2016 Part 10 Section 1 (N/A for existing)",
                   "New factory: topsoil (top 20 cm) stockpiled and reused on site or donated (N/A for existing)",
                   "Post-occupancy erosion control measures", "Operation and maintenance plan for the erosion control measures"], "Measure")
    result(sh, "SSP_MR2", mr=all_yes(rng(sh, f, l)), heading="Result – SSP MR2")
    docs(sh, [
        ("MR1: approved drawings; statutory approvals; consent to operate; declaration that no approval is pending", "Both"),
        ("MR1: occupancy certificate", "Certification"),
        ("MR2: erosion control narrative and drawings; topsoil stockpile location or donation letter; O&M plan; photographs", "Both"),
    ], "3. Documents to submit")
    return sh


def ssp12():
    sh = new_credit("SSP CR1-2", "SSP Credits 1 and 2 – Proximity to Public Transport (1); Basic Amenities (2)", "", "SSP")
    requirement(sh, [
        "CR1 (1 point): Option 1 – the factory entrance is within 2.0 km walking distance of a rail station, bus stop or other public transport; or Option 2 – shuttle service for at least 50% of employees. [Factory V2.0]",
        "CR2 (2 points): at least three Category 1 amenities within 2 km (1 point) and at least three Category 2 amenities in-situ (1 point). Category 1: grocery / retail, school, bank, restaurant, multipurpose hall, fire station, clinic / hospital / dental, pharmacy, courier. Category 2: first aid, creche, lockers and showers, canteen, resting rooms, gymnasium. [Factory V2.0]",
    ])
    sh.section("2. SSP CR1 – Proximity to Public Transport")
    sh.kv("Option 1: walking distance from the entrance to the nearest public transport stop (m)", None, "in", FMT_INT, name="SSP1_Dist")
    sh.kv("Option 2: share of employees served by the shuttle service", None, "in", FMT_PCT, name="SSP1_Shuttle")
    result(sh, "SSP_1", pts='=IF(OR(AND(ISNUMBER(SSP1_Dist),SSP1_Dist<=GV_SSP1_DIST),N(SSP1_Shuttle)>=GV_SSP1_SHUTTLE),1,0)', maxpts=1,
           stat='=IF(AND(NOT(ISNUMBER(SSP1_Dist)),NOT(ISNUMBER(SSP1_Shuttle))),"Enter data",IF(R_SSP_1_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR1")
    sh.section("3. SSP CR2 – Basic Amenities")
    sh.sub("3.1 Category 1 – within 2 km of the factory")
    f, l = grid(sh, ["Amenity", "Name of facility", "Distance (m)", "Functional?", "Counts?"], len(CAT1), [
        dict(kind="label", v=lambda r, i: CAT1[i]), dict(kind="in"), dict(kind="in", fmt=FMT_INT), dict(kind="in", align="center", dv="L_YesNo"),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IF(AND(ISNUMBER(D%d),D%d<=GV_SSP2_DIST,E%d="Yes"),1,0)' % (r, r, r)),
    ])
    sh.kv("Category 1 amenities counted", "=SUM(%s)" % colrng(sh, f, l, "F"), "calc", "0", name="SSP2_N1")
    sh.sub("3.2 Category 2 – in-situ (within the factory premises)")
    f, l = grid(sh, ["Amenity", "Location / drawing reference", "Capacity", "Provided?", "Counts?"], len(CAT2), [
        dict(kind="label", v=lambda r, i: CAT2[i]), dict(kind="in"), dict(kind="in"), dict(kind="in", align="center", dv="L_YesNo"),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IF(E%d="Yes",1,0)' % r),
    ])
    sh.kv("Category 2 amenities counted", "=SUM(%s)" % colrng(sh, f, l, "F"), "calc", "0", name="SSP2_N2")
    result(sh, "SSP_2", pts="=IF(SSP2_N1>=GV_SSP2_N,1,0)+IF(SSP2_N2>=GV_SSP2_N,1,0)", maxpts=2,
           stat='=IF(SSP2_N1+SSP2_N2=0,"Enter data",IF(R_SSP_2_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR2")
    docs(sh, [
        ("CR1: vicinity map with scale showing the walking route to public transport; or shuttle contract with routes, frequency, capacity and employee count", "Both"),
        ("CR2: vicinity map marking Category 1 amenities within 2 km; site plan / drawings of Category 2 amenities; photographs (certification)", "Both"),
    ], "4. Documents to submit")
    return sh


def ssp34():
    sh = new_credit("SSP CR3-4", "SSP Credits 3 and 4 – Natural Topography or Vegetation (2); Urban Heat Island Mitigation (4)", "", "SSP")
    requirement(sh, [
        "CR3 Option 1: natural topography / landscape retained or restored on the ground on at least 20% of site area = 1, 30% = 2. Option 2: vegetation over built structures and ground on at least 30% = 1, 40% = 2. Exemplary: more than 40% natural topography / landscape. [Factory V2.0]",
        "CR4 roof (2 points): high-reflective (SRI) material and / or vegetation on more than 50% of the exposed roof = 1, more than 75% = 2. SRI at least 78 for low-sloped roofs (below 2:12) and 29-64 for steep roofs. Covered parking with a roof counts as roof. [Factory V2.0]",
        "CR4 non-roof (2 points): tree shade, open-grid pavers or hardscape with SRI 29-64 on more than 50% of exposed non-roof impervious area = 1, more than 75% = 2. Exemplary: UHI measures on 95% of the roof. The guide prints a plain > for these steps (strictly more than). [Factory V2.0]",
    ])
    sh.section("2. SSP CR3 – Natural Topography or Vegetation")
    ret = sh.kv("Option 1: natural topography / landscape on the ground (m2)", "=N(Veg_Existing)+Sum_Veg", "in", FMT_AREA,
                note="Defaults to retained landscape plus ground vegetation from Project Inputs; overwrite if different. Turf is not natural landscape.")
    sh.kv("Option 1 share of site", '=IF(N(Site_Area)>0,N(%s)/Site_Area,"")' % ret, "res", FMT_PCT, name="SSP3_RetPct")
    sh.kv("Option 2: vegetation on ground and built structures (m2)", "=Veg_Total+N(Veg_Existing)", "calc", FMT_AREA, name="SSP3_Veg")
    sh.kv("Option 2 share of site", '=IF(N(Site_Area)>0,SSP3_Veg/Site_Area,"")', "res", FMT_PCT, name="SSP3_VegPct")
    sh.kv("Option 1 points", "=" + ladder_pts("SSP3_RetPct", "LAD_SSP3A_T", "LAD_SSP3A_P"), "calc", "0", name="SSP3_P1")
    sh.kv("Option 2 points", "=" + ladder_pts("SSP3_VegPct", "LAD_SSP3B_T", "LAD_SSP3B_P"), "calc", "0", name="SSP3_P2")
    sh.kv("Exemplary performance eligible?", '=IF(N(SSP3_RetPct)>GV_SSP3_EX,"Yes","No")', "calc", name="Ex_SSP3")
    result(sh, "SSP_3", pts="=MAX(SSP3_P1,SSP3_P2)", maxpts=2, stat='=IF(N(Site_Area)=0,"Enter data",IF(R_SSP_3_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR3")

    sh.section("3. SSP CR4 – Urban Heat Island Mitigation, roof")
    sh.kv("Exposed roof area including covered parking (Project Inputs)", "=Roof_Exposed", "calc", FMT_AREA)
    f, l = grid(sh, ["Roof finish", "Slope", "Area (m2)", "SRI (test report)", "Meets SRI?"], 10, [
        dict(kind="in"), dict(kind="in", dv="L_Slope"), dict(kind="in", fmt=FMT_AREA), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(C%d="",NOT(ISNUMBER(E%d))),"",IF(LEFT(C%d,3)="Low",IF(E%d>=GV_SSP4_SRI_LOW,"Yes","No"),IF(AND(E%d>=GV_SSP4_SRI_STEEP_MIN,E%d<=GV_SSP4_SRI_STEEP_MAX),"Yes","No")))' % (r, r, r, r, r, r)),
    ])
    hi = sh.kv("High-SRI roof area", '=SUMIFS(%s,%s,"Yes")' % (colrng(sh, f, l, "D"), colrng(sh, f, l, "F")), "calc", FMT_AREA)
    vg = sh.kv("Vegetated roof area", "=Sum_GreenRoof", "in", FMT_AREA, note="Defaults to green roof area on Project Inputs.")
    sh.kv("Roof share treated (high-SRI + vegetation)", '=IF(N(Roof_Exposed)>0,MIN(1,(%s+N(%s))/Roof_Exposed),"")' % (hi, vg), "res", FMT_PCT, name="SSP4_RoofPct")
    sh.kv("Roof points", "=" + ladder_gt("SSP4_RoofPct", "LAD_SSP4_T", "LAD_SSP4_P"), "calc", "0", name="SSP4_P1")
    sh.section("4. SSP CR4 – Urban Heat Island Mitigation, non-roof")
    sh.kv("Exposed non-roof impervious area (Project Inputs)", "=NonRoof_Exposed", "calc", FMT_AREA)
    a1 = sh.kv("Area under tree shade", None, "in", FMT_AREA)
    a2 = sh.kv("Open-grid pavers", None, "in", FMT_AREA)
    a3 = sh.kv("Hardscape with SRI 29-64", None, "in", FMT_AREA)
    sh.kv("Non-roof share treated", '=IF(N(NonRoof_Exposed)>0,MIN(1,(N(%s)+N(%s)+N(%s))/NonRoof_Exposed),"")' % (a1, a2, a3), "res", FMT_PCT, name="SSP4_NRPct")
    sh.kv("Non-roof points", "=" + ladder_gt("SSP4_NRPct", "LAD_SSP4_T", "LAD_SSP4_P"), "calc", "0", name="SSP4_P2")
    sh.kv("Exemplary performance eligible?", '=IF(N(SSP4_RoofPct)>=GV_SSP4_EX,"Yes","No")', "calc", name="Ex_SSP4")
    result(sh, "SSP_4", pts="=SSP4_P1+SSP4_P2", maxpts=4, stat='=IF(AND(N(Roof_Exposed)=0,N(NonRoof_Exposed)=0),"Enter data",IF(R_SSP_4_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR4")
    docs(sh, [
        ("CR3: site plan marking natural topography / landscape and vegetation over structures with areas; landscape calculation", "Both"),
        ("CR4: roof plan with exposed roof area, finishes and vegetated areas; site plan marking tree shade, open-grid pavers and SRI hardscape", "Both"),
        ("CR4: SRI test reports or manufacturer data; purchase invoices and photographs", "Certification"),
    ], "5. Documents to submit")
    return sh


def ssp5_8():
    sh = new_credit("SSP CR5-8", "SSP Credits 5-8 – Green Transportation (3); Universal Design (2); Light Pollution Reduction (1); Green Education and Awareness (1)", "", "SSP")
    requirement(sh, [
        "CR5 (3 points): Option 1 – EV charging infrastructure for at least 10% of total parking capacity (two- and four-wheelers) = 1, 20% = 2; and Option 2 – eco-friendly (non-fossil fuel) transport service for employees, with an agreement of at least 3 years = 1. [Factory V2.0]",
        "CR6 (2 points): universal design per NBC 2016 – preferred parking within 30 m of the entrance, easy access to the main entrance, uniform floor level or ramps, accessible restrooms and visual warning signage. [Factory V2.0]",
        "CR7 (1 point): no exterior fixture emits more than 5% of its lumens at or above 90 degrees from nadir, and exterior LPD at least 30% below ASHRAE 90.1-2016 Section 9.4.2-2. [Factory V2.0]",
        "CR8 (1 point): at least two of – promotional materials on green features; permanent educational signage; at least two outreach programmes a year. [Factory V2.0]",
    ])
    sh.section("2. SSP CR5 – Green Transportation")
    sh.kv("Total parking capacity (Project Inputs, two- and four-wheelers including visitors)", "=Park_Total", "calc", FMT_INT)
    ev = sh.kv("Option 1: parking spaces with EV charging", None, "in", FMT_INT)
    sh.kv("Option 1 share of total parking capacity", '=IF(N(Park_Total)>0,N(%s)/Park_Total,"")' % ev, "res", FMT_PCT, name="SSP5_EVPct")
    sh.kv("Option 1 points", "=" + ladder_pts("SSP5_EVPct", "LAD_SSP5_T", "LAD_SSP5_P"), "calc", "0", name="SSP5_P1")
    sv = sh.kv("Option 2: eco-friendly (non-fossil fuel) transport service for employees?", None, "in", dv="L_YesNo")
    yr = sh.kv("Option 2: agreement period (years)", None, "in", FMT_NUM)
    sh.kv("Option 2 points", '=IF(AND(%s="Yes",N(%s)>=GV_SSP5_YEARS),1,0)' % (sv, yr), "calc", "0", name="SSP5_P2")
    result(sh, "SSP_5", pts="=SSP5_P1+SSP5_P2", maxpts=3, stat='=IF(AND(NOT(ISNUMBER(%s)),%s=""),"Enter data",IF(R_SSP_5_PTS>0,"Compliant","Not compliant"))' % (ev, sv), heading="Result – SSP CR5")
    sh.section("3. SSP CR6 – Universal Design")
    f, l = yn(sh, ["Preferred parking for differently abled within 30 m of the entrance", "Easy access to the main entrance", "Uniform floor level, or ramps with handrails where levels change",
                   "Accessible restrooms", "Visual warning signage"], "Provision (NBC 2016)")
    result(sh, "SSP_6", pts='=IF(%s="Compliant",2,0)' % all_yes(rng(sh, f, l)), maxpts=2, stat="=" + all_yes(rng(sh, f, l)), heading="Result – SSP CR6")
    sh.section("4. SSP CR7 – Light Pollution Reduction")
    up = sh.kv("Highest share of fixture lumens at or above 90 degrees from nadir", None, "in", FMT_PCT, name="SSP7_Up")
    sh.kv("Exterior LPD reduction against ASHRAE 90.1-2016 Section 9.4.2-2", None, "in", FMT_PCT, name="SSP7_LPD")
    result(sh, "SSP_7", pts='=IF(AND(ISNUMBER(SSP7_Up),SSP7_Up<=GV_SSP7_UP,N(SSP7_LPD)>=GV_SSP7_LPD),1,0)', maxpts=1,
           stat='=IF(NOT(ISNUMBER(SSP7_LPD)),"Enter data",IF(R_SSP_7_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR7")
    sh.section("5. SSP CR8 – Green Education and Awareness")
    f, l = yn(sh, ["Promotional materials on the green features (brochures, website, video)", "Permanent educational signage on site", "At least two outreach programmes a year"], "Activity", opts="L_YesNo")
    sh.kv("Activities provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="SSP8_N")
    result(sh, "SSP_8", pts="=IF(SSP8_N>=GV_SSP8_N,1,0)", maxpts=1, stat='=IF(COUNTBLANK(%s)=ROWS(%s),"Enter data",IF(R_SSP_8_PTS>0,"Compliant","Not compliant"))' % (rng(sh, f, l), rng(sh, f, l)), heading="Result – SSP CR8")
    docs(sh, [
        ("CR5: parking layout marking EV charging points; charger specifications; transport service agreement (3 years or more) and vehicle details", "Both"),
        ("CR6: drawings of accessible parking, entrance, ramps, restrooms and signage; photographs", "Both"),
        ("CR7: exterior lighting layout, fixture cut-sheets with lumen distribution, LPD calculation", "Both"),
        ("CR8: copies of promotional material, signage photographs, outreach programme plan and records", "Both"),
    ], "6. Documents to submit")
    return sh
