"""NB V3 stage 4: Water Conservation credit tabs."""
from common import *
import lib
from lib import *

N_FX = 40
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def wc_rwh():
    sh = new_credit("WC MR1 & CR3", "WC Mandatory Requirement 1 and Credit 3 – Rainwater Harvesting, Roof and Non-roof (4 points)",
                    "One-day rainfall run-off from roof and non-roof areas against the harvesting capacity provided. Run-off comes from the surface schedule on 'Project Inputs'.", "WC")
    requirement(sh, [
        "Mandatory, Case A: capture the one-day rainfall run-off from roof and non-roof areas. One-day rainfall = 9% (peak-month rainfall up to 250 mm), 7.5% (251-350), 6% (351-500), 4.5% (501-700) or 3% (701 and above) of the average peak-month rainfall of the last 5 years. [V3.0]",
        "Mandatory, Case B: where the water table is shallower than 8 m or the Central / State Ground Water Board does not recommend artificial recharge, give the justification for not implementing. [V3.0]",
        "Credit 3 (2-4 points): Case A 12 / 10 / 8 / 6 / 4% (2 points), 15 / 12.5 / 10 / 7.5 / 5% (3), 18 / 15 / 12 / 9 / 6% (4) by rainfall band. Case B (high water table) 6 / 5 / 4 / 3 / 2% (2), 9 / 7.5 / 6 / 4.5 / 3% (3), 12 / 10 / 8 / 6 / 4% (4). [V3.0]",
        "Exemplary: Case A 21 / 17.5 / 14 / 10.5 / 7%; Case B 15 / 12.5 / 10 / 7.5 / 5%. Run-off coefficients from Table 4. Filtering media before tanks, water bodies or storm drains. [V3.0]",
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
    f3, l3 = yn(sh, ["Ground water table shallower than 8 m, or Central / State Ground Water Board does not recommend recharge (notification or hydrology report attached) – Case B only",
                     "Filtering media provided before water enters tanks, water bodies or storm drains", "Run-off calculated with the Table 4 run-off coefficients"], "Check")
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
    sh = new_credit("WC MR2 & CR4", "WC Mandatory Requirement 2 and Credit 4 – Water Efficient Plumbing Fixtures (5 points)",
                    "FTE-based daily water use of the proposed fixtures against the Table 5 baseline (mandatory and points).", "WC")
    requirement(sh, [
        "MR2: total annual water use of the plumbing fixtures must not exceed the Table 5 baseline: WC full flush 6 L (1 use per male and female FTE), half flush 3 L (2 per female), urinal 4 L (2 per male), faucets 6 L/min x 15 s (4 uses), health faucet 6 L/min x 15 s (1), showerhead 10 L/min x 8 min (0.1). Flow rates reported at 3 bar. [V3.0]",
        "CR4: aggregate saving below the same baseline: 8% = 1, 12% = 2, 16% = 3, 20% = 4, 24% = 5. Exemplary: at least 28%. [V3.0]",
        "FTE = 8 hours a day, visitors included, 50% male and 50% female by default. Treated wastewater and rainwater are not counted. Dishwashing taps excluded; rain showers counted. GreenPro-certified fixtures may be used. [V3.0]",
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
    sh.sub("2.3 Compliance routes and basis")
    gp = sh.kv("All plumbing fixtures are GreenPro (or IGBC-approved third-party) certified?", None, "in", dv="L_YesNo", key="wc2_gp", note="Attach certificates.")
    sh.kv("Savings used for CR4 points", "=WC2_SavBase", "res", FMT_PCT, name="WC4_Sav")
    sh.kv("Exemplary performance eligible? (at least 28%)", '=IF(ISNUMBER(WC2_SavBase),IF(WC2_SavBase>=GV_WC4_EX,"Yes","No"),"")', "calc", name="Ex_WC4")
    result(sh, "WC_MR2", mr='IF(%s="Yes","Compliant",IF(NOT(ISNUMBER(WC2_SavBase)),"Enter data",IF(WC2_SavBase>=0,"Compliant","Not compliant")))' % gp, heading="3. Result – WC MR2")
    ptsf = "=" + ladder_pts("WC4_Sav", "LAD_WC4_T", "LAD_WC4_P")
    result(sh, "WC_4", pts=ptsf, maxpts=5, stat='=IF(NOT(ISNUMBER(WC4_Sav)),"Enter data",IF(%s>0,"Compliant","Not compliant"))' % ptsf[1:], heading="4. Result – WC CR4")
    docs(sh, [
        ("List of fixtures with make, model and flow rates; FTE occupancy calculation by typology (offices, shops, service apartments separately); water-use reduction calculation (this tab)", "Both"),
        ("Manufacturer cut-sheets showing flow at 3 bar (or the conversion calculation)", "Both"),
        ("Owner declaration of flow rates; tenant-scope fixtures: draft or signed lease agreement specifying flow rates", "Precert"),
        ("Purchase invoices and photographs of installed fixtures", "Certification"),
    ], "5. Documents to submit")
    return sh



def wc12():
    sh = new_credit("WC CR1-2", "WC Credits 1 and 2 – Landscape Design (2); Management of Irrigation Systems (1)", "Both credits apply only where at least 10% of the site is landscaped (including over built structures).", "WC")
    requirement(sh, [
        "CR1 (2 points): turf on less than 30% of landscaped area = 1; drought-tolerant / native / adaptive species on at least 30% = 1. Turf slope not more than 25%. Exemplary: no turf and at least 60% drought-tolerant species. [V3.0]",
        "CR2 (1 point): at least four of – central shut-off valve; soil moisture sensors; independent zones; drip for at least 75% of planting beds; time-based controller; pressure-regulating devices; other innovative measure. [V3.0]",
    ])
    sh.section("2. Applicability")
    sh.kv("Landscaped area including over built structures (Project Inputs)", "=Landscape_Area", "calc", FMT_AREA)
    sh.kv("Share of site", '=IF(N(Site_Area)>0,Landscape_Area/Site_Area,"")', "calc", FMT_PCT, name="WC1_LandPct")
    sh.kv("Credits applicable?", '=IF(NOT(ISNUMBER(WC1_LandPct)),"Enter data",IF(WC1_LandPct>=GV_WC1_LAND,"Yes","No – less than 10% of site landscaped"))', "calc", name="WC1_App")
    sh.section("3. WC CR1 – Landscape Design")
    sh.kv("Turf area (Project Inputs)", "=Sum_Turf", "calc", FMT_AREA)
    sh.kv("Turf share of landscaped area", '=IF(N(Landscape_Area)>0,Sum_Turf/Landscape_Area,"")', "res", FMT_PCT, name="WC1_TurfPct")
    nat = sh.kv("Area with drought-tolerant / native / adaptive species", None, "in", FMT_AREA)
    sh.kv("Native share of landscaped area", '=IF(N(Landscape_Area)>0,N(%s)/Landscape_Area,"")' % nat, "res", FMT_PCT, name="WC1_NatPct")
    slo = sh.kv("Steepest turf slope", None, "in", FMT_PCT)
    sh.kv("Turf point", '=IF(AND(WC1_App="Yes",ISNUMBER(WC1_TurfPct),WC1_TurfPct<=GV_WC1_TURF,N(%s)<=GV_WC1_SLOPE),1,0)' % slo, "calc", "0", name="WC1_P1")
    sh.kv("Native species point", '=IF(AND(WC1_App="Yes",ISNUMBER(WC1_NatPct),WC1_NatPct>=GV_WC1_NATIVE),1,0)', "calc", "0", name="WC1_P2")
    sh.kv("Exemplary performance eligible?", '=IF(AND(N(Sum_Turf)=0,N(WC1_NatPct)>=GV_WC1_EX),"Yes","No")', "calc", name="Ex_WC1")
    result(sh, "WC_1", pts="=WC1_P1+WC1_P2", maxpts=2, stat='=IF(N(Landscape_Area)=0,"Enter data",IF(WC1_App<>"Yes",WC1_App,IF(WC1_P1+WC1_P2>0,"Compliant","Not compliant")))', heading="Result – WC CR1")
    sh.section("4. WC CR2 – Management of Irrigation Systems")
    f, l = yn(sh, ["Central shut-off valve", "Soil moisture sensors", "Independent zones by plant type / water need", "Drip irrigation for at least 75% of planting beds",
                   "Time-based controller", "Pressure-regulating devices", "Other innovative measure (describe)"], "Feature", opts="L_YesNo")
    sh.kv("Features provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="WC2_N")
    result(sh, "WC_2", pts='=IF(AND(WC1_App="Yes",WC2_N>=GV_WC2_FEAT),1,0)', maxpts=1, stat='=IF(COUNTBLANK(%s)=ROWS(%s),"Enter data",IF(R_WC_2_PTS>0,"Compliant","Not compliant"))' % (rng(sh, f, l), rng(sh, f, l)), heading="Result – WC CR2")
    docs(sh, [
        ("CR1: landscape plan with turf and planting areas; species list marking native / adaptive / drought-tolerant species; turf slope details", "Both"),
        ("CR2: irrigation layout and specification of each feature; photographs and invoices", "Both"),
    ], "5. Documents to submit")
    return sh


def wc5():
    sh = new_credit("WC CR5", "WC Credit 5 – Wastewater Treatment and Reuse (5 points)", "Treatment (2 points) and reuse (3 points).", "WC")
    requirement(sh, [
        "Treatment (2 points): treat 100% of wastewater on site to CPCB / SPCB reuse standards. [V3.0]",
        "Reuse (3 points): treated wastewater meets at least 25% = 1, 50% = 2, 75% = 3 of total water needed for landscaping, flushing and cooling-tower make-up (water-cooled chillers). Landscape demand 6 L/m2/day for 300 days or justified. Treated and reused in-situ (a central plant serving the campus is allowed); captured rainwater can be counted; bore, wells and municipal water count as potable. Exemplary: at least 95%. [V3.0]",
    ])
    sh.section("2. Treatment")
    gen = sh.kv("Wastewater generated (kL/day)", None, "in", FMT_NUM, name="WC5_Gen", note="Typically 80-90% of total water supplied; show the basis.")
    cap = sh.kv("On-site treatment capacity (kL/day)", None, "in", FMT_NUM, name="WC5_Cap")
    std = sh.kv("Treated water meets CPCB / SPCB reuse standards?", None, "in", dv="L_YesNo")
    sh.kv("Share treated", '=IF(N(WC5_Gen)>0,MIN(1,N(WC5_Cap)/WC5_Gen),"")', "res", FMT_PCT, name="WC5_Share")
    sh.kv("Treatment points", '=IF(AND(ISNUMBER(WC5_Share),WC5_Share>=1,%s="Yes"),GV_WC5_TREAT_PTS,0)' % std, "calc", "0", name="WC5_P1")
    sh.section("3. Reuse")
    la = sh.kv("Landscape area irrigated (m2)", "=Landscape_Area", "in", FMT_AREA)
    lr = sh.kv("Landscape demand rate (L/m2/day)", "=GV_WC5_LAND_LPD", "in", FMT_NUM, note="6 L/m2/day by default; overwrite only with a justified figure.")
    sh.kv("Landscape demand (kL/day)", "=N(%s)*N(%s)/1000" % (la, lr), "calc", FMT_NUM, name="WC5_Land")
    sh.kv("Flushing demand (kL/day) – from WC MR2 & CR4", "=N(WC_Flush_KLD)", "calc", FMT_NUM, name="WC5_Flush")
    ct = sh.kv("Cooling-tower make-up (kL/day)", None, "in", FMT_NUM, name="WC5_CT")
    sh.kv("Total demand for these uses (kL/day)", "=WC5_Land+WC5_Flush+N(WC5_CT)", "res", FMT_NUM, name="WC5_Total")
    tw = sh.kv("Treated wastewater used for these uses (kL/day)", None, "in", FMT_NUM)
    rw = sh.kv("Captured rainwater used for these uses (kL/day)", None, "in", FMT_NUM)
    sh.kv("Reuse check: treated water used within plant capacity", '=IF(N(%s)=0,"N/A",IF(N(%s)<=N(WC5_Cap),"Meets","Check – more treated water used than the plant produces"))' % (tw, tw), "calc", name="WC5_TWChk")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Share of demand met by treated wastewater and rainwater", '=IF(WC5_Total>0,MIN(1,(N(%s)+N(%s))/WC5_Total),"")' % (tw, rw), "res", FMT_PCT, name="WC5_Reuse")
    sh.kv("Reuse points", "=" + ladder_pts("WC5_Reuse", "LAD_WC5_T", "LAD_WC5_P"), "calc", "0", name="WC5_P2")
    sh.kv("Exemplary performance eligible?", '=IF(N(WC5_Reuse)>=GV_WC5_EX,"Yes","No")', "calc", name="Ex_WC5")
    result(sh, "WC_5", pts="=WC5_P1+WC5_P2", maxpts=5, stat='=IF(NOT(ISNUMBER(WC5_Gen)),"Enter data",IF(WC5_P1+WC5_P2>0,"Compliant","Not compliant"))', heading="4. Result")
    docs(sh, [
        ("STP design basis, capacity and technology; treated water quality standards (CPCB / SPCB)", "Both"),
        ("Water balance showing treated water and rainwater used for landscaping, flushing and cooling-tower make-up; dual plumbing layout", "Both"),
        ("Treated water test reports; photographs of the plant and dual plumbing", "Certification"),
    ], "5. Documents to submit")
    return sh


def wc6():
    sh = new_credit("WC CR6", "WC Credit 6 – Water Metering (1 point owner-occupied, 2 points tenant-occupied)", "", "WC")
    requirement(sh, [
        "Building level (1 point): sub-meters for at least three of – municipal water; bore water; treated wastewater; landscape; flushing; cooling-tower make-up; other. [V3.0]",
        "Tenant level (1 point, tenant-occupied only): sub-metering of potable water (municipal / bore) and non-potable water (flushing) for each tenant. [V3.0]",
    ])
    f, l = yn(sh, ["Municipal water", "Bore water", "Treated wastewater", "Landscape water", "Flushing water", "Cooling-tower make-up", "Other (describe)"], "Building-level sub-meter", opts="L_YesNo")
    sh.kv("Building-level sub-meters provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="WC6_N")
    t = sh.kv("Tenant-level potable and flushing water meters for each tenant (tenant-occupied only)", None, "in", dv="L_YesNoNA")
    result(sh, "WC_6", pts='=IF(WC6_N>=GV_WC6_BLD,1,0)+IF(AND(Is_Tenant=1,%s="Yes"),1,0)' % t, maxpts=2,
           stat='=IF(COUNTBLANK(%s)=ROWS(%s),"Enter data",IF(R_WC_6_PTS>0,"Compliant","Not compliant"))' % (rng(sh, f, l), rng(sh, f, l)), heading="Result")
    docs(sh, [("Water metering layout and schematic; meter specifications; photographs", "Both")], "Documents to submit")
    return sh
