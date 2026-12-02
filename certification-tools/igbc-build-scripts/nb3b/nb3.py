"""NB V3 stage 3: Sustainable Architecture and Design; Site Selection and Planning credit tabs."""
from common import *
import lib
from lib import *

AMENITIES = ["ATM / Bank", "Clinic / Hospital", "Crèche / School", "Grocery / Supermarket", "Laundry / Dry cleaners", "Park / Garden", "Pharmacy", "Post office / Courier",
             "Restaurant / Cafeteria", "Service apartment / Hotel", "Sports club / Fitness centre / Gym", "Theatre", "Utility bill payment centre"]


def sa():
    sh = new_credit("SA CR1-3", "SA Credits 1-3 – Integrated Design Approach (1); Site Preservation (2); Passive Architecture (2)",
                    "Sustainable Architecture and Design. Each credit has its own result block.", "SA")
    requirement(sh, [
        "SA CR1 (1 point): involve a multi-disciplinary team (architect, commissioning authority, energy modeller, facility manager, general contractor, green building consultant, interior designer, landscape architect, MEP, project manager, structural) at each stage; document at least three meetings at different stages. [V3.0]",
        "SA CR2 (2 points): one point for each of – at least 10% of existing topography / landscape undisturbed; 75% of existing trees preserved; at least 50% of natural rocks retained (by surface area, outside the footprint); site contour retained on at least 50% of the site (sites with slope of 25% or more); 100% of water bodies and channels retained. [V3.0]",
        "SA CR3 (2 points): Option 1 simulation – energy saved by passive measures alone at least 2% = 1, at least 4% = 2. Option 2 prescriptive – 1 point each (maximum 2): 80% of exterior openings shaded with projection factor 0.5; skylights to ECBC 2007 Table 4.6; daylighting 110-2,200 lux in 50% of regularly occupied spaces (clear sky, 21 September, noon); passive cooling / heating technologies; other passive measures. [V3.0]",
    ])
    sh.section("2. SA CR1 – Integrated Design Approach")
    m = sh.kv("Documented integrated design meetings held at different stages", None, "in", FMT_INT, name="SA1_Meet")
    f, l = yn(sh, ["Architect", "Commissioning authority", "Energy modeller", "Facility manager", "General contractor", "Green building consultant", "Interior designer", "Landscape architect",
                   "MEP consultant", "Project manager", "Structural consultant"], "Team member involved", opts="L_YesNoNA")
    result(sh, "SA_1", pts='=IF(AND(N(SA1_Meet)>=GV_SA1_MEET,COUNTIF(%s,"No")=0,COUNTIF(%s,"Yes")>0),1,0)' % (rng(sh, f, l), rng(sh, f, l)), maxpts=1,
           stat='=IF(NOT(ISNUMBER(SA1_Meet)),"Enter data",IF(N(R_SA_1_PTS)>0,"Compliant","Not compliant"))', heading="Result – SA CR1")

    sh.section("3. SA CR2 – Site Preservation")
    t1 = sh.kv("Existing topography / landscape left undisturbed (share of site)", None, "in", FMT_PCT, name="SA2_Topo")
    t2 = sh.kv("Existing trees preserved (share of existing trees)", None, "in", FMT_PCT, name="SA2_Trees")
    t3 = sh.kv("Natural rocks retained (share by surface area, outside footprint)", None, "in", FMT_PCT, name="SA2_Rocks")
    sl = sh.kv("Site slope is 25% (4:1) or more?", None, "in", dv="L_YesNo")
    t4 = sh.kv("Site contour retained (share of site including footprint)", None, "in", FMT_PCT)
    t5 = sh.kv("All water bodies and channels retained (100%)?", None, "in", dv="L_YesNoNA")
    cnt = ('(N({a})>=GV_SA2_TOPO)+(N({b})>=GV_SA2_TREES)+(N({c})>=GV_SA2_ROCKS)+AND({s}="Yes",N({d})>=GV_SA2_CONTOUR)+({e}="Yes")').format(a=t1, b=t2, c=t3, s=sl, d=t4, e=t5)
    sh.kv("Measures met", "=" + cnt, "calc", "0", name="SA2_N")
    result(sh, "SA_2", pts="=MIN(GV_SA2_MAX,SA2_N)", maxpts=2, stat='=IF(COUNTA(%s,%s,%s,%s)=0,"Enter data",IF(SA2_N>0,"Compliant","Not compliant"))' % (t1, t2, t3, t5), heading="Result – SA CR2")

    sh.section("4. SA CR3 – Passive Architecture")
    sh.sub("4.1 Option 1 – simulation")
    s = sh.kv("Annual energy saved by passive measures alone (share of total annual energy)", None, "in", FMT_PCT, name="SA3_Sav")
    p1 = sh.kv("Option 1 points", "=" + ladder_pts("SA3_Sav", "LAD_SA3_T", "LAD_SA3_P"), "calc", "0", name="SA3_P1")
    sh.sub("4.2 Option 2 – prescriptive measures")
    o1 = sh.kv("Exterior openings shaded with projection factor of at least 0.5 (share)", None, "in", FMT_PCT)
    o2 = sh.kv("Skylights meet ECBC 2007 Table 4.6 (U-value and SHGC)?", None, "in", dv="L_YesNoNA")
    o3 = sh.kv("Regularly occupied spaces at 110-2,200 lux (share)", "=IF(RO_Area>0,SR_UDI_Area/RO_Area,\"\")", "calc", FMT_PCT, note="From the Space Register; overwrite only with a separate study.")
    o4 = sh.kv("Passive cooling / heating technologies implemented?", None, "in", dv="L_YesNo")
    o5 = sh.kv("Other passive measures implemented and quantified?", None, "in", dv="L_YesNo")
    n2 = '(N({a})>=GV_SA3_OPEN)+({b}="Yes")+(N({c})>=GV_SA3_DAY)+({d}="Yes")+({e}="Yes")'.format(a=o1, b=o2, c=o3, d=o4, e=o5)
    sh.kv("Option 2 measures met", "=" + n2, "calc", "0", name="SA3_N")
    sh.kv("Option 2 points", "=MIN(GV_SA3_MAX,SA3_N)", "calc", "0", name="SA3_P2")
    result(sh, "SA_3", pts="=MAX(SA3_P1,SA3_P2)", maxpts=2, stat='=IF(AND(NOT(ISNUMBER(SA3_Sav)),SA3_N=0),"Enter data",IF(MAX(SA3_P1,SA3_P2)>0,"Compliant","Not compliant"))', heading="Result – SA CR3")
    docs(sh, [
        ("SA CR1: list of team members with roles; minutes of at least three integrated design meetings at different stages", "Both"),
        ("SA CR2: site survey before construction (topography, trees, rocks, water bodies); site plan showing retained features; photographs", "Both"),
        ("SA CR3 Option 1: simulation report isolating passive measures, base and proposed annual energy", "Both"),
        ("SA CR3 Option 2: shading calculation with projection factors; skylight cut-sheets; daylight study; narrative and drawings of passive measures", "Both"),
    ], "5. Documents to submit")
    return sh


