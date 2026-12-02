"""NB V4 stage 3: Site Selection and Planning credit tabs."""
from common import *
import lib
from lib import *

AMENITIES = ["ATM / Bank", "Healthcare clinic / Hospital", "Grocery / Supermarket", "Park / Garden", "Pharmacy", "Post office / Courier",
             "Stationery / Xerox / Print shop", "Restaurant / Cafeteria", "Utility bill payment centre", "Service apartment / Hotel",
             "Sports club / Fitness / Gym", "Petrol / Diesel / CNG pump", "Vehicle repair / service centre"]


def ssp_mr():
    sh = new_credit("SSP MR1-3", "SSP Mandatory Requirements 1, 2 and 3 – Local Building Regulations; Site Management During Construction; Differently Abled Friendly Design",
                    "Mandatory checklists. Each requirement must be met for certification.", "SSP")
    # ---- MR1
    requirement(sh, [
        "Comply with local building regulations: approved site plan and building plans; completion certificate signed by the Principal Architect or occupancy certificate from the local authority (certification). [V4.0]",
        "Environmental Clearance from MoEF&CC / SEIAA as applicable. Buildings with built-up area of 20,000 m2 or more submit the EC certificate or approved EIA report for certification. Comply with local norms or the EIA, whichever is stricter. [V4.0]",
    ], "1. SSP MR1 – Local Building Regulations")
    sh.kv("Environmental clearance (EC / EIA) required?", '=IF(N(BUA_Total)>=GV_BIG_BUA,"Yes – BUA is 20,000 m2 or more","No – BUA below 20,000 m2")', "calc")
    f, l = yn(sh, ["Approved site plan and building plans (with area and parking statement)", "Commencement certificate (or challan + architect declaration + signed drawings)",
                   "Environmental clearance certificate / EIA report approved by MoEF&CC or SEIAA (mark N/A if not required)",
                   "Completion certificate (Principal Architect) or occupancy certificate from local authority – certification stage",
                   "Compliance with local norms or the EIA, whichever is stricter"], "Requirement")
    result(sh, "SSP_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – SSP MR1")
    # ---- MR2
    sh.blank()
    sh.section("2. SSP MR2 – Site Management During Construction")
    sh.text(["Case A: erosion and sedimentation control per ECSBC 2024 or NBC 2016 Part 10 Section 1 Chapter 11. Topsoil 150-200 mm is stockpiled, preserved and reused or donated (not applicable to brownfield and redevelopment). "
             "Brownfield sites are remediated first. Desilting chambers, sediment traps and soil stabilisation are provided. If the topsoil is not fertile a soil fertility test report is needed. [V4.0]",
             "Case B: basic facilities for the construction workforce that exceed the BOCW Act 1996 and Rules 1998. At least 3 toilet seats and 3 urinals for the first 100 workers and one more of each for every further 100 (or the local byelaw), separate for men and women. [V4.0]",
             "The guide lists both cases under 'Compliance Options'. This workbook treats both as required. See Guideline Log."], bullet=True)
    sh.sub("2.1 Case A – erosion and sedimentation control")
    fa, la = yn(sh, ["Erosion control measures before, during and after construction per ECSBC 2024 / NBC 2016 Part 10",
                     "Fertile topsoil (150-200 mm) stockpiled, preserved and reused or donated (N/A for brownfield and redevelopment)",
                     "Soil fertility test report submitted where topsoil is not fertile (N/A if fertile)",
                     "Brownfield remediation as per local byelaws (N/A if not brownfield)",
                     "Desilting chambers, sediment traps and soil stabilisation measures provided",
                     "Post-construction: natural vegetation, storm water channels with sediment traps / check dams, soil stabilisers, silt fences or erosion mats"], "Measure")
    sh.sub("2.2 Case B – facilities for construction workforce")
    w = sh.kv("Peak number of construction workers on site", None, "in", FMT_INT, key="w_peak", name="SSP2_Workers")
    wf = sh.kv("Of which women working full time", None, "in", FMT_INT)
    req = sh.kv("Toilet seats required (3 for the first 100, plus 1 per further 100)", '=IF(N(%s)<=0,"",IF(%s<=100,3,3+ROUNDUP((%s-100)/100,0)))' % (w, w, w), "calc", FMT_INT, name="SSP2_SeatReq")
    ur = sh.kv("Urinals required (same basis)", "=%s" % req, "calc", FMT_INT)
    sm = sh.kv("Toilet seats provided – men", None, "in", FMT_INT)
    sf = sh.kv("Toilet seats provided – women", None, "in", FMT_INT)
    um = sh.kv("Urinals provided – men", None, "in", FMT_INT)
    sh.kv("Sanitary check", '=IF(NOT(ISNUMBER(%s)),"Enter data",IF(AND(N(%s)+N(%s)>=%s,N(%s)>=%s,N(%s)>=1,N(%s)>=1),"Compliant","Not compliant"))' % (req, sm, sf, req, um, ur, sm, sf), "calc", name="SSP2_Sanitary")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Crèche needed (more than 50 women working full time)?", '=IF(N(%s)>50,"Yes","No")' % wf, "calc")
    fb, lb = yn(sh, ["Adequate housing meeting or exceeding local / labour byelaw (transport provided if outside site)", "Workers thermally comfortable", "First-aid and emergency facilities",
                     "Adequate drinking water", "Personal protective equipment", "Dust suppression", "Adequate illumination in work areas", "Site emergency alarm",
                     "Day care / crèche for workers' children (N/A if 50 or fewer women full time)"], "Facility")
    mr2 = '=IF(AND(%s="Compliant",%s="Compliant",SSP2_Sanitary="Compliant"),"Compliant",IF(AND(%s="Enter data",%s="Enter data"),"Enter data","Not compliant"))' % (
        all_yes(rng(sh, fa, la)), all_yes(rng(sh, fb, lb)), all_yes(rng(sh, fa, la)), all_yes(rng(sh, fb, lb)))
    result(sh, "SSP_MR2", mr=mr2, heading="Result – SSP MR2")
    # ---- MR3
    sh.blank()
    sh.section("3. SSP MR3 – Differently Abled Friendly Design (NBC 2016 Part 3 Annex B)")
    sh.text(["Parking: up to 100 spaces: 4 accessible; up to 200: 6; above 200: 6 plus 1 for every additional 100. Size 3900 x 5400 mm including a 1500 mm transfer zone, within 30 m of the main entrance or lobby, signage at least 2.1 m high and symbol painted on the floor. [V4.0]",
             "Entrance: clear door width at least 900 mm, non-slip ramp with handrail on at least one side, tactile warning blocks at ramp ends. Lift: opening at least 900 mm, car at least 1500 x 1500 mm, audio and braille. "
             "Restrooms: at least one unisex wheelchair-accessible toilet per building (or separate male / female). Walkways, floor level changes and visual warning signage per NBC. [V4.0]"])
    sh.kv("Total parking spaces (Project Inputs)", "=Park_Total", "calc", FMT_INT)
    ra = sh.kv("Accessible parking spaces required", '=IF(N(Park_Total)<=0,"",IF(Park_Total<=100,GV_SSP3_ACC_100,IF(Park_Total<=200,GV_SSP3_ACC_200,GV_SSP3_ACC_200+GV_SSP3_ACC_EXTRA*ROUNDUP((Park_Total-200)/100,0))))', "calc", FMT_INT, name="SSP3_ParkReq")
    pa = sh.kv("Accessible parking spaces provided", None, "in", FMT_INT, key="acc_park", name="SSP3_ParkProv")
    sh.kv("Parking check", '=IF(NOT(ISNUMBER(%s)),"Enter data",IF(N(%s)>=%s,"Compliant","Not compliant"))' % (ra, pa, ra), "calc", name="SSP3_ParkChk")
    sh.cf_status("C%d" % (sh.r - 1))
    pw = sh.kv("Accessible space width provided (m)", None, "in", FMT_NUM)
    pl = sh.kv("Accessible space length provided (m)", None, "in", FMT_NUM)
    sh.kv("Space size check", '=IF(OR(NOT(ISNUMBER(%s)),NOT(ISNUMBER(%s))),"Enter data",IF(AND(%s>=GV_SSP3_PARK_W,%s>=GV_SSP3_PARK_L),"Compliant","Not compliant"))' % (pw, pl, pw, pl), "calc", name="SSP3_SizeChk")
    sh.cf_status("C%d" % (sh.r - 1))
    tb = sh.kv("Accessible toilets provided (per building)", None, "in", FMT_INT)
    sh.kv("Toilet check (one unisex or separate per building)", '=IF(NOT(ISNUMBER(%s)),"Enter data",IF(AND(N(Num_Bldg)>0,N(%s)>=Num_Bldg),"Compliant","Not compliant"))' % (tb, tb), "calc", name="SSP3_ToiletChk")
    sh.cf_status("C%d" % (sh.r - 1))
    fc, lc = yn(sh, ["Accessible parking within 30 m of the main entrance / lobbies, with signage at least 2.1 m high and floor symbol",
                     "Entrance clear door width at least 900 mm", "Non-slip ramp with handrail on at least one side; tactile warning blocks at ramp start and end",
                     "At least one accessible entrance with ramp per NBC 2016 Table 10 / B-6.2", "Lift opening at least 900 mm, car at least 1500 x 1500 mm, audio and braille",
                     "Accessible restroom doors swing out / two-way / sliding; slip-resistant floor; signage per B-9.18",
                     "Main walkways per B-2.2.2; uniform floor level (changes up to 6 mm; 6-12 mm sloped 1:2 or flatter)", "Visual warning signage ('Steps Ahead', 'Differently abled parking', wayfinding)"], "Measure")
    result(sh, "SSP_MR3", mr='IF(AND(SSP3_ParkChk="Compliant",SSP3_SizeChk="Compliant",SSP3_ToiletChk="Compliant",%s="Compliant"),"Compliant",IF(AND(SSP3_ParkChk="Enter data",SSP3_SizeChk="Enter data"),"Enter data","Not compliant"))' % all_yes(rng(sh, fc, lc)),
           heading="Result – SSP MR3")
    docs(sh, [
        ("MR1: approved drawings with area and parking statement; commencement certificate; EC certificate or EIA report (BUA 20,000 m2 or more)", "Precert"),
        ("MR1: as-built approved drawings; occupancy certificate (or completion certificate + developer declaration); geotagged photographs", "Certification"),
        ("MR2 Case A: narrative on erosion and sedimentation control measures before / during / after construction; conceptual drawings; owner declaration; soil fertility report if applicable", "Both"),
        ("MR2 Case B: narrative; calculation of workers against toilets (male / female); drawings; contract extract or owner declaration; photographs", "Both"),
        ("MR3: narrative; calculation of accessible parking against total; accessible toilets per building; dimensioned drawings (parking, ramps with slope section, toilet plan and section); owner declaration", "Precert"),
        ("MR3: geotagged photographs showing signage and accessible features", "Certification"),
    ], "4. Documents to submit")
    return sh


