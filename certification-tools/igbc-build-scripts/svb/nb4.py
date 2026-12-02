"""Service Buildings (Pilot) stage 4: Energy Efficiency credit tabs."""
from common import *
import lib
from lib import *

V = "[SVC Pilot]"
PASSIVE = ["Orientation and internal zoning by sun-path analysis", "Skylights to ECBC 2017 Table 4-15 (SRR at most 5%, U 4.25, SHGC 0.35)",
           "Courtyard (shorter side at most 2.5 x height of abutting walls)", "Corridors exposed to ambient conditions shaded 75% in daytime",
           "75% of exterior openings with projection factor 0.3 or more", "75% of windows designed (punched / bay) for climate and orientation",
           "Light shelves for 50% of windows", "75% of external walls as Trombe / high-mass / cavity / hollow-brick walls", "Roof garden on 50% of net roof area",
           "Vertical landscaping on 25% of exterior walls (excluding glazing)", "Cross ventilation for 50% of unconditioned regularly occupied spaces",
           "Passive cooling / heating technology (wind tower, earth tunnel, geothermal)"]


def _z(key):
    return "INDEX(ENV_%s,MATCH(Climate_Zone,ENV_ZONES,0))" % key


def ee_energy():
    sh = new_credit("EE MR1 & CR2", "EE Mandatory Requirement 1 and Credit 2 – Minimum and Enhanced Energy Efficiency (10 points)",
                    "Option 1 simulation or Option 2 prescriptive (non-air-conditioned; AC for critical areas up to 25% of regularly occupied area). One route for MR1 and CR2.", "EE")
    requirement(sh, [
        "Service buildings may use either route; other buildings with AC on more than 25% of regularly occupied area must simulate. " + V,
        "MR1 Option 1: whole-building simulation to ASHRAE 90.1-2013 App G or ECBC 2017 at 24 +/- 2 C, proposed energy not above base; existing buildings calibrated; RE not counted for MR1; each building independently. Option 2: LPD 10% below ASHRAE 90.1-2013 / ECBC 2017 (interior, exterior, parking); unitary up to 10.5 kWr BEE 3-star, above 10.5 kWr COP 3.3 (water-cooled) / 2.8 (air-cooled); VRF and chillers to ECBC 2017; fans BEE 3-star. " + V,
        "CR2 Option 1: energy cost saving – new 14% = 1 rising 2% per point to 32% = 10; existing 10% = 1 to 28% = 10. CR2 Option 2 (maximum 8): envelope 3 (at least three of glazing SHGC, glazing U, wall U, roof U meeting Appendix II, 1 point each; glazing not counted if WWR is above 40%); LPD at least 20 / 30 / 40% = 1 / 2 / 3; lighting controls 1; AC 2 (unitary 4 / 5-star, VRF or chillers 5 / 10% over ECBC); fans 75% at 5-star = 1 or with DC motors = 2; solar or heat-pump (COP 3.2) hot water = 1; pumps 1 and motors 1. Exemplary: more than 34% (new) / 30% (existing), or LPD 50%. " + V,
    ])
    sh.section("2. Route")
    sh.kv("Route", "Option 2 – prescriptive", "in", dv='"Option 1 – simulation,Option 2 – prescriptive"', name="EE_Route", span=3)
    sh.kv("Route check", '=IF(AND(LEFT(EE_Route,8)="Option 2",Is_Service=0,N(AC_RO_Share)>GV_EE_AC_PRES),"Check – AC on more than 25% of regularly occupied area needs the simulation route","OK")', "calc", name="EE_RouteChk", span=3)
    sh.cf_status("C%d" % (sh.r - 1))
    sh.section("3. Option 2 – prescriptive")
    sh.kv("Climate zone used", "=Climate_Zone", "calc")
    sh.kv("Window-to-wall ratio", None, "in", FMT_PCT, name="EE_WWR")
    rows = [("Glazing SHGC", "SHGC", True), ("Glazing U-value (W/m2K)", "GLZ", True), ("Wall assembly U-value (W/m2K)", "WALL", False), ("Roof assembly U-value (W/m2K)", "ROOF", False)]
    f, l = grid(sh, ["Parameter", "Proposed", "Appendix II limit", "Meets?"], 4, [
        dict(kind="label", v=lambda r, i: rows[i][0]), dict(kind="in", fmt="0.00"),
        dict(kind="calc", fmt="0.00", v=lambda r, i: '=IFERROR(%s,"")' % _z(rows[i][1])),
        dict(kind="calc", align="center", v=lambda r, i: ('=IF(N(EE_WWR)>GV_EE_WWR,"N/A",' if rows[i][2] else '=IF(FALSE,"",') + 'IF(NOT(ISNUMBER(C%d)),"",IF(C%d<=D%d,"Yes","No")))' % (r, r, r)),
    ], height=32)
    sh.kv("Envelope measures meeting Appendix II", '=COUNTIF(E%d:E%d,"Yes")' % (f, l), "calc", "0", name="EE2_EnvN")
    sh.kv("Envelope points (1 per measure once at least three meet; maximum 3)", '=IF(EE2_EnvN>=GV_EE2_ENV_N,MIN(3,EE2_EnvN),0)', "calc", "0", name="EE2_PEnv")
    sh.kv("LPD reduction (interior, exterior and parking – lowest)", None, "in", FMT_PCT, name="EE2_LPD")
    sh.kv("Lighting controls on all non-emergency exterior and common-area lighting?", None, "in", dv="L_YesNo", name="EE2_Ctrl")
    sh.kv("Unitary AC: lowest BEE star rating (blank if none)", None, "in", FMT_INT, name="EE2_Unit")
    sh.kv("Above 10.5 kWr: lowest COP (blank if none)", None, "in", FMT_NUM, name="EE2_BigCOP")
    sh.kv("Above 10.5 kWr: water-cooled?", None, "in", dv="L_YesNoNA", name="EE2_BigWC")
    sh.kv("VRF / chillers meet ECBC 2017 minimum (MR1)?", None, "in", dv="L_YesNoNA", name="EE2_VRFMR")
    sh.kv("VRF: efficiency over ECBC 2017 (blank if none)", None, "in", FMT_PCT, name="EE2_VRF")
    sh.kv("Chillers: efficiency over ECBC 2017 (blank if none)", None, "in", FMT_PCT, name="EE2_Chil")
    sh.kv("Fans: lowest BEE star rating", None, "in", FMT_INT, name="EE2_FanStar")
    sh.kv("Share of fans at BEE 5-star", None, "in", FMT_PCT, name="EE2_Fan5")
    sh.kv("Share of fans with DC motors", None, "in", FMT_PCT, name="EE2_FanDC")
    sh.kv("Hot water: 100% solar or heat pump with COP 3.2 or more?", None, "in", dv="L_YesNoNA", name="EE2_HW")
    sh.kv("Pumps: BEE 5-star / IE3 / 70% (above 3 HP), ISI others?", None, "in", dv="L_YesNoNA", name="EE2_Pump")
    sh.kv("Motors: BEE 5-star / IE3 / 85% (above 3 HP), ISI others?", None, "in", dv="L_YesNoNA", name="EE2_Motor")
    mr2 = ('IF(NOT(ISNUMBER(EE2_LPD)),"Enter data",IF(AND(EE2_LPD>=GV_EE_LPD_MR,OR(NOT(ISNUMBER(EE2_Unit)),EE2_Unit>=GV_EE_MR_UNIT_STAR),'
           'OR(NOT(ISNUMBER(EE2_BigCOP)),EE2_BigCOP>=IF(EE2_BigWC="Yes",GV_EE_MR_WC_COP,GV_EE_MR_AC_COP)),EE2_VRFMR<>"No",OR(NOT(ISNUMBER(EE2_FanStar)),EE2_FanStar>=GV_EE_MR_FAN_STAR)),"Compliant","Not compliant"))')
    sh.kv("Option 2 MR1 check", "=" + mr2, "calc", name="EE_PresOK")
    sh.cf_status("C%d" % (sh.r - 1))
    ac = 'MIN(2,MAX(IF(N(AC_RO_Share)<GV_EE_AC_PRES,%s,0),%s,%s))' % (ladder_pts("EE2_Unit", "LAD_EE2_UNIT_T", "LAD_EE2_UNIT_P"), ladder_pts("EE2_VRF", "LAD_EE2_EFF_T", "LAD_EE2_EFF_P"), ladder_pts("EE2_Chil", "LAD_EE2_EFF_T", "LAD_EE2_EFF_P"))
    pb = ('MIN(GV_EE2_PB_MAX,EE2_PEnv+{lpd}+IF(EE2_Ctrl="Yes",1,0)+{ac}+IF(N(EE2_FanDC)>=GV_EE2_FAN,2,IF(N(EE2_Fan5)>=GV_EE2_FAN,1,0))+IF(EE2_HW="Yes",1,0)'
          '+IF(EE2_Pump="Yes",1,0)+IF(EE2_Motor="Yes",1,0))').format(lpd=ladder_pts("EE2_LPD", "LAD_EE2_LPD_T", "LAD_EE2_LPD_P"), ac=ac)
    sh.kv("Option 2 points (maximum 8)", '=IF(EE_PresOK="Compliant",%s,0)' % pb, "res", "0", name="EE2_PB")
    sh.section("4. Option 1 – simulation results by building (annual energy cost)")
    fb, lb = grid(sh, ["Building", "Base case – manual (Rs/yr)", "Proposed – manual (Rs/yr)", "Base case used", "Proposed used", "Saving", "Meets base case?"], 5, [
        dict(kind="calc", v=lambda r, i: '=IF(INDEX(BLD_NAME,%d)="",IF(%d=1,"Whole project",""),INDEX(BLD_NAME,%d))' % (i + 1, i + 1, i + 1)),
        dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: '=IF(ISNUMBER(C%d),C%d,IF(B%d="",0,SUMIFS(IMP_EBASE,IMP_EBLD,B%d)))' % (r, r, r, r)),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: '=IF(ISNUMBER(D%d),D%d,IF(B%d="",0,SUMIFS(IMP_EPROP,IMP_EBLD,B%d)))' % (r, r, r, r)),
        dict(kind="calc", fmt="0.0%", v=lambda r, i: '=IF(N(E%d)>0,1-N(F%d)/E%d,"")' % (r, r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(NOT(ISNUMBER(G%d)),"",IF(G%d>=0,"Yes","No"))' % (r, r)),
    ], height=47)
    add_name("EEB_OK", sh.title, colrng(sh, fb, lb, "H"))
    sh.kv("Base-case annual energy cost (Rs/yr)", "=SUM(%s)" % colrng(sh, fb, lb, "E"), "calc", FMT_INT, name="EE_Base")
    sh.kv("Proposed-case annual energy cost (Rs/yr)", "=SUM(%s)" % colrng(sh, fb, lb, "F"), "calc", FMT_INT, name="EE_Prop")
    sh.kv("Energy cost saving over the base case", '=IF(N(EE_Base)>0,1-EE_Prop/EE_Base,"")', "res", "0.0%", name="EE_Sav")
    f3, l3 = yn(sh, ["Base case to ASHRAE 90.1-2013 App G or ECBC 2017 at 24 +/- 2 C", "Existing buildings: calibrated with actual schedules and loads (N/A for new)",
                     "Process loads (server rooms, substations) excluded only with a narrative"], "Simulation check")
    sh.kv("Option 1 MR1 check", '=IF(NOT(ISNUMBER(EE_Sav)),"Enter data",IF(AND(EE_Sav>=0,COUNTIF(EEB_OK,"No")=0,COUNTIF(%s,"No")=0),"Compliant","Not compliant"))' % rng(sh, f3, l3), "calc", name="EE_SimOK")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Option 1 points", '=IF(EE_SimOK="Compliant",IF(Is_Existing=1,%s,%s),0)' % (ladder_pts("EE_Sav", "LAD_EE2_EXIST_T", "LAD_EE2_EXIST_P"), ladder_pts("EE_Sav", "LAD_EE2_NEW_T", "LAD_EE2_NEW_P")), "res", "0", name="EE2_PA")
    sh.kv("Exemplary performance eligible?", '=IF(OR(AND(LEFT(EE_Route,8)="Option 1",N(EE_Sav)>IF(Is_Existing=1,GV_EE2_EX_EXIST,GV_EE2_EX_NEW)),AND(LEFT(EE_Route,8)="Option 2",N(EE2_LPD)>=GV_EE2_EX_LPD)),"Yes","No")', "calc", name="Ex_EE2")
    result(sh, "EE_MR1", mr='IF(LEFT(EE_Route,8)="Option 1",EE_SimOK,EE_PresOK)', heading="5. Result – EE MR1")
    result(sh, "EE_2", pts='=IF(LEFT(EE_Route,8)="Option 1",EE2_PA,EE2_PB)', maxpts=10, stat='=IF(R_EE_MR1_MR="Enter data","Enter data",IF(R_EE_2_PTS>0,"Compliant","Not compliant"))', heading="6. Result – EE CR2")
    docs(sh, [("Option 2: LPD calculation (building area or space-by-space); AC, VRF, chiller and fan ratings; envelope calculations and cut-sheets; hot water, pump and motor specifications", "Both"),
              ("Option 1: simulation report with base and proposed inputs, energy cost by end use and tariff; calibration for existing buildings", "Both"),
              ("Purchase invoices and photographs", "Certification")], "7. Documents to submit")
    return sh


