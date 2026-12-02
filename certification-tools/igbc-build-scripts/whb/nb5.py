"""LPW V1.0 stage 5: Energy Efficiency credit tabs."""
from common import *
import lib
from lib import *
from whmax import mx, cap, na, mr_na, stat

V = "[LPW V1.0]"


def _z(key):
    return "INDEX(ENV_%s,MATCH(Climate_Zone,ENV_ZONES,0))" % key


def ee_energy():
    sh = new_credit("EE MR1 & CR1", "EE Mandatory Requirement 1 and Credit 1 – Minimum and Enhanced Energy Performance (owner 13 / 15, tenant 11 / 13, fit-out 7)",
                    "One route for MR1 and CR1: Option 1 prescriptive, Option 2 simulation (AC area at least 50%), Option 3 specific energy consumption (existing owner-occupied and fit-outs).", "EE")
    requirement(sh, [
        "MR1 Option 1: interior and exterior LPD at least 10% below ECBC 2017 (Section 6) or ASHRAE 90.1-2013 (Section 9); air-conditioners to ECBC 2017 / ASHRAE 90.1-2013 where AC spaces are at least 10% of warehouse and office area. Each warehouse meets the criteria independently. " + V,
        "MR1 Option 2 (AC at least 50%): whole-building simulation to ECBC 2017 or ASHRAE 90.1-2013 App G at 26 +/- 2 C, proposed energy not above the base case; existing buildings use calibrated simulation; RE not counted for MR1. Option 3 (existing owner-occupied, fit-outs): SEC (kWh/m3) maintained or reduced from the year three years earlier. " + V,
        "CR1 Option 1 points (capped at the scheme maximum): envelope 5 (naturally ventilated parks / warehouses only: fixed glazing SHGC 1, skylight SHGC 1, roof U 1-2, wall U 1-2 by climate zone); interior LPD more than 20% = 1, more than 30% = 2 (fit-outs 20 / 25 / 30% = 1 / 2 / 3); exterior LPD at least 40% = 1, 50% = 2; lighting controls 1; AC 2 (unitary 4-star 1 / 5-star 2, VRF or chillers more than 2.5% / 5% over baseline); pre-cooling or low-energy cooling on 25% of spaces 2; HVLS fans on at least 50% / 75% of warehouse area 1 / 2; pumps 1 and motors 1; DG sets 3-star or SFC below 272 g/kWh 1, 5-star or below 220 g/kWh 2; distribution transformers 1; appliances (fit-outs) 1. " + V,
        "CR1 Options 2 / 3: new 8% = 1 rising 2% per point (owner to 36% = 15, tenant 32% = 13, fit-out 20% = 7); existing 6% = 1 rising 2% per point (owner 30% = 13, tenant 26% = 11, fit-out 18% = 7). Tenant interior LPD counted up to 30% with a lease clause, otherwise 10%. " + V,
    ])
    sh.section("2. Route")
    sh.kv("Share of BUA air-conditioned (Project Inputs)", "=AC_Share", "calc", FMT_PCT)
    sh.kv("Route", "Option 1 – prescriptive", "in", dv='"Option 1 – prescriptive,Option 2 – simulation,Option 3 – specific energy consumption"', name="EE_Route", span=3)
    sh.kv("Route check", '=IF(AND(LEFT(EE_Route,8)="Option 2",N(AC_Share)<GV_EE_AC_SIM),"Check – simulation needs at least 50% of BUA air-conditioned",'
          'IF(AND(LEFT(EE_Route,8)="Option 3",OR(Is_Existing=0,Is_Tenant=1)),"Check – SEC route is for existing owner-occupied projects and fit-outs","OK"))', "calc", name="EE_RouteChk", span=3)
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Air-conditioning measures apply (AC at least 10%)?", '=IF(N(AC_Share)>=GV_EE_AC_MIN,"Yes","No")', "calc", name="EE_ACApp")
    sh.kv("Envelope measures apply (naturally ventilated park / warehouse)?", '=IF(AND(Is_FitOut=0,N(AC_Share)<GV_EE_AC_SIM),"Yes","No")', "calc", name="EE_EnvApp")

    sh.section("3. Option 1 – prescriptive")
    sh.kv("Climate zone used", "=Climate_Zone", "calc")
    sh.sub("3.1 Envelope (Appendix II)")
    rows = [("Fixed glazing SHGC", "SHGC", None), ("Skylight SHGC", "SKY", None), ("Roof assembly U-value (W/m2K)", "ROOF1", "ROOF2"), ("Wall assembly U-value (W/m2K)", "WALL1", "WALL2")]
    f, l = grid(sh, ["Parameter", "Proposed", "Limit – 1 point", "Limit – 2 points", "Points"], 4, [
        dict(kind="label", v=lambda r, i: rows[i][0]), dict(kind="in", fmt="0.00"),
        dict(kind="calc", fmt="0.00", v=lambda r, i: '=IFERROR(%s,"")' % _z(rows[i][1])),
        dict(kind="calc", fmt="0.00", v=lambda r, i: ('=IFERROR(%s,"")' % _z(rows[i][2])) if rows[i][2] else "N/A"),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IF(NOT(ISNUMBER(C%d)),0,IF(AND(ISNUMBER(E%d),C%d<=E%d),2,IF(AND(ISNUMBER(D%d),C%d<=D%d),1,0)))' % (r, r, r, r, r, r, r)),
    ], height=32)
    sh.kv("Envelope points (maximum 5)", '=IF(EE_EnvApp="Yes",MIN(GV_EE1_ENV_MAX,SUM(%s)),0)' % colrng(sh, f, l, "F"), "calc", "0", name="EE1_PEnv")
    sh.sub("3.2 Lighting")
    sh.kv("Interior LPD reduction over ECBC 2017 / ASHRAE 90.1-2013", None, "in", FMT_PCT, name="EE1_IntLPD")
    sh.kv("Tenant-occupied: interior lighting in tenant scope?", None, "in", dv="L_YesNoNA", name="EE1_TenLPD")
    sh.kv("Tenant-occupied: lease clause mandating the interior LPD?", None, "in", dv="L_YesNoNA", name="EE1_TenLease")
    sh.kv("Interior LPD reduction counted", '=IF(NOT(ISNUMBER(EE1_IntLPD)),"",IF(AND(Is_Tenant=1,EE1_TenLPD="Yes"),MIN(EE1_IntLPD,IF(EE1_TenLease="Yes",GV_EE1_TEN_LPD,GV_EE1_TEN_LPD0)),EE1_IntLPD))', "res", FMT_PCT, name="EE1_IntUsed")
    sh.kv("Exterior and parking LPD reduction", None, "in", FMT_PCT, name="EE1_ExtLPD")
    sh.kv("Lighting controls on all non-emergency interior and exterior lighting?", None, "in", dv="L_YesNo", name="EE1_Ctrl")
    sh.kv("Lighting points", '=IF(Is_FitOut=1,%s,%s+%s)+IF(EE1_Ctrl="Yes",1,0)' % (ladder_pts("EE1_IntUsed", "LAD_EE1_INTF_T", "LAD_EE1_INTF_P"), ladder_pts("EE1_IntUsed", "LAD_EE1_INT_T", "LAD_EE1_INT_P"),
                                                                                ladder_pts("EE1_ExtLPD", "LAD_EE1_EXT_T", "LAD_EE1_EXT_P")), "calc", "0", name="EE1_PLight")
    sh.sub("3.3 HVAC, fans, pumps, DG, transformers, appliances")
    sh.kv("AC equipment meets ECBC 2017 / ASHRAE 90.1-2013 (MR1, if AC at least 10%)?", None, "in", dv="L_YesNoNA", name="EE1_ACMR")
    sh.kv("Unitary AC: lowest BEE star rating (blank if none)", None, "in", FMT_INT, name="EE1_Unit")
    sh.kv("VRF: efficiency over baseline (blank if none)", None, "in", FMT_PCT, name="EE1_VRF")
    sh.kv("Chillers: efficiency over baseline (blank if none)", None, "in", FMT_PCT, name="EE1_Chil")
    sh.kv("AC points", '=IF(EE_ACApp<>"Yes",0,MIN(2,MAX(%s,%s,%s)))' % (ladder_pts("EE1_Unit", "LAD_EE1_UNIT_T", "LAD_EE1_UNIT_P"), ladder_pts("EE1_VRF", "LAD_EE1_EFF_T", "LAD_EE1_EFF_P"),
                                                                        ladder_pts("EE1_Chil", "LAD_EE1_EFF_T", "LAD_EE1_EFF_P")), "calc", "0", name="EE1_PAC")
    sh.kv("Share of warehouse and office spaces with pre-cooling / low-energy mechanical cooling", None, "in", FMT_PCT, name="EE1_Pre")
    sh.kv("Share of warehouse area with HVLS fans", None, "in", FMT_PCT, name="EE1_HVLS")
    sh.kv("Pumps (domestic / sewage): BEE 5-star, IE3 or at least 70% efficient?", None, "in", dv="L_YesNoNA", name="EE1_Pump")
    sh.kv("Motors: BEE 5-star, IE3 or at least 85% efficient?", None, "in", dv="L_YesNoNA", name="EE1_Motor")
    sh.kv("DG sets: lowest BEE star rating (blank if not rated)", None, "in", FMT_INT, name="EE1_DGStar")
    sh.kv("DG sets: highest specific fuel consumption (g/kWh)", None, "in", FMT_INT, name="EE1_DGSFC")
    sh.kv("Distribution transformers meet ECBC 2017 Tables 7-1 / 7-2?", None, "in", dv="L_YesNoNA", name="EE1_Trf")
    sh.kv("Fit-outs: share of appliance rated power at BEE 3-star or better", None, "in", FMT_PCT, name="EE1_Appl")
    sh.kv("DG points", '=IF(OR(N(EE1_DGStar)>=5,AND(ISNUMBER(EE1_DGSFC),EE1_DGSFC<GV_EE1_DG_SFC2)),2,IF(OR(N(EE1_DGStar)>=3,AND(ISNUMBER(EE1_DGSFC),EE1_DGSFC<GV_EE1_DG_SFC1)),1,0))', "calc", "0", name="EE1_PDG")
    oth = ('IF(N(EE1_Pre)>=GV_EE1_PRECOOL,2,0)+{h}+IF(Is_FitOut=1,0,IF(EE1_Pump="Yes",1,0)+IF(EE1_Motor="Yes",1,0)+IF(EE1_Trf="Yes",1,0))+EE1_PDG'
           '+IF(AND(Is_FitOut=1,N(EE1_Appl)>=GV_EE1_APPL),1,0)').format(h=ladder_pts("EE1_HVLS", "LAD_EE1_HVLS_T", "LAD_EE1_HVLS_P"))
    sh.kv("Other measure points", "=" + oth, "calc", "0", name="EE1_POth")
    sh.kv("Option 1 MR1 check", '=IF(NOT(ISNUMBER(EE1_IntLPD)),"Enter data",IF(AND(EE1_IntLPD>=GV_EE_LPD_MR,OR(Is_FitOut=1,N(EE1_ExtLPD)>=GV_EE_LPD_MR),OR(EE_ACApp<>"Yes",EE1_ACMR<>"No")),"Compliant","Not compliant"))', "calc", name="EE_PresOK")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Option 1 points (before the scheme cap)", '=IF(EE_PresOK="Compliant",EE1_PEnv+EE1_PLight+EE1_PAC+EE1_POth,0)', "res", "0", name="EE1_PB")

    sh.section("4. Option 2 – simulation results by building (annual energy cost)")
    fb, lb = grid(sh, ["Building", "Base case – manual (Rs/yr)", "Proposed – manual (Rs/yr)", "Base case used", "Proposed used", "Saving", "Meets base case?"], 10, [
        dict(kind="calc", v=lambda r, i: '=IF(INDEX(BLD_NAME,%d)="",IF(%d=1,"Whole project",""),INDEX(BLD_NAME,%d))' % (i + 1, i + 1, i + 1)),
        dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: '=IF(ISNUMBER(C%d),C%d,IF(B%d="",0,SUMIFS(IMP_EBASE,IMP_EBLD,B%d)))' % (r, r, r, r)),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: '=IF(ISNUMBER(D%d),D%d,IF(B%d="",0,SUMIFS(IMP_EPROP,IMP_EBLD,B%d)))' % (r, r, r, r)),
        dict(kind="calc", fmt="0.0%", v=lambda r, i: '=IF(N(E%d)>0,1-N(F%d)/E%d,"")' % (r, r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(NOT(ISNUMBER(G%d)),"",IF(G%d>=0,"Yes","No"))' % (r, r)),
    ], height=47)
    sh.note_row("Process and cold-storage refrigeration loads may be excluded from both cases with a narrative (default process energy 25% of baseline). For CR1 the proposed case may subtract on-site RE; for MR1 it may not.")
    add_name("EEB_OK", sh.title, colrng(sh, fb, lb, "H"))
    sh.kv("Base-case annual energy cost (Rs/yr)", "=SUM(%s)" % colrng(sh, fb, lb, "E"), "calc", FMT_INT, name="EE_Base")
    sh.kv("Proposed-case annual energy cost (Rs/yr)", "=SUM(%s)" % colrng(sh, fb, lb, "F"), "calc", FMT_INT, name="EE_Prop")
    sh.kv("Energy cost saving over the base case", '=IF(N(EE_Base)>0,1-EE_Prop/EE_Base,"")', "res", "0.0%", name="EE_Sav")
    f3, l3 = yn(sh, ["Base case to ECBC 2017 or ASHRAE 90.1-2013 Appendix G at 26 +/- 2 C", "Each warehouse / building meets its own base case",
                     "Existing buildings: calibrated simulation with actual schedules and loads (N/A for new)"], "Simulation check")
    sh.kv("Option 2 MR1 check", '=IF(NOT(ISNUMBER(EE_Sav)),"Enter data",IF(AND(EE_Sav>=0,COUNTIF(EEB_OK,"No")=0,COUNTIF(%s,"No")=0,N(AC_Share)>=GV_EE_AC_SIM),"Compliant","Not compliant"))' % rng(sh, f3, l3), "calc", name="EE_SimOK")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.section("5. Option 3 – specific energy consumption (existing owner-occupied and fit-outs)")
    e0 = sh.kv("Baseline year (three years earlier): annual energy incl. DG and wheeled RE, excl. on-site RE (kWh)", None, "in", FMT_INT)
    e1 = sh.kv("Reporting year: annual energy (kWh)", None, "in", FMT_INT)
    vol = sh.kv("Conditioned / enclosed volume excluding basement parking (m3)", None, "in", FMT_INT)
    sh.kv("SEC, baseline year (kWh/m3)", '=IF(N(%s)>0,N(%s)/%s,"")' % (vol, e0, vol), "calc", "0.000", name="EE_SEC0")
    sh.kv("SEC, reporting year (kWh/m3)", '=IF(N(%s)>0,N(%s)/%s,"")' % (vol, e1, vol), "calc", "0.000", name="EE_SEC1")
    sh.kv("Reduction in SEC", '=IF(N(EE_SEC0)>0,1-EE_SEC1/EE_SEC0,"")', "res", FMT_PCT, name="EE_SECRed")
    sh.kv("Option 3 MR1 check", '=IF(NOT(ISNUMBER(EE_SECRed)),"Enter data",IF(AND(EE_SECRed>=0,Is_Existing=1,Is_Tenant=0),"Compliant","Not compliant"))', "calc", name="EE_SECOK")
    sh.section("6. Points and exemplary performance")
    lad = "IF(Is_Existing=1,%s,%s)" % (ladder_pts("EE_Sav", "LAD_EE1_EXIST_T", "LAD_EE1_EXIST_P"), ladder_pts("EE_Sav", "LAD_EE1_NEW_T", "LAD_EE1_NEW_P"))
    sh.kv("Option 2 points (before the scheme cap)", '=IF(EE_SimOK="Compliant",%s,0)' % lad, "res", "0", name="EE1_PA")
    sh.kv("Option 3 points (before the scheme cap)", '=IF(EE_SECOK="Compliant",%s,0)' % ladder_pts("EE_SECRed", "LAD_EE1_EXIST_T", "LAD_EE1_EXIST_P"), "res", "0", name="EE1_PC")
    exs = ('OR(AND(LEFT(EE_Route,8)="Option 2",N(EE_Sav)>=IF(Is_FitOut=1,IF(Is_Existing=1,GV_EE1_EX_SIM_FE,GV_EE1_EX_SIM_FN),IF(Is_Existing=1,GV_EE1_EX_SIM_E,GV_EE1_EX_SIM_N))),'
           'AND(LEFT(EE_Route,8)="Option 3",N(EE_SECRed)>=CHOOSE(WH_Cat,GV_EE1_EX_SEC_O,GV_EE1_EX_SEC_T,GV_EE1_EX_SEC_F)),'
           'AND(LEFT(EE_Route,8)="Option 1",OR(CHOOSE(WH_Cat,AND(N(EE1_IntUsed)>=GV_EE1_EX_INT_O,N(EE1_ExtLPD)>=GV_EE1_EX_EXT),N(EE1_ExtLPD)>=GV_EE1_EX_EXT,N(EE1_IntUsed)>=GV_EE1_EX_INT_F),'
           'MAX(N(EE1_VRF),N(EE1_Chil))>=GV_EE1_EX_AC)))')
    sh.kv("Exemplary performance eligible?", '=IF(%s,"Yes","No")' % exs, "calc", name="Ex_EE1")
    result(sh, "EE_MR1", mr='IF(LEFT(EE_Route,8)="Option 2",EE_SimOK,IF(LEFT(EE_Route,8)="Option 3",EE_SECOK,EE_PresOK))', heading="7. Result – EE MR1")
    raw = 'IF(LEFT(EE_Route,8)="Option 2",EE1_PA,IF(LEFT(EE_Route,8)="Option 3",EE1_PC,EE1_PB))'
    result(sh, "EE_1", pts="=" + cap("EE CR1", raw), maxpts="owner 13 / 15, tenant 11 / 13, fit-out 7",
           stat='=IF(R_EE_MR1_MR="Enter data","Enter data",IF(R_EE_1_PTS>0,"Compliant","Not compliant"))', heading="8. Result – EE CR1")
    docs(sh, [
        ("Option 1: SHGC and U-value calculations with cut-sheets; interior and exterior LPD calculations; lighting control layout; HVAC, HVLS, pump, motor, DG and transformer specifications and ratings; appliance list (fit-outs)", "Both"),
        ("Option 2: simulation report with base and proposed inputs, energy cost by end use, tariff, process-load narrative; calibration for existing buildings", "Both"),
        ("Option 3: energy bills / meter records for the baseline and reporting years; volume calculation", "Both"),
        ("Tenant-occupied: lease clauses for ECMs in tenant scope (declaration at precertification)", "Both"),
    ], "9. Documents to submit")
    return sh


