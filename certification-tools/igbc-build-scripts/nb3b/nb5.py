"""NB V3 stage 5: Energy Efficiency credit tabs."""
from common import *
import lib
from lib import *

N_RF = 20


def _lim(key, kind):
    return "INDEX(%s_%s,MATCH(Climate_Zone,%s_ZONES,0))" % (kind, key, kind)


def ee_ref():
    sh = new_credit("EE MR1 & CR1", "EE Mandatory Requirement 1 and Credit 1 – Ozone Depleting Substances; Eco-friendly Refrigerants (1 point)", "", "EE")
    requirement(sh, [
        "MR1: CFC-free refrigerants in all HVAC equipment; halon-free fire suppression and fire extinguishing systems. [V3.0]",
        "CR1 (1 point): LCGWP + LCODP x 100,000 of at most 13, weighted by cooling capacity across equipment. LCODP = ODP x (Lr x Life + Mr) x Rc / Life; LCGWP = GWP x (Lr x Life + Mr) x Rc / Life. Lr = annual leakage (0.5-2%, default 2%); Mr = end-of-life loss (2-10%, default 10%); "
        "Rc = refrigerant charge (0.065-0.65 kg per kW of cooling); Life = equipment life (default 10 years). Units with less than 0.25 kg of refrigerant are excluded. [V3.0]",
    ])
    sh.section("2. EE MR1 – Ozone Depleting Substances")
    f, l = yn(sh, ["All HVAC equipment uses CFC-free refrigerants", "Fire suppression and extinguishing systems are halon-free"], "Requirement")
    result(sh, "EE_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – EE MR1")
    sh.section("3. EE CR1 – refrigerant impact by equipment")
    sh.text(["One row per equipment type. Leave leakage, end-of-life loss and life blank to use the guide defaults. Charge per kW (Rc) = refrigerant charge / cooling capacity."], bullet=False, italic=True)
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
    result(sh, "EE_1", pts='=IF(AND(ISNUMBER(EE1_Val),EE1_Val<=GV_EE1_LIMIT),1,0)', maxpts=1, stat='=IF(NOT(ISNUMBER(EE1_Val)),"Enter data",IF(EE1_Val<=GV_EE1_LIMIT,"Compliant","Not compliant"))', heading="Result – EE CR1")
    docs(sh, [
        ("MR1: HVAC schedule with refrigerant types; fire suppression specification (halon-free); cut-sheets", "Both"),
        ("CR1: refrigerant impact calculation (this tab) with charge, capacity, ODP and GWP for each equipment type; manufacturer data", "Both"),
    ], "4. Documents to submit")
    return sh