def ssp1():
    sh = new_credit("SSP CR1", "SSP Credit 1 – Access to Amenities and Transport (2 points)",
                    "Option 1 basic amenities (1 point) and Option 2 transit connectivity (1 point).", "SSP")
    requirement(sh, [
        "Option 1 (1 point): at least 7 basic amenities within 800 m walking distance of the building entrance. Each amenity counts once, must be functional at completion; amenities inside the campus count; in a multi-building campus measure within the campus or from the campus entrance. [V4.0]",
        "Option 2 (1 point): within 800 m walking distance of an intra-city rail station, bus stop, auto stand (permanent) or other public transport; or a non-fossil-fuel shuttle (operated or on contract) for at least 20% of occupants with preferred parking spaces (EV spaces need charging). [V4.0]",
        "Mixed-use: the credit is not split by use. No exemplary performance. [V4.0]",
    ])
    sh.section("2. Option 1 – basic amenities")
    f, l = grid(sh, ["Amenity (13 allowed)", "Name of facility", "Walking distance (m)", "Functional at completion?", "Counts?"], len(AMENITIES), [
        dict(kind="label", v=lambda r, i: AMENITIES[i]),
        dict(kind="in"),
        dict(kind="in", fmt=FMT_INT),
        dict(kind="in", align="center", dv="L_YesNo"),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IF(AND(ISNUMBER(D%d),D%d<=GV_SSP1_DIST,E%d="Yes"),1,0)' % (r, r, r)),
    ])
    n = sh.kv("Amenities counted", "=SUM(%s)" % colrng(sh, f, l, "F"), "calc", "0", name="SSP1_N")
    p1 = sh.kv("Option 1 point", '=IF(SSP1_N>=GV_SSP1_N,1,0)', "calc", "0", name="SSP1_P1")
    sh.section("3. Option 2 – transit connectivity")
    f2, l2 = grid(sh, ["Public transport", "Name / route", "Walking distance (m)", "Permanent facility?"], 4, [
        dict(kind="label", v=lambda r, i: ["Intra-city rail station", "Bus stop", "Auto stand (permanent)", "Other public transport"][i]),
        dict(kind="in"),
        dict(kind="in", fmt=FMT_INT),
        dict(kind="in", align="center", dv="L_YesNo"),
    ])
    sh.kv("Public transport within walking distance?", '=IF(COUNTIFS(%s,"<="&GV_SSP1_DIST,%s,"Yes")>0,"Yes","No")' % (colrng(sh, f2, l2, "D"), colrng(sh, f2, l2, "E")), "calc", name="SSP1_Transit")
    sh.sub("Shuttle alternative")
    sp = sh.kv("Occupants served by the shuttle", None, "in", FMT_PCT)
    sf = sh.kv("Shuttle runs on non-fossil fuel (operated or contracted)?", None, "in", dv="L_YesNo")
    spk = sh.kv("Preferred parking spaces provided for the shuttle/EV (with charging)?", None, "in", dv="L_YesNo")
    sh.kv("Shuttle check", '=IF(NOT(ISNUMBER(%s)),"Enter data",IF(AND(%s>=GV_SSP1_SHUTTLE,%s="Yes",%s="Yes"),"Compliant","Not compliant"))' % (sp, sp, sf, spk), "calc", name="SSP1_Shuttle")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Option 2 point", '=IF(OR(SSP1_Transit="Yes",SSP1_Shuttle="Compliant"),1,0)', "calc", "0", name="SSP1_P2")
    result(sh, "SSP_1", pts="=SSP1_P1+SSP1_P2", maxpts=2, stat='=IF(SSP1_N=0,"Enter data",IF(SSP1_P1+SSP1_P2>0,"Compliant","Not compliant"))')
    docs(sh, [
        ("Vicinity map with scale showing pedestrian access within 800 m to amenities and transit stops", "Both"),
        ("Shuttle: declaration at precertification; contract with provider, vehicle details, frequency, route and alighting point at certification", "Both"),
        ("Geotagged photographs of amenities and transit stops", "Certification"),
    ], "4. Documents to submit")
    return sh