def ssp_mr():
    sh = new_credit("SSP MR1-2", "SSP Mandatory Requirements 1 and 2 – Local Building Regulations; Soil Erosion Control",
                    "Mandatory checklists. Each requirement must be met for certification.", "SSP")
    requirement(sh, [
        "MR1: approved site plan and / or building plans; completion status or certificate signed by the architect, engineer or owner, or a third-party commissioning authority, or the occupancy certificate. Built-up area of 20,000 m2 or more: Environmental Clearance / EIA approved by MoEF or SEIAA for certification. [V3.0]",
        "MR2: erosion and sedimentation control per NBC 2005 Part 10 Section 1 Chapters 4 and 5; topsoil (10-20 cm) stockpiled for reuse or donated (justify if not fertile); erosion control after occupancy. [V3.0]",
    ], "1. Guideline requirement")
    sh.kv("Environmental clearance required?", '=IF(N(BUA_Total)>=GV_BIG_BUA,"Yes – BUA is 20,000 m2 or more","No – BUA below 20,000 m2")', "calc")
    f, l = yn(sh, ["Approved site plan and / or building plans", "Completion certificate (architect / engineer / owner or third-party CxA) or occupancy certificate – certification stage",
                   "Environmental clearance / EIA approved by MoEF or SEIAA (N/A below 20,000 m2)"], "Requirement")
    result(sh, "SSP_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – SSP MR1")
    sh.section("2. SSP MR2 – Soil Erosion Control")
    f, l = yn(sh, ["Erosion and sedimentation control plan per NBC 2005 Part 10 Section 1 Chapters 4 and 5", "Topsoil (10-20 cm) stockpiled and reused on site or donated (justification if not fertile)",
                   "Sediment control measures during construction (silt fences, sediment traps, desilting chambers)", "Post-occupancy erosion control measures"], "Measure")
    result(sh, "SSP_MR2", mr=all_yes(rng(sh, f, l)), heading="Result – SSP MR2")
    docs(sh, [
        ("MR1: approved drawings; EC / EIA where BUA is 20,000 m2 or more", "Precert"),
        ("MR1: completion or occupancy certificate", "Certification"),
        ("MR2: narrative and drawings of erosion control; topsoil stockpile location or donation letter; photographs", "Both"),
    ], "3. Documents to submit")
    return sh