def ee_energy():
    sh = new_credit("EE MR2 & CR2", "EE Mandatory Requirement 2 and Credit 2 – Minimum and Enhanced Energy Efficiency (15 points)",
                    "Case A air-conditioned: ASHRAE 90.1-2010 Appendix G simulation (energy cost). Case B non-air-conditioned owner-occupied: prescriptive. Switches come from 'Project Inputs'.", "EE")
    requirement(sh, [
        "MR2 Case A (air-conditioned): comply with ECBC (May 2008) or ASHRAE 90.1-2010 through whole-building simulation (Appendix G, comfort 24 +/- 2 C) or the prescriptive route; each building, including a common basement, independently. Tenant-occupied: the lease mandates efficient AC and lighting; spaces not yet fitted out use proposed = base. On-site RE can be subtracted; solar hot water modelled against electric heaters; process loads excluded with a narrative. [V3.0]",
        "MR2 Case B (non-air-conditioned, owner-occupied; AC only for critical areas up to 10% of regularly occupied area): envelope to Annexure II (SHGC; window U only where WWR is above 40%; wall U; roof U); LPD at least 10% below ECBC for interior, exterior and parking; unitary AC BEE 3-star or COP 3.1; heat pumps COP 2.5 where HDD18 is above 150; fans, pumps and motors BEE 3-star. [V3.0]",
        "CR2 Case A: energy cost saving over ASHRAE 90.1-2010 App G – owner 6% = 1 rising 2% per point to 34% = 15; tenant and major renovation 4% = 1 to 32% = 15. Exemplary: more than 36% (owner) or 34% (tenant, renovation). [V3.0]",
        "CR2 Case B (owner, non-AC, maximum 8): envelope 3 (at least three of SHGC, window U, wall U, roof U meeting Annexure III); LPD 20% = 1, 30% = 2; lighting controls 1; AC BEE 5-star or COP 3.5 = 1; heating 10% above COP 2.5 = 1 (HDD18 above 150); fans BEE 5-star = 2; pumps and motors BEE 5-star = 1. [V3.0]",
    ])
    sh.section("2. Case")
    sh.kv("Air-conditioning (Project Inputs)", "=Cond_Type", "calc")
    sh.kv("Occupancy / building type", '=Occ_Type&" / "&Bld_Type', "calc")
    sh.kv("Case applied", '=IF(Is_AC=1,"Case A – simulation",IF(Is_Tenant=1,"Case A – simulation (Case B is for owner-occupied only)","Case B – prescriptive"))', "calc", name="EE_Case", span=3)

    sh.section("3. Case A – simulation results by building (annual energy cost)")
    fb, lb = grid(sh, ["Building", "Base case – manual (Rs/yr)", "Proposed before RE – manual (Rs/yr)", "On-site RE credited (Rs/yr, optional)", "Base case used", "Proposed used", "Saving", "Meets base case?"], 10, [
        dict(kind="calc", v=lambda r, i: '=IF(INDEX(BLD_NAME,%d)="",IF(%d=1,"Whole project",""),INDEX(BLD_NAME,%d))' % (i + 1, i + 1, i + 1)),
        dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: '=IF(ISNUMBER(C%d),C%d,IF(B%d="",0,SUMIFS(IMP_EBASE,IMP_EBLD,B%d)))' % (r, r, r, r)),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: '=IF(ISNUMBER(D%d),D%d,IF(B%d="",0,SUMIFS(IMP_EPROP,IMP_EBLD,B%d)))' % (r, r, r, r)),
        dict(kind="calc", fmt="0.0%", v=lambda r, i: '=IF(N(F%d)>0,1-MAX(0,N(G%d)-N(E%d))/F%d,"")' % (r, r, r, r)),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(NOT(ISNUMBER(H%d)),"",IF(H%d>=0,"Yes","No"))' % (r, r)),
    ], height=62)
    sh.note_row("Leave the manual columns blank to use the results pasted on 'Simulation Import'. Enter energy cost, because V3 points are on energy cost savings.")
    add_name("EEB_OK", sh.title, colrng(sh, fb, lb, "I"))
    sh.kv("Base-case annual energy cost – project (Rs/yr)", "=SUM(%s)" % colrng(sh, fb, lb, "F"), "calc", FMT_INT, name="EE_Base")
    sh.kv("Proposed-case annual energy cost before RE (Rs/yr)", "=SUM(%s)" % colrng(sh, fb, lb, "G"), "calc", FMT_INT, name="EE_Prop")
    sh.kv("On-site RE credited (Rs/yr)", "=SUM(%s)" % colrng(sh, fb, lb, "E"), "calc", FMT_INT, name="EE_RESub")
    sh.kv("Proposed-case annual energy cost after RE (Rs/yr)", "=MAX(0,N(EE_Prop)-N(EE_RESub))", "calc", FMT_INT, name="EE_PropNet")
    sh.kv("Energy cost saving over the base case", '=IF(N(EE_Base)>0,1-EE_PropNet/EE_Base,"")', "res", "0.0%", name="EE_Sav")
    f, l = yn(sh, ["ASHRAE 90.1-2010 Appendix G base case without amendments; comfort 24 +/- 2 C", "Each building (including the common basement) assessed independently",
                   "Tenant-occupied: lease mandates efficient AC and lighting (N/A for owner-occupied)", "Process loads excluded only with a narrative"], "Simulation check")
    sim_ok = 'IF(NOT(ISNUMBER(EE_Sav)),"Enter data",IF(AND(EE_Sav>=0,COUNTIF(EEB_OK,"No")=0,COUNTIF(C%d:C%d,"No")=0),"Compliant","Not compliant"))' % (f, l)
    sh.kv("Case A mandatory check", "=" + sim_ok, "calc", name="EE_SimOK")
    sh.cf_status("C%d" % (sh.r - 1))
    lo = ladder_pts("EE_Sav", "LAD_EE2_O_T", "LAD_EE2_O_P")
    lt = ladder_pts("EE_Sav", "LAD_EE2_T_T", "LAD_EE2_T_P")
    lr = ladder_pts("EE_Sav", "LAD_EE2_R_T", "LAD_EE2_R_P")
    sh.kv("Case A points", '=IF(AND(LEFT(EE_Case,6)="Case A",EE_SimOK="Compliant"),IF(Is_Reno=1,%s,IF(Is_Tenant=1,%s,%s)),0)' % (lr, lt, lo), "res", "0", name="EE2_PA")
    sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(EE_Sav),IF(EE_Sav>IF(OR(Is_Tenant=1,Is_Reno=1),GV_EE2_EX_T,GV_EE2_EX_O),"Yes","No"),"")', "calc", name="Ex_EE2")

    sh.section("4. Case B – prescriptive (non-air-conditioned, owner-occupied)")
    sh.kv("Climate zone used", "=Climate_Zone", "calc")
    wwr = sh.kv("Window-to-wall ratio", None, "in", FMT_PCT, name="EE_WWR")
    sh.kv("WWR above 40%?", '=IF(NOT(ISNUMBER(EE_WWR)),"",IF(EE_WWR>GV_EE_WWR,"Yes","No"))', "calc", name="EE_WWRHi")
    rows = [("Fenestration SHGC, maximum", 'IF(EE_WWRHi="Yes",%s,%s)' % (_lim("SHGC_HI", "ENVM"), _lim("SHGC_LO", "ENVM")), 'IF(EE_WWRHi="Yes",%s,%s)' % (_lim("SHGC_HI", "ENVE"), _lim("SHGC_LO", "ENVE"))),
            ("Glazing U-value (W/m2K), maximum", 'IF(EE_WWRHi="Yes",%s,"N/A")' % _lim("GLZ_U", "ENVM"), 'IF(EE_WWRHi="Yes",%s,%s)' % (_lim("GLZ_U_HI", "ENVE"), _lim("GLZ_U_LO", "ENVE"))),
            ("Wall assembly U-value (W/m2K), maximum", _lim("WALL", "ENVM"), _lim("WALL", "ENVE")),
            ("Roof assembly U-value (W/m2K), maximum", _lim("ROOF", "ENVM"), _lim("ROOF", "ENVE"))]
    f2, l2 = grid(sh, ["Parameter", "Proposed", "Annexure II limit (MR2)", "Meets MR2?", "Annexure III limit (CR2)", "Meets CR2?"], 4, [
        dict(kind="label", v=lambda r, i: rows[i][0]), dict(kind="in", fmt="0.00"),
        dict(kind="calc", fmt="0.00", v=lambda r, i: "=IFERROR(%s,\"\")" % rows[i][1]),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(D%d="N/A","N/A",IF(OR(NOT(ISNUMBER(C%d)),NOT(ISNUMBER(D%d))),"",IF(C%d<=D%d,"Yes","No")))' % (r, r, r, r, r)),
        dict(kind="calc", fmt="0.00", v=lambda r, i: "=IFERROR(%s,\"\")" % rows[i][2]),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(NOT(ISNUMBER(C%d)),NOT(ISNUMBER(F%d))),"",IF(C%d<=F%d,"Yes","No"))' % (r, r, r, r)),
    ], height=32)
    sh.kv("Envelope meets Annexure II", '=IF(COUNTIF(E%d:E%d,"Yes")+COUNTIF(E%d:E%d,"N/A")=4,"Compliant",IF(COUNTBLANK(E%d:E%d)>0,"Enter data","Not compliant"))' % (f2, l2, f2, l2, f2, l2), "calc", name="EE_EnvMR")
    sh.kv("Envelope measures meeting Annexure III", '=COUNTIF(G%d:G%d,"Yes")' % (f2, l2), "calc", "0", name="EE2_EnvN")
    lpd = sh.kv("LPD reduction over ECBC (interior, exterior and parking – lowest)", None, "in", FMT_PCT, name="EE2_LPDRed")
    ctl = sh.kv("Lighting controls on all non-emergency exterior and common-area lighting?", None, "in", dv="L_YesNo")
    ac = sh.kv("AC (if any): COP of unitary units (BEE 5-star = 3.5; 3-star = 3.1)", None, "in", FMT_NUM, note="Leave blank if there is no air-conditioning.")
    hdd = sh.kv("Heating degree days (base 18 C)", None, "in", FMT_INT)
    hp = sh.kv("Heat pump COP (if heating installed)", None, "in", FMT_NUM)
    fan = sh.kv("Fans: BEE star rating", None, "in", FMT_INT)
    pmp = sh.kv("Pumps and motors: BEE star rating", None, "in", FMT_INT)
    mr_b = ('IF(LEFT(EE_Case,6)<>"Case B","N/A",IF(EE_EnvMR="Enter data","Enter data",IF(AND(EE_EnvMR="Compliant",N(EE2_LPDRed)>=GV_EE_LPD_MR,OR(NOT(ISNUMBER({ac})),{ac}>=GV_EE_AC_UNIT_COP_MR),'
            'OR(N({hdd})<=GV_EE_HDD,N({hp})>=GV_EE_HP_COP_MR),N({fan})>=GV_EE_STAR_MR,N({pmp})>=GV_EE_STAR_MR),"Compliant","Not compliant")))').format(ac=ac, hdd=hdd, hp=hp, fan=fan, pmp=pmp)
    sh.kv("Case B mandatory check", "=" + mr_b, "calc", name="EE_PresOK")
    sh.cf_status("C%d" % (sh.r - 1))
    pb = ('IF(LEFT(EE_Case,6)<>"Case B",0,MIN(GV_EE_CR2_B_MAX,IF(EE2_EnvN>=GV_EE_CR2_ENV_N,3,0)+{lpd}+IF({ctl}="Yes",1,0)+IF(AND(ISNUMBER({ac}),N({ac})>=GV_EE_CR2_AC_COP),1,0)'
          '+IF(AND(N({hdd})>GV_EE_HDD,N({hp})>=GV_EE_HP_COP_MR*(1+GV_EE_CR2_HP_IMP)),1,0)+IF(N({fan})>=GV_EE_CR2_STAR,2,0)+IF(N({pmp})>=GV_EE_CR2_STAR,1,0)))').format(
        lpd=ladder_pts("EE2_LPDRed", "LAD_EE2_LPD_T", "LAD_EE2_LPD_P"), ctl=ctl, ac=ac, hdd=hdd, hp=hp, fan=fan, pmp=pmp)
    sh.kv("Case B points (maximum 8)", "=IF(EE_PresOK=\"Compliant\"," + pb + ",0)", "res", "0", name="EE2_PB")
    result(sh, "EE_MR2", mr='IF(LEFT(EE_Case,6)="Case A",EE_SimOK,EE_PresOK)', heading="5. Result – EE MR2")
    result(sh, "EE_2", pts="=MAX(EE2_PA,EE2_PB)", maxpts=15, stat='=IF(R_EE_MR2_MR="Enter data","Enter data",IF(R_EE_2_PTS>0,"Compliant","Not compliant"))', heading="6. Result – EE CR2")
    docs(sh, [
        ("Case A: simulation report (ASHRAE 90.1-2010 App G) with base and proposed inputs, energy cost by end use, tariff, unmet hours; narrative of energy conservation measures", "Both"),
        ("Case A tenant-occupied: green lease clauses mandating efficient AC and lighting", "Both"),
        ("Case B: SHGC / U-value calculations and cut-sheets; LPD calculation against ECBC; BEE star labels of AC, fans, pumps and motors", "Both"),
        ("Purchase invoices and photographs of installed systems", "Certification"),
    ], "7. Documents to submit")
    return sh