def ssp2():
    sh = new_credit("SSP CR2", "SSP Credit 2 – Electric Vehicle Charging (2 points)",
                    "EV charging equipment (1 point) and EV-ready infrastructure (1 point).", "SSP")
    requirement(sh, [
        "Option 1: charging equipment that serves at least 10% of total 2W + 4W parking capacity (excluding visitor parking) = 1 point; EV infrastructure ready for at least 10% in addition = 1 more point. [V4.0]",
        "Option 2: EV infrastructure ready for 10% of 2W + 4W spaces = 1 point. EV-ready means a full circuit, panel capacity and conduit with wiring to a junction box or charging outlet. [V4.0]",
        "Norms: 4W - 1 slow / moderate charger per 3 EVs, 1 fast per 10 EVs. 2W - 1 slow / moderate per 2 EVs, 1 fast per 10. Charger types: Fast CCS (50 kW or more, 200-1000 V), CHAdeMO (50 kW or more), Type-2 AC (22 kW or more); moderate / slow Bharat DC-001 (15 kW), Bharat AC-001 (10 kW). [V4.0]",
        "Low-emitting vehicles on contract count. Exemplary performance: charging equipment for at least 20%. [V4.0]",
    ])
    sh.section("2. Calculation")
    sh.kv("Parking capacity for the percentage (2W + 4W, excluding visitors)", "=Park_EVBase", "calc", FMT_INT)
    f, l = grid(sh, ["Charger type", "Number installed", "EVs served per charger", "EVs served"], 4, [
        dict(kind="label", v=lambda r, i: ["4W - slow / moderate", "4W - fast", "2W - slow / moderate", "2W - fast"][i]),
        dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt=FMT_INT, v=lambda r, i: "=" + ["GV_SSP2_4W_SLOW", "GV_SSP2_4W_FAST", "GV_SSP2_2W_SLOW", "GV_SSP2_2W_FAST"][i]),
        dict(kind="calc", fmt=FMT_INT, v=lambda r, i: "=N(C%d)*D%d" % (r, r)),
    ])
    served = sh.kv("EVs the charging equipment can serve", "=SUM(%s)" % colrng(sh, f, l, "E"), "calc", FMT_INT, name="SSP2_Served")
    share = sh.kv("Share of 2W + 4W parking served by charging equipment", '=IF(N(Park_EVBase)>0,SSP2_Served/Park_EVBase,"")', "res", FMT_PCT, name="SSP2_Share")
    rd = sh.kv("Parking spaces that are EV-ready (circuit, panel capacity, conduit with wiring)", None, "in", FMT_INT)
    rs = sh.kv("Share of 2W + 4W parking that is EV-ready", '=IF(N(Park_EVBase)>0,N(%s)/Park_EVBase,"")' % rd, "res", FMT_PCT, name="SSP2_ReadyShare")
    ld = sh.kv("Connected EV load (kW)", None, "in", FMT_NUM, note="Compare with the spare capacity of the transformer.")
    tr = sh.kv("Spare transformer capacity (kW)", None, "in", FMT_NUM)
    sh.kv("Transformer check", '=IF(OR(NOT(ISNUMBER(%s)),NOT(ISNUMBER(%s))),"Enter data",IF(%s>=%s,"Compliant","Not compliant"))' % (ld, tr, tr, ld), "calc")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Equipment point (10% or more)", '=IF(ISNUMBER(SSP2_Share),IF(SSP2_Share>=GV_SSP2_PCT,1,0),0)', "calc", "0", name="SSP2_P1")
    sh.kv("EV-ready point (10% or more)", '=IF(ISNUMBER(SSP2_ReadyShare),IF(SSP2_ReadyShare>=GV_SSP2_PCT,1,0),0)', "calc", "0", name="SSP2_P2")
    sh.kv("Exemplary performance eligible? (equipment 20% or more)", '=IF(ISNUMBER(SSP2_Share),IF(SSP2_Share>=GV_SSP2_EX,"Yes","No"),"")', "calc", name="Ex_SSP2")
    result(sh, "SSP_2", pts="=SSP2_P1+SSP2_P2", maxpts=2, stat='=IF(NOT(ISNUMBER(SSP2_Share)),"Enter data",IF(SSP2_P1+SSP2_P2>0,"Compliant","Not compliant"))')
    docs(sh, [
        ("Narrative; calculation of EVs catered (%) and EV-ready spaces; connected load against transformer rating and spare capacity", "Both"),
        ("Parking layouts with signage and earmarked future EV spaces; charger cut-sheets; owner declaration", "Both"),
        ("Purchase invoices and photographs of chargers and EV-ready points", "Certification"),
    ], "3. Documents to submit")
    return sh