def ssp123():
    sh = new_credit("SSP CR1-3", "SSP Credits 1-3 – Basic Amenities (1); Proximity to Public Transport (1); Low-emitting Vehicles (1)", "", "SSP")
    requirement(sh, [
        "CR1: at least 7 basic amenities within 1 km walking distance; functional at completion; each counted once; campus amenities allowed. [V3.0]",
        "CR2: Option 1 – within 800 m walking distance of an intra-city rail station, bus stop or other public transport. Option 2 – shuttle to the nearest station / stop for at least 25% of occupants. [V3.0]",
        "CR3: Option 1A – electric vehicles for at least 5% of occupants (excluding visitors) with preferred parking and charging; Option 1B – CNG vehicles for 5% with preferred parking and a CNG station within 5 km; Option 2 – charging facilities for low-emitting vehicles for at least 5% of parking capacity (excluding visitor parking). [V3.0]",
    ])
    sh.section("2. SSP CR1 – Basic Amenities")
    f, l = grid(sh, ["Amenity (13 allowed)", "Name of facility", "Walking distance (m)", "Functional at completion?", "Counts?"], len(AMENITIES), [
        dict(kind="label", v=lambda r, i: AMENITIES[i]), dict(kind="in"), dict(kind="in", fmt=FMT_INT), dict(kind="in", align="center", dv="L_YesNo"),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IF(AND(ISNUMBER(D%d),D%d<=GV_SSP1_DIST,E%d="Yes"),1,0)' % (r, r, r)),
    ])
    sh.kv("Amenities counted", "=SUM(%s)" % colrng(sh, f, l, "F"), "calc", "0", name="SSP1_N")
    result(sh, "SSP_1", pts="=IF(SSP1_N>=GV_SSP1_N,1,0)", maxpts=1, stat='=IF(SSP1_N=0,"Enter data",IF(SSP1_N>=GV_SSP1_N,"Compliant","Not compliant"))', heading="Result – SSP CR1")
    sh.section("3. SSP CR2 – Proximity to Public Transport")
    tr = sh.kv("Walking distance to the nearest public transport stop (m)", None, "in", FMT_INT, name="SSP2_Dist")
    sp = sh.kv("Shuttle: share of occupants served (Option 2)", None, "in", FMT_PCT, name="SSP2_Shuttle")
    result(sh, "SSP_2", pts='=IF(OR(AND(ISNUMBER(SSP2_Dist),SSP2_Dist<=GV_SSP2_DIST),N(SSP2_Shuttle)>=GV_SSP2_SHUTTLE),1,0)', maxpts=1,
           stat='=IF(AND(NOT(ISNUMBER(SSP2_Dist)),NOT(ISNUMBER(SSP2_Shuttle))),"Enter data",IF(R_SSP_2_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR2")
    sh.section("4. SSP CR3 – Low-emitting Vehicles")
    sh.kv("Regular occupants (FTE excluding visitors)", "=SUM(OCC_REG)", "calc", FMT_INT, name="SSP3_Occ")
    ev = sh.kv("Option 1A: occupants served by electric vehicles", None, "in", FMT_INT)
    evp = sh.kv("Option 1A: preferred parking and charging provided?", None, "in", dv="L_YesNo")
    cng = sh.kv("Option 1B: occupants served by CNG vehicles", None, "in", FMT_INT)
    cngd = sh.kv("Option 1B: distance to nearest CNG station (km)", None, "in", FMT_NUM)
    cngp = sh.kv("Option 1B: preferred parking provided?", None, "in", dv="L_YesNo")
    ch = sh.kv("Option 2: parking spaces with low-emitting vehicle charging", None, "in", FMT_INT)
    sh.kv("Option 1A share", '=IF(N(SSP3_Occ)>0,N(%s)/SSP3_Occ,"")' % ev, "calc", FMT_PCT, name="SSP3_EVPct")
    sh.kv("Option 1B share", '=IF(N(SSP3_Occ)>0,N(%s)/SSP3_Occ,"")' % cng, "calc", FMT_PCT, name="SSP3_CNGPct")
    sh.kv("Option 2 share of parking capacity (excluding visitors)", '=IF(N(Park_EVBase)>0,N(%s)/Park_EVBase,"")' % ch, "calc", FMT_PCT, name="SSP3_ChgPct")
    pts = ('IF(OR(AND(N(SSP3_EVPct)>=GV_SSP3_PCT,{a}="Yes"),AND(N(SSP3_CNGPct)>=GV_SSP3_PCT,{b}="Yes",ISNUMBER({c}),N({c})<=GV_SSP3_CNG_KM),N(SSP3_ChgPct)>=GV_SSP3_PCT),1,0)').format(a=evp, b=cngp, c=cngd)
    result(sh, "SSP_3", pts="=" + pts, maxpts=1, stat='=IF(COUNTA(%s,%s,%s)=0,"Enter data",IF(R_SSP_3_PTS>0,"Compliant","Not compliant"))' % (ev, cng, ch), heading="Result – SSP CR3")
    docs(sh, [
        ("CR1: vicinity map with scale showing amenities within 1 km walking distance; photographs (certification)", "Both"),
        ("CR2: vicinity map showing public transport within 800 m; or shuttle contract with routes, frequency and capacity", "Both"),
        ("CR3: vehicle purchase / contract details, parking layout with preferred spaces and charging points, or CNG station location", "Both"),
    ], "5. Documents to submit")
    return sh


def ssp45():
    sh = new_credit("SSP CR4-5", "SSP Credits 4 and 5 – Natural Topography or Vegetation (2); Preservation or Transplantation of Trees (1)", "", "SSP")
    requirement(sh, [
        "CR4 Option 1: natural topography and / or vegetation retained on the ground on at least 15% of site area = 1, 20% = 2. Ground only; grass medians, pavers, jogging tracks, theatres, parking, playgrounds and pools are disturbance; native / adaptive species only. [V3.0]",
        "CR4 Option 2: vegetation over built structures and ground on at least 30% of site area (including the footprint) = 1, 40% = 2. Vertical landscaping allowed. Exemplary: 25% undisturbed (Option 1) or 50% restored (Option 2). [V3.0]",
        "CR5: Case A – preserve or transplant at least 75% of existing fully grown trees (harvest trees excluded); and Case B – saplings (existing and transplanted included): 8 or more on sites up to 1 acre, 12 per acre on larger sites; native / adaptive, in the ground at occupancy. The notes allow Case B alone where Case A cannot be met, so the point follows Case B. [V3.0]",
    ])
    sh.section("2. SSP CR4 – Natural Topography or Vegetation")
    ret = sh.kv("Option 1: natural topography / vegetation retained on the ground (m2)", "=N(Veg_Existing)", "in", FMT_AREA, note="Defaults to 'Existing landscape retained' on Project Inputs; overwrite if different.")
    sh.kv("Option 1 share of site", '=IF(N(Site_Area)>0,N(%s)/Site_Area,"")' % ret, "res", FMT_PCT, name="SSP4_RetPct")
    sh.kv("Option 2: vegetation on ground and built structures (m2)", "=Veg_Total+N(Veg_Existing)", "calc", FMT_AREA, name="SSP4_Veg",
          note="From the surface schedule; restored and retained vegetation both count here.")
    sh.kv("Option 2 share of site", '=IF(N(Site_Area)>0,SSP4_Veg/Site_Area,"")', "res", FMT_PCT, name="SSP4_VegPct")
    sh.kv("Option 1 points", "=" + ladder_pts("SSP4_RetPct", "LAD_SSP4A_T", "LAD_SSP4A_P"), "calc", "0", name="SSP4_P1")
    sh.kv("Option 2 points", "=" + ladder_pts("SSP4_VegPct", "LAD_SSP4B_T", "LAD_SSP4B_P"), "calc", "0", name="SSP4_P2")
    sh.kv("Exemplary performance eligible?", '=IF(OR(N(SSP4_RetPct)>=GV_SSP4_EX1,N(SSP4_VegPct)>=GV_SSP4_EX2),"Yes","No")', "calc", name="Ex_SSP4")
    result(sh, "SSP_4", pts="=MAX(SSP4_P1,SSP4_P2)", maxpts=2, stat='=IF(N(Site_Area)=0,"Enter data",IF(R_SSP_4_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR4")
    sh.section("3. SSP CR5 – Preservation or Transplantation of Trees")
    ex = sh.kv("Case A: existing fully grown trees on site (excluding fruit-harvest trees)", None, "in", FMT_INT)
    kp = sh.kv("Case A: preserved or transplanted", None, "in", FMT_INT)
    sh.kv("Case A share", '=IF(N(%s)>0,N(%s)/%s,"N/A")' % (ex, kp, ex), "calc", FMT_PCT, name="SSP5_Pct")
    sh.kv("Site area in acres", '=IF(N(Site_Area)>0,Site_Area/GV_SSP5_ACRE,"")', "calc", "0.00")
    sh.kv("Case B: saplings required", '=IF(N(Site_Area)<=0,"",IF(Site_Area<=GV_SSP5_ACRE,GV_SSP5_SMALL,ROUNDUP(GV_SSP5_PER_ACRE*Site_Area/GV_SSP5_ACRE,0)))', "calc", FMT_INT, name="SSP5_Req")
    sh.kv("Case B: trees and saplings in the ground (including existing and transplanted)", None, "in", FMT_INT, name="SSP5_Trees")
    sh.kv("Case A met?", '=IF(SSP5_Pct="N/A","N/A – no existing trees",IF(N(SSP5_Pct)>=GV_SSP5_TREES,"Yes","No – Case B must carry the credit"))', "calc")
    result(sh, "SSP_5", pts='=IF(AND(ISNUMBER(SSP5_Req),N(SSP5_Trees)>=N(SSP5_Req)),1,0)', maxpts=1,
           stat='=IF(NOT(ISNUMBER(SSP5_Trees)),"Enter data",IF(R_SSP_5_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR5")
    docs(sh, [
        ("CR4: site plan before and after development with retained and restored vegetation areas; species list (native / adaptive); landscape calculation", "Both"),
        ("CR5: tree survey of existing trees; transplantation plan; landscape plan with sapling count; photographs at occupancy", "Both"),
    ], "4. Documents to submit")
    return sh


def ssp67():
    sh = new_credit("SSP CR6-7", "SSP Credits 6 and 7 – Heat Island Reduction, Non-roof (2) and Roof (2)", "", "SSP")
    requirement(sh, [
        "CR6 Option 1: at least 50% of exposed non-roof impervious area under tree shade (5-8 years), open-grid / grass pavers or hardscape with SRI 29-64 = 1, 75% = 2. Option 2: at least 50% of parking under cover = 1, 75% = 2 (the cover's exposed roof meets the roof criteria). Exemplary: 95%. [V3.0]",
        "CR7 Option 1: high-SRI material on at least 75% of the exposed roof (including covered parking) = 1, 95% = 2; SRI at least 78 (slope up to 2:12) or 29-64 (steeper). Option 2: vegetation on at least 50% = 1, 75% = 2. Option 3: high-SRI and vegetation together on at least 75% = 1, 95% = 2. Exemplary: vegetation on 95%. [V3.0]",
        "Exposed roof excludes equipment, PV / solar water heaters, skylights, water bodies and driveways. Broken china mosaic is exempt from SRI testing. Pavers over basements SRI 29-64. [V3.0]",
    ])
    sh.section("2. SSP CR6 – Non-roof")
    sh.kv("Exposed non-roof impervious area (Project Inputs)", "=NonRoof_Exposed", "calc", FMT_AREA)
    a1 = sh.kv("Area under tree shade (5-8 years)", None, "in", FMT_AREA)
    a2 = sh.kv("Open-grid / grass pavers", None, "in", FMT_AREA)
    a3 = sh.kv("Hardscape with SRI 29-64", None, "in", FMT_AREA)
    sh.kv("Option 1 treated share", '=IF(N(NonRoof_Exposed)>0,MIN(1,(N(%s)+N(%s)+N(%s))/NonRoof_Exposed),"")' % (a1, a2, a3), "res", FMT_PCT, name="SSP6_NRPct")
    pt = sh.kv("Option 2: total parking spaces outside basements (surface and structured)", None, "in", FMT_INT)
    pc = sh.kv("Option 2: parking spaces under cover", None, "in", FMT_INT)
    sh.kv("Option 2 covered share", '=IF(N(%s)>0,N(%s)/%s,"")' % (pt, pc, pt), "res", FMT_PCT, name="SSP6_ParkPct")
    sh.kv("Option 1 points", "=" + ladder_pts("SSP6_NRPct", "LAD_SSP6_T", "LAD_SSP6_P"), "calc", "0", name="SSP6_P1")
    sh.kv("Option 2 points", "=" + ladder_pts("SSP6_ParkPct", "LAD_SSP6_T", "LAD_SSP6_P"), "calc", "0", name="SSP6_P2")
    sh.kv("Exemplary performance eligible?", '=IF(OR(N(SSP6_NRPct)>=GV_SSP6_EX,N(SSP6_ParkPct)>=GV_SSP6_EX),"Yes","No")', "calc", name="Ex_SSP6")
    result(sh, "SSP_6", pts="=MAX(SSP6_P1,SSP6_P2)", maxpts=2, stat='=IF(AND(NOT(ISNUMBER(SSP6_NRPct)),NOT(ISNUMBER(SSP6_ParkPct))),"Enter data",IF(R_SSP_6_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR6")
    sh.section("3. SSP CR7 – Roof")
    sh.kv("Exposed roof area (Project Inputs)", "=Roof_Exposed", "calc", FMT_AREA)
    f, l = grid(sh, ["Roof finish", "Slope", "Area (m2)", "SRI (test report)", "Meets SRI?"], 10, [
        dict(kind="in"), dict(kind="in", dv="L_Slope"), dict(kind="in", fmt=FMT_AREA), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(C%d="",NOT(ISNUMBER(E%d))),"",IF(LEFT(C%d,3)="Low",IF(E%d>=GV_SSP7_SRI_LOW,"Yes","No"),IF(AND(E%d>=GV_SSP7_SRI_STEEP_MIN,E%d<=GV_SSP7_SRI_STEEP_MAX),"Yes","No")))' % (r, r, r, r, r, r)),
    ])
    hi = sh.kv("High-SRI roof area", '=SUMIFS(%s,%s,"Yes")' % (colrng(sh, f, l, "D"), colrng(sh, f, l, "F")), "calc", FMT_AREA)
    vg = sh.kv("Vegetated roof area", "=Sum_GreenRoof", "in", FMT_AREA, note="Defaults to green roof area on Project Inputs; artificial vegetation does not count.")
    sh.kv("Option 1 high-SRI share", '=IF(N(Roof_Exposed)>0,MIN(1,%s/Roof_Exposed),"")' % hi, "res", FMT_PCT, name="SSP7_HiPct")
    sh.kv("Option 2 vegetated share", '=IF(N(Roof_Exposed)>0,MIN(1,N(%s)/Roof_Exposed),"")' % vg, "res", FMT_PCT, name="SSP7_VegPct")
    sh.kv("Option 3 combined share", '=IF(N(Roof_Exposed)>0,MIN(1,(%s+N(%s))/Roof_Exposed),"")' % (hi, vg), "res", FMT_PCT, name="SSP7_ComPct")
    sh.kv("Option 1 points", "=" + ladder_pts("SSP7_HiPct", "LAD_SSP7A_T", "LAD_SSP7A_P"), "calc", "0", name="SSP7_P1")
    sh.kv("Option 2 points", "=" + ladder_pts("SSP7_VegPct", "LAD_SSP7B_T", "LAD_SSP7B_P"), "calc", "0", name="SSP7_P2")
    sh.kv("Option 3 points", "=" + ladder_pts("SSP7_ComPct", "LAD_SSP7A_T", "LAD_SSP7A_P"), "calc", "0", name="SSP7_P3")
    sh.kv("Exemplary performance eligible?", '=IF(N(SSP7_VegPct)>=GV_SSP7_EX,"Yes","No")', "calc", name="Ex_SSP7")
    result(sh, "SSP_7", pts="=MAX(SSP7_P1,SSP7_P2,SSP7_P3)", maxpts=2, stat='=IF(N(Roof_Exposed)=0,"Enter data",IF(R_SSP_7_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR7")
    docs(sh, [
        ("CR6: site plan marking shaded areas, open-grid pavers and SRI hardscape with areas; SRI test reports; parking layout showing covered spaces", "Both"),
        ("CR7: roof plan with exposed roof area, finishes and green roof areas; SRI test reports (ASTM, NABL laboratory)", "Both"),
        ("Photographs and purchase invoices of finishes", "Certification"),
    ], "4. Documents to submit")
    return sh


def ssp8_11():
    sh = new_credit("SSP CR8-11", "SSP Credits 8-11 – Outdoor Light Pollution (1); Universal Design (1); Construction Workforce (1); Green Building Guidelines (1)", "", "SSP")
    requirement(sh, [
        "CR8: Option 1 – no fixture emits more than 5% of its lumens at or above 90 degrees from nadir, and facade / exterior LPD at least 30% below ASHRAE 90.1-2010 Section 9.4.3; or Option 2 – simulation meeting the maximum illuminance for the lighting zone (LZ1-LZ4) and the same LPD reduction. [V3.0]",
        "CR9: preferred car parking (at least one for the first 100 spaces plus one for every 250 more, or the bye-law), easy access to the main entrance, non-slip ramps with handrails, braille and audio in lifts, seating near lift lobbies, uniform floor level, accessible restroom in common areas (at least one per building), adequate walkways, visual warning signage (NBC 2005). [V3.0]",
        "CR10: facilities exceeding the BOCW Act 1996: housing; at least 3 seats and 3 urinals for the first 100 workers and 1 each per further 100 (separate for men and women); first aid; drinking water; PPE; dust suppression; illumination; site emergency alarm; crèche if more than 50 women work. [V3.0]",
        "CR11: Case A owner-occupied – green building guidelines for occupants and renovation guidelines for the facilities team. Case B tenant-occupied – green features in brochures, post-occupancy guidelines for tenants and renovation guidelines for facility management. [V3.0]",
    ])
    sh.section("2. SSP CR8 – Outdoor Light Pollution Reduction")
    op = sh.kv("Option used", "Option 1 – prescriptive", "in", dv='"Option 1 – prescriptive,Option 2 – simulation"')
    up = sh.kv("Option 1: highest share of fixture lumens at or above 90 degrees from nadir", None, "in", FMT_PCT)
    sm = sh.kv("Option 2: illuminance at the boundary and beyond within the lighting-zone limits?", None, "in", dv="L_YesNo")
    lpd = sh.kv("Facade and exterior LPD reduction against ASHRAE 90.1-2010 Section 9.4.3", None, "in", FMT_PCT, name="SSP8_LPD")
    result(sh, "SSP_8", pts='=IF(AND(N(SSP8_LPD)>=GV_SSP8_LPD,IF(LEFT(%s,8)="Option 1",AND(ISNUMBER(%s),N(%s)<=GV_SSP8_UP),%s="Yes")),1,0)' % (op, up, up, sm), maxpts=1,
           stat='=IF(NOT(ISNUMBER(SSP8_LPD)),"Enter data",IF(R_SSP_8_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR8")
    sh.section("3. SSP CR9 – Universal Design")
    sh.kv("Total parking spaces", "=Park_Total", "calc", FMT_INT)
    sh.kv("Preferred car park spaces required", '=IF(N(Park_Total)<=0,"",GV_SSP9_PARK_FIRST+IF(Park_Total>100,ROUNDUP((Park_Total-100)/GV_SSP9_PARK_EVERY,0),0))', "calc", FMT_INT, name="SSP9_Req")
    sh.kv("Preferred car park spaces provided", None, "in", FMT_INT, name="SSP9_Prov")
    f, l = yn(sh, ["Easy access to the main entrance", "Non-slip ramps with handrails", "Braille and audio assistance in lifts", "Seating near lift lobbies", "Uniform floor level (no abrupt changes)",
                   "Accessible restroom in common areas (at least one per building, or the bye-law)", "Walkways of adequate width", "Visual warning signage"], "Measure")
    result(sh, "SSP_9", pts='=IF(AND(ISNUMBER(SSP9_Req),N(SSP9_Prov)>=SSP9_Req,%s="Compliant"),1,0)' % all_yes(rng(sh, f, l)), maxpts=1,
           stat='=IF(NOT(ISNUMBER(SSP9_Prov)),"Enter data",IF(R_SSP_9_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR9")
    sh.section("4. SSP CR10 – Basic Facilities for Construction Workforce")
    w = sh.kv("Peak number of construction workers", None, "in", FMT_INT, name="SSP10_Workers")
    wf = sh.kv("Of which women", None, "in", FMT_INT)
    sh.kv("Toilet seats and urinals required (each)", '=IF(N(SSP10_Workers)<=0,"",GV_SSP10_SEATS+IF(SSP10_Workers>100,ROUNDUP((SSP10_Workers-100)/100,0),0))', "calc", FMT_INT, name="SSP10_Req")
    s1 = sh.kv("Toilet seats provided (men + women)", None, "in", FMT_INT)
    s2 = sh.kv("Urinals provided", None, "in", FMT_INT)
    sh.kv("Crèche needed?", '=IF(N(%s)>GV_SSP10_CRECHE,"Yes","No")' % wf, "calc")
    f, l = yn(sh, ["Housing (on site, or off site with transport)", "Separate toilets for men and women", "First aid", "Drinking water", "Personal protective equipment", "Dust suppression",
                   "Adequate illumination", "Site emergency alarm", "Crèche (N/A if 50 or fewer women)"], "Facility")
    result(sh, "SSP_10", pts='=IF(AND(ISNUMBER(SSP10_Req),N(%s)>=SSP10_Req,N(%s)>=SSP10_Req,%s="Compliant"),1,0)' % (s1, s2, all_yes(rng(sh, f, l))), maxpts=1,
           stat='=IF(NOT(ISNUMBER(SSP10_Workers)),"Enter data",IF(R_SSP_10_PTS>0,"Compliant","Not compliant"))', heading="Result – SSP CR10")
    sh.section("5. SSP CR11 – Green Building Guidelines")
    f, l = yn(sh, ["Case A (owner): green building guidelines for occupants published (N/A for tenant-occupied)", "Case A (owner): renovation guidelines for the facilities team (N/A for tenant-occupied)",
                   "Case B (tenant): design-stage green features in project brochures (N/A for owner-occupied)", "Case B (tenant): post-occupancy guidelines for tenants (N/A for owner-occupied)",
                   "Case B (tenant): renovation guidelines for facility management (N/A for owner-occupied)", "Guidelines cover the credits listed in Exhibit A as applicable"], "Requirement")
    result(sh, "SSP_11", pts='=IF(%s="Compliant",1,0)' % all_yes(rng(sh, f, l)), maxpts=1, stat="=" + all_yes(rng(sh, f, l)), heading="Result – SSP CR11")
    docs(sh, [
        ("CR8: exterior lighting layout, fixture cut-sheets (lumen distribution), LPD calculation; or photometric simulation by lighting zone", "Both"),
        ("CR9: drawings of accessible parking, ramps, lifts, restrooms and signage; photographs", "Both"),
        ("CR10: workforce facility plan, sanitary calculation by men and women, contract clause; photographs", "Both"),
        ("CR11: green building guidelines / brochure / tenant guidelines document", "Both"),
    ], "6. Documents to submit")
    return sh
