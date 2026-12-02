"""Stage 3: Sustainable Design credit tabs."""
from common import *
import lib
from lib import *


def sd_mr():
    sh = new_credit("SD MR1-2", "SD Mandatory Requirements 1 and 2 – Local Building Regulations; Soil Erosion Control",
                    "Both are required. Mark each measure Yes / No / N/A; N/A counts as satisfied.", "SD")
    requirement(sh, [
        "MR1 – Design and execute the project as per local building bye-laws. [Base]",
        "MR2 – Soil erosion control during pre-construction and construction per NBC 2016 best practice: stockpile fertile topsoil for reuse, sell or donate; storm-water plan so run-off is filtered of TSS before it reaches the municipal drain; measures for soil erosion after occupancy. [Base]",
        "SOP (Nov 2025): geotagged, timestamped photographs of ESC measures; if the project is already under construction, photographs of measures implemented before and during construction. [SOP-Nov25]",
    ])
    sh.section("2. Checklist")
    sh.sub("2.1 SD MR1 – Local building regulations")
    f1, l1 = yn(sh, [
        "Site plan / floor plans approved by the local authority (or attested drawings from the Principal Architect plus developer declaration)",
        "Declaration from developer to build as per local regulations",
        "Environmental clearance (MoEF / SEIAA) obtained or applied for, if applicable",
        "Certification stage: fit-for-occupancy / completion certificate (or Principal Architect fit-for-occupancy letter) and approved as-built drawings",
    ], "SD MR1 measure")
    sh.blank()
    sh.sub("2.2 SD MR2 – Soil erosion control")
    f2, l2 = yn(sh, [
        "Fertile topsoil stockpiled before construction and reused on site or sold / donated",
        "Storm-water management plan during construction (TSS removed before discharge to municipal drain)",
        "Measures for soil erosion post occupancy (rainwater pits, filtered drains, swales, retained vegetation)",
        "Measures conform to NBC 2016 (Chapter 11 No. 7; Part 10 Section 1 Nos. 4 and 5)",
        "Photographs of pre-construction and during-construction ESC measures (geotagged, timestamped)",
    ], "SD MR2 measure")
    result(sh, "SD_MR1", stat=all_yes(rng(sh, f1, l1)), mr=all_yes(rng(sh, f1, l1)), heading="3. Result – SD MR1")
    result(sh, "SD_MR2", stat=all_yes(rng(sh, f2, l2)), mr=all_yes(rng(sh, f2, l2)), heading="4. Result – SD MR2")
    docs(sh, [
        ("MR1: drawings approved by local authority (site plan, floor plans) or signed drawings from Principal Architect", "Precert"),
        ("MR1: environmental clearance (MoEF / SEIAA) or application copy, as applicable", "Precert"),
        ("MR1: completion / occupancy certificate or fit-for-occupancy letter; as-built drawings", "Certification"),
        ("MR1: photographs of building during and after construction (timestamped)", "Certification"),
        ("MR2: narrative on ESC measures for pre-construction, construction and post-occupancy", "Both"),
        ("MR2: site plan highlighting ESC measures", "Both"),
        ("MR2: geotagged and timestamped photographs of ESC measures", "Both"),
        ("Redevelopment projects (Case B, Addendum 14 Jun 2024), precertification: signed legal agreement with the housing society; approved drawings from the local authority; sustainable demolition plan (commencement certificate per local rules)", "Precert"),
        ("Redevelopment projects, certification: redevelopment approval and six-monthly progress reports; completion certificate; waste management plan analysing construction and demolition waste for recovery, reuse, recycling and reduction", "Certification"),
    ], "5. Documents to submit")
    return sh