def ee_cx():
    sh = new_credit("EE MR3 & CR5", "EE Mandatory Requirement 3 and Credit 5 – Commissioning Plan; Commissioning, Post-installation (2 points)", "", "EE")
    requirement(sh, [
        "MR3: commissioning plan by a third-party commissioning authority (CxA) not involved in design, with at least 3 years' experience; air-conditioned buildings under 2,000 m2 and non-air-conditioned buildings may use the owner or designer. The plan covers the owner's project requirements, audit plan, observation reports, M&V plan, post-occupancy survey and functional performance reports. [V3.0]",
        "CR5 (2 points): report of observations and variations against the MR3 plan from post-installation commissioning, plus an agreement for post-occupancy commissioning by a third-party CxA for one year. Tenant-occupied: not applicable if commissioning (or high-side AC) is outside the developer's scope. [V3.0]",
    ])
    sh.kv("Air-conditioned area (Project Inputs)", "=BUA_AC", "calc", FMT_AREA)
    sh.kv("Third-party CxA needed?", '=IF(AND(Is_AC=1,N(BUA_AC)>=GV_COMM_SMALL),"Yes","No – owner or designer may prepare the plan")', "calc", name="EE3_CxNeed")
    f, l = yn(sh, ["Commissioning authority appointed (third party where required, not involved in design, 3+ years' experience)", "Owner's project requirements and basis of design",
                   "Commissioning audit plan for HVAC, lighting, controls, RE and water systems", "Observation and variation reporting", "Measurement and verification plan",
                   "Post-occupancy survey plan", "Functional performance test reports (certification)"], "Plan element")
    result(sh, "EE_MR3", mr=all_yes(rng(sh, f, l)), heading="Result – EE MR3")
    sh.section("2. EE CR5 – post-installation commissioning")
    f2, l2 = yn(sh, ["Report of observations and variations against the commissioning plan after installation", "Agreement for post-occupancy commissioning by a third-party CxA for one year"], "Requirement")
    result(sh, "EE_5", pts='=IF(AND(Is_Tenant=1,Dev_Scope_Cx="No"),0,IF(%s="Compliant",2,0))' % all_yes(rng(sh, f2, l2)), maxpts=2,
           stat='=IF(AND(Is_Tenant=1,Dev_Scope_Cx="No"),"N/A – not in developer scope",%s)' % all_yes(rng(sh, f2, l2)), heading="Result – EE CR5")
    docs(sh, [
        ("MR3: commissioning plan; CxA appointment letter and experience", "Precert"),
        ("CR5: post-installation commissioning report with observations and variations; one-year post-occupancy commissioning agreement", "Certification"),
    ], "3. Documents to submit")
    return sh