def ee_cx():
    sh = new_credit("EE MR2", "EE Mandatory Requirement 2 – Commissioning of Building Equipment and Systems (new projects with at least 50% of BUA air-conditioned)", "", "EE")
    requirement(sh, [
        "MR2: agreement with a third-party commissioning authority (not involved in design, 3+ years' experience, ISHRAE certified professional) for pre- and post-occupancy commissioning for one year; owner's brief; commissioning plan (HVAC per ISHRAE 10003-2020, pumps and motors, lighting, RE, CO2 monitoring, metering, EMS, DG, STP pumps, other non-process systems); design and construction review report; commissioning report. Applies only to new projects with at least 50% of BUA air-conditioned. " + V,
    ])
    sh.kv("Applicable?", '=IF(OR(Is_Existing=1,N(AC_Share)<GV_EE_AC_SIM),"No – existing project or less than 50% air-conditioned","Yes")', "calc", name="EE2_App", span=3)
    f, l = yn(sh, ["Third-party CxA agreement for pre- and post-occupancy commissioning for one year (ISHRAE certified, 3+ years)", "Owner's brief on performance expectations",
                   "Commissioning plan covering the listed systems (HVAC per ISHRAE 10003-2020)", "Design and construction review report with observations and how they were addressed",
                   "Commissioning report for each system (certification)"], "Requirement")
    result(sh, "EE_MR2", mr='IF(EE2_App<>"Yes","N/A",%s)' % all_yes(rng(sh, f, l)), heading="Result – EE MR2")
    docs(sh, [("CxA agreement and credentials; owner's brief; commissioning plan", "Precert"), ("Design review report; commissioning report", "Certification")], "Documents to submit")
    return sh


