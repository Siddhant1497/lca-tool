"""Factory V2.0 stage 5: Energy Efficiency credit tabs."""
from common import *
import lib
from lib import *

N_RF = 20
SP = ("AC", "OT")
SPN = {"AC": "Air-conditioned spaces", "OT": "Other spaces"}


def ee_ref():
    sh = new_credit("EE MR1 & CR1", "EE Mandatory Requirement 1 and Credit 1 – Ozone Depleting Substances; Refrigerant Management (1 point)", "", "EE")
    requirement(sh, [
        "MR1: zero-ODP refrigerants in all HVAC equipment and fire suppression systems. Existing factory: a phase-out plan for equipment still using ODS. [Factory V2.0]",
        "CR1 (1 point): LCGWP + LCODP x 100,000 of at most 13, weighted by cooling capacity. LCODP = ODP x (Lr x Life + Mr) x Rc / Life; LCGWP = GWP x (Lr x Life + Mr) x Rc / Life; Lr default 2%, Mr default 10%, Life default 10 years. Units with less than 0.25 kg of refrigerant are excluded. Exemplary: average refrigerant GWP below 500. [Factory V2.0]",
    ])
    sh.section("2. EE MR1 – Ozone Depleting Substances")
    f, l = yn(sh, ["All HVAC equipment uses zero-ODP refrigerants (existing factory: phase-out plan for the rest)", "Fire suppression systems use zero-ODP agents"], "Requirement")
    result(sh, "EE_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – EE MR1")
    sh.section("3. EE CR1 – refrigerant impact by equipment")
    sh.text(["One row per equipment type. Leave leakage, end-of-life loss and life blank to use the guide defaults. Rc = refrigerant charge / cooling capacity."], bullet=False, italic=True)
    f, l = grid(sh, ["Equipment / refrigerant", "Number of units", "Cooling capacity per unit (kW)", "Refrigerant charge per unit (kg)", "ODP", "GWP", "Annual leakage (Lr)", "End-of-life loss (Mr)",
                     "Life (years)", "Rc (kg/kW)", "LCGWP + LCODP x 10^5", "Counted capacity (kW)"], N_RF, [
        dict(kind="in"), dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt="0.000"), dict(kind="in", fmt="0.000"), dict(kind="in", fmt=FMT_INT),
        dict(kind="in", fmt=FMT_PCT), dict(kind="in", fmt=FMT_PCT), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt="0.000", v=lambda r, i: '=IF(AND(N(D%d)>0,ISNUMBER(E%d)),E%d/D%d,"")' % (r, r, r, r)),
        dict(kind="calc", fmt="0.00", v=lambda r, i: ('=IF(NOT(ISNUMBER(K{r})),"",(N(G{r})+N(F{r})*100000)*(IF(ISNUMBER(H{r}),H{r},GV_EE1_LR)*IF(ISNUMBER(J{r}),J{r},GV_EE1_LIFE)+IF(ISNUMBER(I{r}),I{r},GV_EE1_MR))*K{r}/IF(ISNUMBER(J{r}),J{r},GV_EE1_LIFE))').format(r=r)),
        dict(kind="calc", fmt="#,##0.0;-#,##0.0;", v=lambda r, i: '=IF(AND(ISNUMBER(L%d),N(E%d)>=GV_EE1_SMALL),N(C%d)*D%d,0)' % (r, r, r, r)),
    ], height=47)
    sh.kv("Total counted cooling capacity (kW)", "=SUM(%s)" % colrng(sh, f, l, "M"), "calc", FMT_NUM, name="EE1_Cap")
    sh.kv("Capacity-weighted LCGWP + LCODP x 10^5", '=IF(EE1_Cap>0,SUMPRODUCT(%s,%s)/EE1_Cap,"")' % (colrng(sh, f, l, "L"), colrng(sh, f, l, "M")), "res", "0.00", name="EE1_Val")
    sh.kv("Capacity-weighted average GWP", '=IF(EE1_Cap>0,SUMPRODUCT(%s,%s)/EE1_Cap,"")' % (colrng(sh, f, l, "G"), colrng(sh, f, l, "M")), "calc", FMT_INT, name="EE1_GWP")
    sh.kv("Exemplary performance eligible?", '=IF(AND(ISNUMBER(EE1_GWP),N(EE1_GWP)<GV_EE1_EX_GWP),"Yes","No")', "calc", name="Ex_EE1")
    result(sh, "EE_1", pts='=IF(AND(ISNUMBER(EE1_Val),EE1_Val<=GV_EE1_LIMIT),1,0)', maxpts=1, stat='=IF(NOT(ISNUMBER(EE1_Val)),"Enter data",IF(EE1_Val<=GV_EE1_LIMIT,"Compliant","Not compliant"))', heading="Result – EE CR1")
    docs(sh, [
        ("MR1: HVAC and fire suppression schedule with refrigerant / agent types; cut-sheets; existing factory: ODS phase-out plan", "Both"),
        ("CR1: refrigerant impact calculation (this tab) with charge, capacity, ODP and GWP for each equipment type; manufacturer data", "Both"),
    ], "4. Documents to submit")
    return sh