def ssp3():
    sh = new_credit("SSP CR3", "SSP Credit 3 – Sustainable Landscape (5 points)",
                    "Case A site preservation (1 point) and Case B landscape design (up to 4 points: vegetation 2, trees 1, plantation strategy 1).", "SSP")
    requirement(sh, [
        "Case A (1 point): retain at least 20% of existing vegetated area undisturbed, or 100% of water bodies and natural rocks, or preserve 75% of existing trees. [V4.0]",
        "Case B Option 1 (up to 2 points): native / adaptive / drought-tolerant vegetation over ground and built structures on at least 20% of site area = 1, at least 30% = 2. Existing landscape is not counted. Vertical landscaping with native evergreen climbers counts. "
        "Grass pavers, grass medians, jogging tracks, open-air theatres and playgrounds are disturbed areas and do not count; potted, artificial or invasive monoculture planting does not count. [V4.0]",
        "Case B Option 2 (1 point): one or more tree sapling (native / adaptive, medium to large canopy in 5-8 years, not in pots) for every 80 m2 of site area, in place at occupancy. Existing and transplanted trees may be counted. [V4.0]",
        "Case B Option 3 (1 point): turf at most 20% of total landscaped area and drought-tolerant / native / adaptive species at least 60%; turf slope not more than 25%. [V4.0]",
        "Exemplary performance: vegetation on at least 40% of site area, or no turf and more than 80% native / drought tolerant. [V4.0]",
    ])
    sh.section("2. Case A – site preservation")
    ev = sh.kv("Existing vegetated area on site before development", None, "in", FMT_AREA)
    rv = sh.kv("Existing vegetated area retained undisturbed", None, "in", FMT_AREA)
    ew = sh.kv("Existing water bodies / natural rock outcrops (area)", None, "in", FMT_AREA)
    rw = sh.kv("Of which retained", None, "in", FMT_AREA)
    et = sh.kv("Existing trees on site (number)", None, "in", FMT_INT)
    rt = sh.kv("Existing trees preserved (number)", None, "in", FMT_INT)
    sh.kv("Route 1 – retained vegetation share", '=IF(N(%s)>0,N(%s)/%s,"")' % (ev, rv, ev), "calc", FMT_PCT)
    sh.kv("Route 2 – water bodies and rocks retained", '=IF(N(%s)>0,N(%s)/%s,"")' % (ew, rw, ew), "calc", FMT_PCT)
    sh.kv("Route 3 – existing trees preserved", '=IF(N(%s)>0,N(%s)/%s,"")' % (et, rt, et), "calc", FMT_PCT)
    r1, r2, r3 = ["C%d" % (sh.r - 3 + i) for i in range(3)]
    sh.kv("Case A point", '=IF(OR(AND(ISNUMBER(%s),N(%s)>=GV_SSP3_RET_VEG),AND(ISNUMBER(%s),N(%s)>=1),AND(ISNUMBER(%s),N(%s)>=GV_SSP3_RET_TREES)),1,0)' % (r1, r1, r2, r2, r3, r3), "calc", "0", name="SSP3_PA")
    sh.section("3. Case B – landscape design")
    sh.sub("3.1 Option 1 – vegetation")
    sh.kv("Vegetation on ground and built structures (Project Inputs)", "=Veg_Total", "calc", FMT_AREA)
    nn = sh.kv("Of which non-native / non-adaptive / invasive / potted (deduct)", None, "in", FMT_AREA)
    sh.kv("Qualifying vegetation", "=MAX(0,Veg_Total-N(%s))" % nn, "calc", FMT_AREA, name="SSP3_Veg")
    sh.kv("Share of site area", '=IF(N(Site_Area)>0,SSP3_Veg/Site_Area,"")', "res", FMT_PCT, name="SSP3_VegPct")
    sh.kv("Option 1 points", "=" + ladder_pts("SSP3_VegPct", "LAD_SSP3_T", "LAD_SSP3_P"), "calc", "0", name="SSP3_P1")
    sh.sub("3.2 Option 2 – trees")
    sh.kv("Saplings / trees required (site area / 80 m2)", '=IF(N(Site_Area)>0,ROUNDUP(Site_Area/GV_SSP3_TREE_AREA,0),"")', "calc", FMT_INT, name="SSP3_TreeReq")
    f, l = grid(sh, ["Tree group", "Number (in ground, not potted)"], 3, [dict(kind="label", v=lambda r, i: ["Existing retained", "Existing transplanted", "New saplings"][i]), dict(kind="in", fmt=FMT_INT)])
    sh.kv("Trees provided", "=SUM(%s)" % colrng(sh, f, l, "C"), "calc", FMT_INT, name="SSP3_Trees")
    sh.kv("Option 2 point", '=IF(ISNUMBER(SSP3_TreeReq),IF(SSP3_Trees>=SSP3_TreeReq,1,0),0)', "calc", "0", name="SSP3_P2")
    sh.sub("3.3 Option 3 – plantation strategy")
    sh.kv("Turf area (Project Inputs)", "=Sum_Turf", "calc", FMT_AREA)
    nt = sh.kv("Native / adaptive / drought-tolerant planting area", None, "in", FMT_AREA)
    ts = sh.kv("Maximum slope of turf areas", None, "in", FMT_PCT)
    sh.kv("Turf share of landscaped area", '=IF(N(Landscape_Area)>0,Sum_Turf/Landscape_Area,"")', "calc", FMT_PCT, name="SSP3_TurfPct")
    sh.kv("Native / adaptive share of landscaped area", '=IF(N(Landscape_Area)>0,N(%s)/Landscape_Area,"")' % nt, "calc", FMT_PCT, name="SSP3_NatPct")
    sh.kv("Option 3 point", '=IF(AND(ISNUMBER(SSP3_TurfPct),ISNUMBER(SSP3_NatPct)),IF(AND(SSP3_TurfPct<=GV_SSP3_TURF,SSP3_NatPct>=GV_SSP3_NATIVE,N(%s)<=GV_SSP3_SLOPE),1,0),0)' % ts, "calc", "0", name="SSP3_P3")
    sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(SSP3_VegPct),IF(OR(SSP3_VegPct>=GV_SSP3_EX_VEG,AND(Sum_Turf=0,ISNUMBER(SSP3_NatPct),SSP3_NatPct>GV_SSP3_EX_NAT)),"Yes","No"),"")', "calc", name="Ex_SSP3")
    result(sh, "SSP_3", pts="=MIN(5,SSP3_PA+SSP3_P1+SSP3_P2+SSP3_P3)", maxpts=5,
           stat='=IF(AND(N(Site_Area)=0,N(%s)=0),"Enter data",IF(SSP3_PA+SSP3_P1+SSP3_P2+SSP3_P3>0,"Compliant","Not compliant"))' % ev)
    docs(sh, [
        ("Case A: narrative; site survey, sections and satellite images before and after; calculation; owner declaration", "Both"),
        ("Case B Option 1: landscape drawing with legend; vegetation calculation; species list (native / adaptive); owner declaration", "Both"),
        ("Case B Option 2: narrative; drawing showing saplings; site area against sapling calculation; species list; declaration", "Both"),
        ("Case B Option 3: plan of turf and drought-tolerant / native planting; calculation; species list; declaration", "Both"),
        ("Geotagged photographs of the implemented landscape", "Certification"),
    ], "4. Documents to submit")
    return sh


