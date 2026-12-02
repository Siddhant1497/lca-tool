"""NB V4 stage 5: Energy Efficiency credit tabs."""
from common import *
import lib
from lib import *


def ee_mr13():
    sh = new_credit("EE MR1 & MR3", "EE Mandatory Requirement 1 and 3 – Eco-friendly Refrigerants; Commissioning Plan",
                    "Refrigerant GWP check and the commissioning-plan checklist.", "EE")
    requirement(sh, [
        "MR1: use HFC refrigerants with a global warming potential (GWP) below 2100 in HVAC systems, and halon-free / no ozone-depleting fire-suppression systems. [V4.0]",
        "MR3: a third-party Commissioning Authority (CxA) not otherwise involved in the project has an agreement for commissioning. Air-conditioned buildings under 2,000 m2 BUA: the owner or designer may submit the plan. Non-air-conditioned buildings: owner / designer plan. [V4.0]",
        "The plan covers owner's project requirements, a post-occupancy audit plan (HVAC, unitary AC, temperature and humidity measurement, pumps and motors, lighting, renewable energy, CO2 monitoring, energy and water metering, BMS, DG, STP), CxA observations, an M&V plan for yearly reporting, a post-occupancy comfort survey and functional test reports. [V4.0]",
    ])
    sh.section("2. EE MR1 – refrigerants")
    f, l = grid(sh, ["HVAC system / equipment", "Refrigerant", "GWP", "Below limit?"], 8, [
        dict(kind="in"), dict(kind="in"), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(NOT(ISNUMBER(D%d)),"",IF(D%d<GV_EE1_GWP,"Yes","No"))' % (r, r)),
    ])
    n = sh.kv("Systems with refrigerant listed", "=COUNT(%s)" % colrng(sh, f, l, "D"), "calc", "0")
    f2, l2 = yn(sh, ["Fire-suppression systems are halon-free (no ozone-depleting substances)"], "Requirement")
    result(sh, "EE_MR1", mr='IF(%s=0,"Enter data",IF(AND(COUNTIF(%s,"No")=0,C%d="Yes"),"Compliant","Not compliant"))' % (n, colrng(sh, f, l, "E"), f2), heading="Result – EE MR1")
    sh.section("3. EE MR3 – commissioning plan")
    sh.kv("Commissioning route that applies", '=IF(Is_AC=1,IF(N(BUA_AC)<GV_COMM_SMALL,"Case 1a – air-conditioned under 2,000 m2: owner / designer plan allowed","Case 1b – air-conditioned 2,000 m2 or more: third-party CxA agreement"),"Case 2 – non-air-conditioned: owner / designer plan")', "calc", span=4)
    f3, l3 = yn(sh, ["Third-party CxA agreement signed with scope (not required for case 1a and case 2; financials may be withheld)", "CxA is not otherwise involved in design or construction",
                     "Owner's project requirements and design basis documented", "Draft pre-functional checklists", "Draft commissioning plan (with post-occupancy audit plan for the listed systems)",
                     "Draft M&V plan for yearly reporting", "Post-occupancy comfort survey planned"], "Item")
    result(sh, "EE_MR3", mr=all_yes(rng(sh, f3, l3)), heading="Result – EE MR3")
    docs(sh, [
        ("MR1: narrative of refrigerant type; HVAC cut-sheets; declaration by developer / MEP that fire suppression is halon-free", "Precert"),
        ("MR1: photographs of equipment nameplates and fire-suppression systems", "Certification"),
        ("MR3: case 1a - narrative of CxA experience, owner's brief, draft commissioning plan. Case 1b - signed CxA agreement, ISHRAE / ASHRAE professional certificate, experience narrative, OPR / design basis, draft checklists, draft commissioning plan and M&V plan. Case 2 - narrative, owner's brief, draft plan and M&V", "Precert"),
        ("MR3: commissioning report with observations and variations; functional test reports; post-occupancy survey", "Certification"),
    ], "4. Documents to submit")
    return sh


def _lim(key, kind):
    """Zone lookup of a prescriptive limit. kind: ENVM or ENVE."""
    return "INDEX(%s_%s,MATCH(Climate_Zone,%s_ZONES,0))" % (kind, key, kind)