def ee_re():
    sh = new_credit("EE CR3-4", "EE Credits 3 and 4 – On-site Renewable Energy (owner 6, tenant 8); Off-site Renewable Energy (2)", "", "EE")
    requirement(sh, [
        "CR3 owner-occupied: on-site RE as a share of total annual energy – 1% = 2, 2% = 3, 3% = 4, 4% = 5, 5% = 6. Tenant-occupied: share of annual lighting energy (including tenant spaces and exterior) – 2% = 2 rising 1% per point to 8% = 8. Exemplary: 6% (owner) / 9% (tenant). [V3.0]",
        "CR4 Option 1: investment in off-site RE (contract at least 2 years) for at least 50% = 1, 100% = 2 of total annual energy (tenant: lighting energy). Option 2: renewable energy certificates (valid 2 years) for at least 25% = 1, 50% = 2. Hydro projects up to 25 MW; RE counted once. Exemplary: RECs for 75%. [V3.0]",
    ])
    sh.section("2. Annual energy")
    te = sh.kv("Total annual energy consumption (kWh/yr)", None, "in", FMT_INT, name="EE3_TotE")
    tl = sh.kv("Annual lighting energy incl. tenant spaces and exterior (kWh/yr) – tenant-occupied basis", None, "in", FMT_INT, name="EE3_LightE")
    sh.kv("Basis used", '=IF(Is_Tenant=1,"Lighting energy","Total energy")', "calc")
    sh.kv("Denominator used (kWh/yr)", "=IF(Is_Tenant=1,N(EE3_LightE),N(EE3_TotE))", "calc", FMT_INT, name="EE3_Total")
    sh.section("3. EE CR3 – on-site renewable energy")
    pv = sh.kv("Solar PV capacity (kWp)", None, "in", FMT_NUM)
    yl = sh.kv("Specific yield (kWh/kWp/yr)", None, "in", FMT_INT)
    ot = sh.kv("Other on-site RE (kWh/yr)", None, "in", FMT_INT)
    sh.kv("On-site RE generation (kWh/yr)", "=N(%s)*N(%s)+N(%s)" % (pv, yl, ot), "res", FMT_INT, name="EE3_On")
    sh.kv("On-site share", '=IF(EE3_Total>0,EE3_On/EE3_Total,"")', "res", FMT_PCT, name="EE3_OnPct")
    sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(EE3_OnPct),IF(EE3_OnPct>=IF(Is_Tenant=1,GV_EE3_EX_T,GV_EE3_EX_O),"Yes","No"),"")', "calc", name="Ex_EE3")
    result(sh, "EE_3", pts='=IF(Is_Tenant=1,%s,%s)' % (ladder_pts("EE3_OnPct", "LAD_EE3_T_T", "LAD_EE3_T_P"), ladder_pts("EE3_OnPct", "LAD_EE3_O_T", "LAD_EE3_O_P")), maxpts="6 owner / 8 tenant",
           stat='=IF(NOT(ISNUMBER(EE3_OnPct)),"Enter data",IF(R_EE_3_PTS>0,"Compliant","Not compliant"))', heading="Result – EE CR3")
    sh.section("4. EE CR4 – off-site renewable energy")
    inv = sh.kv("Option 1: off-site RE contracted (kWh/yr, contract of at least 2 years)", None, "in", FMT_INT, name="EE4_Inv")
    rec = sh.kv("Option 2: renewable energy certificates (kWh/yr, valid 2 years)", None, "in", FMT_INT, name="EE4_REC")
    sh.kv("Option 1 share", '=IF(EE3_Total>0,N(EE4_Inv)/EE3_Total,"")', "res", FMT_PCT, name="EE4_InvPct")
    sh.kv("Option 2 share", '=IF(EE3_Total>0,N(EE4_REC)/EE3_Total,"")', "res", FMT_PCT, name="EE4_RECPct")
    sh.kv("Exemplary performance eligible?", '=IF(N(EE4_RECPct)>=GV_EE4_EX,"Yes","No")', "calc", name="Ex_EE4")
    result(sh, "EE_4", pts="=MAX(%s,%s)" % (ladder_pts("EE4_InvPct", "LAD_EE4_INV_T", "LAD_EE4_INV_P"), ladder_pts("EE4_RECPct", "LAD_EE4_REC_T", "LAD_EE4_REC_P")), maxpts=2,
           stat='=IF(AND(N(EE4_Inv)=0,N(EE4_REC)=0),"Enter data",IF(R_EE_4_PTS>0,"Compliant","Not compliant"))', heading="Result – EE CR4")
    docs(sh, [
        ("CR3: RE system layout and capacity; generation estimate (simulation such as PVsyst); annual energy (or lighting energy) calculation", "Both"),
        ("CR4: off-site RE agreement (2 years) or REC purchase documents; quantity in kWh", "Both"),
    ], "5. Documents to submit")
    return sh