def ssp4():
    sh = new_credit("SSP CR4", "SSP Credit 4 – Heat Island Reduction, Roof and Non-roof (3 points)",
                    "Option 1 non-roof (up to 2 points) and Option 2 roof (1 point).", "SSP")
    requirement(sh, [
        "Option 1 (non-roof): at least 50% of exposed non-roof impervious area treated with tree shade (existing, or saplings maturing in 5-8 years), open-grid or grass pavers, or hardscape with SRI 29-64 = 1 point; at least 75% = 2 points. SRI per ASTM by a NABL laboratory. Exclude service areas (DG, transformer, STP). [V4.0]",
        "Option 2 (roof, 1 point): high-reflective cover on more than 95% of exposed roof, or vegetation on more than 75%. Minimum SRI: low-sloped roof (below 2:12) 82; steep roof 29-64; podium or basement roof 29-64. Roof includes podium, covered surface parking, utility blocks and areas under elevated solar PV (1.8 m above ground). "
        "PV or solar water heaters mounted in contact with the roof can be counted as mitigation. Exclude equipment platforms, skylights, driveways, roads and play areas. [V4.0]",
        "Newly coated paint: use its SRI. Artificial vegetation is not counted. Broken China mosaic is exempt from the SRI test. [V4.0]",
        "Exemplary performance: non-roof 95% (tree cover, pavers or SRI), or roof 95% vegetation only. [V4.0]",
    ])
    sh.section("2. Option 1 – non-roof")
    sh.kv("Exposed non-roof impervious area (Project Inputs)", "=NonRoof_Exposed", "calc", FMT_AREA)
    sh.sub("2.1 Hardscape surfaces with high SRI")
    f, l = grid(sh, ["Hardscape product", "Area (m2)", "SRI (ASTM, NABL)", "SRI within limits?", "Counted area"], 6, [
        dict(kind="in"), dict(kind="in", fmt=FMT_AREA),
        dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", v=lambda r, i: '=IF(NOT(ISNUMBER(D%d)),"",IF(AND(D%d>=GV_SSP4_SRI_MIN,D%d<=GV_SSP4_SRI_MAX),"Yes","No"))' % (r, r, r), align="center"),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: '=IF(E%d="Yes",N(C%d),0)' % (r, r)),
    ])
    sri = sh.kv("Hardscape area with SRI 29-64", "=SUM(%s)" % colrng(sh, f, l, "F"), "calc", FMT_AREA)
    tsh = sh.kv("Area shaded by trees (existing or saplings maturing in 5-8 years)", None, "in", FMT_AREA, note="Do not double count areas that are both shaded and high-SRI.")
    gp = sh.kv("Area of open-grid / grass pavers", None, "in", FMT_AREA)
    sh.kv("Total non-roof area treated", "=MIN(N(NonRoof_Exposed),%s+N(%s)+N(%s))" % (sri, tsh, gp), "calc", FMT_AREA, name="SSP4_NRTreated")
    sh.kv("Share of exposed non-roof impervious area treated", '=IF(N(NonRoof_Exposed)>0,SSP4_NRTreated/NonRoof_Exposed,"")', "res", FMT_PCT, name="SSP4_NRPct")
    sh.kv("Option 1 points", "=" + ladder_pts("SSP4_NRPct", "LAD_SSP4_T", "LAD_SSP4_P"), "calc", "0", name="SSP4_P1")
    sh.section("3. Option 2 – roof")
    sh.kv("Exposed roof area (Project Inputs)", "=Roof_Exposed", "calc", FMT_AREA)
    f2, l2 = grid(sh, ["Roof surface", "Area (m2)", "Roof type", "SRI (ASTM, NABL)", "Meets SRI?", "Counted area"], 6, [
        dict(kind="in"), dict(kind="in", fmt=FMT_AREA), dict(kind="in", dv="L_Slope"), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(NOT(ISNUMBER(E%d)),D%d=""),"",IF(D%d="Low-sloped (<2:12)",IF(E%d>=GV_SSP4_ROOF_SRI_LOW,"Yes","No"),IF(AND(E%d>=GV_SSP4_ROOF_SRI_STEEP_MIN,E%d<=GV_SSP4_ROOF_SRI_STEEP_MAX),"Yes","No")))' % (r, r, r, r, r, r)),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: '=IF(F%d="Yes",N(C%d),0)' % (r, r)),
    ])
    hi = sh.kv("Roof area with compliant SRI", "=SUM(%s)" % colrng(sh, f2, l2, "G"), "calc", FMT_AREA)
    pv = sh.kv("PV / solar water heaters mounted in contact with the roof", None, "in", FMT_AREA)
    vg = sh.kv("Roof vegetation (green roof, planters in ground contact; not artificial)", "=Sum_GreenRoof", "calc", FMT_AREA)
    sh.kv("High-reflective share of exposed roof", '=IF(N(Roof_Exposed)>0,MIN(1,(%s+N(%s))/Roof_Exposed),"")' % (hi, pv), "calc", FMT_PCT, name="SSP4_HiPct")
    sh.kv("Vegetation share of exposed roof", '=IF(N(Roof_Exposed)>0,MIN(1,%s/Roof_Exposed),"")' % vg, "calc", FMT_PCT, name="SSP4_VegPct")
    sh.kv("Option 2 point", '=IF(OR(AND(ISNUMBER(SSP4_HiPct),N(SSP4_HiPct)>GV_SSP4_ROOF_HI),AND(ISNUMBER(SSP4_VegPct),N(SSP4_VegPct)>GV_SSP4_ROOF_VEG)),1,0)', "calc", "0", name="SSP4_P2")
    sh.kv("Exemplary performance eligible?", '=IF(OR(ISNUMBER(SSP4_NRPct),ISNUMBER(SSP4_VegPct)),IF(OR(N(SSP4_NRPct)>=GV_SSP4_EX,N(SSP4_VegPct)>=GV_SSP4_EX),"Yes","No"),"")', "calc", name="Ex_SSP4")
    result(sh, "SSP_4", pts="=MIN(3,SSP4_P1+SSP4_P2)", maxpts=3, stat='=IF(AND(NOT(ISNUMBER(SSP4_NRPct)),NOT(ISNUMBER(SSP4_HiPct))),"Enter data",IF(SSP4_P1+SSP4_P2>0,"Compliant","Not compliant"))')
    docs(sh, [
        ("Narrative; site drawing with legend of hardscape, shade, pavers and SRI areas; calculations; tree list with canopy information", "Both"),
        ("SRI brochures or NABL test reports for hardscape and roof finishes; roof plans and roof area calculation; list of reflective materials", "Both"),
        ("Purchase invoices and photographs of installed finishes and trees", "Certification"),
    ], "4. Documents to submit")
    return sh