def ee23():
    sh = new_credit("EE CR2-3", "EE Credits 2 and 3 – Renewable Energy, On-site and Off-site (owner 5, tenant 6, fit-out 3 / 5); Energy Metering and Management (2)", "", "EE")
    requirement(sh, [
        "CR2 owner-occupied (base: total annual energy excluding process loads): on-site at least 5% = 1, more than 10 / 15 / 20 / 25% = 2-5; off-site more than 50 / 100 / 150% = 1-3. Tenant-occupied (base: infrastructure and exterior lighting energy): on-site at least 25% = 1, more than 40 / 55 / 70 / 85 / 100% = 2-6; off-site at least 150 / 200% = 1 / 2, more than 250% = 3. Fit-outs: on-site more than 5 / 10 / 15% = 1-3, at least 20% = 4, more than 25% = 5; off-site more than 50 / 100 / 150%. Off-site contract at least 5 years. Exemplary: on-site 30% (owner, fit-out) / 150% (tenant); off-site 200% / 300%. " + V,
        "CR3: Case A – separate meter for each warehouse, a process meter (owner-occupied) and at least four sub-meters (fit-outs: two) = 1; Case B – energy management system for AC, lighting, fresh air, CO2 and RE, and a commitment to share annual energy data with IGBC = 1. Exemplary: EMS integrated with data loggers. " + V,
    ])
    sh.section("2. EE CR2 – Renewable Energy")
    sh.kv("Basis for this scheme", '=CHOOSE(WH_Cat,"Total annual energy excluding process loads","Infrastructure and exterior lighting energy","Warehouse energy excluding process loads")', "calc", span=3)
    sh.kv("Annual energy on that basis (kWh/yr)", None, "in", FMT_INT, name="EE2_Base")
    pv = sh.kv("On-site solar PV capacity (kWp)", None, "in", FMT_NUM)
    yl = sh.kv("Specific yield (kWh/kWp/yr)", None, "in", FMT_INT)
    ot = sh.kv("Other on-site RE (kWh/yr)", None, "in", FMT_INT)
    sh.kv("On-site RE generation (kWh/yr)", "=N(%s)*N(%s)+N(%s)" % (pv, yl, ot), "calc", FMT_INT, name="EE2_On")
    sh.kv("Off-site RE contracted, 5 years or more (kWh/yr)", None, "in", FMT_INT, name="EE2_Off")
    sh.kv("On-site share", '=IF(N(EE2_Base)>0,EE2_On/EE2_Base,"")', "res", FMT_PCT, name="EE2_OnPct")
    sh.kv("Off-site share", '=IF(N(EE2_Base)>0,N(EE2_Off)/EE2_Base,"")', "res", FMT_PCT, name="EE2_OffPct")
    on = "CHOOSE(WH_Cat,%s,%s,%s)" % (ladder_pts("EE2_OnPct", "LAD_EE2_ON_O_T", "LAD_EE2_ON_O_P"), ladder_pts("EE2_OnPct", "LAD_EE2_ON_T_T", "LAD_EE2_ON_T_P"), ladder_pts("EE2_OnPct", "LAD_EE2_ON_F_T", "LAD_EE2_ON_F_P"))
    off = "IF(Is_Tenant=1,%s,%s)" % (ladder_pts("EE2_OffPct", "LAD_EE2_OFF_T_T", "LAD_EE2_OFF_T_P"), ladder_pts("EE2_OffPct", "LAD_EE2_OFF_O_T", "LAD_EE2_OFF_O_P"))
    sh.kv("On-site points", "=" + on, "calc", "0", name="EE2_POn")
    sh.kv("Off-site points", "=" + off, "calc", "0", name="EE2_POff")
    sh.kv("Exemplary performance eligible?", '=IF(OR(N(EE2_OnPct)>=IF(Is_Tenant=1,GV_EE2_EX_ON_T,GV_EE2_EX_ON_O),N(EE2_OffPct)>=IF(Is_Tenant=1,GV_EE2_EX_OFF_T,GV_EE2_EX_OFF_O)),"Yes","No")', "calc", name="Ex_EE2")
    result(sh, "EE_2", pts="=" + cap("EE CR2", "EE2_POn+EE2_POff"), maxpts="owner 5, tenant 6, fit-out 3 / 5",
           stat=stat("EE CR2", "R_EE_2_PTS>0", "N(EE2_Base)>0"), heading="Result – EE CR2")
    sh.section("3. EE CR3 – Energy Metering and Management")
    m1 = sh.kv("Separate energy meter for each warehouse?", None, "in", dv="L_YesNoNA", name="EE3_WhMeter")
    m2 = sh.kv("Separate energy meter for process loads (owner-occupied and fit-outs)?", None, "in", dv="L_YesNoNA", name="EE3_ProcMeter")
    f, l = yn(sh, ["Exterior and common-area lighting", "Interior lighting", "Municipal water pumping", "Ground water pumping", "Treated wastewater pumping", "Renewable energy generation",
                   "Power back-up (DG sets, gas turbines)", "Air-conditioning", "Process loads", "Other energy-consuming equipment"], "Sub-meter", opts="L_YesNo")
    sh.kv("Sub-meters provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="EE3_N")
    ems = sh.kv("Case B: EMS monitoring and controlling AC, lighting, fresh air, CO2 and RE (as applicable)?", None, "in", dv="L_YesNo", name="EE3_EMS")
    cm = sh.kv("Case B: commitment to share annual energy data with IGBC?", None, "in", dv="L_YesNo", name="EE3_Commit")
    dl = sh.kv("EMS integrated with data loggers (exemplary)?", None, "in", dv="L_YesNo", name="EE3_Logger")
    pa = 'IF(AND(EE3_WhMeter<>"No",OR(Is_Tenant=1,EE3_ProcMeter<>"No"),EE3_N>=IF(Is_FitOut=1,2,4)),1,0)'
    sh.kv("Exemplary performance eligible?", '=IF(AND(EE3_EMS="Yes",EE3_Logger="Yes"),"Yes","No")', "calc", name="Ex_EE3")
    result(sh, "EE_3", pts='=%s+IF(AND(EE3_EMS="Yes",EE3_Commit="Yes"),1,0)' % pa, maxpts=2, stat=stat("EE CR3", "R_EE_3_PTS>0", 'OR(EE3_WhMeter<>"",EE3_EMS<>"")'), heading="Result – EE CR3")
    docs(sh, [("CR2: RE system details and generation estimate; off-site RE agreement (5 years or more); annual energy calculation on the scheme basis", "Both"),
              ("CR3: metering single-line diagram with meter list; EMS points list; commitment letter", "Both")], "4. Documents to submit")
    return sh