def ee_energy():
    sh = new_credit("EE MR2 & CR2", "EE Mandatory Requirement 2 and Credit 2 – Minimum and Enhanced Energy Performance (12 points)",
                    "Option 1 prescriptive (envelope, lighting, HVAC, low-energy cooling) or Option 2 whole-building simulation. One route is used for both MR2 and CR2.", "EE")
    requirement(sh, [
        "MR2 Option 1 (prescriptive, ASHRAE 90.1-2016 basis): roof U at most 1.2 (AC spaces) / 1.5 (other spaces) W/m2K; wall U 1.5 / 2.2; non-north SHGC 0.40 / 0.6 (WWR below 40%) and 0.35 / 0.5 (WWR above 40%), 0.8 in cold climate; LPD 10% below ASHRAE 90.1-2016 / NBC 2016; unitary / split up to 10.5 kWr air-cooled BEE 3-star, above 10.5 kWr water-cooled EER 3.3 and air-cooled EER 2.8; chillers BEE 2-star. The First Addendum removed fans, pumps and motors. [Factory V2.0 + Addendum 1]",
        "MR2 Option 2: whole-building simulation against NBC 2016 or ASHRAE 90.1-2016 Appendix G; existing factory uses a calibrated simulation; on-site RE not counted; process loads included in both cases. [Factory V2.0]",
        "CR2 Option 1 (maximum 12): envelope 3 (roof U 0.6 / 1.0 = 1 or 0.3 / 0.5 = 2; wall U 0.75 / 1.5 = 1; SHGC 0.3 / 0.4 below 40% WWR or 0.25 / 0.3 above = 1); lighting 3 (LPD 30% below ECBC 2017 = 1, 50% = 2; automatic control of 50% of lighting load = 1); HVAC 4 (Case A chillers BEE 3 / 4 / 5-star = 1 / 2 / 4; Case B AC 4 / 5-star = 1 / 2, HVLS fans 1, evaporative cooling 1); low-energy cooling systems 2. [Factory V2.0]",
        "CR2 Option 2: energy cost saving – new factory 2.5% = 1 rising 2.5% per point to 30% = 12; existing factory 2% = 1 rising 2% per point to 24% = 12. Exemplary: more than 35% (new) / 26% (existing). [Factory V2.0]",
    ])
    sh.section("2. Route and space types")
    sh.kv("Route", "Option 1 – prescriptive", "in", dv='"Option 1 – prescriptive,Option 2 – simulation"', name="EE_Route", span=3)
    sh.kv("Air-conditioning (Project Inputs)", "=Cond_Type", "calc")
    sh.kv("Air-conditioned spaces present?", '=IF(Cond_Type="Non-air-conditioned","No","Yes")', "calc", name="EE_HasAC")
    sh.kv("Other (non-AC) spaces present?", '=IF(Cond_Type="Air-conditioned","No","Yes")', "calc", name="EE_HasOT")
    sh.kv("Climate zone used", "=Climate_Zone", "calc")
    sh.kv("Window-to-wall ratio", None, "in", FMT_PCT, name="EE_WWR")
    sh.kv("WWR above 40%?", '=IF(NOT(ISNUMBER(EE_WWR)),"",IF(EE_WWR>GV_EE_WWR,"Yes","No"))', "calc", name="EE_WWRHi")

    sh.section("3. Option 1 – envelope by space type")
    rows = []
    for s in SP:
        shgc_mr = 'IF(Climate_Zone="Cold",GV_EE_SHGC_COLD,IF(EE_WWRHi="Yes",GV_EE_MR_SHGC_%s_HI,GV_EE_MR_SHGC_%s_LO))' % (s, s)
        shgc_cr = 'IF(EE_WWRHi="Yes",GV_EE2_SHGC_%s_HI,GV_EE2_SHGC_%s_LO)' % (s, s)
        rows += [(SPN[s] + " – roof U (W/m2K)", "GV_EE_MR_ROOF_" + s, "GV_EE2_ROOF1_" + s, "GV_EE2_ROOF2_" + s, s),
                 (SPN[s] + " – wall U (W/m2K)", "GV_EE_MR_WALL_" + s, "GV_EE2_WALL_" + s, None, s),
                 (SPN[s] + " – non-north SHGC", shgc_mr, shgc_cr, None, s)]
    f, l = grid(sh, ["Parameter", "Proposed", "MR2 limit", "Meets MR2?", "CR2 limit (1 point)", "CR2 limit (2 points, roof)", "CR2 points"], len(rows), [
        dict(kind="label", v=lambda r, i: rows[i][0]), dict(kind="in", fmt="0.00"),
        dict(kind="calc", fmt="0.00", v=lambda r, i: "=" + rows[i][1]),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(EE_Has%s="No","N/A",IF(NOT(ISNUMBER(C%d)),"",IF(C%d<=D%d,"Yes","No")))' % (rows[i][4], r, r, r)),
        dict(kind="calc", fmt="0.00", v=lambda r, i: "=" + rows[i][2]),
        dict(kind="calc", fmt="0.00", v=lambda r, i: ("=" + rows[i][3]) if rows[i][3] else "N/A"),
        dict(kind="calc", fmt="0", v=lambda r, i: ('=IF(EE_Has%s="No","",IF(NOT(ISNUMBER(C%d)),0,IF(AND(ISNUMBER(G%d),C%d<=G%d),2,IF(C%d<=F%d,1,0))))' % (rows[i][4], r, r, r, r, r, r))),
    ], height=32)
    sh.note_row("A measure earns points only if every space type present meets it; the lowest of the two space types is used.")
    sh.kv("Envelope meets MR2", '=IF(COUNTBLANK(E%d:E%d)>0,"Enter data",IF(COUNTIF(E%d:E%d,"No")=0,"Compliant","Not compliant"))' % (f, l, f, l), "calc", name="EE_EnvMR")
    roof = 'MIN(IF(EE_HasAC="Yes",N(H%d),9),IF(EE_HasOT="Yes",N(H%d),9))' % (f, f + 3)
    wall = 'MIN(IF(EE_HasAC="Yes",N(H%d),9),IF(EE_HasOT="Yes",N(H%d),9))' % (f + 1, f + 4)
    shg = 'MIN(IF(EE_HasAC="Yes",N(H%d),9),IF(EE_HasOT="Yes",N(H%d),9))' % (f + 2, f + 5)
    sh.kv("Envelope points (maximum 3)", "=MIN(GV_EE2_ENV_MAX,%s+MIN(1,%s)+MIN(1,%s))" % (roof, wall, shg), "calc", "0", name="EE2_PEnv")
    sh.section("4. Option 1 – lighting, HVAC, low-energy cooling")
    sh.kv("Interior LPD reduction over ASHRAE 90.1-2016 / NBC 2016 (MR2)", None, "in", FMT_PCT, name="EE_LPDMR")
    sh.kv("Interior LPD reduction over ECBC 2017 (CR2)", None, "in", FMT_PCT, name="EE2_LPDRed")
    sh.kv("Share of lighting load with automatic control", None, "in", FMT_PCT, name="EE2_Ctrl")
    sh.kv("Lighting points (maximum 3)", "=%s+IF(N(EE2_Ctrl)>=GV_EE2_CTRL,1,0)" % ladder_pts("EE2_LPDRed", "LAD_EE2_LPD_T", "LAD_EE2_LPD_P"), "calc", "0", name="EE2_PLight")
    u1 = sh.kv("Unitary / split up to 10.5 kWr air-cooled: lowest BEE star rating (blank if none)", None, "in", FMT_INT)
    u2 = sh.kv("Above 10.5 kWr water-cooled: lowest EER (blank if none)", None, "in", FMT_NUM)
    u3 = sh.kv("Above 10.5 kWr air-cooled: lowest EER (blank if none)", None, "in", FMT_NUM)
    sh.kv("HVAC case", "Case A – chillers", "in", dv='"Case A – chillers,Case B – other / non-conditioned"', name="EE2_HCase")
    ch = sh.kv("Chillers: lowest BEE star rating (blank if none)", None, "in", FMT_INT, name="EE2_ChStar")
    ac = sh.kv("Case B: AC lowest BEE star rating (blank if none)", None, "in", FMT_INT, name="EE2_ACStar")
    hv = sh.kv("Case B: HVLS fans provided?", None, "in", dv="L_YesNo")
    ev = sh.kv("Case B: evaporative cooling provided?", None, "in", dv="L_YesNo")
    hvac_mr = ('AND(OR(NOT(ISNUMBER({a})),{a}>=GV_EE_MR_UNIT_STAR),OR(NOT(ISNUMBER({b})),{b}>=GV_EE_MR_WC_EER),OR(NOT(ISNUMBER({c})),{c}>=GV_EE_MR_AC_EER),'
               'OR(NOT(ISNUMBER(EE2_ChStar)),EE2_ChStar>=GV_EE_MR_CHILLER))').format(a=u1, b=u2, c=u3)
    sh.kv("HVAC equipment meets MR2?", '=IF(%s,"Yes","No")' % hvac_mr, "calc", name="EE_HvacMR")
    sh.kv("HVAC points (maximum 4)", '=MIN(GV_EE2_HVAC_MAX,IF(LEFT(EE2_HCase,6)="Case A",%s,%s+IF(%s="Yes",1,0)+IF(%s="Yes",1,0)))' % (
        ladder_pts("EE2_ChStar", "LAD_EE2_CH_T", "LAD_EE2_CH_P"), ladder_pts("EE2_ACStar", "LAD_EE2_AC_T", "LAD_EE2_AC_P"), hv, ev), "calc", "0", name="EE2_PHvac")
    f2, l2 = yn(sh, ["Desiccant cooling", "Radiant cooling", "Solar air-conditioning", "Ground-source heat pump", "Trigeneration", "Adiabatic cooling"], "Low-energy cooling system", opts="L_YesNo")
    sh.kv("Low-energy cooling points", '=IF(COUNTIF(%s,"Yes")>0,GV_EE2_LEC_PTS,0)' % rng(sh, f2, l2), "calc", "0", name="EE2_PLec")
    sh.kv("Option 1 MR2 check", '=IF(EE_EnvMR="Enter data","Enter data",IF(AND(EE_EnvMR="Compliant",N(EE_LPDMR)>=GV_EE_MR_LPD,EE_HvacMR="Yes"),"Compliant","Not compliant"))', "calc", name="EE_PresOK")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Option 1 points (maximum 12)", '=IF(EE_PresOK="Compliant",MIN(GV_EE2_MAX,EE2_PEnv+EE2_PLight+EE2_PHvac+EE2_PLec),0)', "res", "0", name="EE2_PB")

    sh.section("5. Option 2 – simulation results by building (annual energy cost)")
    fb, lb = grid(sh, ["Building", "Base case – manual (Rs/yr)", "Proposed – manual (Rs/yr)", "Base case used", "Proposed used", "Saving", "Meets base case?"], 10, [
        dict(kind="calc", v=lambda r, i: '=IF(INDEX(BLD_NAME,%d)="",IF(%d=1,"Whole project",""),INDEX(BLD_NAME,%d))' % (i + 1, i + 1, i + 1)),
        dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: '=IF(ISNUMBER(C%d),C%d,IF(B%d="",0,SUMIFS(IMP_EBASE,IMP_EBLD,B%d)))' % (r, r, r, r)),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: '=IF(ISNUMBER(D%d),D%d,IF(B%d="",0,SUMIFS(IMP_EPROP,IMP_EBLD,B%d)))' % (r, r, r, r)),
        dict(kind="calc", fmt="0.0%", v=lambda r, i: '=IF(N(E%d)>0,1-N(F%d)/E%d,"")' % (r, r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(NOT(ISNUMBER(G%d)),"",IF(G%d>=0,"Yes","No"))' % (r, r)),
    ], height=47)
    sh.note_row("Leave the manual columns blank to use the results pasted on 'Simulation Import'. Process loads stay in both cases; on-site renewable energy is not subtracted.")
    add_name("EEB_OK", sh.title, colrng(sh, fb, lb, "H"))
    sh.kv("Base-case annual energy cost (Rs/yr)", "=SUM(%s)" % colrng(sh, fb, lb, "E"), "calc", FMT_INT, name="EE_Base")
    sh.kv("Proposed-case annual energy cost (Rs/yr)", "=SUM(%s)" % colrng(sh, fb, lb, "F"), "calc", FMT_INT, name="EE_Prop")
    sh.kv("Energy cost saving over the base case", '=IF(N(EE_Base)>0,1-EE_Prop/EE_Base,"")', "res", "0.0%", name="EE_Sav")
    f3, l3 = yn(sh, ["Base case to NBC 2016 or ASHRAE 90.1-2016 Appendix G", "Process loads included in base and proposed cases", "On-site renewable energy not counted",
                     "Existing factory: model calibrated against metered energy data (N/A for new)"], "Simulation check")
    sh.kv("Option 2 MR2 check", '=IF(NOT(ISNUMBER(EE_Sav)),"Enter data",IF(AND(EE_Sav>=0,COUNTIF(EEB_OK,"No")=0,COUNTIF(%s,"No")=0),"Compliant","Not compliant"))' % rng(sh, f3, l3), "calc", name="EE_SimOK")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Option 2 points", '=IF(EE_SimOK="Compliant",IF(Is_Existing=1,%s,%s),0)' % (ladder_pts("EE_Sav", "LAD_EE2_EXIST_T", "LAD_EE2_EXIST_P"), ladder_pts("EE_Sav", "LAD_EE2_NEW_T", "LAD_EE2_NEW_P")), "res", "0", name="EE2_PA")
    sh.kv("Exemplary performance eligible?", '=IF(AND(LEFT(EE_Route,8)="Option 2",ISNUMBER(EE_Sav)),IF(EE_Sav>IF(Is_Existing=1,GV_EE2_EX_EXIST,GV_EE2_EX_NEW),"Yes","No"),"No")', "calc", name="Ex_EE2")
    result(sh, "EE_MR2", mr='IF(LEFT(EE_Route,8)="Option 2",EE_SimOK,EE_PresOK)', heading="6. Result – EE MR2")
    result(sh, "EE_2", pts='=IF(LEFT(EE_Route,8)="Option 2",EE2_PA,EE2_PB)', maxpts=12, stat='=IF(R_EE_MR2_MR="Enter data","Enter data",IF(R_EE_2_PTS>0,"Compliant","Not compliant"))', heading="7. Result – EE CR2")
    docs(sh, [
        ("Option 1: U-value and SHGC calculations with cut-sheets for AC and other spaces; LPD calculations; lighting control layout; HVAC schedule with BEE star labels / EER; low-energy cooling details", "Both"),
        ("Option 2: simulation report with base and proposed inputs, energy cost by end use, tariff; existing factory: calibration against metered data", "Both"),
        ("Purchase invoices and photographs of installed systems", "Certification"),
    ], "8. Documents to submit")
    return sh


