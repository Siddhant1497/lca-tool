"""LPW V1.0 stage 6: Water Conservation credit tabs."""
from common import *
import lib
from lib import *
from whmax import mx, cap, na, mr_na, stat

N_FX = 40
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
V = "[LPW V1.0]"


def wc_rwh():
    sh = new_credit("WC MR1 & CR1", "WC Mandatory Requirement 1 and Credit 1 – Rainwater Harvesting (5 points; fit-outs 2)",
                    "One-day rainfall run-off from roof and non-roof areas against the capture / recharge capacity of each system. MR1 does not apply to fit-outs.", "WC")
    requirement(sh, [
        "One-day rainfall = 9% (average peak-month rainfall up to 250 mm), 7.5% (251-350), 6% (351-500), 4.5% (501-700), 3% (701 and above) of the average peak-month rainfall of the last 5 years (IMD CRIS district data). Run-off coefficients from Table 5. " + V,
        "MR1 Case A: capture / recharge at least 15% of the one-day run-off volume from roof areas and / or at least 20% from non-roof areas. Case B: exemption with justification where the Ground Water Board does not recommend recharge or the water table is less than 8 m. " + V,
        "CR1 Case A: at least 30% of roof run-off = 2, at least 40% of non-roof run-off = 2; Case B (high water table): 15% roof = 2, 20% non-roof = 2; storm-water drain network with filtration connected to the municipal drain = 1. Fit-outs: roof only (2). Exemplary: Case A 45% roof or 60% non-roof; Case B 30% roof or 40% non-roof. " + V,
    ])
    sh.section("2. Inputs and calculation")
    sh.sub("2.1 Monthly rainfall, last 5 years (mm)")
    sh.header(["Month", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"])
    yr = sh.r
    sh.cell("B%d" % yr, "Calendar year", border=True, bold=True)
    for c in "CDEFG":
        sh.cell("%s%d" % (c, yr), None, "in", "0", align="center")
    sh.r += 1
    f = sh.r
    for m in MONTHS:
        r = sh.r
        sh.cell("B%d" % r, m, border=True)
        for c in "CDEFG":
            sh.cell("%s%d" % (c, r), None, "in", FMT_NUM, align="center")
        sh.r += 1
    l = sh.r - 1
    r = sh.r
    sh.cell("B%d" % r, "Peak-month rainfall (mm)", "hdr")
    for c in "CDEFG":
        sh.cell("%s%d" % (c, r), "=IF(COUNT(%s%d:%s%d)=0,\"\",MAX(%s%d:%s%d))" % (c, f, c, l, c, f, c, l), "res", FMT_NUM, align="center")
    sh.r += 1
    sh.kv("Average peak-month rainfall of the 5 years (mm)", '=IF(COUNT(C%d:G%d)=0,"",AVERAGE(C%d:G%d))' % (r, r, r, r), "res", FMT_NUM, name="RWH_Avg")
    sh.kv("One-day rainfall share (Table 4)", '=IF(ISNUMBER(RWH_Avg),INDEX(RWH_DAY,MATCH(RWH_Avg,RWH_T,1)),"")', "calc", "0.0%", name="RWH_DayPct")
    sh.kv("One-day rainfall depth (mm)", '=IF(ISNUMBER(RWH_DayPct),RWH_Avg*RWH_DayPct,"")', "calc", FMT_NUM, name="RWH_Depth")
    sh.sub("2.2 Case and run-off volumes")
    sh.kv("Case", "Case A – rainwater harvesting", "in", dv='"Case A – rainwater harvesting,Case B – high ground water table"', name="RWH_Case", span=4)
    sh.kv("Roof run-off area (area x coefficient, m2)", '=SUMIFS(SF_RUNOFF,SF_CAT,"Roof")+SUMIFS(SF_RUNOFF,SF_CAT,"Green roof")', "calc", FMT_AREA, name="RWH_RA_Roof")
    sh.kv("Non-roof run-off area (area x coefficient, m2)", "=SUM(SF_RUNOFF)-RWH_RA_Roof", "calc", FMT_AREA, name="RWH_RA_Non")
    sh.kv("One-day roof run-off volume (m3)", '=IF(ISNUMBER(RWH_Depth),RWH_RA_Roof*RWH_Depth/1000,"")', "res", FMT_NUM, name="RWH_V_Roof")
    sh.kv("One-day non-roof run-off volume (m3)", '=IF(ISNUMBER(RWH_Depth),RWH_RA_Non*RWH_Depth/1000,"")', "res", FMT_NUM, name="RWH_V_Non")
    sh.sub("2.3 Capture / recharge capacity provided (m3)")
    cr = sh.kv("Roof system: storage tanks and recharge structures (m3)", None, "in", FMT_NUM, name="RWH_Cap_Roof")
    cn = sh.kv("Non-roof system: recharge pits, trenches, ponds (m3)", None, "in", FMT_NUM, name="RWH_Cap_Non")
    sh.kv("Roof run-off captured", '=IF(N(RWH_V_Roof)>0,MIN(1,N(RWH_Cap_Roof)/RWH_V_Roof),"")', "res", FMT_PCT, name="RWH_Roof")
    sh.kv("Non-roof run-off captured", '=IF(N(RWH_V_Non)>0,MIN(1,N(RWH_Cap_Non)/RWH_V_Non),"")', "res", FMT_PCT, name="RWH_Non")
    sd = sh.kv("Storm-water drain network with filtration connected to the municipal drain / downstream?", None, "in", dv="L_YesNo", name="RWH_Drain")
    f3, l3 = yn(sh, ["Case B only: Ground Water Board does not recommend recharge, or water table less than 8 m (report attached)", "Filtering media before tanks, water bodies or storm drains"], "Check")
    caseA = 'LEFT(RWH_Case,6)="Case A"'
    sh.kv("Roof points", '=IF(N(RWH_Roof)>=IF(%s,GV_WC1_A_ROOF,GV_WC1_B_ROOF),2,0)' % caseA, "calc", "0", name="RWH_PR")
    sh.kv("Non-roof points", '=IF(AND(Is_FitOut=0,N(RWH_Non)>=IF(%s,GV_WC1_A_NONROOF,GV_WC1_B_NONROOF)),2,0)' % caseA, "calc", "0", name="RWH_PN")
    sh.kv("Exemplary performance eligible?", '=IF(OR(N(RWH_Roof)>=IF(%s,GV_WC1_EXA_ROOF,GV_WC1_EXB_ROOF),AND(Is_FitOut=0,N(RWH_Non)>=IF(%s,GV_WC1_EXA_NONROOF,GV_WC1_EXB_NONROOF))),"Yes","No")' % (caseA, caseA), "calc", name="Ex_WC1")
    mr = ('IF({na},"N/A",IF(LEFT(RWH_Case,6)="Case B",IF(C{f}="Yes","Compliant","Not compliant"),IF(NOT(ISNUMBER(RWH_Depth)),"Enter data",'
          'IF(AND(OR(N(RWH_Roof)>=GV_WC_MR_ROOF,N(RWH_Non)>=GV_WC_MR_NONROOF),C{g}<>"No"),"Compliant","Not compliant"))))').format(na=mr_na("WC MR1"), f=f3, g=f3 + 1)
    result(sh, "WC_MR1", mr=mr, heading="3. Result – WC MR1")
    result(sh, "WC_1", pts="=" + cap("WC CR1", 'RWH_PR+RWH_PN+IF(AND(Is_FitOut=0,RWH_Drain="Yes"),1,0)'), maxpts="5 (fit-outs 2)",
           stat=stat("WC CR1", "R_WC_1_PTS>0", "ISNUMBER(RWH_Depth)"), heading="4. Result – WC CR1")
    docs(sh, [
        ("IMD rainfall data (5 years); run-off calculation by surface; storm-water and RWH layout with tank / pit / trench sizes", "Both"),
        ("Case B: Ground Water Board notification or hydrology report", "Both"),
        ("Photographs of the harvesting system and filtration", "Certification"),
    ], "5. Documents to submit")
    return sh


def wc_fixtures():
    sh = new_credit("WC MR2 & CR2", "WC Mandatory Requirement 2 and Credit 2 – Water Efficient Plumbing Fixtures (4 points)",
                    "FTE-based daily water use of the proposed fixtures against the Table 6 baseline at 3 bar (mandatory and points).", "WC")
    requirement(sh, [
        "MR2: aggregate fixture water use must not exceed the Table 6 baseline: WC full flush 6 L (1 use per male and female FTE), half flush 3 L (2 per female), urinal 4 L (2 per male), faucets 6 L/min x 15 s (4 uses), health faucet 6 L/min x 15 s (1), showerhead 10 L/min x 8 min (0.1). Flow rates at 3 bar; UPC-India. Treated wastewater and rainwater are not counted. [LPW V1.0]",
        "CR2: saving of at least 10% = 1, 15% = 2, 20% = 3, 25% = 4. Exemplary: more than 30%. Tenant-occupied with fixtures in tenant scope: saving counted up to 25% with lease clauses, otherwise 5%. FTE includes visitors, 50 / 50 by default. [LPW V1.0]",
    ])
    sh.section("2. Fixture schedule")
    sh.text(["One row per fixture model. A dual-flush WC needs two rows (full flush and half flush) with the same quantity. A single-flush WC is one row with category 'WC - single flush' (counted in both full and half-flush uses)."], bullet=False, italic=True)
    f, l = grid(sh, ["Make and model", "Fixture category", "Quantity", "Cutsheet flow (L/min) or flush (L)", "Cutsheet test pressure (bar)", "Value at design pressure", "Quantity x value"], N_FX, [
        dict(kind="in"), dict(kind="in", dv="L_FixtureCat"), dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM),
        dict(kind="calc", fmt="0.000", v=lambda r, i: '=IF(OR(C%d="",NOT(ISNUMBER(E%d))),"",IF(OR(LEFT(C%d,2)="WC",C%d="Urinal"),E%d,E%d*SQRT(IF(C%d="Showerhead / hand-held spray",GV_WC3_SHOWER_P,GV_WC_DESIGN_P)/IF(N(F%d)>0,F%d,IF(C%d="Showerhead / hand-held spray",GV_WC3_SHOWER_P,GV_WC_DESIGN_P)))))' % (r, r, r, r, r, r, r, r, r, r)),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: '=IF(AND(ISNUMBER(D%d),ISNUMBER(G%d)),D%d*G%d,0)' % (r, r, r, r)),
    ], height=47)
    add_name("WF_CAT", sh.title, colrng(sh, f, l, "C"))
    add_name("WF_QTY", sh.title, colrng(sh, f, l, "D"))
    add_name("WF_QV", sh.title, colrng(sh, f, l, "H"))
    sh.note_row("Pressure conversion Q2 = Q1 x sqrt(P2/P1) applies to flow fixtures only, to the 3 bar reporting pressure. Leave the test pressure blank if the cutsheet is already at 3 bar. Flush volumes are not converted.")

    sh.blank()
    sh.sub("2.1 Proposed average value per fixture type (weighted by quantity)")
    cats = {1: ["WC - full flush", "WC - single flush"], 2: ["WC - half flush", "WC - single flush"], 3: ["Urinal"], 4: ["Faucet / tap"], 5: ["Health faucet"], 6: ["Kitchen faucet"], 7: ["Showerhead / hand-held spray"]}

    def sumifs(rn, k):
        return "+".join('SUMIFS(%s,WF_CAT,"%s")' % (rn, c) for c in cats[k])

    f2, l2 = grid(sh, ["Fixture", "Installed quantity", "Proposed average value"], 7, [
        dict(kind="calc", v=lambda r, i: "=INDEX(FX_NAME,%d)" % (i + 1)),
        dict(kind="calc", fmt=FMT_INT, v=lambda r, i: "=" + sumifs("WF_QTY", i + 1)),
        dict(kind="calc", fmt="0.000", v=lambda r, i: '=IF(C%d>0,(%s)/C%d,"")' % (r, sumifs("WF_QV", i + 1), r)),
    ])
    sh.blank()
    sh.sub("2.2 Daily water use (litres per day)")
    f3, l3 = grid(sh, ["Fixture", "Daily uses (all FTE)", "Baseline", "Baseline (repeat)", "Proposed"], 7, [
        dict(kind="calc", v=lambda r, i: "=INDEX(FX_NAME,%d)" % (i + 1)),
        dict(kind="calc", fmt="#,##0.0", v=lambda r, i: ("=SUMPRODUCT(OCC_TOT,OCC_SH)" if i == 6 else "=N(FTE_M)*INDEX(FX_USE_M,%d)+N(FTE_F)*INDEX(FX_USE_F,%d)" % (i + 1, i + 1))),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: "=IF(C%d>0,C%d*INDEX(FX_BASE,%d)*INDEX(FX_DUR,%d),0)" % (f2 + i, r, i + 1, i + 1)),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: "=IF(C%d>0,C%d*INDEX(FX_ENH,%d)*INDEX(FX_DUR,%d),0)" % (f2 + i, r, i + 1, i + 1)),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: "=IF(AND(C%d>0,ISNUMBER(D%d)),C%d*D%d*INDEX(FX_DUR,%d),0)" % (f2 + i, f2 + i, r, f2 + i, i + 1)),
    ])
    r = sh.r
    sh.cell("B%d" % r, "Total (litres per day)", "hdr")
    sh.cell("C%d" % r, None, "hdr")
    for col in "DEF":
        sh.cell("%s%d" % (col, r), "=SUM(%s%d:%s%d)" % (col, f3, col, l3), "res", FMT_INT, align="center")
    tr = r
    sh.r += 1
    sh.blank()
    sh.kv("MR2 baseline daily use (kL/day)", "=D%d/1000" % tr, "calc", FMT_NUM, name="WC2_Base_KLD")
    sh.kv("Proposed daily use (kL/day)", "=F%d/1000" % tr, "calc", FMT_NUM, name="WC2_Prop_KLD")
    sh.kv("Savings against MR2 baseline", '=IF(D%d>0,1-F%d/D%d,"")' % (tr, tr, tr), "res", FMT_PCT, name="WC2_SavBase")
    sh.kv("Flushing demand in proposed case (kL/day)", "=(F%d+F%d+F%d)/1000" % (f3, f3 + 1, f3 + 2), "calc", FMT_NUM, name="WC_Flush_KLD", note="WC and urinal use; read by WC CR5.")
    sh.kv("Data check", '=IF(N(FTE_Total)=0,"Enter data – fill FTE occupants on Project Inputs",IF(OR(C%d=0,AND(C%d=0,SUMIFS(WF_QTY,WF_CAT,"WC - single flush")=0)),"Check – WC full-flush and half-flush rows needed","OK"))' % (f2, f2 + 1), "calc", name="WC2_Check")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.sub("2.3 Result basis")
    sh.kv("Tenant-occupied: fixtures in tenant scope?", None, "in", dv="L_YesNoNA", name="WC2_TenScope")
    sh.kv("Tenant-occupied: lease clauses fix the flow rates?", None, "in", dv="L_YesNoNA", name="WC2_TenLease")
    sh.kv("Savings used for CR2 points", '=IF(NOT(ISNUMBER(WC2_SavBase)),"",IF(AND(Is_Tenant=1,WC2_TenScope="Yes"),MIN(WC2_SavBase,IF(WC2_TenLease="Yes",GV_WC2_TEN,GV_WC2_TEN0)),WC2_SavBase))', "res", FMT_PCT, name="WC2_Sav")
    sh.kv("Exemplary performance eligible? (more than 30%)", '=IF(AND(ISNUMBER(WC2_Sav),N(WC2_Sav)>GV_WC2_EX,NOT(AND(Is_Tenant=1,WC2_TenScope="Yes"))),"Yes","No")', "calc", name="Ex_WC2")
    result(sh, "WC_MR2", mr='IF(NOT(ISNUMBER(WC2_SavBase)),"Enter data",IF(WC2_SavBase>=0,"Compliant","Not compliant"))', heading="3. Result – WC MR2")
    ptsf = "=" + ladder_pts("WC2_Sav", "LAD_WC2_T", "LAD_WC2_P")
    result(sh, "WC_2", pts=ptsf, maxpts=4, stat='=IF(NOT(ISNUMBER(WC2_Sav)),"Enter data",IF(%s>0,"Compliant","Not compliant"))' % ptsf[1:], heading="4. Result – WC CR2")
    docs(sh, [
        ("List of fixtures with make, model and flow rates; FTE occupancy calculation by shift and occupant group; water-use reduction calculation (this tab)", "Both"),
        ("Manufacturer cut-sheets showing flow at 3 bar (or the conversion calculation)", "Both"),
        ("Purchase invoices and photographs of installed fixtures", "Certification"),
    ], "5. Documents to submit")
    return sh



