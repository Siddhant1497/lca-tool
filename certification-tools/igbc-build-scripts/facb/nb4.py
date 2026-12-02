"""Factory V2.0 stage 4: Water Conservation credit tabs."""
from common import *
import lib
from lib import *

N_FX = 40
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def wc_rwh():
    sh = new_credit("WC MR1 & CR3", "WC Mandatory Requirement 1 and Credit 3 – Rainwater Harvesting, Roof and Non-roof (4 points)",
                    "One-day rainfall run-off from roof and non-roof areas against the harvesting capacity provided. Run-off comes from the surface schedule on 'Project Inputs'.", "WC")
    requirement(sh, [
        "Mandatory, Case A: capture the one-day rainfall run-off from roof and non-roof areas. One-day rainfall = 6% (average peak-month rainfall up to 500 mm), 4.5% (501-700 mm) or 3% (701 mm and above) of the average peak-month rainfall of the last 5 years. [Factory V2.0 WC MR1]",
        "Mandatory, Case B: where the Central / State Ground Water Board does not recommend artificial recharge or the water table condition in the guide applies, give the justification (hydrology report or notification). [Factory V2.0 WC MR1]",
        "Credit 3 (2-4 points), Case A: 8 / 6 / 4% (2 points), 10 / 7.5 / 5% (3), 12 / 9 / 6% (4) by rainfall band. Case B: 4 / 3 / 2% (2), 6 / 4.5 / 3% (3), 8 / 6 / 4% (4). Exemplary: Case A 14 / 11 / 8%; Case B 10 / 8 / 6%. Run-off coefficients from Table 3. [Factory V2.0 WC CR3]",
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
    avg = sh.kv("Average peak-month rainfall of the 5 years (mm)", '=IF(COUNT(C%d:G%d)=0,"",AVERAGE(C%d:G%d))' % (r, r, r, r), "res", FMT_NUM, name="RWH_Avg")
    sh.sub("2.2 Case and run-off areas")
    sh.kv("Case", "Case A – roof and non-roof", "in", dv='"Case A – roof and non-roof,Case B – high water table"', name="RWH_Case", span=4)
    sh.kv("Run-off area, roof and non-roof (area x coefficient, m2)", "=SUM(SF_RUNOFF)", "calc", FMT_AREA, name="RWH_RA_All")
    sh.kv("Run-off area, roof only (area x coefficient, m2)", '=SUMIFS(SF_RUNOFF,SF_CAT,"Roof")+SUMIFS(SF_RUNOFF,SF_CAT,"Green roof")', "calc", FMT_AREA, name="RWH_RA_Roof")
    sh.kv("Run-off area used (roof and non-roof)", "=RWH_RA_All", "res", FMT_AREA, name="RWH_RA")
    sh.sub("2.3 Harvesting capacity provided (m3 per day equivalent)")
    f2, l2 = grid(sh, ["Element", "Number", "Capacity each (m3)", "Total (m3)"], 4, [
        dict(kind="label", v=lambda r, i: ["Storage tank(s) – excluding desilting chambers and oil / grease pits", "Recharge pits / wells", "Recharge trenches", "Ponds / other storage"][i]),
        dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_NUM), dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: "=N(C%d)*N(D%d)" % (r, r)),
    ])
    sh.kv("Storage and recharge volume", "=SUM(%s)" % colrng(sh, f2, l2, "E"), "calc", FMT_NUM, name="RWH_Vol")
    ir = sh.kv("Infiltration rate of the soil (mm/hour) – FAO or third-party report", None, "in", FMT_NUM, note="Sand 20-30; sandy loam 20-30; loam 10-20; clay loam 5-10; clay 1-5 (FAO, as printed).")
    ia = sh.kv("Infiltration area of pits, trenches and permeable areas used (m2)", None, "in", FMT_AREA)
    ih = sh.kv("Effective hours of percolation in the design day", 24, "in", FMT_NUM)
    sh.kv("Percolation in a day (m3)", "=N(%s)*N(%s)*N(%s)/1000" % (ir, ia, ih), "calc", FMT_NUM, name="RWH_Perc",
          note="Alternatively enter a third-party percolation test result in the next row.")
    pt = sh.kv("Third-party percolation report: water percolated per day (m3), if used instead", None, "in", FMT_NUM)
    sh.kv("Total capacity provided (m3)", "=RWH_Vol+MAX(RWH_Perc,N(%s))" % pt, "res", FMT_NUM, name="RWH_Prov")
    sh.sub("2.4 Required and achieved capture")
    sh.kv("Mandatory capture (% of average peak-month rainfall)", '=IF(ISNUMBER(RWH_Avg),INDEX(RWH_MR,MATCH(RWH_Avg,RWH_T,1)),"")', "calc", "0.0%", name="RWH_ReqPct")
    sh.kv("Mandatory capture volume (m3)", '=IF(ISNUMBER(RWH_ReqPct),RWH_RA*RWH_Avg/1000*RWH_ReqPct,"")', "calc", FMT_NUM, name="RWH_Req")
    sh.kv("Capture achieved (% of average peak-month rainfall)", '=IF(AND(ISNUMBER(RWH_Avg),N(RWH_RA)>0),RWH_Prov/(RWH_RA*RWH_Avg/1000),"")', "res", "0.0%", name="RWH_Ach")
    sh.kv("Credit 3 band: 2 points need", '=IF(ISNUMBER(RWH_Avg),INDEX(CHOOSE(IF(LEFT(RWH_Case,6)="Case A",1,2),RWH_P2,RWH_B2),MATCH(RWH_Avg,RWH_T,1)),"")', "calc", "0.0%")
    sh.kv("Credit 3 band: 3 points need", '=IF(ISNUMBER(RWH_Avg),INDEX(CHOOSE(IF(LEFT(RWH_Case,6)="Case A",1,2),RWH_P3,RWH_B3),MATCH(RWH_Avg,RWH_T,1)),"")', "calc", "0.0%")
    sh.kv("Credit 3 band: 4 points need", '=IF(ISNUMBER(RWH_Avg),INDEX(CHOOSE(IF(LEFT(RWH_Case,6)="Case A",1,2),RWH_P4,RWH_B4),MATCH(RWH_Avg,RWH_T,1)),"")', "calc", "0.0%")
    p2, p3, p4 = ["C%d" % (sh.r - 3 + i) for i in range(3)]
    pts = sh.kv("Credit 3 points", '=IF(NOT(ISNUMBER(RWH_Ach)),0,IF(RWH_Ach>=%s,4,IF(RWH_Ach>=%s,3,IF(RWH_Ach>=%s,2,0))))' % (p4, p3, p2), "calc", "0", name="RWH_Pts")
    sh.kv("Exemplary performance eligible?", '=IF(AND(ISNUMBER(RWH_Ach),ISNUMBER(RWH_Avg)),IF(RWH_Ach>=INDEX(CHOOSE(IF(LEFT(RWH_Case,6)="Case A",1,2),RWH_EX,RWH_BEX),MATCH(RWH_Avg,RWH_T,1)),"Yes","No"),"")', "calc", name="Ex_WC3")
    sh.sub("2.5 Case B justification and design checks")
    f3, l3 = yn(sh, ["Case B only: Central / State Ground Water Board does not recommend recharge, or the guide's water-table condition applies (notification or hydrology report attached)",
                     "Filtering media provided before water enters tanks, water bodies or storm drains", "Run-off calculated with the Table 3 run-off coefficients"], "Check")
    mr = ('IF(LEFT(RWH_Case,6)="Case B",IF(C%d="Yes","Compliant","Not compliant"),IF(NOT(ISNUMBER(RWH_Req)),"Enter data",IF(AND(RWH_Prov>=RWH_Req,C%d="Yes"),"Compliant","Not compliant")))') % (f3, f3 + 1)
    result(sh, "WC_MR1", mr=mr, heading="3. Result – WC MR1")
    result(sh, "WC_3", pts="=RWH_Pts", maxpts=4, stat='=IF(NOT(ISNUMBER(RWH_Ach)),"Enter data",IF(RWH_Pts>0,"Compliant","Not compliant"))', heading="4. Result – WC CR3")
    docs(sh, [
        ("Narrative; tentative run-off calculation for roof and non-roof (this tab); conceptual storm-water layout showing ponds, pits and tanks; plan and section with dimensions", "Precert"),
        ("Percolation: project-specific soil / hydro-geological test report signed and stamped by a third party (if percolation rate is used); filtration media and void ratio for pits", "Both"),
        ("Case B: third-party approved hydrology report of the water table at different locations, or Ground Water Board notification", "Both"),
        ("Geotagged photographs during and after construction of the harvesting system", "Certification"),
    ], "5. Documents to submit")
    return sh