def ee_cx():
    sh = new_credit("EE MR3", "EE Mandatory Requirement 3 – Commissioning Plan (new factory only)", "", "EE")
    requirement(sh, [
        "MR3: agreement with a third-party commissioning authority (at least 3 years' experience) for the building systems. Unitary, split and standalone AC are exempt; non-air-conditioned factories may use an owner / designer plan. Not applicable to existing factories. [Factory V2.0]",
    ])
    sh.kv("Applicable?", '=IF(Is_Existing=1,"No – existing factory","Yes")', "calc", name="EE3_App")
    f, l = yn(sh, ["Commissioning authority agreement (third party, 3+ years' experience); owner / designer for non-AC factories", "Owner's project requirements and basis of design",
                   "Commissioning plan covering HVAC, lighting, controls, renewable energy and water systems", "Functional performance test reports (certification)"], "Plan element")
    result(sh, "EE_MR3", mr='IF(Is_Existing=1,"N/A",%s)' % all_yes(rng(sh, f, l)), heading="Result – EE MR3")
    docs(sh, [("Commissioning authority agreement and experience; commissioning plan", "Precert"), ("Functional performance test reports", "Certification")], "Documents to submit")
    return sh


def ee3_5():
    sh = new_credit("EE CR3-5", "EE Credits 3-5 – Green Power (8); Captive Power Generation (1); Energy Monitoring (2)", "", "EE")
    requirement(sh, [
        "CR3 (8 points): on-site and / or off-site renewable energy as a share of total annual non-process energy – 30% = 1, 40% = 2, 50% = 3, 60% = 4, 70% = 5, 80% = 6, 90% = 7, 100% = 8. [Factory V2.0]",
        "CR4 (1 point): applies only where DG sets cater to at least 50% of the total load. DG sets CPCB-certified and running on biofuel, LPG, CNG, or a bio-diesel blend of at least 5%. [Factory V2.0]",
        "CR5 (2 points): 1 point for every two sub-meters – AC, internal lighting, external lighting, BTU (chilled water), renewable energy, process, pumping, any end use of 10% or more. Exemplary: energy monitoring with dashboards. [Factory V2.0]",
    ])
    sh.section("2. EE CR3 – Green Power")
    sh.kv("Total annual non-process energy (kWh/yr)", None, "in", FMT_INT, name="EE3_Total")
    pv = sh.kv("On-site solar PV capacity (kWp)", None, "in", FMT_NUM)
    yl = sh.kv("Specific yield (kWh/kWp/yr)", None, "in", FMT_INT)
    ot = sh.kv("Other on-site RE (kWh/yr)", None, "in", FMT_INT)
    sh.kv("On-site RE generation (kWh/yr)", "=N(%s)*N(%s)+N(%s)" % (pv, yl, ot), "calc", FMT_INT, name="EE3_On")
    sh.kv("Off-site RE (open access / PPA / RECs) (kWh/yr)", None, "in", FMT_INT, name="EE3_Off")
    sh.kv("Renewable share of non-process energy", '=IF(N(EE3_Total)>0,(EE3_On+N(EE3_Off))/EE3_Total,"")', "res", FMT_PCT, name="EE3_Pct")
    result(sh, "EE_3", pts="=" + ladder_pts("EE3_Pct", "LAD_EE3_T", "LAD_EE3_P"), maxpts=8,
           stat='=IF(NOT(ISNUMBER(EE3_Pct)),"Enter data",IF(R_EE_3_PTS>0,"Compliant","Not compliant"))', heading="Result – EE CR3")
    sh.section("3. EE CR4 – Captive Power Generation")
    sh.kv("Share of total load catered by DG sets", None, "in", FMT_PCT, name="EE4_DGShare")
    sh.kv("Credit applicable?", '=IF(NOT(ISNUMBER(EE4_DGShare)),"Enter data",IF(EE4_DGShare>=GV_EE4_DG_SHARE,"Yes","No – DG sets cater to less than 50% of the load"))', "calc", name="EE4_App")
    c1 = sh.kv("All DG sets CPCB-certified?", None, "in", dv="L_YesNo")
    fu = sh.kv("Fuel", None, "in", dv='"Biofuel compatible,LPG,CNG,Bio-diesel blend,Diesel only"')
    bl = sh.kv("Bio-diesel blend share (if blend)", None, "in", FMT_PCT)
    result(sh, "EE_4", pts='=IF(AND(EE4_App="Yes",%s="Yes",OR(%s="Biofuel compatible",%s="LPG",%s="CNG",AND(%s="Bio-diesel blend",N(%s)>=GV_EE4_BIO))),1,0)' % (c1, fu, fu, fu, fu, bl), maxpts=1,
           stat='=IF(EE4_App="Enter data","Enter data",IF(EE4_App<>"Yes","N/A – credit not applicable",IF(R_EE_4_PTS>0,"Compliant","Not compliant")))', heading="Result – EE CR4")
    sh.section("4. EE CR5 – Energy Monitoring")
    f, l = yn(sh, ["Air-conditioning", "Internal lighting", "External lighting", "BTU meter (chilled water)", "Renewable energy", "Process", "Pumping", "Any other end use of 10% or more of total"], "Sub-meter", opts="L_YesNo")
    sh.kv("Sub-meters provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="EE5_N")
    dash = sh.kv("Energy monitoring with dashboards (exemplary)?", None, "in", dv="L_YesNo")
    sh.kv("Exemplary performance eligible?", '=IF(AND(%s="Yes",EE5_N>=2*GV_EE5_PER_PT),"Yes","No")' % dash, "calc", name="Ex_EE5")
    result(sh, "EE_5", pts="=MIN(2,INT(EE5_N/GV_EE5_PER_PT))", maxpts=2, stat='=IF(COUNTBLANK(%s)=ROWS(%s),"Enter data",IF(R_EE_5_PTS>0,"Compliant","Not compliant"))' % (rng(sh, f, l), rng(sh, f, l)), heading="Result – EE CR5")
    docs(sh, [
        ("CR3: RE system details and generation estimate; PPA / open-access agreement or RECs; annual non-process energy calculation", "Both"),
        ("CR4: DG load share calculation; CPCB certificates; fuel specification", "Both"),
        ("CR5: metering single-line diagram with meter list; dashboard screenshots (exemplary)", "Both"),
    ], "5. Documents to submit")
    return sh