def wc35():
    sh = new_credit("WC CR3-5", "WC Credits 3-5 – Water Efficient Irrigation (1); Wastewater Treatment and Reuse (4); Water Metering (owner 1, tenant 2, fit-out 1)", "Credits 3 and 4 do not apply to fit-outs.", "WC")
    requirement(sh, [
        "CR3 (1 point): at least four of – central shut-off valve; soil moisture sensors; drip for 75% of planting beds; sprinklers for 75% of turf; time-based controller; pressure-regulating devices; other innovative method. Landscape at least 10% of site. " + V,
        "CR4: on-site treatment of 100% of wastewater to CPCB / SPCB reuse standards = 2 (a mandated common plant counts); treated wastewater for at least 25% = 1, 50% = 2 of water for landscaping (6 L/m2/day, 300 days), flushing and cooling-tower make-up. Exemplary: 75%. " + V,
        "CR5: park level – separate meter for each warehouse and sub-meters for at least three uses = 1; warehouse level (tenant-occupied only) – at least two sub-meters = 1; fit-outs – at least two sub-meters = 1. " + V,
    ])
    sh.section("2. WC CR3 – Water Efficient Irrigation")
    f, l = yn(sh, ["Central shut-off valve", "Soil moisture sensors integrated with irrigation", "Drip irrigation for at least 75% of planting beds", "Sprinklers for at least 75% of turf",
                   "Time-based controller", "Pressure-regulating devices", "Other innovative method (not treated wastewater)"], "Feature", opts="L_YesNo")
    sh.kv("Features provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="WC3_N")
    result(sh, "WC_3", pts="=" + cap("WC CR3", 'IF(AND(N(Landscape_Pct)>=GV_PPD1_LAND,WC3_N>=GV_WC3_FEAT),1,0)'), maxpts=1,
           stat=stat("WC CR3", "R_WC_3_PTS>0", "COUNTA(%s)>0" % rng(sh, f, l)), heading="Result – WC CR3")
    sh.section("3. WC CR4 – Wastewater Treatment and Reuse")
    sh.kv("Wastewater generated (kL/day)", None, "in", FMT_NUM, name="WC4_Gen")
    sh.kv("Treatment capacity on site, or mandated common plant (kL/day)", None, "in", FMT_NUM, name="WC4_Cap")
    std = sh.kv("Treated water meets CPCB / SPCB reuse standards?", None, "in", dv="L_YesNo", name="WC4_Std")
    sh.kv("Share treated", '=IF(N(WC4_Gen)>0,MIN(1,N(WC4_Cap)/WC4_Gen),"")', "res", FMT_PCT, name="WC4_Share")
    sh.kv("Landscape demand (kL/day)", "=N(Landscape_Area)*GV_WC4_LAND_LPD/1000", "calc", FMT_NUM, name="WC4_Land")
    sh.kv("Flushing demand (kL/day) – from WC MR2 & CR2", "=N(WC_Flush_KLD)", "calc", FMT_NUM, name="WC4_Flush")
    sh.kv("Cooling-tower make-up (kL/day)", None, "in", FMT_NUM, name="WC4_CT")
    sh.kv("Total demand for these uses (kL/day)", "=WC4_Land+WC4_Flush+N(WC4_CT)", "res", FMT_NUM, name="WC4_Total")
    tw = sh.kv("Treated wastewater and captured rainwater used for these uses (kL/day)", None, "in", FMT_NUM, name="WC4_Used")
    sh.kv("Share of demand met", '=IF(WC4_Total>0,MIN(1,N(WC4_Used)/WC4_Total),"")', "res", FMT_PCT, name="WC4_Reuse")
    sh.kv("Exemplary performance eligible?", '=IF(N(WC4_Reuse)>=GV_WC4_EX,"Yes","No")', "calc", name="Ex_WC4")
    raw = 'IF(AND(N(WC4_Share)>=1,WC4_Std="Yes"),2,0)+%s' % ladder_pts("WC4_Reuse", "LAD_WC4_T", "LAD_WC4_P")
    result(sh, "WC_4", pts="=" + cap("WC CR4", raw), maxpts=4, stat=stat("WC CR4", "R_WC_4_PTS>0", "N(WC4_Gen)>0"), heading="Result – WC CR4")
    sh.section("4. WC CR5 – Water Metering")
    sh.kv("Park level: separate water meter for each warehouse?", None, "in", dv="L_YesNoNA", name="WC5_WhMeter")
    f, l = yn(sh, ["Municipal water supply", "Bore water", "Tanker water", "Treated wastewater", "Landscape", "Flushing", "Cooling-tower make-up", "Other major use"], "Park-level sub-meter", opts="L_YesNo")
    sh.kv("Park-level sub-meters", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="WC5_NP")
    sh.kv("Warehouse level (tenant-occupied) or fit-out: sub-meters for potable, flushing, process or other uses", None, "in", FMT_INT, name="WC5_NW")
    raw = 'IF(Is_FitOut=1,IF(N(WC5_NW)>=2,1,0),IF(AND(WC5_WhMeter<>"No",WC5_NP>=3),1,0)+IF(AND(Is_Tenant=1,N(WC5_NW)>=2),1,0))'
    result(sh, "WC_5", pts="=" + cap("WC CR5", raw), maxpts="owner 1, tenant 2, fit-out 1", stat=stat("WC CR5", "R_WC_5_PTS>0", 'OR(WC5_NP>0,N(WC5_NW)>0)'), heading="Result – WC CR5")
    docs(sh, [("CR3: irrigation layout and specifications; photographs", "Both"),
              ("CR4: STP design basis and capacity; treated water test reports; water balance for landscaping, flushing and cooling-tower make-up; dual plumbing layout", "Both"),
              ("CR5: water metering schematic with meter list", "Both")], "5. Documents to submit")
    return sh