def ssp56():
    sh = new_credit("SSP CR5-6", "SSP Credit 5 – Outdoor Light Pollution Reduction (1 point) and Credit 6 – Sustainability Initiatives (2 points)",
                    "Credit 5 is a technical checklist. Credit 6 has two options (design and construction stage; post-occupancy).", "SSP")
    requirement(sh, [
        "CR5: fully shielded fixtures with zero upward light (including facade lighting); upward light ratio not more than 0.5%; CCT not more than 3000 K; fixed installation, or adjustment limited to +/-10 degrees; facade luminaires with defined optics. "
        "Adaptive dimming controls and switching signage off after midnight are optional. No exemplary performance. [V4.0]",
        "CR6 Option 1 (1 point): integrated design approach with a multi-disciplinary team from concept (architect, commissioning authority, energy modeller, facility manager, general contractor, green building consultant, interior designer, landscape architect, MEP, project manager, structural), at least 3 meetings at different stages; "
        "and awareness sessions for the workforce (health and safety, environment, social), sustainability training for project team and vendors, and signage of green features. [V4.0]",
        "CR6 Option 2 (1 point): permanent educational signage in common areas; a screen showing building performance dashboard and green features; project-specific green building guidelines for occupants. [V4.0]",
    ], "1. Guideline requirements")
    sh.section("2. SSP CR5 – outdoor light pollution")
    ulr = sh.kv("Upward light ratio of exterior fixtures (maximum)", None, "in", "0.00%")
    cct = sh.kv("Correlated colour temperature (maximum, K)", None, "in", FMT_INT)
    tilt = sh.kv("Adjustment from fixed position (maximum, degrees)", None, "in", FMT_NUM)
    sh.kv("Numeric check", '=IF(OR(NOT(ISNUMBER(%s)),NOT(ISNUMBER(%s)),NOT(ISNUMBER(%s))),"Enter data",IF(AND(%s<=GV_SSP5_ULR,%s<=GV_SSP5_CCT,%s<=GV_SSP5_TILT),"Compliant","Not compliant"))' % (ulr, cct, tilt, ulr, cct, tilt), "calc", name="SSP5_Num")
    sh.cf_status("C%d" % (sh.r - 1))
    f, l = yn(sh, ["All exterior luminaires (including facade) fully shielded with zero upward light", "Facade luminaires have defined optics", "Fixed installation (no uncontrolled tilt)",
                   "Optional: adaptive dimming controls", "Optional: signage lighting switched off after midnight"], "Measure")
    first3 = f
    chk = 'IF(AND(SSP5_Num="Compliant",COUNTIF(C%d:C%d,"Yes")+COUNTIF(C%d:C%d,"N/A")=3),"Compliant",IF(SSP5_Num="Enter data","Enter data","Not compliant"))' % (f, f + 2, f, f + 2)
    result(sh, "SSP_5", pts='=IF(%s="Compliant",1,0)' % chk, maxpts=1, stat="=" + chk, heading="Result – SSP CR5")
    sh.section("3. SSP CR6 – sustainability initiatives")
    sh.sub("3.1 Option 1 – design and construction stage")
    m = sh.kv("Integrated design meetings documented (number)", None, "in", FMT_INT)
    f1, l1 = yn(sh, ["Multi-disciplinary team involved from concept stage (roles listed)", "Initial strategies compared with proposed strategies (narrative)", "Awareness sessions for workforce on health and safety, environment, social",
                     "Sustainability training for project team and vendors (green procurement, resource efficiency)", "Signage of green features on site"], "Requirement")
    o1 = '=IF(AND(N(%s)>=GV_SSP6_MEET,COUNTIF(C%d:C%d,"Yes")=%d),1,0)' % (m, f1, l1, l1 - f1 + 1)
    p1 = sh.kv("Option 1 point", o1, "calc", "0", name="SSP6_P1")
    sh.sub("3.2 Option 2 – post-occupancy")
    f2, l2 = yn(sh, ["Permanent educational signage in common areas", "Screen showing building performance dashboard and green features", "Project-specific green building guidelines for occupants (covering the listed credits)"], "Requirement")
    p2 = sh.kv("Option 2 point", '=IF(COUNTIF(C%d:C%d,"Yes")=%d,1,0)' % (f2, l2, l2 - f2 + 1), "calc", "0", name="SSP6_P2")
    result(sh, "SSP_6", pts="=SSP6_P1+SSP6_P2", maxpts=2, stat='=IF(COUNTBLANK(C%d:C%d)+COUNTBLANK(C%d:C%d)=%d,"Enter data",IF(SSP6_P1+SSP6_P2>0,"Compliant","Not compliant"))' % (f1, l1, f2, l2, (l1 - f1 + 1) + (l2 - f2 + 1)), heading="Result – SSP CR6")
    docs(sh, [
        ("CR5: narrative; photometric data sheets (ULR, CCT, adjustability); exterior lighting layout; owner declaration", "Both"),
        ("CR5: purchase invoices and photographs of installed fixtures", "Certification"),
        ("CR6 Option 1: list of project team with roles; narrative on integrated design with initial against proposed strategies; at least 3 meeting records; awareness-session narrative and declaration", "Both"),
        ("CR6 Option 2: narrative; declaration of signage and presentation screen; draft green building guidelines for occupants", "Both"),
    ], "4. Documents to submit")
    return sh