def wc_fixtures():
    sh = new_credit("WC MR2 & CR6", "WC Mandatory Requirement 2 and Credit 6 – Enhanced Water Efficiency (4 points)",
                    "FTE-based daily water use of the proposed fixtures against the Table 4 baseline at 4 bar (mandatory and points).", "WC")
    requirement(sh, [
        "MR2: water use of the plumbing fixtures must not exceed the Table 4 baseline: WC full flush 6 L (1 use per male and female FTE), half flush 3 L (2 per female), urinal 3.8 L (2 per male), faucets 6 L/min x 15 s (4 uses), health faucet 6 L/min x 15 s (1), showerhead 10 L/min x 8 min (0.1). Flow rates at 4 bar; UPC 2022 basis. [Factory V2.0 WC MR2]",
        "CR6: savings over the same baseline of at least 15% = 1, 20% = 2, 25% = 3, 30% = 4. Exemplary: 35% or more. [Factory V2.0 WC CR6]",
        "FTE = 8 hours a day, visitors included, 50% male and 50% female by default. [Factory V2.0]",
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
    sh.note_row("Pressure conversion Q2 = Q1 x sqrt(P2/P1) applies to flow fixtures only, to the 4 bar reporting pressure. Leave the test pressure blank if the cutsheet is already at 4 bar. Flush volumes are not converted.")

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
    sh.kv("Savings used for CR6 points", "=WC2_SavBase", "res", FMT_PCT, name="WC6_Sav")
    sh.kv("Exemplary performance eligible? (35% or more)", '=IF(ISNUMBER(WC2_SavBase),IF(WC2_SavBase>=GV_WC6_EX,"Yes","No"),"")', "calc", name="Ex_WC6")
    result(sh, "WC_MR2", mr='IF(NOT(ISNUMBER(WC2_SavBase)),"Enter data",IF(WC2_SavBase>=0,"Compliant","Not compliant"))', heading="3. Result – WC MR2")
    ptsf = "=" + ladder_pts("WC6_Sav", "LAD_WC6_T", "LAD_WC6_P")
    result(sh, "WC_6", pts=ptsf, maxpts=4, stat='=IF(NOT(ISNUMBER(WC6_Sav)),"Enter data",IF(%s>0,"Compliant","Not compliant"))' % ptsf[1:], heading="4. Result – WC CR6")
    docs(sh, [
        ("List of fixtures with make, model and flow rates; FTE occupancy calculation by shift and occupant group; water-use reduction calculation (this tab)", "Both"),
        ("Manufacturer cut-sheets showing flow at 4 bar (or the conversion calculation)", "Both"),
        ("Purchase invoices and photographs of installed fixtures", "Certification"),
    ], "5. Documents to submit")
    return sh





def wc12():
    sh = new_credit("WC CR1-2", "WC Credits 1 and 2 – Landscape Design (3); Efficient Irrigation (2)", "Both credits apply only where at least 15% of the site is landscaped.", "WC")
    requirement(sh, [
        "CR1 (3 points): turf on at most 30% of landscaped area = 1, at most 20% = 2; drought-tolerant / native / adaptive species on at least 30% = 1. Turf slope not more than 25%. Exemplary: more than 75% drought-tolerant / native species, or fruit / vegetable-bearing plants on 10% of the landscape. [Factory V2.0]",
        "CR2 (2 points): 1 point for every two of – central shut-off valve; pressure-regulating devices; time-based controller; independent zones; other innovative measure. [Factory V2.0]",
    ])
    sh.section("2. Applicability")
    sh.kv("Landscaped area including over built structures (Project Inputs)", "=Landscape_Area", "calc", FMT_AREA)
    sh.kv("Share of site", '=IF(N(Site_Area)>0,Landscape_Area/Site_Area,"")', "calc", FMT_PCT, name="WC1_LandPct")
    sh.kv("Credits applicable?", '=IF(NOT(ISNUMBER(WC1_LandPct)),"Enter data",IF(WC1_LandPct>=GV_WC1_LAND,"Yes","No – less than 15% of site landscaped"))', "calc", name="WC1_App")
    sh.section("3. WC CR1 – Landscape Design")
    sh.kv("Turf area (Project Inputs)", "=Sum_Turf", "calc", FMT_AREA)
    sh.kv("Turf share of landscaped area", '=IF(N(Landscape_Area)>0,Sum_Turf/Landscape_Area,"")', "res", FMT_PCT, name="WC1_TurfPct")
    nat = sh.kv("Area with drought-tolerant / native / adaptive species", None, "in", FMT_AREA)
    sh.kv("Native share of landscaped area", '=IF(N(Landscape_Area)>0,N(%s)/Landscape_Area,"")' % nat, "res", FMT_PCT, name="WC1_NatPct")
    fr = sh.kv("Area with fruit / vegetable-bearing plants", None, "in", FMT_AREA)
    slo = sh.kv("Steepest turf slope", None, "in", FMT_PCT)
    sh.kv("Turf points", '=IF(AND(WC1_App="Yes",ISNUMBER(WC1_TurfPct),N(%s)<=GV_WC1_SLOPE),IF(WC1_TurfPct<=GV_WC1_TURF2,2,IF(WC1_TurfPct<=GV_WC1_TURF1,1,0)),0)' % slo, "calc", "0", name="WC1_P1")
    sh.kv("Native species point", '=IF(AND(WC1_App="Yes",ISNUMBER(WC1_NatPct),WC1_NatPct>=GV_WC1_NATIVE),1,0)', "calc", "0", name="WC1_P2")
    sh.kv("Exemplary performance eligible?", '=IF(OR(N(WC1_NatPct)>GV_WC1_EX,AND(N(Landscape_Area)>0,N(%s)/MAX(1,N(Landscape_Area))>=GV_WC1_EX_FRUIT)),"Yes","No")' % fr, "calc", name="Ex_WC1")
    result(sh, "WC_1", pts="=WC1_P1+WC1_P2", maxpts=3, stat='=IF(N(Landscape_Area)=0,"Enter data",IF(WC1_App<>"Yes",WC1_App,IF(WC1_P1+WC1_P2>0,"Compliant","Not compliant")))', heading="Result – WC CR1")
    sh.section("4. WC CR2 – Efficient Irrigation")
    f, l = yn(sh, ["Central shut-off valve", "Pressure-regulating devices", "Time-based controller", "Independent zones by plant type / water need", "Other innovative measure (describe)"], "Measure", opts="L_YesNo")
    sh.kv("Measures provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="WC2_N")
    result(sh, "WC_2", pts='=IF(WC1_App="Yes",MIN(2,INT(WC2_N/GV_WC2_PER_PT)),0)', maxpts=2,
           stat='=IF(COUNTBLANK(%s)=ROWS(%s),"Enter data",IF(R_WC_2_PTS>0,"Compliant","Not compliant"))' % (rng(sh, f, l), rng(sh, f, l)), heading="Result – WC CR2")
    docs(sh, [
        ("CR1: landscape plan with turf and planting areas; species list marking native / adaptive / drought-tolerant species; turf slope details", "Both"),
        ("CR2: irrigation layout and specification of each measure; photographs and invoices", "Both"),
    ], "5. Documents to submit")
    return sh


def wc45():
    sh = new_credit("WC CR4-5", "WC Credits 4 and 5 – Wastewater Treatment (1); Water Metering (2)", "", "WC")
    requirement(sh, [
        "CR4 (1 point): treat 100% of the wastewater (grey and black water) on site to CPCB / SPCB reuse standards; or, per the First Addendum, divert it to the common effluent treatment plant (CETP) of the industrial park. [Factory V2.0 + Addendum 1]",
        "CR5 (2 points): sub-meters covering at least 80% of total water consumption = 1, 90% = 2. Exemplary: online monitoring with a dashboard. [Factory V2.0]",
    ])
    sh.section("2. WC CR4 – Wastewater Treatment")
    rt = sh.kv("Route", "On-site treatment", "in", dv='"On-site treatment,Industrial park CETP"', name="WC4_Route")
    gen = sh.kv("Wastewater generated (kL/day)", None, "in", FMT_NUM, name="WC4_Gen")
    cap = sh.kv("On-site treatment capacity (kL/day)", None, "in", FMT_NUM, name="WC4_Cap")
    std = sh.kv("Treated water meets CPCB / SPCB reuse standards?", None, "in", dv="L_YesNo")
    cetp = sh.kv("CETP route: all wastewater connected to the industrial park CETP (agreement attached)?", None, "in", dv="L_YesNo", name="WC4_CETP")
    sh.kv("Share treated on site", '=IF(N(WC4_Gen)>0,MIN(1,N(WC4_Cap)/WC4_Gen),"")', "res", FMT_PCT, name="WC4_Share")
    result(sh, "WC_4", pts='=IF(WC4_Route="Industrial park CETP",IF(%s="Yes",1,0),IF(AND(ISNUMBER(WC4_Share),WC4_Share>=1,%s="Yes"),1,0))' % (cetp, std), maxpts=1,
           stat='=IF(AND(NOT(ISNUMBER(WC4_Gen)),%s=""),"Enter data",IF(R_WC_4_PTS>0,"Compliant","Not compliant"))' % cetp, heading="Result – WC CR4")
    sh.section("3. WC CR5 – Water Metering")
    f, l = grid(sh, ["Water use / source", "Annual consumption (kL)", "Sub-metered?", "Metered (kL)"], 10, [
        dict(kind="in"), dict(kind="in", fmt=FMT_NUM), dict(kind="in", align="center", dv="L_YesNo"),
        dict(kind="calc", fmt="#,##0;-#,##0;", v=lambda r, i: '=IF(D%d="Yes",N(C%d),0)' % (r, r)),
    ])
    sh.kv("Total water consumption (kL/year)", "=SUM(%s)" % colrng(sh, f, l, "C"), "calc", FMT_NUM, name="WC5_Tot")
    sh.kv("Share metered", '=IF(WC5_Tot>0,SUM(%s)/WC5_Tot,"")' % colrng(sh, f, l, "E"), "res", FMT_PCT, name="WC5_Pct")
    dash = sh.kv("Online monitoring with dashboard (exemplary)?", None, "in", dv="L_YesNo")
    sh.kv("Exemplary performance eligible?", '=IF(AND(%s="Yes",N(WC5_Pct)>=INDEX(LAD_WC5_T,2)),"Yes","No")' % dash, "calc", name="Ex_WC5")
    result(sh, "WC_5", pts="=" + ladder_pts("WC5_Pct", "LAD_WC5_T", "LAD_WC5_P"), maxpts=2,
           stat='=IF(NOT(ISNUMBER(WC5_Pct)),"Enter data",IF(R_WC_5_PTS>0,"Compliant","Not compliant"))', heading="Result – WC CR5")
    docs(sh, [
        ("CR4: STP / ETP design basis, capacity and technology; treated water test reports; or CETP connection agreement with the industrial park", "Both"),
        ("CR5: water metering schematic with meter list and the consumption each meter covers; meter specifications; photographs; dashboard screenshots for exemplary", "Both"),
    ], "4. Documents to submit")
    return sh


def wc7():
    sh = new_credit("WC CR7", "WC Credit 7 – Alternative Water Sources (4 points)", "Water performance ratio (WPR) = alternate water used / total water demand, on an annual basis.", "WC")
    requirement(sh, [
        "CR7 (4 points): WPR of 40% = 1, 50% = 2, 60% = 3, 70% = 4 (table prints plain values; read as at least). Alternate water: treated wastewater, captured rainwater, AC condensate, purchased treated wastewater. Landscape demand 6 L/m2/day for turf and 2 L/m2/day for other planting, 300 days a year. Exemplary: WPR more than 75%. [Factory V2.0]",
    ])
    sh.section("2. Annual water demand")
    od = sh.kv("Operating days per year (domestic use)", None, "in", FMT_INT, name="WC7_Days", note="Project figure; state the basis in the narrative.")
    sh.kv("Domestic fixture use (kL/year) – WC MR2 & CR6 proposed case x operating days", "=N(WC2_Prop_KLD)*N(WC7_Days)", "calc", FMT_NUM, name="WC7_Dom")
    sh.kv("Landscape demand (kL/year)", "=(N(Sum_Turf)*GV_WC7_TURF_LPD+(N(Landscape_Area)-N(Sum_Turf))*GV_WC7_OTHER_LPD)*GV_WC7_DAYS/1000", "calc", FMT_NUM, name="WC7_Land")
    pr = sh.kv("Process water (kL/year)", None, "in", FMT_NUM)
    ct = sh.kv("Cooling-tower make-up (kL/year)", None, "in", FMT_NUM)
    ot = sh.kv("Other uses (kL/year)", None, "in", FMT_NUM)
    sh.kv("Total water demand (kL/year)", "=WC7_Dom+WC7_Land+N(%s)+N(%s)+N(%s)" % (pr, ct, ot), "res", FMT_NUM, name="WC7_Total")
    sh.section("3. Alternate water used (kL/year)")
    a = [sh.kv(t, None, "in", FMT_NUM) for t in ("Treated wastewater reused", "Captured rainwater used", "AC condensate recovered", "Purchased treated wastewater")]
    sh.kv("Total alternate water (kL/year)", "=" + "+".join("N(%s)" % x for x in a), "calc", FMT_NUM, name="WC7_Alt")
    sh.kv("Water performance ratio", '=IF(N(WC7_Total)>0,MIN(1,WC7_Alt/WC7_Total),"")', "res", FMT_PCT, name="WC7_WPR")
    sh.kv("Exemplary performance eligible?", '=IF(N(WC7_WPR)>GV_WC7_EX,"Yes","No")', "calc", name="Ex_WC7")
    result(sh, "WC_7", pts="=" + ladder_pts("WC7_WPR", "LAD_WC7_T", "LAD_WC7_P"), maxpts=4,
           stat='=IF(NOT(ISNUMBER(WC7_WPR)),"Enter data",IF(R_WC_7_PTS>0,"Compliant","Not compliant"))', heading="4. Result")
    docs(sh, [
        ("Annual water balance showing every demand and every alternate source; dual plumbing layout", "Both"),
        ("Treated water test reports; purchase agreement for treated wastewater; meter records (certification)", "Both"),
    ], "5. Documents to submit")
    return sh