def ee1():
    sh = new_credit("EE CR1", "EE Credit 1 – Passive Architecture (3 points)", "", "EE")
    requirement(sh, [
        "Option 1: passive measures save at least 2% = 1, 3% = 2, 4% = 3 of total annual energy (whole-building simulation). Option 2 (only with EE MR1 Option 2): 1 point per climate-responsive passive measure in Table 9, maximum 3. Roof area under PV does not count. " + V,
    ])
    sh.kv("Option 1: energy saved by passive measures alone (share of total annual energy)", None, "in", FMT_PCT, name="EE1_Sav")
    sh.kv("Option 1 points", "=" + ladder_pts("EE1_Sav", "LAD_EE1_T", "LAD_EE1_P"), "calc", "0", name="EE1_P1")
    f, l = yn(sh, PASSIVE, "Option 2: passive measure (Table 9)", opts="L_YesNo")
    sh.kv("Option 2 measures met", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="EE1_N")
    sh.kv("Option 2 points (only with the prescriptive energy route)", '=IF(LEFT(EE_Route,8)="Option 2",MIN(GV_EE1_PRES_MAX,EE1_N),0)', "calc", "0", name="EE1_P2")
    result(sh, "EE_1", pts="=MAX(EE1_P1,EE1_P2)", maxpts=3, stat='=IF(AND(NOT(ISNUMBER(EE1_Sav)),EE1_N=0),"Enter data",IF(R_EE_1_PTS>0,"Compliant","Not compliant"))', heading="Result")
    docs(sh, [("Option 1: simulation isolating passive measures; Option 2: drawings and calculations for each passive measure (sun path, projection factors, SRR, wall areas, cross-ventilation plans)", "Both")], "Documents to submit")
    return sh