def sd1():
    sh = new_credit("SD CR1", "SD Credit 1 – Natural Topography or Vegetation (4 points)",
                    "Vegetation share of the site. Reads the Site surface schedule on 'Project Inputs'.", "SD")
    requirement(sh, [
        "Case A – vegetation on ground only: 15% of site area = 1 point; 25% = 2 points. [Base, points table p.27]",
        "Case B – ground plus built structures (podium, roof, vertical greenery): 30% = 3 points; 40% = 4 points. [Base]",
        "The project must meet any local bye-law requirement for landscaping; credit points are not awarded otherwise. [Base note 2]",
        "Creepers are not vegetation on built structures. Tree canopy over hardscape or non-roof surfaces is not counted here. [1st Addendum 2021]",
        "Grass pavers, potted plants, jogging track, open-air theatre, parking, playground, swimming pool, tot-lots and walkways are not natural topography. [Base note 4]",
        "Exemplary performance: more than 50% of site vegetated (ground + built). [Base]",
    ])
    sh.section("2. Inputs and calculation")
    sh.kv("Total site area (m2)", "=Site_Area", "calc", FMT_AREA)
    sh.kv("Vegetation on ground (m2)", "=Veg_Ground", "calc", FMT_AREA, note="Turf + other ground vegetation from the surface schedule + natural features entered on Project Inputs.")
    sh.kv("Vegetation on built structures (m2)", "=Sum_GreenRoof+N(Veg_Vertical)", "calc", FMT_AREA, note="Roof / podium gardens + vertical greenery.")
    sh.kv("Local bye-law landscaping requirement met?", None, "in", dv="L_YesNoNA", key="sd1_bylaw", note="Attach the extract of the bye-law.")
    pa = sh.kv("Case A – share of site vegetated on ground", '=IF(N(Site_Area)>0,Veg_Ground/Site_Area,"")', "calc", FMT_PCT)
    add_name("SD1_PctA", sh.title, pa)
    pb = sh.kv("Case B – share of site vegetated (ground + built)", '=IF(N(Site_Area)>0,Veg_Total/Site_Area,"")', "calc", FMT_PCT)
    add_name("SD1_PctB", sh.title, pb)
    ta = sh.kv("Points – Case A", '=IF(ISNUMBER(%s),IF(%s>=GV_SD1_A2,2,IF(%s>=GV_SD1_A1,1,0)),0)' % (pa, pa, pa), "calc", "0")
    tb = sh.kv("Points – Case B", '=IF(ISNUMBER(%s),IF(%s>=GV_SD1_B2,4,IF(%s>=GV_SD1_B1,3,0)),0)' % (pb, pb, pb), "calc", "0")
    byl = "C%d" % (sh.r - 5)
    pts = sh.kv("Points after bye-law check", '=IF(%s="No",0,MAX(%s,%s))' % (byl, ta, tb), "calc", "0")
    ex = sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(%s),IF(%s>GV_SD1_EX,"Yes","No"),"")' % (pb, pb), "calc", name="Ex_SD1")
    result(sh, "SD_1", pts="=%s" % pts, maxpts=4,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s="No","Not compliant – bye-law requirement not met",IF(%s>0,"Compliant","Not compliant")))' % (pb, byl, pts),
           heading="3. Result")
    docs(sh, [
        ("Copy of the local bye-law highlighting the landscaping requirement", "Both"),
        ("Landscape drawings showing vegetated areas on ground and built structures with area breakup", "Both"),
        ("Area calculation: site area, natural topography / vegetation on ground and built structures", "Both"),
        ("Long-shot photographs of natural topography and landscape areas", "Certification"),
    ], "4. Documents to submit")
    return sh