def ee6():
    sh = new_credit("EE CR6", "EE Credit 6 – Energy Metering and Management (2 points)", "", "EE")
    requirement(sh, [
        "Case A (1 point): sub-meters for at least five of – interior and common-area lighting; exterior lighting; municipal water pumping; ground water pumping; treated wastewater pumping; RE generation; power back-up; elevators / escalators; BTU meter (tenant-occupied only); other. [V3.0]",
        "Case B (1 point): building management system to monitor and control AC, lighting, RE, elevators, fresh air and CO2. Commit to provide annual building energy data to IGBC. [V3.0]",
    ])
    f, l = yn(sh, ["Interior and common-area lighting", "Exterior lighting", "Municipal water pumping", "Ground water pumping", "Treated wastewater pumping", "Renewable energy generation",
                   "Power back-up", "Elevators / escalators", "BTU meter (tenant-occupied only)", "Other (describe)"], "Sub-meter", opts="L_YesNo")
    sh.kv("Sub-meters provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="EE6_N")
    f2, l2 = yn(sh, ["BMS: air-conditioning management", "BMS: lighting management", "BMS: renewable energy management", "BMS: elevator management", "BMS: fresh air monitoring",
                     "BMS: CO2 control and monitoring"], "BMS function", opts="L_YesNoNA")
    cm = sh.kv("Commitment to share annual building energy data with IGBC?", None, "in", dv="L_YesNo")
    pa = 'IF(EE6_N>=GV_EE6_METERS,1,0)'
    pb = 'IF(%s="Compliant",1,0)' % all_yes(rng(sh, f2, l2))
    result(sh, "EE_6", pts='=IF(%s="Yes",%s+%s,0)' % (cm, pa, pb), maxpts=2, stat='=IF(%s="","Enter data",IF(R_EE_6_PTS>0,"Compliant","Not compliant"))' % cm, heading="Result")
    sh.note_row("V3 does not state how many BMS functions are needed; the workbook expects every applicable function (Yes or N/A). See Guideline Log.")
    docs(sh, [("Metering single-line diagram; BMS points list; commitment letter for annual energy data", "Both")], "Documents to submit")
    return sh