def ee3_5():
    sh = new_credit("EE CR3-5", "EE Credits 3-5 – On-site Renewable Energy (5); Energy Saving Appliances (1); Energy Metering (1)", "", "EE")
    requirement(sh, [
        "CR3: on-site RE of at least 4% = 1, 6% = 2, 8% = 3, 10% = 4, 12% = 5 of total annual energy (interior and exterior; process loads may be excluded with a narrative). Solar hot water is not counted as generation. Exemplary: 14%. " + V,
        "CR4: BEE 3-star (or equivalent) appliances for at least 50% of total rated power of appliances. CR5: separate meter for each building, a process meter, and sub-meters for at least three major uses. " + V,
    ])
    sh.section("2. EE CR3 – On-site Renewable Energy")
    sh.kv("Total annual energy consumption (kWh/yr)", None, "in", FMT_INT, name="EE3_Total")
    pv = sh.kv("Solar PV capacity (kWp)", None, "in", FMT_NUM)
    yl = sh.kv("Specific yield (kWh/kWp/yr)", None, "in", FMT_INT)
    ot = sh.kv("Other on-site RE (kWh/yr)", None, "in", FMT_INT)
    sh.kv("On-site RE generation (kWh/yr)", "=N(%s)*N(%s)+N(%s)" % (pv, yl, ot), "calc", FMT_INT, name="EE3_On")
    sh.kv("On-site share", '=IF(N(EE3_Total)>0,EE3_On/EE3_Total,"")', "res", FMT_PCT, name="EE3_Pct")
    sh.kv("Exemplary performance eligible?", '=IF(N(EE3_Pct)>=GV_EE3_EX,"Yes","No")', "calc", name="Ex_EE3")
    result(sh, "EE_3", pts="=" + ladder_pts("EE3_Pct", "LAD_EE3_T", "LAD_EE3_P"), maxpts=5, stat='=IF(NOT(ISNUMBER(EE3_Pct)),"Enter data",IF(R_EE_3_PTS>0,"Compliant","Not compliant"))', heading="Result – EE CR3")
    sh.section("3. EE CR4 – Energy Saving Appliances")
    tot = sh.kv("Total rated power of appliances (kW)", None, "in", FMT_NUM)
    st = sh.kv("Rated power of BEE 3-star or better appliances (kW)", None, "in", FMT_NUM)
    sh.kv("Share", '=IF(N(%s)>0,N(%s)/%s,"")' % (tot, st, tot), "res", FMT_PCT, name="EE4_Pct")
    result(sh, "EE_4", pts="=IF(N(EE4_Pct)>=GV_EE4_SHARE,1,0)", maxpts=1, stat='=IF(NOT(ISNUMBER(EE4_Pct)),"Enter data",IF(R_EE_4_PTS>0,"Compliant","Not compliant"))', heading="Result – EE CR4")
    sh.section("4. EE CR5 – Energy Metering")
    sh.kv("Separate energy meter for each building?", None, "in", dv="L_YesNoNA", name="EE5_Bld")
    sh.kv("Separate energy meter for process requirements?", None, "in", dv="L_YesNoNA", name="EE5_Proc")
    f, l = yn(sh, ["Interior lighting", "Exterior lighting", "Air-conditioning", "Municipal water pumping", "Ground water pumping", "Renewable energy generation", "Power back-up (DG sets)", "Other equipment"], "Sub-meter", opts="L_YesNo")
    sh.kv("Sub-meters provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="EE5_N")
    result(sh, "EE_5", pts='=IF(AND(EE5_Bld<>"No",EE5_Proc<>"No",EE5_Bld<>"",EE5_N>=GV_EE5_SUB),1,0)', maxpts=1, stat='=IF(EE5_Bld="","Enter data",IF(R_EE_5_PTS>0,"Compliant","Not compliant"))', heading="Result – EE CR5")
    docs(sh, [("CR3: RE system details and generation estimate; annual energy calculation (prescriptive equipment list or simulation)", "Both"),
              ("CR4: appliance list with BEE labels and rated power", "Both"), ("CR5: metering single-line diagram with meter list", "Both")], "5. Documents to submit")
    return sh