def ee_energy():
    sh = new_credit("EE MR2 & CR2", "EE Mandatory Requirement 2 and Credit 2 – Minimum and Enhanced Energy Efficiency (up to 10 points owner, 13 tenant, 13 major renovation)",
                    "Option 1 whole-building simulation (ECSBC 2024 or ASHRAE 90.1-2022 Appendix G) and Option 2 prescriptive (non-air-conditioned, owner-occupied buildings). Project switches come from 'Project Inputs'.", "EE")
    requirement(sh, [
        "MR2: comply with ECSBC 2024 or ASHRAE 90.1-2022 through Option 1 whole-building simulation (Appendix G, no amendments) or Option 2 prescriptive (non-air-conditioned, owner-occupied only; AC only for critical areas up to 10% of regularly occupied area). Annual energy must not exceed the base case. Each building (including the common basement) is assessed independently. [V4.0]",
        "Renewable energy generated on site can be subtracted; solar hot water can be modelled in the proposed case; process loads can be excluded with justification; district cooling counts as purchased chilled water. [V4.0]",
        "Tenant-occupied: the green lease mandates efficient AC and lighting, and signed lease agreements cover at least 50% of the spaces by area. [V4.0]",
        "CR2 Option 1 (air-conditioned): points from % energy saving over the base case (tables on Guideline Values, owner / tenant / major renovation, ECSBC or ASHRAE). Exemplary: owner above 24% (ECSBC) or 5.5% (ASHRAE), tenant 30% / 7%, major renovation 28% / 6.5%. [V4.0]",
        "CR2 Option 2 (non-air-conditioned, owner-occupied, maximum 10): envelope (3, one each for fenestration, wall, roof), lighting LPD (2), lighting controls (1), space conditioning (2), low-energy comfort system (1), hot water (1), fans (2). [V4.0]",
    ])
    sh.section("2. Route and switches")
    sh.kv("Occupancy type (Project Inputs)", "=Occ_Type", "calc")
    sh.kv("Building type (Project Inputs)", "=Bld_Type", "calc")
    sh.kv("Air-conditioning (Project Inputs)", "=Cond_Type", "calc")
    sh.kv("Route", "Option 1 – Simulation", "in", dv='"Option 1 – Simulation,Option 2 – Prescriptive"', name="EE_Route", span=4,
          note="Prescriptive is allowed only for non-air-conditioned, owner-occupied buildings.")
    sh.kv("Route allowed?", '=IF(EE_Route="Option 1 – Simulation","Yes",IF(AND(Is_AC=0,Is_Tenant=0),"Yes","No – prescriptive needs a non-air-conditioned, owner-occupied building"))', "calc", name="EE_RouteOK")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Standard used for the base case", "ECSBC 2024", "in", dv='"ECSBC 2024,ASHRAE 90.1-2022"', name="EE_Std")

    sh.section("3. Option 1 – simulation results")
    sh.text(["Enter results for each building (including a common basement modelled separately). Every building must use no more energy than its own base case. Points use the project total."], bullet=False, italic=True)
    fb, lb = grid(sh, ["Building", "Base case – manual (kWh/yr)", "Proposed before RE – manual (kWh/yr)", "On-site RE allocated (kWh/yr, optional)", "Base case used", "Proposed used", "Saving", "Meets base case?"], 10, [
        dict(kind="calc", v=lambda r, i: '=IF(INDEX(BLD_NAME,%d)="",IF(%d=1,"Whole project",""),INDEX(BLD_NAME,%d))' % (i + 1, i + 1, i + 1)),
        dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: '=IF(ISNUMBER(C%d),C%d,IF(B%d="",0,SUMIFS(IMP_EBASE,IMP_EBLD,B%d)))' % (r, r, r, r)),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: '=IF(ISNUMBER(D%d),D%d,IF(B%d="",0,SUMIFS(IMP_EPROP,IMP_EBLD,B%d)))' % (r, r, r, r)),
        dict(kind="calc", fmt="0.0%", v=lambda r, i: '=IF(N(F%d)>0,1-MAX(0,N(G%d)-N(E%d))/F%d,"")' % (r, r, r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(NOT(ISNUMBER(H%d)),"",IF(H%d>=0,"Yes","No"))' % (r, r)),
    ], height=62)
    sh.note_row("Leave the manual columns blank to use the results pasted on 'Simulation Import' (matched by building name; a single-building project uses 'Whole project').")
    add_name("EEB_OK", sh.title, colrng(sh, fb, lb, "I"))
    base = sh.kv("Base-case annual energy – project (kWh/year)", "=SUM(%s)" % colrng(sh, fb, lb, "F"), "calc", FMT_INT, name="EE_Base")
    prop = sh.kv("Proposed-case annual energy before on-site renewables – project (kWh/year)", "=SUM(%s)" % colrng(sh, fb, lb, "G"), "calc", FMT_INT, name="EE_Prop")
    sh.kv("On-site RE allocated to buildings (kWh/year)", "=SUM(%s)" % colrng(sh, fb, lb, "E"), "calc", FMT_INT, name="EE_REAlloc")
    sh.kv("On-site renewable generation from EE CR3 (kWh/year)", "=N(EE3_On)", "calc", FMT_INT)
    sh.kv("Override: renewable generation modelled in the simulation, if different (kWh/year)", None, "in", FMT_INT, name="EE_RESubOvr",
          note="Leave blank so the energy credit and the renewable credit use the same figure.")
    re_ = sh.kv("On-site renewable generation subtracted (kWh/year)", "=IF(ISNUMBER(EE_RESubOvr),EE_RESubOvr,IF(EE_REAlloc>0,EE_REAlloc,N(EE3_On)))", "calc", FMT_INT, name="EE_RESub")
    sh.kv("Proposed-case annual energy after renewables (kWh/year)", "=MAX(0,N(EE_Prop)-N(EE_RESub))", "calc", FMT_INT, name="EE_PropNet")
    sh.kv("Energy saving over the base case", '=IF(N(EE_Base)>0,1-EE_PropNet/EE_Base,"")', "res", "0.0%", name="EE_Sav")
    sh.kv("Proposed energy performance index (kWh/m2/year on BUA)", '=IF(AND(N(BUA_Total)>0,N(EE_Prop)>0),EE_Prop/BUA_Total,"")', "calc", FMT_NUM, name="EE_EPI")
    sh.kv("Base-case energy performance index (kWh/m2/year on BUA)", '=IF(AND(N(BUA_Total)>0,N(EE_Base)>0),EE_Base/BUA_Total,"")', "calc", FMT_NUM)
    f, l = yn(sh, ["Each building (including the common basement) assessed independently", "Appendix G base case without amendments; process loads excluded only with justification",
                   "Tenant-occupied: green lease mandates efficient AC and lighting (N/A if owner-occupied)"], "Simulation check")
    ls = sh.kv("Tenant-occupied: share of space (by area) under signed lease agreements", None, "in", FMT_PCT, name="EE_Lease")
    sh.kv("Lease check", '=IF(Is_Tenant=0,"N/A",IF(NOT(ISNUMBER(EE_Lease)),"Enter data",IF(EE_Lease>=GV_IEQ2_LEASE,"Compliant","Not compliant")))', "calc", name="EE_LeaseChk")
    sh.cf_status("C%d" % (sh.r - 1))
    sim_ok = 'IF(NOT(ISNUMBER(EE_Sav)),"Enter data",IF(AND(EE_Sav>=0,COUNTIF(EEB_OK,"No")=0,COUNTIF(C%d:C%d,"No")=0,OR(EE_LeaseChk="N/A",EE_LeaseChk="Compliant")),"Compliant","Not compliant"))' % (f, l)
    sh.kv("Option 1 mandatory check", "=" + sim_ok, "calc", name="EE_SimOK")
    sh.cf_status("C%d" % (sh.r - 1))
    sav = "EE_Sav"
    ec_o = ladder_pts(sav, "LAD_EE2_EC_O_T", "LAD_EE2_EC_O_P")
    ec_t = ladder_pts(sav, "LAD_EE2_EC_T_T", "LAD_EE2_EC_T_P")
    ec_r = ladder_pts(sav, "LAD_EE2_EC_R_T", "LAD_EE2_EC_R_P")
    as_o = ladder_pts(sav, "LAD_EE2_AS_O_T", "LAD_EE2_AS_O_P")
    as_t = ladder_pts(sav, "LAD_EE2_AS_T_T", "LAD_EE2_AS_T_P")
    as_r = ladder_pts(sav, "LAD_EE2_AS_R_T", "LAD_EE2_AS_R_P")
    sh.kv("Option 1 points", '=IF(AND(Is_AC=1,EE_SimOK="Compliant"),IF(EE_Std="ECSBC 2024",IF(Is_Reno=1,%s,IF(Is_Tenant=1,%s,%s)),IF(Is_Reno=1,%s,IF(Is_Tenant=1,%s,%s))),0)' % (ec_r, ec_t, ec_o, as_r, as_t, as_o), "res", "0", name="EE2_P1",
          note="Zero unless the building is air-conditioned and the mandatory check is met.")
    sh.kv("Exemplary performance eligible? (Option 1)", '=IF(ISNUMBER(EE_Sav),IF(EE_Sav>IF(EE_Std="ECSBC 2024",IF(Is_Reno=1,GV_EE2_EX_EC_R,IF(Is_Tenant=1,GV_EE2_EX_EC_T,GV_EE2_EX_EC_O)),IF(Is_Reno=1,GV_EE2_EX_ASH_R,IF(Is_Tenant=1,GV_EE2_EX_ASH_T,GV_EE2_EX_ASH_O))),"Yes","No"),"")', "calc", name="Ex_EE2")

    sh.section("4. Option 2 – prescriptive (non-air-conditioned, owner-occupied)")
    sh.sub("4.1 Envelope (ECSBC 2024 Chapter 5 – zone limits from Guideline Values)")
    sh.kv("Climate zone used", "=Climate_Zone", "calc")
    sh.kv("Wall limit row used", '=IF(N(AGA)>=10000,"All building types",IF(Typology="No-star hotel","No-star hotel under 10,000 m2",IF(Typology="Business / office","Business under 10,000 m2",IF(Typology="School","School under 10,000 m2","All building types"))))', "calc", span=3, name="EE_WallRow")
    sh.kv("Roof limit row used", '=IF(AND(Typology="Assembly / hospitality",N(AGA)>10000),"Assembly and hospitality above 10,000 m2","All building types")', "calc", span=3, name="EE_RoofRow")
    wall_m = 'IF(EE_WallRow="No-star hotel under 10,000 m2",%s,IF(EE_WallRow="Business under 10,000 m2",%s,IF(EE_WallRow="School under 10,000 m2",%s,%s)))' % (_lim("WALL_HOTEL", "ENVM"), _lim("WALL_BUS", "ENVM"), _lim("WALL_SCH", "ENVM"), _lim("WALL_ALL", "ENVM"))
    wall_e = 'IF(EE_WallRow="No-star hotel under 10,000 m2",%s,IF(EE_WallRow="Business under 10,000 m2",%s,IF(EE_WallRow="School under 10,000 m2",%s,%s)))' % (_lim("WALL_HOTEL", "ENVE"), _lim("WALL_BUS", "ENVE"), _lim("WALL_SCH", "ENVE"), _lim("WALL_ALL", "ENVE"))
    roof_m = 'IF(EE_RoofRow="All building types",%s,%s)' % (_lim("ROOF_ALL", "ENVM"), _lim("ROOF_ASM", "ENVM"))
    roof_e = _lim("ROOF_ALL", "ENVE")
    shgc_n_m = 'IF(Lat_Hi="Yes",%s,%s)' % (_lim("SHGC_N_HI", "ENVM"), _lim("SHGC_N_LO", "ENVM"))
    shgc_n_e = 'IF(Lat_Hi="Yes",%s,%s)' % (_lim("SHGC_N_HI", "ENVE"), _lim("SHGC_N_LO", "ENVE"))
    rows = [("Vertical fenestration U-value (W/m2K), maximum", _lim("FEN_U", "ENVM"), _lim("FEN_U", "ENVE")),
            ("Vertical fenestration SHGC – non-north, maximum", _lim("SHGC_NN", "ENVM"), _lim("SHGC_NN", "ENVE")),
            ("Vertical fenestration SHGC – north, maximum", shgc_n_m, shgc_n_e),
            ("Wall U-value (W/m2K), maximum", wall_m, wall_e),
            ("Roof U-value (W/m2K), maximum", roof_m, roof_e)]
    f2, l2 = grid(sh, ["Parameter", "Proposed", "Mandatory limit (MR2)", "Meets MR2?", "Enhanced limit (CR2)", "Meets CR2?"], 5, [
        dict(kind="label", v=lambda r, i: rows[i][0]), dict(kind="in", fmt="0.00"),
        dict(kind="calc", fmt="0.00", v=lambda r, i: "=IFERROR(%s,\"\")" % rows[i][1]),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(NOT(ISNUMBER(C%d)),NOT(ISNUMBER(D%d))),"",IF(C%d<=D%d,"Yes","No"))' % (r, r, r, r)),
        dict(kind="calc", fmt="0.00", v=lambda r, i: "=IFERROR(%s,\"\")" % rows[i][2]),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(NOT(ISNUMBER(C%d)),NOT(ISNUMBER(F%d))),"",IF(C%d<=F%d,"Yes","No"))' % (r, r, r, r)),
    ], height=32)
    sh.kv("Envelope meets MR2", '=IF(COUNTIF(E%d:E%d,"Yes")=5,"Compliant",IF(COUNTBLANK(E%d:E%d)>0,"Enter data","Not compliant"))' % (f2, l2, f2, l2), "calc", name="EE_EnvMR")
    sh.kv("Fenestration point (U-value and both SHGC meet CR2)", '=IF(COUNTIF(G%d:G%d,"Yes")=3,1,0)' % (f2, f2 + 2), "calc", "0", name="EE2_PFen")
    sh.kv("Wall point", '=IF(G%d="Yes",1,0)' % (f2 + 3), "calc", "0", name="EE2_PWall")
    sh.kv("Roof point", '=IF(G%d="Yes",1,0)' % (f2 + 4), "calc", "0", name="EE2_PRoof")
    sh.sub("4.2 Lighting power density (W/m2)")
    f3, l3 = grid(sh, ["Space group", "Proposed LPD", "ECSBC reference – MR2 (Tables 7.1 / 7.4 / 7.7)", "ECSBC reference – CR2 (Tables 7.2 / 7.5 / 7.8)", "Meets MR2?", "Reduction vs CR2 reference"], 2, [
        dict(kind="label", v=lambda r, i: ["Interior", "Exterior and parking"][i]), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(NOT(ISNUMBER(C%d)),NOT(ISNUMBER(D%d))),"",IF(C%d<=D%d,"Yes","No"))' % (r, r, r, r)),
        dict(kind="calc", fmt="0.0%", v=lambda r, i: '=IF(OR(NOT(ISNUMBER(C%d)),NOT(ISNUMBER(E%d))),"",1-C%d/E%d)' % (r, r, r, r)),
    ], height=47)
    sh.kv("Lighting meets MR2", '=IF(COUNTIF(F%d:F%d,"No")>0,"Not compliant",IF(COUNTIF(F%d:F%d,"Yes")=0,"Enter data","Compliant"))' % (f3, l3, f3, l3), "calc", name="EE_LightMR")
    sh.kv("Lighting points (interior and exterior reductions both considered)", '=IF(COUNT(G%d:G%d)=0,0,IF(MIN(G%d:G%d)>=GV_EE2_LPD2,2,IF(MIN(G%d:G%d)>=GV_EE2_LPD1,1,0)))' % (f3, l3, f3, l3, f3, l3), "calc", "0", name="EE2_PLight")
    sh.sub("4.3 Air conditioning and fans")
    f4, l4 = grid(sh, ["Equipment type", "Rated value (stars / EER / ISEER)", "MR2 minimum", "Meets MR2?", "CR2 minimum", "Meets CR2?"], 6, [
        dict(kind="in", dv="AC_TYPE"),
        dict(kind="in", fmt=FMT_NUM),
        dict(kind="calc", fmt=FMT_NUM, v=lambda r, i: '=IF(B%d="","",IFERROR(INDEX(AC_MR,MATCH(B%d,AC_TYPE,0)),""))' % (r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(NOT(ISNUMBER(C%d)),NOT(ISNUMBER(D%d))),"",IF(C%d>=D%d,"Yes","No"))' % (r, r, r, r)),
        dict(kind="calc", fmt=FMT_NUM, v=lambda r, i: '=IF(B%d="","",IFERROR(INDEX(AC_EN,MATCH(B%d,AC_TYPE,0)),""))' % (r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(NOT(ISNUMBER(C%d)),NOT(ISNUMBER(F%d))),"",IF(C%d>=F%d,"Yes","No"))' % (r, r, r, r)),
    ], height=47)
    sh.kv("Air-conditioning meets MR2", '=IF(COUNTIF(E%d:E%d,"No")>0,"Not compliant",IF(COUNTIF(E%d:E%d,"Yes")=0,"N/A","Compliant"))' % (f4, l4, f4, l4), "calc", name="EE_ACMR")
    sh.kv("Space-conditioning points (all listed equipment meets CR2)", '=IF(COUNTIF(G%d:G%d,"No")>0,0,IF(COUNTIF(G%d:G%d,"Yes")>0,2,0))' % (f4, l4, f4, l4), "calc", "0", name="EE2_PAC",
          note="The guide gives 2 points for space conditioning without splitting them. Awarded when all listed equipment meets the enhanced rating.")
    fan = sh.kv("Fans: BEE star rating of installed fans (minimum)", None, "in", FMT_INT)
    bl = sh.kv("Fans are BLDC?", None, "in", dv="L_YesNo")
    sh.kv("Fans meet MR2 (BEE 3 star or better)", '=IF(AND(NOT(ISNUMBER(%s)),%s<>"Yes"),"Enter data",IF(OR(N(%s)>=GV_EE2_FAN_STAR_MR,%s="Yes"),"Compliant","Not compliant"))' % (fan, bl, fan, bl), "calc", name="EE_FanMR")
    sh.kv("Fan points (BEE 5 star or BLDC)", '=IF(OR(N(%s)>=GV_EE2_FAN_STAR_EN,%s="Yes"),2,0)' % (fan, bl), "calc", "0", name="EE2_PFan")
    sh.sub("4.4 Other prescriptive measures")
    f5, l5 = yn(sh, ["Lighting controls: daylight sensor / occupancy sensor / timer on non-emergency exterior and common-area lighting", "Low-energy comfort system (evaporative, desiccant, solar AC, tri-generation, radiant, GSHP, adiabatic, UFAD)",
                     "Hot water: BEE 3-star solar water heater (IS 12976), heat recovery or heat pumps"], "Measure")
    sh.kv("Other measure points", '=COUNTIF(C%d:C%d,"Yes")' % (f5, l5), "calc", "0", name="EE2_POther")
    sh.kv("Option 2 prescriptive mandatory check", '=IF(OR(EE_EnvMR="Enter data",EE_LightMR="Enter data"),"Enter data",IF(AND(EE_EnvMR="Compliant",EE_LightMR="Compliant",EE_ACMR<>"Not compliant",EE_FanMR="Compliant"),"Compliant","Not compliant"))', "calc", name="EE_PresOK")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Option 2 points (maximum 10)", '=IF(AND(EE_Route="Option 2 – Prescriptive",EE_RouteOK="Yes",EE_PresOK="Compliant"),MIN(GV_EE2_MAX,EE2_PFen+EE2_PWall+EE2_PRoof+EE2_PLight+EE2_PAC+EE2_PFan+EE2_POther),0)', "res", "0", name="EE2_P2")

    mr = 'IF(EE_RouteOK<>"Yes","Not compliant",IF(EE_Route="Option 1 – Simulation",EE_SimOK,EE_PresOK))'
    result(sh, "EE_MR2", mr=mr, heading="5. Result – EE MR2")
    result(sh, "EE_2", pts='=IF(EE_Route="Option 1 – Simulation",EE2_P1,EE2_P2)', maxpts="10 owner / 13 tenant and major renovation",
           stat='=IF(EE_Route="Option 1 – Simulation",IF(NOT(ISNUMBER(EE_Sav)),"Enter data",IF(EE2_P1>0,"Compliant","Not compliant")),IF(EE_PresOK="Enter data","Enter data",IF(EE2_P2>0,"Compliant","Not compliant")))',
           heading="6. Result – EE CR2")
    docs(sh, [
        ("Option 1: narrative with energy conservation measures and % savings; simulation report with area statement (BUA, conditioned area), base-versus-proposed comparison (wall / roof U, glazing U / SHGC, WWR, interior and exterior LPD, EPD, HVAC high and low side, COP, fresh air, renewable capacity)", "Both"),
        ("Option 1: thermal zoning and WWR snapshots; cooling-load calculations; PVWatts / solar report; end-use summary of base case (4 orientations) and proposed case; schedules; input and output reports including unmet hours", "Both"),
        ("Envelope cut-sheets; wall and roof sections with U-value calculations; lighting list, layout, cut-sheets and LPD calculation; HVAC cut-sheets (high and low side), fresh-air CFM, layouts, pump and fan power calculations; solar water heating details", "Both"),
        ("Tenant-occupied: draft or signed tenant lease agreements covering more than 50% of the area, mandating LPD, HVAC and fresh air", "Both"),
        ("Option 2: narrative of climate zone and measures; glazing cut-sheets; wall and roof sections with U-value calculations; lighting and LPD calculations; AC / VRF cut-sheets; HVAC plans; BEE fan cut-sheets", "Both"),
        ("Purchase invoices; photographs of envelope, lighting and equipment nameplates", "Certification"),
    ], "7. Documents to submit")
    return sh


def ee1():
    sh = new_credit("EE CR1", "EE Credit 1 – Passive Design (2 points)",
                    "Case A simulation for air-conditioned buildings; Case B prescriptive measures for non-air-conditioned buildings.", "EE")
    requirement(sh, [
        "Case A (air-conditioned): saving from passive strategies against the baseline, per the ASHRAE SSPC 209 process. At least 2% = 1 point, at least 4% = 2 points. HVAC type and efficiency, LPD and schedules, equipment power density and internal loads stay constant in both models. [V4.0]",
        "Case B (non-air-conditioned, prescriptive): 1 point for every two measures from the list, maximum 2 points. Solar PV on the roof is not a passive measure. Cross-ventilation openings have no obstruction within 2 m and meet IEQ MR1 Case B. [V4.0]",
    ])
    sh.section("2. Case A – simulation")
    b = sh.kv("Baseline annual energy (kWh/year)", None, "in", FMT_INT)
    p = sh.kv("Passive-design annual energy (kWh/year)", None, "in", FMT_INT)
    sh.kv("Saving from passive strategies", '=IF(N(%s)>0,1-N(%s)/%s,"")' % (b, p, b), "res", "0.0%", name="EE1_Sav")
    cy = sh.kv("HVAC, LPD, EPD and schedules held constant in baseline and passive models?", None, "in", dv="L_YesNo")
    pa = "(" + ladder_pts("EE1_Sav", "LAD_EE1_T", "LAD_EE1_P") + ")"
    sh.kv("Case A points", '=IF(AND(Is_AC=1,%s="Yes"),%s,0)' % (cy, pa), "calc", "0", name="EE1_PA")
    sh.section("3. Case B – prescriptive measures")
    sh.text(["Enter the share achieved for percentage-based measures, or Yes / No for the others."], bullet=False, italic=True)
    meas = [("Orientation and thermal zoning (building orientation, zoning of spaces)", None), ("Skylight meeting ECSBC 5.3.4 U-value and SHGC", None),
            ("Courtyard with short side not more than 2.5 times the abutting wall height", None),
            ("Shaded corridors – share shaded", "GV_EE_CR1_SHADE"), ("Exterior openings with projection factor of at least 0.3 – share of openings", "GV_EE_CR1_SHADE"),
            ("Windows designed per climate zone and orientation (punched, bay) – share of windows", "GV_EE_CR1_SHADE"), ("Light shelves – share of windows", "0.5"),
            ("External walls of passive type (Trombe, high thermal mass, cavity, hollow brick) – share of wall area", "GV_EE_CR1_SHADE"),
            ("Cross ventilation – share of unconditioned regularly occupied spaces", "GV_EE_CR1_XV"), ("Passive cooling / heating technology (wind tower, earth tunnel, geothermal)", None)]
    f, l = grid(sh, ["Measure", "Yes / No or share achieved", "Required share", "Meets?"], len(meas), [
        dict(kind="label", v=lambda r, i: meas[i][0]), dict(kind="in", fmt=None, align="center"),
        dict(kind="calc", fmt="0%", v=lambda r, i: ("=" + meas[i][1]) if meas[i][1] else None),
        dict(kind="calc", align="center", v=lambda r, i: ('=IF(ISNUMBER(C%d),IF(C%d>=D%d,"Yes","No"),"")' % (r, r, r)) if meas[i][1] else ('=IF(C%d="Yes","Yes",IF(C%d="No","No",""))' % (r, r))),
    ])
    sh.kv("Measures met", '=COUNTIF(E%d:E%d,"Yes")' % (f, l), "calc", "0", name="EE1_NMeas")
    sh.kv("Case B points", '=IF(Is_AC=0,MIN(2,INT(EE1_NMeas/GV_EE_CR1_B)),0)', "calc", "0", name="EE1_PB")
    result(sh, "EE_1", pts='=IF(Is_AC=1,EE1_PA,EE1_PB)', maxpts=2, stat='=IF(Is_AC=1,IF(NOT(ISNUMBER(EE1_Sav)),"Enter data",IF(EE1_PA>0,"Compliant","Not compliant")),IF(COUNTA(C%d:C%d)=0,"Enter data",IF(EE1_PB>0,"Compliant","Not compliant")))' % (f, l), heading="4. Result")
    docs(sh, [
        ("Case A: narrative with baseline-versus-proposed summary table and % reduction; climate analysis report (DBT, RH, solar radiation, sky cover, wind, rainfall) with graphics", "Both"),
        ("Case A: baseline model inputs; parametric analysis report for each strategy; proposed model inputs; output reports; conceptual drawings (passive concepts only, same active systems in both)", "Both"),
        ("Case B: per measure - orientation and zoning (site plan with north and sun path, zoning plans); skylight narrative and roof plan; courtyard plans and sections; shadow analysis for shaded corridors; PF calculation and window schedule; light-shelf sections; wall types and sections; cross-ventilation plans and calculation; passive cooling narrative and drawings", "Both"),
    ], "5. Documents to submit")
    return sh


def ee3():
    sh = new_credit("EE CR3", "EE Credit 3 – Renewable Energy (up to 10 points)",
                    "On-site renewable energy, off-site renewable energy, or a combination, as a share of total annual energy. Owner and tenant tables differ.", "EE")
    requirement(sh, [
        "On-site RE as % of total annual energy. Owner-occupied: 2% = 1 point, rising 2% per point to 20% = 10 points. Tenant-occupied: nothing below 1%; 1% = 4 points rising 1% per point to 7% = 10 points. [V4.0, tables read from page images]",
        "Off-site RE: owner 50 / 65 / 80 / 95% = 2 / 4 / 6 / 8 points; tenant 10 / 20 / 30 / 40% = 2 / 4 / 6 / 8 points. Combination of on-site and off-site: owner 10% = 1 point rising 10% per point to 90% = 9 points, 95% = 10; tenant 5% = 1 point rising 5% per point to 50% = 10. [V4.0]",
        "Sources: solar, wind, biomass; hydro up to 25 MW only. Solar hot water is not power generation. Green power: at least a one-year agreement with the Electricity Board with renewals for at least 2 more years; DISCOM green tariff counts as off-site RE on the DISCOM certificate; unregulated RECs not accepted; RECs regulated by CERC only, up to the quantity traded on IEX / CERC exchange and shown in the bill. [V4.0]",
        "Total annual energy comes from the performance (simulation) route or the prescriptive route (sum of equipment kWh by operating hours). Exemplary performance (Option 1): on-site RE of at least 22% (owner) or 8% (tenant; the ID list prints 11%). [V4.0]",
    ])
    sh.section("2. Inputs")
    sh.kv("Total annual energy, from EE MR2 & CR2 (kWh/year)", "=N(EE_Prop)", "calc", FMT_INT)
    ov = sh.kv("Override: total annual energy by the prescriptive route (kWh/year)", None, "in", FMT_INT, note="Use if the simulation route is not used.")
    sh.kv("Total annual energy used (kWh/year)", "=IF(N(%s)>0,%s,N(EE_Prop))" % (ov, ov), "res", FMT_INT, name="EE3_Total")
    kwp = sh.kv("On-site solar PV capacity (kWp)", None, "in", FMT_NUM)
    yl = sh.kv("Specific yield (kWh per kWp per year, from PVWatts or simulation)", None, "in", FMT_INT)
    oth = sh.kv("Other on-site RE generation – wind, biomass (kWh/year)", None, "in", FMT_INT)
    sh.kv("On-site RE generation (kWh/year)", "=N(%s)*N(%s)+N(%s)" % (kwp, yl, oth), "calc", FMT_INT, name="EE3_On")
    off = sh.kv("Off-site RE: green power agreement / green tariff / regulated RECs (kWh/year)", None, "in", FMT_INT, name="EE3_Off")
    f, l = yn(sh, ["Green power agreement of at least one year with the Electricity Board, renewals for 2 more years (N/A if no off-site RE)", "RECs are CERC-regulated and no more than the energy traded on the exchange and shown in the bill (N/A if no RECs)",
                   "Renewable system complies with MNRE / State Commission norms; hydro not above 25 MW"], "Off-site and quality checks")
    sh.section("3. Calculation")
    sh.kv("On-site RE share of total annual energy", '=IF(N(EE3_Total)>0,EE3_On/EE3_Total,"")', "res", "0.0%", name="EE3_OnPct")
    sh.kv("Off-site RE share", '=IF(N(EE3_Total)>0,N(EE3_Off)/EE3_Total,"")', "res", "0.0%", name="EE3_OffPct")
    sh.kv("Combined share", '=IF(N(EE3_Total)>0,MIN(1,(EE3_On+N(EE3_Off))/EE3_Total),"")', "res", "0.0%", name="EE3_ComPct")
    chk = 'COUNTIF(C%d:C%d,"No")=0' % (f, l)
    on = pick(ladder_pts("EE3_OnPct", "LAD_EE3_ON_O_T", "LAD_EE3_ON_O_P"), ladder_pts("EE3_OnPct", "LAD_EE3_ON_T_T", "LAD_EE3_ON_T_P"))
    of = pick(ladder_pts("EE3_OffPct", "LAD_EE3_OFF_O_T", "LAD_EE3_OFF_O_P"), ladder_pts("EE3_OffPct", "LAD_EE3_OFF_T_T", "LAD_EE3_OFF_T_P"))
    co = pick(ladder_pts("EE3_ComPct", "LAD_EE3_COM_O_T", "LAD_EE3_COM_O_P"), ladder_pts("EE3_ComPct", "LAD_EE3_COM_T_T", "LAD_EE3_COM_T_P"))
    sh.kv("Points from on-site", "=" + on, "calc", "0", name="EE3_P1")
    sh.kv("Points from off-site", '=IF(%s,%s,0)' % (chk, of), "calc", "0", name="EE3_P2")
    sh.kv("Points from combination", '=IF(%s,%s,0)' % (chk, co), "calc", "0", name="EE3_P3")
    sh.kv("Exemplary performance eligible? (on-site RE)", '=IF(ISNUMBER(EE3_OnPct),IF(EE3_OnPct>=IF(Is_Tenant=1,GV_EE3_EX_T,GV_EE3_EX_O),"Yes","No"),"")', "calc", name="Ex_EE3")
    result(sh, "EE_3", pts="=MIN(10,MAX(EE3_P1,EE3_P2,EE3_P3))", maxpts=10, stat='=IF(NOT(ISNUMBER(EE3_OnPct)),"Enter data",IF(MAX(EE3_P1,EE3_P2,EE3_P3)>0,"Compliant","Not compliant"))', heading="4. Result")
    docs(sh, [
        ("Narrative; calculation of RE generation and share of total annual energy; performance (simulation) or prescriptive total energy calculation; PVWatts / simulation report", "Both"),
        ("Layout of renewable system; cut-sheets; owner declaration", "Both"),
        ("Off-site: green power agreement with the Electricity Board / DISCOM certificate of green tariff; REC documents regulated by CERC", "Both"),
        ("Purchase invoices, commissioning report and photographs", "Certification"),
    ], "5. Documents to submit")
    return sh


def ee45():
    sh = new_credit("EE CR4-5", "EE Credit 4 – Enhanced Commissioning (2 points) and Credit 5 – Energy Metering and Management (2 points)",
                    "Credit 4 checklist and Credit 5 metering / BMS options.", "EE")
    requirement(sh, [
        "CR4: CxA is a third party and an ASHRAE or ISHRAE Building Commissioning Professional with at least 3 years' experience; agreement for post-occupancy commissioning for 1 year; plus all EE MR3 contents. Air-conditioned under 2,000 m2 BUA: owner / designer plan; non-air-conditioned: owner / designer plan. "
        "Tenant-occupied: cannot be attempted if commissioning of equipment or the high-side AC is not in the developer's scope. No exemplary performance. [V4.0]",
        "CR5 Option 1 (1 point): sub-meters for at least 5 of the 10 end uses listed. Option 2 (1 point): BMS monitoring and controlling at least 3 of 6 systems. Either or both. Commit to provide annual building energy-consumption data to IGBC. No exemplary performance. [V4.0]",
    ])
    sh.section("2. EE CR4 – enhanced commissioning")
    sh.kv("Can this building attempt CR4?", '=IF(AND(Is_Tenant=1,Dev_Scope_Cx="No"),"No – commissioning not in developer\'s scope (tenant-occupied)","Yes")', "calc", span=4, name="EE4_Can")
    f, l = yn(sh, ["Third-party CxA who is an ASHRAE or ISHRAE Building Commissioning Professional with at least 3 years' experience (N/A if owner / designer plan applies)", "Agreement for post-occupancy commissioning by a third party for 1 year",
                   "All EE MR3 contents: owner's brief, audit plan, M&V plan, post-occupancy survey, functional test reports"], "Requirement")
    result(sh, "EE_4", pts='=IF(AND(LEFT(EE4_Can,3)="Yes",COUNTIF(C%d:C%d,"Yes")+COUNTIF(C%d:C%d,"N/A")=%d),2,0)' % (f, l, f, l, l - f + 1), maxpts=2,
           stat='=IF(LEFT(EE4_Can,2)="No","N/A – not eligible",IF(COUNTBLANK(C%d:C%d)=%d,"Enter data",IF(COUNTIF(C%d:C%d,"Yes")+COUNTIF(C%d:C%d,"N/A")=%d,"Compliant","Not compliant")))' % (f, l, l - f + 1, f, l, f, l, l - f + 1), heading="Result – EE CR4")
    sh.section("3. EE CR5 – energy metering and management")
    sh.sub("Option 1 – sub-metering")
    f2, l2 = yn(sh, ["Source metering", "Interior and common lighting", "Exterior lighting", "Centralised water pumping", "Treated-wastewater pumping", "Renewable energy generation", "Power backup",
                     "Elevators / escalators", "BTU meter for chilled water (tenant-occupied only; N/A otherwise)", "Other major end use"], "Sub-meter provided on")
    sh.kv("Option 1 point", '=IF(COUNTIF(C%d:C%d,"Yes")>=GV_EE5_OPT1,1,0)' % (f2, l2), "calc", "0", name="EE5_P1")
    sh.sub("Option 2 – BMS")
    f3, l3 = yn(sh, ["AC management", "Lighting management", "Renewable energy management", "Elevator management", "Fresh-air monitoring", "CO2 control and monitoring (maintaining %d ppm differential)" % 530], "BMS monitors and controls")
    sh.kv("Option 2 point", '=IF(COUNTIF(C%d:C%d,"Yes")>=GV_EE5_OPT2,1,0)' % (f3, l3), "calc", "0", name="EE5_P2")
    cm = sh.kv("Commitment to provide annual energy-consumption data to IGBC?", None, "in", dv="L_YesNo")
    result(sh, "EE_5", pts='=IF(%s="Yes",MIN(2,EE5_P1+EE5_P2),0)' % cm, maxpts=2, stat='=IF(%s="","Enter data",IF(AND(%s="Yes",EE5_P1+EE5_P2>0),"Compliant","Not compliant"))' % (cm, cm), heading="Result – EE CR5")
    docs(sh, [
        ("CR4: CxA credentials and experience narrative; agreement for post-occupancy commissioning; owner's brief, audit plan, M&V plan", "Both"),
        ("CR4: commissioning report, functional test reports, post-occupancy survey", "Certification"),
        ("CR5: narrative; metering schedule and SLD; BMS point list and architecture; cut-sheets; owner declaration", "Both"),
        ("CR5: photographs of meters and BMS", "Certification"),
    ], "4. Documents to submit")
    return sh
