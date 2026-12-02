"""NB V4 stage 4: Water Conservation credit tabs."""
from common import *
import lib
from lib import *

N_FX = 40
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def wc_rwh():
    sh = new_credit("WC MR1 & CR2", "WC Mandatory Requirement 1 and Credit 2 – Rainwater Harvesting, Roof and Non-roof (4 points)",
                    "One-day rainfall run-off from roof and non-roof areas against the harvesting capacity provided. Run-off comes from the surface schedule on 'Project Inputs'.", "WC")
    requirement(sh, [
        "Mandatory, Case A: capture at least the one-day rainfall run-off from roof and non-roof areas. One-day rainfall = 9% (peak-month rainfall up to 250 mm), 7.5% (251-350), 6% (351-500), 4.5% (501-700) or 3% (701 and above) of the average peak-month rainfall. [V4.0]",
        "Mandatory, Case B (high ground water): where the Central / State Ground Water Board does not recommend artificial recharge, or the water table is shallower than 8 m, provide justification for not implementing rainwater harvesting. [V4.0]",
        "Credit 2 (up to 4 points): Option 1 captures roof and non-roof run-off, Option 2 (high ground water) captures roof run-off. 2 points at 12 / 10 / 8 / 6 / 4%, 3 points at 15 / 12.5 / 10 / 7.5 / 5%, 4 points at 18 / 15 / 12 / 9 / 6% by rainfall band. The guide prints no 1-point column. [V4.0]",
        "Average peak-month rainfall: average of the peak month of at least the last 5 years. Source: IMD CRIS, Rainfall Statistics, District-wise rainfall. Run-off = area x run-off coefficient x rainfall. Percolation: infiltration rates or a third-party percolation report. Filtering media before tanks, water bodies or storm drains. [V4.0]",
        "Exemplary performance (Innovation credit): capture 21 / 17.5 / 14 / 10.5 / 7% by band (Case A roof and non-roof; Case B roof only). [V4.0]",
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
    sh.kv("Case / option", "Case A / Option 1 – roof and non-roof", "in", dv='"Case A / Option 1 – roof and non-roof,Case B / Option 2 – high ground water (roof only)"', name="RWH_Case", span=4)
    sh.kv("Run-off area, roof and non-roof (area x coefficient, m2)", "=SUM(SF_RUNOFF)", "calc", FMT_AREA, name="RWH_RA_All")
    sh.kv("Run-off area, roof only (area x coefficient, m2)", '=SUMIFS(SF_RUNOFF,SF_CAT,"Roof")+SUMIFS(SF_RUNOFF,SF_CAT,"Green roof")', "calc", FMT_AREA, name="RWH_RA_Roof")
    sh.kv("Run-off area used", '=IF(LEFT(RWH_Case,6)="Case A",RWH_RA_All,RWH_RA_Roof)', "res", FMT_AREA, name="RWH_RA")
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
    sh.kv("Credit 2 band: 2 points need", '=IF(ISNUMBER(RWH_Avg),INDEX(RWH_P2,MATCH(RWH_Avg,RWH_T,1)),"")', "calc", "0.0%")
    sh.kv("Credit 2 band: 3 points need", '=IF(ISNUMBER(RWH_Avg),INDEX(RWH_P3,MATCH(RWH_Avg,RWH_T,1)),"")', "calc", "0.0%")
    sh.kv("Credit 2 band: 4 points need", '=IF(ISNUMBER(RWH_Avg),INDEX(RWH_P4,MATCH(RWH_Avg,RWH_T,1)),"")', "calc", "0.0%")
    p2, p3, p4 = ["C%d" % (sh.r - 3 + i) for i in range(3)]
    pts = sh.kv("Credit 2 points", '=IF(NOT(ISNUMBER(RWH_Ach)),0,IF(RWH_Ach>=%s,4,IF(RWH_Ach>=%s,3,IF(RWH_Ach>=%s,2,0))))' % (p4, p3, p2), "calc", "0", name="RWH_Pts")
    sh.kv("Exemplary performance eligible?", '=IF(AND(ISNUMBER(RWH_Ach),ISNUMBER(RWH_Avg)),IF(RWH_Ach>=INDEX(RWH_EX,MATCH(RWH_Avg,RWH_T,1)),"Yes","No"),"")', "calc", name="Ex_WC2")
    sh.sub("2.5 Case B justification and design checks")
    f3, l3 = yn(sh, ["Ground water table shallower than 8 m, or Central / State Ground Water Board does not recommend recharge (notification or hydrology report attached) – Case B only",
                     "Filtering media provided before water enters tanks, water bodies or storm drains", "Run-off calculated using the NBC 2016 Part 11 Section 7.2 approach"], "Check")
    mr = ('IF(LEFT(RWH_Case,6)="Case B",IF(C%d="Yes","Compliant","Not compliant"),IF(NOT(ISNUMBER(RWH_Req)),"Enter data",IF(AND(RWH_Prov>=RWH_Req,C%d="Yes"),"Compliant","Not compliant")))') % (f3, f3 + 1)
    result(sh, "WC_MR1", mr=mr, heading="3. Result – WC MR1")
    result(sh, "WC_2", pts="=RWH_Pts", maxpts=4, stat='=IF(NOT(ISNUMBER(RWH_Ach)),"Enter data",IF(RWH_Pts>0,"Compliant","Not compliant"))', heading="4. Result – WC CR2")
    docs(sh, [
        ("Narrative; tentative run-off calculation for roof and non-roof (this tab); conceptual storm-water layout showing ponds, pits and tanks; plan and section with dimensions", "Precert"),
        ("Percolation: project-specific soil / hydro-geological test report signed and stamped by a third party (if percolation rate is used); filtration media and void ratio for pits", "Both"),
        ("Case B: third-party approved hydrology report of the water table at different locations, or Ground Water Board notification", "Both"),
        ("Geotagged photographs during and after construction of the harvesting system", "Certification"),
    ], "5. Documents to submit")
    return sh


def wc_fixtures():
    sh = new_credit("WC MR2 & CR3", "WC Mandatory Requirement 2 and Credit 3 – Water Efficient Plumbing Fixtures (5 points)",
                    "FTE-based daily water use of the proposed fixtures against the MR2 baseline (mandatory) and the CR3 enhanced rates (points).", "WC")
    requirement(sh, [
        "MR2: aggregate annual water consumption of the plumbing fixtures must not exceed the baseline. GreenPro-certified fixtures (or those certified by a third-party agency approved by IGBC) may be used to show compliance. [V4.0]",
        "CR3: fixtures with flow rates below the enhanced criteria in aggregate. Points for savings: 15% = 1, 20% = 2, 25% = 3, 30% = 4, 35% = 5 ('less than enhanced rates', individually or in aggregate). Exemplary performance: 40% below the baseline. [V4.0]",
        "Occupancy: FTE (8 hours a day) including visitors, 50% male and 50% female by default. Faucets in restrooms and canteen count; faucets for dishwashers and clothes washing do not. Rain showers count under showerhead. Showerhead use is 1 per occupant for residential-type space (hostel, service apartment). [V4.0]",
        "Flow rates at 4.1 bar. If only a 3 bar cutsheet exists, submit the supplementary calculation Q2 = Q1 x sqrt(P2/P1). Treated wastewater and captured rainwater are not counted in savings. [V4.0]",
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
    sh.note_row("Pressure conversion applies to flow fixtures only. Leave the test pressure blank if the cutsheet is already at the design pressure. Flush volumes are not converted. Showerheads in CR3 use GV_WC3_SHOWER_P (set to 4.1 bar to match the printed table; the guide's note says 5.5 bar).")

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
    f3, l3 = grid(sh, ["Fixture", "Daily uses (all FTE)", "MR2 baseline", "CR3 enhanced", "Proposed"], 7, [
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
    sh.kv("CR3 enhanced daily use (kL/day)", "=E%d/1000" % tr, "calc", FMT_NUM, name="WC2_Enh_KLD")
    sh.kv("Proposed daily use (kL/day)", "=F%d/1000" % tr, "calc", FMT_NUM, name="WC2_Prop_KLD")
    sh.kv("Savings against MR2 baseline", '=IF(D%d>0,1-F%d/D%d,"")' % (tr, tr, tr), "res", FMT_PCT, name="WC2_SavBase")
    sh.kv("Savings against CR3 enhanced rates", '=IF(E%d>0,1-F%d/E%d,"")' % (tr, tr, tr), "res", FMT_PCT, name="WC2_SavEnh")
    sh.kv("Flushing demand in proposed case (kL/day)", "=(F%d+F%d+F%d)/1000" % (f3, f3 + 1, f3 + 2), "calc", FMT_NUM, name="WC_Flush_KLD", note="WC and urinal use; read by WC CR6.")
    sh.kv("Data check", '=IF(N(FTE_Total)=0,"Enter data – fill FTE occupants on Project Inputs",IF(OR(C%d=0,AND(C%d=0,SUMIFS(WF_QTY,WF_CAT,"WC - single flush")=0)),"Check – WC full-flush and half-flush rows needed","OK"))' % (f2, f2 + 1), "calc", name="WC2_Check")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.sub("2.3 Compliance routes and basis")
    gp = sh.kv("All plumbing fixtures are GreenPro (or IGBC-approved third-party) certified?", None, "in", dv="L_YesNo", key="wc2_gp", note="Attach certificates.")
    bs = sh.kv("Basis for CR3 points", "Enhanced rates (as printed)", "in", dv='"Enhanced rates (as printed),MR2 baseline"', name="WC3_Basis",
               note="The CR3 table header says 'less than enhanced rates'; the compliance text says 'less than the baseline criteria'. Open point – see Guideline Log.")
    sh.kv("Savings used for CR3 points", '=IF(WC3_Basis="MR2 baseline",WC2_SavBase,WC2_SavEnh)', "res", FMT_PCT, name="WC3_Sav")
    sh.kv("Exemplary performance eligible? (40% below baseline)", '=IF(ISNUMBER(WC2_SavBase),IF(WC2_SavBase>=0.4,"Yes","No"),"")', "calc", name="Ex_WC3")
    result(sh, "WC_MR2", mr='IF(%s="Yes","Compliant",IF(NOT(ISNUMBER(WC2_SavBase)),"Enter data",IF(WC2_SavBase>=0,"Compliant","Not compliant")))' % gp, heading="3. Result – WC MR2")
    ptsf = "=" + ladder_pts("WC3_Sav", "LAD_WC3_T", "LAD_WC3_P")
    result(sh, "WC_3", pts=ptsf, maxpts=5, stat='=IF(NOT(ISNUMBER(WC3_Sav)),"Enter data",IF(%s>0,"Compliant","Not compliant"))' % ptsf[1:], heading="4. Result – WC CR3")
    docs(sh, [
        ("List of fixtures with make, model and flow rates; FTE occupancy calculation by typology (offices, shops, service apartments separately); water-use reduction calculation (this tab)", "Both"),
        ("Manufacturer cut-sheets or letters showing flow at the design pressure (precertification may use 3 bar; certification needs project-specific letters at 4.1 bar and the conversion calculation)", "Both"),
        ("Owner declaration of flow rates; tenant-scope fixtures: draft or signed lease agreement specifying flow rates", "Precert"),
        ("Purchase invoices and photographs of installed fixtures", "Certification"),
    ], "5. Documents to submit")
    return sh


def wc1():
    sh = new_credit("WC CR1", "WC Credit 1 – Water Use Reduction for Construction (1 point)",
                    "Potable-water reduction of at least 10% in concrete mixing, plastering and curing against national / international practice.", "WC")
    requirement(sh, [
        "Reduce potable water used for construction (concrete mixing, plastering, curing) by at least 10% against national or international practice, using treated wastewater, admixtures and curing compounds, or other measures. [V4.0]",
        "Treated water must meet IS 456:2000 Table 1 limits or CPCB / SPCB norms. Treated water from other sites or authorities by piped connection is allowed. Gunny bags and ponding are conventional practice and do not count. No exemplary performance. [V4.0]",
    ])
    sh.section("2. Calculation (kilolitres over the construction period)")
    b = sh.kv("Baseline potable water for mixing, plastering and curing (kL)", None, "in", FMT_NUM, name="WC1C_Base", note="Conventional practice quantity from the BOQ and standard water-cement ratios.")
    t = sh.kv("Reduction from treated wastewater used in place of potable water (kL)", None, "in", FMT_NUM)
    a = sh.kv("Reduction from admixtures (kL)", None, "in", FMT_NUM)
    c = sh.kv("Reduction from curing compounds (kL)", None, "in", FMT_NUM)
    o = sh.kv("Reduction from other measures (kL)", None, "in", FMT_NUM)
    sh.kv("Total reduction (kL)", "=N(%s)+N(%s)+N(%s)+N(%s)" % (t, a, c, o), "calc", FMT_NUM)
    tot = "C%d" % (sh.r - 1)
    pct = sh.kv("Reduction in potable water", '=IF(N(%s)>0,%s/%s,"")' % (b, tot, b), "res", FMT_PCT, name="WC1C_Pct")
    q = sh.kv("Treated water meets IS 456:2000 Table 1 or CPCB / SPCB limits? (N/A if none used)", None, "in", dv="L_YesNoNA")
    p = '=IF(ISNUMBER(%s),IF(AND(%s>=GV_WC1_PCT,%s<>"No"),1,0),0)' % (pct, pct, q)
    result(sh, "WC_1", pts=p, maxpts=1, stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=GV_WC1_PCT,IF(%s="No","Not compliant","Compliant"),"Not compliant"))' % (pct, pct, q))
    docs(sh, [
        ("Narrative on potable-water reduction measures in construction (conventional practices excluded)", "Both"),
        ("Calculation of percentage reduction through treated wastewater, admixtures and curing compounds (this tab)", "Both"),
        ("Source and quality of treated water with test results; SLD or gate passes if supplied from elsewhere", "Both"),
        ("Brochures, test reports and invoices for admixtures and curing compounds with areas of application; owner declaration", "Both"),
    ], "3. Documents to submit")
    return sh


def wc4():
    sh = new_credit("WC CR4", "WC Credit 4 – Irrigation Water Reduction (2 points)",
                    "Landscape irrigation demand against a base case with flood irrigation (efficiency 0.65) and lawn plant factor (0.85).", "WC")
    requirement(sh, [
        "Proposed water = monthly evapotranspiration (ET) rate x landscape area x plant factor / irrigation efficiency. Savings against the base case: 20% = 1 point, 30% = 2 points. [V4.0]",
        "Base case: efficiency 0.65 and plant factor 0.85 (lawn) for all species. Landscape area is the same in base and proposed case. ET rates from indiawris.gov.in. Plant factors (FAO) and system efficiencies are on 'Guideline Values' (section 4g). [V4.0]",
        "Exemplary performance: more than 40% potable-water saving. [V4.0]",
    ])
    sh.section("2. Evapotranspiration (mm per month, from indiawris.gov.in for the project location)")
    sh.header(["Month"] + MONTHS[:6])
    f = sh.r
    sh.cell("B%d" % f, "ET (mm)", border=True, bold=True)
    for i in range(6):
        sh.cell("%s%d" % ("CDEFGH"[i], f), None, "in", FMT_NUM, align="center")
    sh.r += 1
    sh.header(["Month"] + MONTHS[6:])
    f2 = sh.r
    sh.cell("B%d" % f2, "ET (mm)", border=True, bold=True)
    for i in range(6):
        sh.cell("%s%d" % ("CDEFGH"[i], f2), None, "in", FMT_NUM, align="center")
    sh.r += 1
    sh.kv("Annual ET (mm)", "=SUM(C%d:H%d)+SUM(C%d:H%d)" % (f, f, f2, f2), "calc", FMT_NUM, name="ET_Annual")
    sh.section("3. Landscape schedule")
    sh.text(["One row per planting zone. Choose the plant type and irrigation system from the lists; for 'Other' enter your own factor in the override columns (source required)."], bullet=False, italic=True)
    f3, l3 = grid(sh, ["Planting zone", "Plant type", "Irrigation system", "Area (m2)", "Plant factor override", "Efficiency override", "Plant factor used", "Efficiency used", "Proposed demand (kL/yr)", "Base demand (kL/yr)"], 12, [
        dict(kind="in"), dict(kind="in", dv="PF_NAME"), dict(kind="in", dv="EFF_NAME"), dict(kind="in", fmt=FMT_AREA), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM),
        dict(kind="calc", fmt="0.00", v=lambda r, i: '=IF(C%d="","",IF(ISNUMBER(F%d),F%d,IFERROR(1/(1/INDEX(PF_VAL,MATCH(C%d,PF_NAME,0))),"")))' % (r, r, r, r)),
        dict(kind="calc", fmt="0.00", v=lambda r, i: '=IF(D%d="","",IF(ISNUMBER(G%d),G%d,IFERROR(1/(1/INDEX(EFF_VAL,MATCH(D%d,EFF_NAME,0))),"")))' % (r, r, r, r)),
        dict(kind="calc", fmt="#,##0.0;-#,##0.0;", v=lambda r, i: '=IF(AND(ISNUMBER(E%d),ISNUMBER(H%d),ISNUMBER(I%d),N(I%d)>0),ET_Annual/1000*E%d*H%d/I%d,0)' % (r, r, r, r, r, r, r)),
        dict(kind="calc", fmt="#,##0.0;-#,##0.0;", v=lambda r, i: '=IF(ISNUMBER(E%d),ET_Annual/1000*E%d*GV_WC4_BASE_PF/GV_WC4_BASE_EFF,0)' % (r, r)),
    ], height=47)
    area = sh.kv("Landscape area in this table (m2)", "=SUM(%s)" % colrng(sh, f3, l3, "E"), "calc", FMT_AREA, name="WC4_Area")
    sh.kv("Landscape area on Project Inputs (m2)", "=Landscape_Area", "calc", FMT_AREA)
    sh.kv("Area check", '=IF(N(WC4_Area)=0,"Enter data",IF(ABS(WC4_Area-Landscape_Area)<=0.02*MAX(Landscape_Area,1),"Meets (within 2%)","Check – landscape table differs from Project Inputs"))', "calc")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Rows with an area but a missing plant factor or efficiency", "=SUMPRODUCT((%s>0)*(((%s=\"\")+(%s=\"\"))>0))" % (colrng(sh, f3, l3, "E"), colrng(sh, f3, l3, "H"), colrng(sh, f3, l3, "I")), "calc", "0", name="WC4_Missing")
    prop = sh.kv("Proposed irrigation demand (kL/yr)", "=SUM(%s)" % colrng(sh, f3, l3, "J"), "calc", FMT_INT, name="WC4_Prop")
    base = sh.kv("Base-case irrigation demand (kL/yr)", "=SUM(%s)" % colrng(sh, f3, l3, "K"), "calc", FMT_INT, name="WC4_Base")
    np_ = sh.kv("Irrigation demand met by treated wastewater / rainwater (kL/yr)", None, "in", FMT_INT, name="WC4_NonPot", note="Used only for the potable saving used for exemplary performance.")
    sav = sh.kv("Irrigation water savings against base case", '=IF(AND(N(WC4_Base)>0,WC4_Missing=0),1-WC4_Prop/WC4_Base,"")', "res", FMT_PCT, name="WC4_Sav")
    sh.kv("Potable-water saving (after non-potable supply)", '=IF(N(WC4_Base)>0,1-MAX(0,WC4_Prop-N(WC4_NonPot))/WC4_Base,"")', "calc", FMT_PCT, name="WC4_PotSav")
    sh.kv("Exemplary performance eligible? (potable saving above 40%)", '=IF(ISNUMBER(WC4_PotSav),IF(WC4_PotSav>GV_WC4_EX,"Yes","No"),"")', "calc", name="Ex_WC4")
    ptsf = "=" + ladder_pts("WC4_Sav", "LAD_WC4_T", "LAD_WC4_P")
    result(sh, "WC_4", pts=ptsf, maxpts=2, stat='=IF(NOT(ISNUMBER(WC4_Sav)),"Enter data",IF(%s>0,"Compliant","Not compliant"))' % ptsf[1:], heading="4. Result")
    docs(sh, [
        ("Narrative; calculation of percentage irrigation savings (this tab); ET snapshot from indiawris.gov.in", "Both"),
        ("Landscape plan with irrigation systems (shut-off valve, soil moisture sensors, drip, pressure regulator); owner declaration", "Both"),
        ("Geotagged photographs of installed irrigation systems", "Certification"),
    ], "5. Documents to submit")
    return sh


def wc56():
    sh = new_credit("WC CR5-6", "WC Credit 5 – Wastewater Treatment (2 points) and Credit 6 – Alternate Water Use (4 points)",
                    "Credit 5 checks on-site treatment and in-situ reuse. Credit 6 computes the water performance ratio and the net-zero-water roadmap.", "WC")
    requirement(sh, [
        "CR5: treat 100% of wastewater (grey + black) on site to CPCB / SPCB reuse standards and reuse it in situ = 2 points. If the authority requires a central plant, reuse treated water from that plant. Exemplary performance: black and grey water treated separately. [V4.0]",
        "CR6 Option 1 (up to 3 points): alternate water for at least 25% of total water consumption (domestic, irrigation, cooling-tower and DG make-up) = 1, at least 35% = 2, at least 50% = 3. Water performance ratio = alternate water / total water. "
        "Alternate water: captive rainwater, condensate, purchased or in-situ treated wastewater. Bore, well and municipal supply are potable. Rainwater used for handwash must pass through a water treatment plant. [V4.0]",
        "CR6 Option 2 (1 point): roadmap towards net-zero water: water audit at least once in 3 years, demand reduction, wastewater treatment and alternate water, metering and monitoring, offset or replenishment. Exemplary performance: ratio of at least 65% (the ID exemplary list prints 70%). [V4.0]",
    ], "1. Guideline requirements")
    sh.section("2. WC CR5 – wastewater treatment")
    sh.kv("Wastewater from fixture use, WC MR2 & CR3 (kL/day)", "=N(WC2_Prop_KLD)", "calc", FMT_NUM)
    go = sh.kv("Override: wastewater generated per STP design basis (kL/day)", None, "in", FMT_NUM, name="WC5_GenOvr",
               note="Leave blank to use the fixture-based figure. Enter the STP design inflow if it includes kitchen, laundry or other streams.")
    g = sh.kv("Wastewater generated – grey + black used (kL/day)", "=IF(ISNUMBER(WC5_GenOvr),WC5_GenOvr,N(WC2_Prop_KLD))", "res", FMT_NUM, name="WC5_Gen")
    c = sh.kv("On-site treatment capacity (kL/day)", None, "in", FMT_NUM, name="WC5_Cap")
    sh.kv("Share of wastewater treated on site", '=IF(N(WC5_Gen)>0,MIN(1,N(WC5_Cap)/WC5_Gen),"")', "res", FMT_PCT, name="WC5_Share")
    f, l = yn(sh, ["Treated to CPCB / SPCB reuse standards", "Treated water reused in situ (or central-plant water reused if the authority requires a central plant)", "Plan of treatment plant and declaration of capacity"], "Requirement")
    sh.kv("Exemplary: black and grey water treated separately?", None, "in", dv="L_YesNo", name="Ex_WC5")
    st = ('IF(NOT(ISNUMBER(WC5_Share)),"Enter data",IF(AND(WC5_Share>=GV_WC5_PCT,COUNTIF(C%d:C%d,"Yes")=%d),"Compliant","Not compliant"))') % (f, l, l - f + 1)
    result(sh, "WC_5", pts='=IF(%s="Compliant",2,0)' % st, maxpts=2, stat="=" + st, heading="Result – WC CR5")
    sh.section("3. WC CR6 – alternate water use (kL/day)")
    sh.text(["Demand is pulled from the fixture calculation (WC MR2 & CR3) and irrigation (WC CR4); enter an override only where the design basis differs. Alternate supply cannot exceed the demand of that use."], bullet=False, italic=True)
    uses = [("Domestic – flushing", "=N(WC_Flush_KLD)"), ("Domestic – handwash, cooking, drinking, showers", "=MAX(0,N(WC2_Prop_KLD)-N(WC_Flush_KLD))"), ("Pool and fountains", None),
            ("Irrigation", "=N(WC4_Prop)/365"), ("Cooling-tower make-up", None), ("DG make-up", None), ("Other", None)]
    f2, l2 = grid(sh, ["End use", "Linked demand", "Override demand", "Demand used", "Rainwater (captive)", "Treated wastewater (in-situ)", "Purchased treated wastewater", "AC condensate", "Alternate supplied", "Potable"], len(uses), [
        dict(kind="label", v=lambda r, i: uses[i][0]),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: uses[i][1]),
        dict(kind="in", fmt=FMT_NUM),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: "=IF(ISNUMBER(D%d),D%d,N(C%d))" % (r, r, r)),
        dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt=FMT_NUM),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: "=MIN(E%d,SUM(F%d:I%d))" % (r, r, r)),
        dict(kind="calc", fmt="#,##0.00;-#,##0.00;", v=lambda r, i: "=E%d-J%d" % (r, r)),
    ], height=47)
    sh.ws.column_dimensions["J"].width = 14
    sh.ws.column_dimensions["K"].width = 14
    sh.kv("Total water consumption (kL/day)", "=SUM(%s)" % colrng(sh, f2, l2, "E"), "calc", FMT_NUM, name="WC6_Total")
    sh.kv("Alternate water consumption (kL/day)", "=SUM(%s)" % colrng(sh, f2, l2, "J"), "calc", FMT_NUM, name="WC6_Alt")
    sh.kv("In-situ treated wastewater used (kL/day)", "=SUM(%s)" % colrng(sh, f2, l2, "G"), "calc", FMT_NUM, name="WC6_TWUsed")
    sh.kv("Treated wastewater available from the on-site plant (kL/day)", "=MIN(N(WC5_Gen),N(WC5_Cap))", "calc", FMT_NUM, name="WC6_TWAvail")
    sh.kv("Treated-water balance check", '=IF(WC6_TWUsed=0,"N/A",IF(WC6_TWUsed<=WC6_TWAvail,"Meets","Check – more treated water used than the plant can supply"))', "calc", name="WC6_TWChk")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Water performance ratio", '=IF(N(WC6_Total)>0,WC6_Alt/WC6_Total,"")', "res", FMT_PCT, name="WC6_Ratio")
    sh.kv("Option 1 points", "=" + ladder_pts("WC6_Ratio", "LAD_WC6_T", "LAD_WC6_P"), "calc", "0", name="WC6_P1")
    sh.sub("Option 2 – net-zero-water roadmap")
    f3, l3 = yn(sh, ["Water audit at least once in 3 years", "Demand reduction measures", "Wastewater treatment and alternate water use", "Metering and monitoring", "Offset / replenishment measures",
                     "Roadmap signed and stamped on project letterhead"], "Roadmap element")
    sh.kv("Option 2 point", '=IF(COUNTIF(C%d:C%d,"Yes")=%d,1,0)' % (f3, l3, l3 - f3 + 1), "calc", "0", name="WC6_P2")
    sh.kv("Exemplary performance eligible? (ratio 65% or more)", '=IF(ISNUMBER(WC6_Ratio),IF(WC6_Ratio>=GV_WC6_EX,"Yes","No"),"")', "calc", name="Ex_WC6")
    result(sh, "WC_6", pts="=MIN(4,WC6_P1+WC6_P2)", maxpts=4, stat='=IF(AND(NOT(ISNUMBER(WC6_Ratio)),WC6_P2=0),"Enter data",IF(WC6_P1+WC6_P2>0,"Compliant","Not compliant"))', heading="Result – WC CR6")
    docs(sh, [
        ("CR5: narrative with treated-water quality standards; common treatment facility details if wastewater is diverted; site plan showing the plant; declaration of capacity", "Both"),
        ("CR5: technical data sheet, purchase invoice or commissioning report, photographs of the plant", "Certification"),
        ("CR6: calculation of water requirement for domestic, irrigation, cooling tower and DG make-up; daily and annual water balance including wastewater reuse; plumbing schematic for treated-water reuse; owner declaration", "Both"),
        ("CR6 Option 2: net-zero-water roadmap signed and stamped on letterhead", "Both"),
        ("CR6: photographs of treated-water plumbing lines", "Certification"),
    ], "4. Documents to submit")
    return sh


def wc7():
    sh = new_credit("WC CR7", "WC Credit 7 – Water Metering and Management (2 points)",
                    "Option 1 sub-metering (1 point) or Option 2 smart metering with automated management (up to 2 points).", "WC")
    requirement(sh, [
        "Option 1 (1 point): sub-metering for at least 3 of: municipal supply, bore water, input to STP, irrigation, flushing, cooling-tower make-up, stored rainwater, other major use. [V4.0]",
        "Option 2 (2 points): at least 4 smart / IoT meters integrated with a smart water management system. Smart monitoring (1 point): digital flow meters, tank-level sensors, dashboard, data logging. Automated management (1 point): pump automation by tank level, valve automation (zone control), overflow prevention. [V4.0]",
        "Commit to provide annual building water-consumption data to IGBC; metering at building level. Tenant-level metering counts only for tenant-occupied buildings. No exemplary performance. [V4.0]",
    ])
    sh.section("2. Option 1 – sub-metering")
    f, l = yn(sh, ["Municipal supply", "Bore / well water", "Input to STP", "Irrigation", "Flushing", "Cooling-tower make-up", "Stored rainwater", "Other major use"], "Sub-meter provided on")
    p1 = sh.kv("Option 1 point", '=IF(COUNTIF(C%d:C%d,"Yes")>=GV_WC7_OPT1,1,0)' % (f, l), "calc", "0", name="WC7_P1")
    sh.section("3. Option 2 – smart metering and management")
    sm = sh.kv("Number of smart / IoT meters integrated with the water management system", None, "in", FMT_INT)
    sh.sub("Smart monitoring")
    f2, l2 = yn(sh, ["Digital flow meters", "Tank-level sensors", "Dashboard", "Data logging"], "Feature")
    sh.sub("Automated management")
    f3, l3 = yn(sh, ["Pump automation by tank level", "Valve automation (zone control)", "Overflow prevention"], "Feature")
    sh.kv("Smart monitoring point", '=IF(AND(N(%s)>=GV_WC7_OPT2,COUNTIF(C%d:C%d,"Yes")=%d),1,0)' % (sm, f2, l2, l2 - f2 + 1), "calc", "0", name="WC7_PM")
    sh.kv("Automated management point", '=IF(AND(N(%s)>=GV_WC7_OPT2,COUNTIF(C%d:C%d,"Yes")=%d),1,0)' % (sm, f3, l3, l3 - f3 + 1), "calc", "0", name="WC7_PA")
    cm = sh.kv("Commitment to provide annual water-consumption data to IGBC?", None, "in", dv="L_YesNo")
    result(sh, "WC_7", pts='=IF(%s="Yes",MAX(WC7_P1,WC7_PM+WC7_PA),0)' % cm, maxpts=2,
           stat='=IF(%s="","Enter data",IF(AND(%s="Yes",MAX(WC7_P1,WC7_PM+WC7_PA)>0),"Compliant","Not compliant"))' % (cm, cm))
    docs(sh, [
        ("Option 1: narrative of building / tenant-level meters; owner declaration; SLD; meter cut-sheets", "Both"),
        ("Option 2: narrative of the water management system; cut-sheets; owner declaration", "Both"),
        ("Photographs of installed meters and the dashboard", "Certification"),
    ], "4. Documents to submit")
    return sh