def sd2():
    sh = new_credit("SD CR2", "SD Credit 2 – Heat Island Effect, Non-roof and Roof (4 points)",
                    "Two parts: non-roof (2 points) and roof (2 points).", "SD")
    requirement(sh, [
        "Non-roof: at least 50% of exposed non-roof impervious area treated with tree shade within 5 years, open-grid / grass pavers, or hardscape with SRI 29 to 64. 50% = 1 point, 75% = 2 points. [Base; 1st Addendum]",
        "Non-roof impervious areas include footpaths, pathways, roads and uncovered surface parking. Trees planted before occupancy; canopy estimated over 5 years. [Base]",
        "Concrete flooring (monolithic floor finish) does not count for non-roof compliance. [1st Addendum 2021; SOP]",
        "Roof: at least 75% of exposed roof area with high-SRI materials, high-albedo materials or a roof garden. 75% = 1 point, 95% = 2 points. [Base]",
        "Minimum roof SRI: low-sloped roof (slope below 1:6) 78; steep-sloped roof (above 1:6) 29. [Base]",
        "Exposed roof includes podium and covered surface parking exposed to the sky. It excludes equipment platforms, solar PV / SWH, skylights, swimming pool, driveways, pathways, roads and play areas. [Base]",
        "Exemplary performance: tree cover or 100% of non-roof area, or 100% of roof area covered with vegetation. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    sh.sub("2.1 Non-roof areas")
    sh.kv("Exposed non-roof impervious area (m2)", "=Sum_Hard", "calc", FMT_AREA, note="From the surface schedule (Hardscape category).")
    a1 = sh.kv("Hardscape shaded by tree canopy within 5 years (m2)", None, "in", FMT_AREA, key="sd2_tree", note="Canopy area over paved surfaces, estimated at 5 years.")
    a2 = sh.kv("Open-grid / grass paver area (m2)", '=SUMIFS(SF_AREA,SF_TYPE,"Open-grid grass pavement")+SUMIFS(SF_AREA,SF_TYPE,"Open-grid concrete pavement")', "calc", FMT_AREA)
    a3 = sh.kv("Hardscape with SRI 29 to 64, light-coloured pavers (m2)", None, "in", FMT_AREA, key="sd2_sri", note="Attach SRI test certificate or GreenPro / eco-label.")
    a4 = sh.kv("Less: overlap between the three treatments above (m2)", None, "in", FMT_AREA, note="Enter any area counted twice (for example pavers under tree canopy).")
    comp = sh.kv("Compliant non-roof area (m2)", "=MAX(0,N(%s)+N(%s)+N(%s)-N(%s))" % (a1, a2, a3, a4), "calc", FMT_AREA)
    pnr = sh.kv("Share of non-roof impervious area treated", '=IF(N(Sum_Hard)>0,%s/Sum_Hard,"")' % comp, "calc", FMT_PCT)
    add_name("SD2_PctNR", sh.title, pnr)
    tnr = sh.kv("Points – non-roof (maximum 2)", '=IF(ISNUMBER(%s),IF(%s>=GV_SD2_NR2,2,IF(%s>=GV_SD2_NR1,1,0)),0)' % (pnr, pnr, pnr), "calc", "0")
    sh.blank()
    sh.sub("2.2 Roof areas")
    sh.kv("Exposed roof area (m2)", "=Roof_Exposed", "calc", FMT_AREA, note="Roofs + green roofs - exclusions on Project Inputs.")
    hdr = sh.header(["Roof finish / material", "Slope type", "SRI value", "Area (m2)", "SRI limit applied", "Meets SRI?", "Compliant area (m2)"])
    f = sh.r
    for i in range(6):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.cell("D%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("E%d" % r, None, "in", FMT_AREA, align="center")
        sh.cell("F%d" % r, '=IF(C%d="Low-sloped (< 1:6)",GV_SD2_SRI_LOW,IF(C%d="Steep-sloped (> 1:6)",GV_SD2_SRI_STEEP,""))' % (r, r), "calc", FMT_INT, align="center")
        sh.cell("G%d" % r, '=IF(AND(ISNUMBER(D%d),ISNUMBER(F%d)),IF(D%d>=F%d,"Yes","No"),"")' % (r, r, r, r), "calc", align="center")
        sh.cell("H%d" % r, '=IF(G%d="Yes",N(E%d),0)' % (r, r), "calc", FMT_AREA, align="center")
        sh.r += 1
    l = sh.r - 1
    sh.dv_list("C%d:C%d" % (f, l), ["Low-sloped (< 1:6)", "Steep-sloped (> 1:6)"])
    sh.kv("High-albedo or other qualifying roof area not listed above (m2)", None, "in", FMT_AREA, note="Use only with manufacturer data showing high reflectance (GreenPro / eco-label).")
    extra = "C%d" % (sh.r - 1)
    sh.kv("Vegetated roof / roof garden area (m2)", "=Sum_GreenRoof", "calc", FMT_AREA)
    gr = "C%d" % (sh.r - 1)
    comp_r = sh.kv("Compliant roof area (m2)", "=SUM(H%d:H%d)+N(%s)+%s" % (f, l, extra, gr), "calc", FMT_AREA)
    pr = sh.kv("Share of exposed roof area treated", '=IF(N(Roof_Exposed)>0,MIN(1,%s/Roof_Exposed),"")' % comp_r, "calc", FMT_PCT)
    add_name("SD2_PctR", sh.title, pr)
    tr = sh.kv("Points – roof (maximum 2)", '=IF(ISNUMBER(%s),IF(%s>=GV_SD2_R2,2,IF(%s>=GV_SD2_R1,1,0)),0)' % (pr, pr, pr), "calc", "0")
    sh.kv("Exemplary performance eligible?", '=IF(OR(AND(ISNUMBER(%s),%s>=1),AND(ISNUMBER(%s),%s>=1)),"Yes","No")' % (pnr, pnr, pr, pr), "calc", name="Ex_SD2",
          note="Check that tree cover or vegetation, not other treatments, delivers the 100%.")
    result(sh, "SD_2", pts="=%s+%s" % (tnr, tr), maxpts=4,
           stat='=IF(AND(NOT(ISNUMBER(%s)),NOT(ISNUMBER(%s))),"Enter data",IF(%s+%s>0,"Compliant","Not compliant"))' % (pnr, pr, tnr, tr),
           heading="3. Result")
    docs(sh, [
        ("Narrative on strategies for non-roof and roof heat-island reduction", "Both"),
        ("Site plan and roof plan highlighting hardscape, tree shade, pavers and roof treatments with area calculations", "Both"),
        ("List of trees / species expected to provide shade within 5 years", "Both"),
        ("SRI test certificate or manufacturer cut-sheet showing SRI value; GreenPro / eco-label details", "Both"),
        ("Tax invoices of the SRI materials", "Certification"),
        ("Geotagged and timestamped photographs of roof and non-roof areas", "Certification"),
    ], "4. Documents to submit")
    return sh


def sd3():
    sh = new_credit("SD CR3", "SD Credit 3 – Passive Architecture (2 points)",
                    "One point for each passive measure implemented, maximum 2.", "SD")
    requirement(sh, [
        "Exterior openings: at least 80% of fenestration has a projection factor of 0.5 or more (overhang length / height from sill to bottom of overhang; permanent). [Base]",
        "Skylights / open courtyards: skylight area at least 10% of building roof area (skylights over basement or podium can count). [Base]",
        "Daylighting: 50% of common areas (lobbies, corridors, staircases) at 110 lux or more at the working plane, clear sky, 21 September, 12 noon. [Base]",
        "Passive cooling / heating: wind tower, earth tunnel, geothermal or other passive measures. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    sh.sub("2.1 Exterior openings")
    t = sh.kv("Total exterior fenestration area (m2)", None, "in", FMT_AREA, key="sd3_fen")
    p = sh.kv("Fenestration area with projection factor of at least 0.5 (m2)", None, "in", FMT_AREA, key="sd3_pf")
    s1 = sh.kv("Share meeting projection factor", '=IF(N(%s)>0,%s/%s,"")' % (t, p, t), "calc", FMT_PCT)
    m1 = sh.kv("Measure met?", '=IF(ISNUMBER(%s),IF(%s>=GV_SD3_PF_SHARE,1,0),0)' % (s1, s1), "calc", "0")
    sh.blank()
    sh.sub("2.2 Skylights / open courtyards")
    sk = sh.kv("Skylight / open-to-sky area (m2)", None, "in", FMT_AREA, key="sd3_sky")
    rf = sh.kv("Building roof area (m2)", "=Sum_Roof+Sum_GreenRoof", "calc", FMT_AREA, note="From the surface schedule. Overwrite on Project Inputs if the roof total differs.")
    s2 = sh.kv("Skylight share of roof area", '=IF(N(%s)>0,%s/%s,"")' % (rf, sk, rf), "calc", FMT_PCT)
    m2 = sh.kv("Measure met?", '=IF(ISNUMBER(%s),IF(%s>=GV_SD3_SKY,1,0),0)' % (s2, s2), "calc", "0")
    sh.blank()
    sh.sub("2.3 Daylighting in common areas")
    ca = sh.kv("Total common area – lobbies, corridors, staircases (m2)", None, "in", FMT_AREA, key="sd3_com")
    cd = sh.kv("Common area at 110 lux or more (m2)", None, "in", FMT_AREA, key="sd3_com_ok", note="From simulation or lux measurement report.")
    s3 = sh.kv("Share of common area daylit", '=IF(N(%s)>0,%s/%s,"")' % (ca, cd, ca), "calc", FMT_PCT)
    m3 = sh.kv("Measure met?", '=IF(ISNUMBER(%s),IF(%s>=GV_SD3_DL_SHARE,1,0),0)' % (s3, s3), "calc", "0")
    sh.blank()
    sh.sub("2.4 Passive cooling / heating technology")
    pc = sh.kv("Passive cooling / heating technology implemented?", None, "in", dv="L_YesNo", key="sd3_passive")
    m4 = sh.kv("Measure met?", '=IF(%s="Yes",1,0)' % pc, "calc", "0")
    result(sh, "SD_3", pts="=MIN(2,%s+%s+%s+%s)" % (m1, m2, m3, m4), maxpts=2,
           stat='=IF(AND(N(%s)=0,N(%s)=0,N(%s)=0,%s=""),"Enter data",IF(%s+%s+%s+%s>0,"Compliant","Not compliant"))' % (t, sk, ca, pc, m1, m2, m3, m4),
           heading="3. Result")
    docs(sh, [
        ("Narrative on the passive measures implemented", "Both"),
        ("Sketches / drawings for each passive measure; sectional drawings and projection factor calculation", "Both"),
        ("Daylight simulation report with glazing cut-sheets (daylighting option)", "Both"),
        ("Photographs of the implemented passive measures; external facade photographs", "Certification"),
        ("Purchase invoice of glass, showing make and model (daylighting option)", "Certification"),
    ], "4. Documents to submit")
    return sh


def sd4():
    sh = new_credit("SD CR4", "SD Credit 4 – Universal Design (2 points)",
                    "Part A (1 point) needs all three provisions. Part B (1 point) needs any four of five measures. NBC 2016 and the Nov 2025 clarifications apply.", "SD")
    requirement(sh, [
        "A. Preferred accessible car park: one space per 250 dwelling units, near main entrance or lift lobby; clear space 3900 mm x 5400 mm (two shared slots: 6300 mm x 5400 mm). [Clarification Nov 2025; NBC 2016 B-3.5]",
        "A. Accessible common toilet: at least one per 250 dwelling units, Type A or Type B per NBC 2016 B-9.2 (ambulant-only toilets do not qualify); door opening at least 1000 mm, swing outside. [Base; Clarification Nov 2025]",
        "A. Wheelchair and stretcher provision near the security area. [Base]",
        "B. Any four: uniform floor levels with ramps and handrails (NBC Table 10); adequate walkway width; Braille and audio in lifts with reachable call buttons; at least one stretcher lift for towers above 15 m (NBC Table 13 car size); visual warning signage (installed at 2.1 m, accessible parking marked on the floor). [Base; Clarification Nov 2025]",
        "Toilets in the clubhouse cannot be used for compliance. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    sh.sub("2.1 Part A – provisions")
    sh.kv("Dwelling units in project", "=Num_DU", "calc", FMT_INT)
    rq = sh.kv("Accessible car parks required", '=IF(N(Num_DU)>0,MAX(1,ROUNDUP(Num_DU/GV_SD4_DU_PARK,0)),"")', "calc", FMT_INT)
    pv = sh.kv("Accessible car parks provided", None, "in", FMT_INT, key="sd4_park")
    w = sh.kv("Clear width of each space (m)", None, "in", FMT_NUM, key="sd4_w", note="For two slots sharing a transfer area, enter the combined 6.3 m / 2 = 3.15 m per slot.")
    ln = sh.kv("Clear length (m)", None, "in", FMT_NUM, key="sd4_l")
    nr = sh.kv("Located near main entrance / lift lobby?", None, "in", dv="L_YesNo", key="sd4_near")
    pa = sh.kv("Parking requirement met?", '=IF(OR(NOT(ISNUMBER(%s)),NOT(ISNUMBER(%s))),"Enter data",IF(AND(%s>=%s,OR(AND(%s>=GV_SD4_PARK_W,%s>=GV_SD4_PARK_L),AND(%s*2>=GV_SD4_SHARED_W,%s>=GV_SD4_PARK_L)),%s="Yes"),"Yes","No"))' % (rq, pv, pv, rq, w, ln, w, ln, nr), "calc")
    sh.blank()
    tq = sh.kv("Accessible common toilets required", '=IF(N(Num_DU)>0,MAX(1,ROUNDUP(Num_DU/GV_SD4_DU_TOILET,0)),"")', "calc", FMT_INT)
    tp = sh.kv("Accessible Type A / Type B toilets provided (excluding clubhouse)", None, "in", FMT_INT, key="sd4_toilet")
    td = sh.kv("Door opening at least 1000 mm and swing outside?", None, "in", dv="L_YesNo", key="sd4_door")
    ta = sh.kv("Toilet requirement met?", '=IF(OR(NOT(ISNUMBER(%s)),NOT(ISNUMBER(%s))),"Enter data",IF(AND(%s>=%s,%s="Yes"),"Yes","No"))' % (tq, tp, tp, tq, td), "calc")
    sh.blank()
    wc = sh.kv("Wheelchair and stretcher provided near security area?", None, "in", dv="L_YesNo", key="sd4_wc")
    A = sh.kv("Part A achieved? (all three)", '=IF(OR(%s="Enter data",%s="Enter data",%s=""),"Enter data",IF(AND(%s="Yes",%s="Yes",%s="Yes"),"Yes","No"))' % (pa, ta, wc, pa, ta, wc), "calc", name="SD4_A")
    sh.blank()
    sh.sub("2.2 Part B – any four measures")
    fb, lb = yn(sh, [
        "Uniform floor levels in common and external areas; ramps with handrails on at least one side per NBC 2016 Table 10 (1:12 gradient up to 750 mm rise; landings every 5 m / 9 m)",
        "Walkways and pathways of adequate width in exterior areas",
        "Braille and audio assistance in lifts; call buttons within reach of wheelchair users",
        "At least one lift sized for a stretcher in towers above 15 m (NBC 2016 Table 13)",
        "Visual warning signage in common and exterior areas (at 2.1 m height; accessible parking marked on floor)",
    ], "Part B measure", opts="L_YesNo")
    cnt = sh.kv("Measures provided (of 5)", '=COUNTIF(%s,"Yes")' % rng(sh, fb, lb), "calc", FMT_INT)
    B = sh.kv("Part B achieved?", '=IF(COUNTBLANK(%s)=ROWS(%s),"Enter data",IF(%s>=GV_SD4_B_MIN,"Yes","No"))' % (rng(sh, fb, lb), rng(sh, fb, lb), cnt), "calc", name="SD4_B")
    result(sh, "SD_4", pts='=IF(%s="Yes",1,0)+IF(%s="Yes",1,0)' % (A, B), maxpts=2,
           stat='=IF(AND(%s="Enter data",%s="Enter data"),"Enter data",IF(%s="Yes",IF(%s="Yes","Compliant","Compliant – Part A only"),IF(%s="Yes","Compliant – Part B only","Not compliant")))' % (A, B, A, B, B),
           heading="3. Result")
    docs(sh, [
        ("Narrative describing all measures for differently abled and elderly people", "Both"),
        ("Site plan / floor plans highlighting the provisions", "Both"),
        ("Detailed drawings of ramps, accessible toilets and accessible parking (NBC 2016 Annex B)", "Both"),
        ("Technical cut-sheets of lifts (stretcher lift car size, Braille, audio)", "Certification"),
        ("Geotagged and timestamped photographs; purchase invoices of lifts", "Certification"),
    ], "4. Documents to submit")
    return sh


def sd5():
    sh = new_credit("SD CR5", "SD Credit 5 – Green Parking Facility (4 points)",
                    "Basement ventilation 1, electric charging 2, bicycle parking 1. Mixed-use projects: residential area only (Mixed-use Addendum).", "SD")
    requirement(sh, [
        "Ventilation (1 point): axial fans, CO sensors and the air changes per hour required by NBC 2016 Part 8 Section 3 in basement parking. Stilt / ground-floor parking is deemed compliant. Vent openings for fire and smoke control (Part 4) do not count. [Base; Clarification Nov 2025]",
        "Electric charging (2 points): common charging facility for 20% of four-wheelers and two-wheelers in the campus = 1 point; 30% = 2 points. [Base]",
        "Rapid chargers: use 12 charging hours per day to derive the vehicles charged. [1st Addendum]",
        "Visitor / common parking: equivalent EVs per charger from MBBL 2016 (Feb 2019): 4W one slow charger per 3 EVs, one fast charger per 10 EVs; 2W one slow charger per 2 EVs. A charger in a dedicated slot for one resident counts as one EV. Charger types per MoP Annexure II (14 Dec 2022). [Clarification Nov 2025]",
        "Bicycle parking (1 point): dedicated facility for at least 5% of dwelling units, marked with signage. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    sh.sub("2.1 Basement ventilation")
    pt = sh.kv("Parking type", None, "in", dv=["Basement", "Stilt / ground floor only"], key="sd5_ptype")
    area = sh.kv("Basement parking floor area (m2)", "=Area_Basement_Park", "calc", FMT_AREA)
    ht = sh.kv("Basement clear height (m)", "=Basement_Height", "calc", FMT_NUM)
    vol = sh.kv("Basement volume (m3)", '=IF(AND(N(%s)>0,N(%s)>0),%s*%s,"")' % (area, ht, area, ht), "calc", FMT_INT)
    fan = sh.kv("Total axial fan capacity (m3/h)", None, "in", FMT_INT, key="sd5_fan")
    ach = sh.kv("Air changes per hour provided", '=IF(AND(ISNUMBER(%s),N(%s)>0),%s/%s,"")' % (vol, fan, fan, vol), "calc", FMT_NUM)
    rach = sh.kv("Air changes per hour required (NBC 2016 Part 8 Sec 3)", None, "in", FMT_NUM, key="sd5_rach", note="Enter the value from NBC 2016 for your parking type; confirm with the MEP consultant.")
    co = sh.kv("CO sensors provided?", None, "in", dv="L_YesNo", key="sd5_co")
    af = sh.kv("Axial fans provided?", None, "in", dv="L_YesNo", key="sd5_af")
    pv = sh.kv("Ventilation point", '=IF(%s="Stilt / ground floor only",1,IF(AND(%s="Yes",%s="Yes",ISNUMBER(%s),ISNUMBER(%s)),IF(%s>=%s,1,0),0))' % (pt, co, af, ach, rach, ach, rach), "calc", "0")
    sh.blank()
    sh.sub("2.2 Electric charging facility")
    sh.kv("Four-wheeler spaces in campus", "=Park_4W", "calc", FMT_INT)
    sh.kv("Two-wheeler spaces in campus", "=Park_2W", "calc", FMT_INT)
    hdr = sh.header(["Charger group", "Number of chargers / points", "Charging time per vehicle (h) – rapid only", "EVs served per charger", "EVs served"])
    rows = [
        ("Slow / moderate chargers (common, visitor) – 4W", "GV_SD5_EV_4W_SC", False, "sd5_c1"),
        ("Slow / moderate chargers (common, visitor) – 2W", "GV_SD5_EV_2W_SC", False, "sd5_c2"),
        ("Rapid / fast chargers – 4W", None, True, "sd5_c3"),
        ("Dedicated chargers in residents' own slots – 4W", "GV_SD5_EV_DED", False, "sd5_c4"),
        ("Dedicated chargers in residents' own slots – 2W", "GV_SD5_EV_DED", False, "sd5_c5"),
    ]
    f = sh.r
    for lab, g, rapid, key in rows:
        r = sh.r
        sh.cell("B%d" % r, lab, border=True)
        sh.cell("C%d" % r, None, "in", FMT_INT, align="center")
        REG[key] = (sh.title, "C%d" % r)
        if rapid:
            sh.cell("D%d" % r, None, "in", FMT_NUM, align="center")
            REG[key + "_h"] = (sh.title, "D%d" % r)
            sh.cell("E%d" % r, '=IF(N(D%d)>0,ROUNDDOWN(GV_SD5_RAPID_H/D%d,0),"")' % (r, r), "calc", FMT_INT, align="center")
            sh.cell("F%d" % r, '=IF(ISNUMBER(E%d),N(C%d)*E%d,0)' % (r, r, r), "calc", FMT_INT, align="center")
        else:
            sh.cell("D%d" % r, "n/a", border=True, align="center")
            sh.cell("E%d" % r, "=%s" % g, "calc", FMT_INT, align="center")
            sh.cell("F%d" % r, "=N(C%d)*E%d" % (r, r), "calc", FMT_INT, align="center")
        sh.r += 1
    l = sh.r - 1
    tot = sh.kv("Total EVs that the facility can serve", "=SUM(F%d:F%d)" % (f, l), "calc", FMT_INT)
    pct = sh.kv("Share of 4W + 2W parking served", '=IF(N(Park_4W)+N(Park_2W)>0,%s/(N(Park_4W)+N(Park_2W)),"")' % tot, "calc", FMT_PCT)
    add_name("SD5_EVPct", sh.title, pct)
    pe = sh.kv("Electric charging points", "=" + ladder_pts(pct, "LAD_SD5_EV_T", "LAD_SD5_EV_P"), "calc", "0", name="SD5_EVPts")
    sh.kv("Charger connector types conform to MoP Annexure II (14 Dec 2022)?", None, "in", dv="L_YesNo", key="sd5_conn")
    sh.blank()
    sh.sub("2.3 Dedicated bicycle parking")
    bs = sh.kv("Dedicated bicycle parking slots", None, "in", FMT_INT, key="sd5_bike")
    bp = sh.kv("Slots as share of dwelling units", '=IF(AND(N(Num_DU)>0,ISNUMBER(%s)),%s/Num_DU,"")' % (bs, bs), "calc", FMT_PCT)
    bsig = sh.kv("Location marked with signage?", None, "in", dv="L_YesNo", key="sd5_bsign")
    pb = sh.kv("Bicycle point", '=IF(AND(ISNUMBER(%s),%s>=GV_SD5_BIKE,%s="Yes"),1,0)' % (bp, bp, bsig), "calc", "0")
    result(sh, "SD_5", pts="=MIN(4,%s+%s+%s)" % (pv, pe, pb), maxpts=4,
           stat='=IF(AND(%s="",N(%s)=0,%s=""),"Enter data",IF(%s+%s+%s>0,"Compliant","Not compliant"))' % (pt, tot, bs, pv, pe, pb),
           heading="3. Result")
    docs(sh, [
        ("Narrative on the strategy for this credit", "Both"),
        ("ACH calculation for basement ventilation; parking plans showing CO sensors and axial fans", "Both"),
        ("Calculations showing share of parking served by chargers; layout of EV chargers and bicycle parking", "Both"),
        ("Manufacturer cut-sheets of EV charging system, axial fans and CO sensors", "Both"),
        ("Mixed-use: parking plans and calculations for residential and commercial areas shown separately", "Both"),
        ("Geotagged and timestamped photographs; purchase invoices of CO sensors, fans and chargers", "Certification"),
        ("Extract of local building bye-laws on parking requirement (mixed-use)", "Precert"),
    ], "4. Documents to submit")
    return sh


def sd6():
    sh = new_credit("SD CR6", "SD Credit 6 – Access to Amenities (2 points)",
                    "1 point for six basic amenities within 1 km walking distance, 1 point for on-site facilities.", "SD")
    requirement(sh, [
        "Access to at least six basic household amenities (Exhibit A) within 1 km walking distance of the building entrance = 1 point. Each amenity counts once. [Base]",
        "On-site (1 point): permanently installed tot-lot play equipment; seating in common spaces; common toilet(s) for visitors and service staff. [Base]",
        "Toilets: one up to 250 dwelling units; above that one per 250 additional dwelling units or one per block / tower. Clubhouse toilets do not count. [Base]",
        "Amenities must be available before or at project completion and open to visitors. Amenities inside the campus can count. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    sh.sub("2.1 Amenities within walking distance (Exhibit A)")
    r = sh.r
    for col, lab in (("B", "Amenity"), ("C", "Available?"), ("D", "Walking distance (m)"), ("E", "Counts?"), ("F", "Name / location")):
        sh.cell("%s%d" % (col, r), lab, "hdr", align="center")
    sh.ws.merge_cells("F%d:H%d" % (r, r))
    sh.r += 1
    items = ["Bank / ATM", "Beauty saloon", "Bus stop / railway / metro station / auto stand", "Clubhouse", "Educational institutions (pre-school, school)",
             "Grocery store / super market", "Stores (clothes, electrical, stationery, milk booth, pharmacy)", "Laundry services", "Medical clinic / hospital",
             "Park / garden", "Place of worship", "Playground / jogging track / walking", "Restaurant", "Refuelling station for automobiles",
             "Sports club / fitness centre / gym", "Theatre"]
    f = sh.r
    for it in items:
        r = sh.r
        sh.cell("B%d" % r, it, border=True)
        sh.cell("C%d" % r, None, "in", align="center")
        sh.cell("D%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("E%d" % r, '=IF(AND(C%d="Yes",ISNUMBER(D%d)),IF(D%d<=GV_SD6_DIST,1,0),0)' % (r, r, r), "calc", "0", align="center")
        sh.ws.merge_cells("F%d:H%d" % (r, r))
        sh.cell("F%d" % r, None, "in")
        sh.r += 1
    l = sh.r - 1
    sh.dv_list("C%d:C%d" % (f, l), "L_YesNo")
    n = sh.kv("Amenities counted", "=SUM(E%d:E%d)" % (f, l), "calc", FMT_INT)
    p1 = sh.kv("Amenities point", "=IF(%s>=GV_SD6_AMEN,1,0)" % n, "calc", "0")
    sh.blank()
    sh.sub("2.2 On-site facilities")
    pl = sh.kv("Tot-lot with permanently installed play equipment?", None, "in", dv="L_YesNo", key="sd6_play")
    se = sh.kv("Seating in common spaces?", None, "in", dv="L_YesNo", key="sd6_seat")
    rq = sh.kv("Common toilets required (by dwelling units)", '=IF(N(Num_DU)>0,IF(Num_DU<=GV_SD6_TOILET_DU,1,1+ROUNDUP((Num_DU-GV_SD6_TOILET_DU)/GV_SD6_TOILET_DU,0)),"")', "calc", FMT_INT,
               note="One per 250 additional dwelling units. Number of towers is on Project Inputs if you rely on 'one per block / tower'.")
    rq2 = sh.kv("Common toilets required (one per block / tower)", '=IF(N(Num_Towers)>0,Num_Towers,"")', "calc", FMT_INT)
    pv = sh.kv("Common toilets provided (excluding clubhouse)", None, "in", FMT_INT, key="sd6_toilet")
    p2 = sh.kv("On-site facilities point", '=IF(AND(%s="Yes",%s="Yes",ISNUMBER(%s),ISNUMBER(%s)),IF(%s>=IF(ISNUMBER(%s),MIN(%s,%s),%s),1,0),0)' % (pl, se, pv, rq, pv, rq2, rq, rq2, rq), "calc", "0",
               note="Requirement taken as the lower of the two readings (per 250 DUs or per tower). Confirm with IGBC if borderline.")
    result(sh, "SD_6", pts="=%s+%s" % (p1, p2), maxpts=2,
           stat='=IF(AND(COUNTA(C%d:C%d)=0,%s=""),"Enter data",IF(%s+%s>0,"Compliant","Not compliant"))' % (f, l, pl, p1, p2),
           heading="3. Result")
    docs(sh, [
        ("Site vicinity map with graphical scale showing amenities and pedestrian access", "Both"),
        ("Drawings highlighting common toilets, seating areas and tot-lots", "Both"),
        ("Photographs of amenities and on-site facilities", "Certification"),
    ], "4. Documents to submit")
    return sh


def sd78():
    sh = new_credit("SD CR7-8", "SD Credit 7 – Construction Workforce Facilities (1) and SD Credit 8 – Green Education & Awareness (1)",
                    "Each credit needs every listed measure. N/A counts as satisfied.", "SD")
    requirement(sh, [
        "CR7: housing and sanitation to local labour bye-laws (or one toilet seat / urinal per 50 workers per shift, separate for men and women), first-aid and emergency facilities, drinking water, PPE, dust suppression, adequate illumination, day care / crèche for workers' children. [Base]",
        "CR8: during construction – awareness sessions for the workforce, signage of green features. After construction – project brochure, awareness sessions for prospective occupants, green home guidelines circulated, permanent signage. [Base]",
        "CR8 (RERA): projects under RERA submit the brochure acknowledged by RERA; others submit a brochure highlighting the green measures to circulate to buyers. [1st Addendum 2021]",
    ])
    sh.section("2. Checklists")
    sh.sub("2.1 SD CR7")
    sh.kv("Peak workers in any shift", None, "in", FMT_INT, key="sd7_workers")
    sh.kv("Toilet seats + urinals provided (men and women separately)", None, "in", FMT_INT, key="sd7_toilets")
    sh.kv("Required at one per 50 workers", '=IF(N(C%d)>0,ROUNDUP(C%d/50,0),"")' % (sh.r - 2, sh.r - 2), "calc", FMT_INT)
    f7, l7 = yn(sh, ["Adequate housing to local / labour bye-law requirement", "Sanitation to local bye-law (or one seat / urinal per 50 workers per shift), separate for men and women",
                     "First-aid and emergency facilities", "Adequate drinking water", "Personal protective equipment", "Dust suppression measures",
                     "Adequate illumination in work areas", "Day care / crèche for workers' children"], "SD CR7 measure")
    sh.blank()
    sh.sub("2.2 SD CR8")
    f8, l8 = yn(sh, ["During construction: awareness sessions for workforce on green and safety measures", "During construction: signage showing envisaged green features",
                     "Post construction: project brochure highlighting green features (RERA-acknowledged where applicable)", "Post construction: awareness sessions for prospective occupants",
                     "Post construction: green home guidelines circulated", "Post construction: permanent signage of implemented green features"], "SD CR8 measure")
    result(sh, "SD_7", pts='=IF(%s="Compliant",1,0)' % all_yes(rng(sh, f7, l7)), stat=all_yes(rng(sh, f7, l7)), maxpts=1, heading="3. Result – SD CR7")
    result(sh, "SD_8", pts='=IF(%s="Compliant",1,0)' % all_yes(rng(sh, f8, l8)), stat=all_yes(rng(sh, f8, l8)), maxpts=1, heading="4. Result – SD CR8")
    docs(sh, [
        ("CR7: narrative and conceptual drawings of workforce facilities; copy of construction contract highlighting facilities", "Both"),
        ("CR7: geotagged and timestamped photographs of facilities (if already under construction)", "Both"),
        ("CR8: narrative with schedule of awareness sessions; photographs of green signage on site", "Precert"),
        ("CR8: project brochure submitted to RERA, or brochure with green measures for buyers", "Precert"),
        ("CR8: photographs of awareness sessions; copy of green home guidelines; acknowledgement of receipt by occupants; photographs of permanent signage", "Certification"),
    ], "5. Documents to submit")
    return sh
