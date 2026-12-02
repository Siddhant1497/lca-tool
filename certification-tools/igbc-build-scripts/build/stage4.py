"""Stage 4: Water Conservation credit tabs."""
from common import *
import lib
from lib import *

N_FX = 40


def wc1():
    sh = new_credit("WC MR1 & CR1", "WC Mandatory Requirement 1 and Credit 1 – Water Efficient Plumbing Fixtures (6 points)",
                    "Flow and flush savings against the UPCI baseline, residential and (for mixed-use) commercial together. Daily uses and baselines are on 'Guideline Values' (section 8).", "WC")
    sh.ws.column_dimensions["D"].width = 36
    sh.ws.column_dimensions["G"].width = 17
    requirement(sh, [
        "Mandatory: GreenPro ecolabelled fixtures, or fixtures with flow rates at least 5% below the UPCI baseline. Credit: savings of 10% = 1 point, 15% = 2, 20% = 3, 25% = 4, 30% = 5, 35% = 6. [Base]",
        "Baseline flow rates are at a design pressure of 4 bar. If a cutsheet is at 3 bar, submit it with the supplementary calculation Q2 = Q1 x sqrt(P2/P1). Flow regulators are acceptable, but the flow rate must be shown at 4 bar and is verified at the site audit. [1st Addendum; Clarification Nov 2025]",
        "Occupancy: two persons for each of the first two bedrooms and one person for each additional bedroom. Rain showers count; bath tubs may be excluded. Treated STP water is not counted. [Base]",
        "Mixed-use: calculate occupancy and water use separately for residential and commercial, then evaluate overall savings. Commercial uses are per full-time-equivalent (FTE) occupant. [Mixed-use Addendum Jun 2025]",
        "Core & Shell residential: show the mandatory requirement through a sale-deed clause on water-efficient fixtures, plus common-area fixtures meeting the baseline. [Base]",
        "Exemplary performance: water consumption 40% below baseline. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    sh.sub("2.1 Proposed fixture schedule")
    sh.text(["One row per fixture model. A dual-flush WC needs two rows (full flush and reduced flush) with the same quantity. A single-flush WC is one row with category 'WC - single flush'."], bullet=False, italic=True)
    sh.header(["Make and model", "Use area", "Fixture category", "Quantity", "Cutsheet flow (L/min) or flush (L)", "Cutsheet test pressure (bar)", "Value at 4 bar", "Quantity x value"])
    f = sh.r
    for i in range(N_FX):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.cell("D%d" % r, None, "in")
        sh.cell("E%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("F%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("G%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("H%d" % r, '=IF(OR(D%d="",NOT(ISNUMBER(F%d))),"",IF(OR(LEFT(D%d,2)="WC",D%d="Urinal"),F%d,F%d*SQRT(GV_DESIGN_PRESSURE/IF(N(G%d)>0,G%d,GV_DESIGN_PRESSURE))))' % (r, r, r, r, r, r, r, r), "calc", "0.000", align="center")
        sh.cell("I%d" % r, '=IF(AND(ISNUMBER(E%d),ISNUMBER(H%d)),E%d*H%d,0)' % (r, r, r, r), "calc", "#,##0.00;-#,##0.00;", align="center")
        sh.r += 1
    l = sh.r - 1
    sh.dv_list("C%d:C%d" % (f, l), "L_FixtureArea")
    sh.dv_list("D%d:D%d" % (f, l), "L_FixtureCat")
    add_name("WF_AREA", sh.title, "C%d:C%d" % (f, l))
    add_name("WF_CAT", sh.title, "D%d:D%d" % (f, l))
    add_name("WF_QTY", sh.title, "E%d:E%d" % (f, l))
    add_name("WF_QV", sh.title, "I%d:I%d" % (f, l))
    REG["wf_rows"] = (f, l)
    sh.note_row("Pressure conversion applies to flow fixtures only (taps, health faucet, kitchen sink, shower). Leave the test pressure blank if the cutsheet is already at 4 bar. Flush volumes are not pressure-converted.")

    sh.blank()
    sh.sub("2.2 Proposed average value per fixture type (weighted by quantity)")
    cats = {1: ["WC - full flush", "WC - single flush"], 2: ["WC - reduced flush", "WC - single flush"], 3: ["Health faucet / bidet / hand-held spray"],
            4: ["Faucet / tap"], 5: ["Kitchen sink tap"], 6: ["Showerhead / hand-held spray"], 7: ["Urinal"]}
    sh.header(["Fixture", "Baseline value", "Residential qty", "Residential proposed average", "Commercial qty", "Commercial proposed average"])
    f2 = sh.r

    def sumifs(rangename, area, k):
        return "+".join('SUMIFS(%s,WF_AREA,"%s",WF_CAT,"%s")' % (rangename, area, c) for c in cats[k])

    for k in range(1, 8):
        r = sh.r
        sh.cell("B%d" % r, "=INDEX(FX_NAME,%d)" % k, "calc")
        sh.cell("C%d" % r, "=INDEX(FX_FLOW,%d)" % k, "calc", FMT_NUM, align="center")
        sh.cell("D%d" % r, "=%s" % sumifs("WF_QTY", "Residential", k), "calc", FMT_INT, align="center")
        sh.cell("E%d" % r, '=IF(D%d>0,(%s)/D%d,"")' % (r, sumifs("WF_QV", "Residential", k), r), "calc", "0.000", align="center")
        sh.cell("F%d" % r, "=%s" % sumifs("WF_QTY", "Commercial", k), "calc", FMT_INT, align="center")
        sh.cell("G%d" % r, '=IF(F%d>0,(%s)/F%d,"")' % (r, sumifs("WF_QV", "Commercial", k), r), "calc", "0.000", align="center")
        sh.r += 1
    l2 = sh.r - 1
    sh.blank()
    sh.sub("2.3 Daily water use (litres per day)")
    sh.header(["Fixture", "Residential baseline", "Residential proposed", "Commercial baseline", "Commercial proposed"])
    f3 = sh.r
    for k in range(1, 8):
        r = sh.r
        q = f2 + k - 1
        sh.cell("B%d" % r, "=INDEX(FX_NAME,%d)" % k, "calc")
        sh.cell("C%d" % r, '=IF(D%d>0,N(Occ_Res)*INDEX(FX_USE_RES,%d)*INDEX(FX_FLOW,%d)*INDEX(FX_DUR,%d),0)' % (q, k, k, k), "calc", FMT_INT, align="center")
        sh.cell("D%d" % r, '=IF(AND(D%d>0,ISNUMBER(E%d)),N(Occ_Res)*INDEX(FX_USE_RES,%d)*E%d*INDEX(FX_DUR,%d),0)' % (q, q, k, q, k), "calc", FMT_INT, align="center")
        sh.cell("E%d" % r, '=IF(AND(Mixed_Use="Yes",F%d>0),(N(FTE_M)*INDEX(FX_USE_COM_M,%d)+N(FTE_F)*INDEX(FX_USE_COM_F,%d))*INDEX(FX_FLOW,%d)*INDEX(FX_DUR,%d),0)' % (q, k, k, k, k), "calc", FMT_INT, align="center")
        sh.cell("F%d" % r, '=IF(AND(Mixed_Use="Yes",F%d>0,ISNUMBER(G%d)),(N(FTE_M)*INDEX(FX_USE_COM_M,%d)+N(FTE_F)*INDEX(FX_USE_COM_F,%d))*G%d*INDEX(FX_DUR,%d),0)' % (q, q, k, k, q, k), "calc", FMT_INT, align="center")
        sh.r += 1
    l3 = sh.r - 1
    r = sh.r
    sh.cell("B%d" % r, "Total (litres per day)", "hdr")
    for col in "CDEF":
        sh.cell("%s%d" % (col, r), "=SUM(%s%d:%s%d)" % (col, f3, col, l3), "res", FMT_INT, align="center")
    tot_row = r
    sh.r += 1
    sh.blank()
    base = sh.kv("Baseline daily use, overall (kL/day)", "=(C%d+E%d)/1000" % (tot_row, tot_row), "calc", FMT_NUM, name="WC_Base_KLD")
    prop = sh.kv("Proposed daily use, overall (kL/day)", "=(D%d+F%d)/1000" % (tot_row, tot_row), "calc", FMT_NUM, name="WC_Prop_KLD")
    sh.kv("Residential savings", '=IF(C%d>0,1-D%d/C%d,"")' % (tot_row, tot_row, tot_row), "calc", FMT_PCT)
    sh.kv("Commercial savings", '=IF(E%d>0,1-F%d/E%d,"")' % (tot_row, tot_row, tot_row), "calc", FMT_PCT)
    sv = sh.kv("Overall water savings over baseline", '=IF(%s>0,1-%s/%s,"")' % (base, prop, base), "res", FMT_PCT, name="WC1_Savings", bold=True)
    flush = sh.kv("Flushing demand in proposed case (kL/day)", "=(D%d+D%d+D%d+F%d+F%d+F%d)/1000" % (f3, f3 + 1, f3 + 6, f3, f3 + 1, f3 + 6), "calc", FMT_NUM, name="WC_Flush_KLD",
                  note="WC and urinal use; read by WC CR4 for treated-water reuse.")
    chk = sh.kv("Data check", '=IF(N(Occ_Res)=0,"Enter data – fill dwelling-unit typologies on Project Inputs",IF(OR(D%d=0,AND(D%d=0,SUMIFS(WF_QTY,WF_AREA,"Residential",WF_CAT,"WC - single flush")=0)),"Check – residential WC full and reduced flush rows needed",IF(AND(Mixed_Use="Yes",N(Occ_Com)=0),"Check – enter commercial FTE occupants","OK")))' % (f2, f2 + 1), "calc")
    sh.cf_status(chk)
    sh.blank()
    sh.sub("2.4 Alternative routes for the mandatory requirement")
    gp = sh.kv("All plumbing fixtures are GreenPro ecolabelled?", None, "in", dv="L_YesNo", key="wc1_gp", note="Attach GreenPro certificates.")
    cs = sh.kv("Core & Shell: sale-deed clause on efficient fixtures and common-area fixtures at or better than baseline?", None, "in", dv="L_YesNoNA", key="wc1_cs")
    mr = ('=IF(OR(%s="Yes",%s="Yes"),"Compliant",IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=GV_WC1_MR,"Compliant","Not compliant")))') % (gp, cs, sv, sv)
    ptsf = "=" + ladder_pts(sv, "LAD_WC1_T", "LAD_WC1_P")
    sh.kv("Exemplary performance eligible? (savings of 40% or more)", '=IF(ISNUMBER(%s),IF(%s>=GV_WC1_EX,"Yes","No"),"")' % (sv, sv), "calc", name="Ex_WC1")
    result(sh, "WC_1", pts=ptsf, mr=mr, stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=GV_WC1_MR,IF(%s>0,"Compliant","Compliant – mandatory only"),"Not compliant"))' % (sv, sv, ptsf[1:]), maxpts=6,
           heading="3. Result")
    docs(sh, [
        ("Water-saving calculation in Excel with formulae (this tab)", "Both"),
        ("Summary sheet of proposed plumbing fixtures (flow and flush) with make and model", "Both"),
        ("Individual manufacturer cut-sheets showing flow rate at 4 bar (or 3 bar plus supplementary calculation)", "Both"),
        ("Mixed-use: separate occupancy calculations for residential and commercial", "Both"),
        ("Purchase order / invoice and photographs of installed flush and flow fixtures", "Certification"),
    ], "4. Documents to submit")
    return sh


def wc2_rwh():
    sh = new_credit("WC MR2 & CR6", "WC Mandatory Requirement 2 and Credit 6 – Rainwater Harvesting (mandatory) and Enhanced Rainwater Harvesting (4 points)",
                    "One-day rainfall run-off from roof and non-roof areas against the harvesting capacity provided. Runoff comes from the surface schedule on 'Project Inputs'.", "WC")
    requirement(sh, [
        "Mandatory (Case A): capture at least the one-day rainfall run-off from roof and non-roof areas. One-day rainfall = a percentage of the average peak-month rainfall (3% to 9% depending on band). [Base]",
        "Credit 6 (Case A): 1 to 4 points for capturing a larger one-day rainfall percentage (4% to 21% depending on band). [Base]",
        "Case B (ground-water table less than 8 m): MR2 may be waived if the Central / State Ground Water Board does not recommend recharge or the water table is shallower than 8 m (notification or hydrological report). Credit 6 then uses the Case B percentages. [Base]",
        "Average peak-month rainfall: average of the last 5 years' peak month. Source: IMD CRIS, Rainfall Statistics, District-wise rainfall, last 5 years. [Base; Clarification Nov 2025]",
        "Run-off volume = area x run-off coefficient x one-day rainfall. Use infiltration rates by soil type from CGWB Manual on Artificial Recharge (2007): very low below 2.5 mm/h, low 2.5-12.5, medium 12.5-25, high above 25. [Clarification Nov 2025]",
        "Exclude the capacity of desilting chambers and oil / grease pits from the harvesting capacity. [Clarification Nov 2025]",
        "Exemplary performance: capture 8% to 24% (Case A) or 6% to 18% (Case B) of peak-month rainfall, by band. [Base]",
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
    for m in ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]:
        r = sh.r
        sh.cell("B%d" % r, m, border=True)
        for c in "CDEFG":
            sh.cell("%s%d" % (c, r), None, "in", "0.0", align="center")
        sh.r += 1
    l = sh.r - 1
    REG["rain_grid"] = (f, l)
    r = sh.r
    sh.cell("B%d" % r, "Peak month of the year (mm)", "hdr")
    for c in "CDEFG":
        sh.cell("%s%d" % (c, r), '=IF(COUNT(%s%d:%s%d)=0,"",MAX(%s%d:%s%d))' % (c, f, c, l, c, f, c, l), "calc", "0.0", align="center")
    pk = r
    sh.r += 1
    avg = sh.kv("Average peak-month rainfall (mm)", '=IF(COUNT(C%d:G%d)=0,"",AVERAGE(C%d:G%d))' % (pk, pk, pk, pk), "res", "0.0", name="RWH_PeakAvg")
    sh.kv("Data source (document name / IMD link)", None, "in", key="rwh_src")
    band = sh.kv("Rainfall band", '=IF(ISNUMBER(%s),MATCH(%s,RAIN_BAND_FROM,1),"")' % (avg, avg), "calc", "0", note="1 = up to 250 mm … 5 = 701 mm and above")
    sh.blank()
    sh.sub("2.2 Site conditions")
    wt = sh.kv("Ground-water table depth (m)", None, "in", FMT_NUM, key="rwh_wt", note="From geotechnical / hydrogeological report. Below 8 m depth = Case B.")
    waive = sh.kv("Case B waiver: authority does not recommend recharge or table is shallower than 8 m (documented)?", None, "in", dv="L_YesNo", key="rwh_waive")
    sh.kv("Soil infiltration class (CGWB 2007)", None, "in", dv=["Very low", "Low", "Medium", "High"], key="rwh_soil")
    sh.kv("Design infiltration rate (mm/h)", None, "in", FMT_NUM, key="rwh_perc", note="From the geotechnical report, consistent with the soil class.")
    caseB = sh.kv("Case B percentages apply to Credit 6?", '=IF(ISNUMBER(%s),IF(%s<GV_WC_WTABLE,"Yes","No"),"No")' % (wt, wt), "calc")
    sh.blank()
    sh.sub("2.3 Run-off")
    ra = sh.kv("Total run-off area (area x coefficient, m2)", "=SUM(SF_RUNOFF)", "calc", FMT_AREA)
    sh.kv("   of which roof (incl. green roof)", '=SUMIFS(SF_RUNOFF,SF_CAT,"Roof")+SUMIFS(SF_RUNOFF,SF_CAT,"Green roof")', "calc", FMT_AREA)
    sh.kv("   of which non-roof", '=%s-C%d' % (ra, sh.r - 1), "calc", FMT_AREA)
    sh.blank()
    sh.sub("2.4 Harvesting capacity provided (m3)")
    c1 = sh.kv("Rainwater storage tank(s) (m3)", None, "in", FMT_NUM, key="rwh_tank")
    c2 = sh.kv("Recharge pits / trenches / wells (m3 per fill)", None, "in", FMT_NUM, key="rwh_pits")
    c3 = sh.kv("Ponds / retention water bodies (m3)", None, "in", FMT_NUM, key="rwh_pond", note="Do not include desilting chambers or oil / grease pits.")
    prov = sh.kv("Total harvesting capacity provided (m3)", "=N(%s)+N(%s)+N(%s)" % (c1, c2, c3), "calc", FMT_NUM)
    add_name("RWH_Prov", sh.title, prov)
    sh.blank()
    sh.sub("2.5 Mandatory requirement (one-day rainfall)")
    pct = sh.kv("One-day rainfall as % of peak-month rainfall", '=IF(ISNUMBER(%s),INDEX(RAIN_MR2,%s),"")' % (band, band), "calc", FMT_PCT)
    odr = sh.kv("One-day rainfall (mm)", '=IF(AND(ISNUMBER(%s),ISNUMBER(%s)),%s*%s,"")' % (pct, avg, pct, avg), "calc", "0.0")
    req = sh.kv("Required run-off volume to capture (m3)", '=IF(ISNUMBER(%s),%s*%s/1000,"")' % (odr, ra, odr), "calc", FMT_NUM)
    add_name("RWH_Req", sh.title, req)
    mr = '=IF(%s="Yes","Compliant",IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=%s,"Compliant","Not compliant")))' % (waive, req, prov, req)
    sh.blank()
    sh.sub("2.6 Credit 6 – enhanced rainwater harvesting")
    sh.header(["Points", "Percentage of peak-month rainfall", "One-day rainfall (mm)", "Required volume (m3)", "Provided meets?"])
    pts_cells = []
    for k in range(1, 5):
        r = sh.r
        sh.cell("B%d" % r, k, border=True, align="center")
        sh.cell("C%d" % r, '=IF(ISNUMBER(%s),IF(%s="Yes",INDEX(RAIN_B,%s,%d),INDEX(RAIN_A,%s,%d)),"")' % (band, caseB, band, k, band, k), "calc", FMT_PCT, align="center")
        sh.cell("D%d" % r, '=IF(AND(ISNUMBER(C%d),ISNUMBER(%s)),C%d*%s,"")' % (r, avg, r, avg), "calc", "0.0", align="center")
        sh.cell("E%d" % r, '=IF(ISNUMBER(D%d),%s*D%d/1000,"")' % (r, ra, r), "calc", FMT_NUM, align="center")
        sh.cell("F%d" % r, '=IF(ISNUMBER(E%d),IF(%s>=E%d,1,0),0)' % (r, prov, r), "calc", "0", align="center")
        pts_cells.append("F%d" % r)
        sh.r += 1
    ptsf = "=SUM(%s)" % ",".join(pts_cells)
    exr = sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(%s),IF(%s>=%s*%s*IF(%s="Yes",INDEX(RAIN_EX_B,%s),INDEX(RAIN_EX_A,%s))/1000,"Yes","No"),"")' % (avg, prov, ra, avg, caseB, band, band), "calc", name="Ex_WC6")
    result(sh, "WC_6", pts=ptsf, mr=mr, stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(SUM(%s)>0,"Compliant","Not compliant"))' % (avg, ",".join(pts_cells)), maxpts=4, heading="3. Result")
    sh.kv("Mandatory requirement is also tracked as 'WC MR2' on the Scorecard", None, "calc")
    docs(sh, [
        ("Narrative on capturing rainwater from roof and non-roof areas", "Both"),
        ("IMD (or other reliable source) rainfall data used in the calculation", "Both"),
        ("Run-off calculation (this tab); site drawing with drainage, RWH structures, sections and capacities", "Both"),
        ("Geotechnical / bore report showing soil type, water table and infiltration rate (CGWB 2007)", "Both"),
        ("Third-party report on water table if shallower than 8 m; authority notification if recharge is not recommended", "Both"),
        ("Photographs of the installed rainwater harvesting system", "Certification"),
    ], "4. Documents to submit")
    return sh


def wc2():
    sh = new_credit("WC CR2", "WC Credit 2 – Landscape Design (3 points)",
                    "Applies only if at least 15% of the site area is vegetated (on ground or roof). One point each for the three cases.", "WC")
    requirement(sh, [
        "Applicability: at least 15% of the site area is vegetated on ground / roof. [1st Addendum 2021]",
        "Case 1 (1 point): turf is 15% or less of the total landscaped area. Case 2 (1 point): native / adaptive species for at least 40% of landscaped area. Case 3 (1 point): fruit / vegetable-bearing plants for at least 5% of landscaped area. [Base]",
        "Landscape means soft landscaping on ground and built structures (basement, podium, roof). Potted plants do not count. Turf slope must not exceed 25% (4:1). Tree canopy can be counted (estimate at 5 years). [Base]",
        "Exemplary performance: more than 85% of the landscaped area with native / adaptive species. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    la = sh.kv("Landscaped area (m2)", "=Landscape_Area", "calc", FMT_AREA, note="Ground + built vegetation from Project Inputs.")
    sv = sh.kv("Vegetated share of site", '=IF(N(Site_Area)>0,%s/Site_Area,"")' % la, "calc", FMT_PCT)
    ap = sh.kv("Credit applicable?", '=IF(ISNUMBER(%s),IF(%s>=GV_WC2_APPL,"Yes","No – below 15%% vegetated"),"")' % (sv, sv), "calc")
    tf = sh.kv("Turf area (m2)", "=Sum_Turf", "calc", FMT_AREA)
    nt = sh.kv("Native / adaptive species area (m2)", None, "in", FMT_AREA, key="wc2_native", note="Use the drought-tolerant list for your climate zone (guide Annexure 4).")
    fr = sh.kv("Fruit / vegetable-bearing planting area (m2)", None, "in", FMT_AREA, key="wc2_fruit")
    ts = sh.kv("All turf slopes at or below 25%?", None, "in", dv="L_YesNoNA", key="wc2_slope")
    s1 = sh.kv("Turf share of landscaped area", '=IF(N(%s)>0,%s/%s,"")' % (la, tf, la), "calc", FMT_PCT)
    s2 = sh.kv("Native / adaptive share", '=IF(N(%s)>0,N(%s)/%s,"")' % (la, nt, la), "calc", FMT_PCT)
    s3 = sh.kv("Fruit / vegetable share", '=IF(N(%s)>0,N(%s)/%s,"")' % (la, fr, la), "calc", FMT_PCT)
    c1 = sh.kv("Case 1 point", '=IF(AND(ISNUMBER(%s),%s<=GV_WC2_TURF,%s<>"No"),1,0)' % (s1, s1, ts), "calc", "0")
    c2 = sh.kv("Case 2 point", '=IF(ISNUMBER(%s),IF(%s>=GV_WC2_NATIVE,1,0),0)' % (s2, s2), "calc", "0")
    c3 = sh.kv("Case 3 point", '=IF(ISNUMBER(%s),IF(%s>=GV_WC2_FRUIT,1,0),0)' % (s3, s3), "calc", "0")
    sh.kv("Exemplary performance eligible?", '=IF(ISNUMBER(%s),IF(%s>GV_WC2_EX,"Yes","No"),"")' % (s2, s2), "calc", name="Ex_WC2")
    result(sh, "WC_2", pts='=IF(LEFT(%s,3)="Yes",MIN(3,%s+%s+%s),0)' % (ap, c1, c2, c3), maxpts=3,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(LEFT(%s,3)<>"Yes","N/A – credit not applicable",IF(%s+%s+%s>0,"Compliant","Not compliant")))' % (sv, ap, c1, c2, c3), heading="3. Result")
    docs(sh, [
        ("Landscape area calculations and plans: total site area; breakup of native / adaptive species, ground covers, fruit and vegetable areas on ground and over built structures", "Both"),
        ("List of proposed plant species", "Both"),
        ("Photographs of the landscaped areas", "Certification"),
    ], "4. Documents to submit")
    return sh


def wc3():
    sh = new_credit("WC CR3", "WC Credit 3 – Management of Irrigation Systems (2 points)",
                    "Credit applies only above the minimum landscape share. Part A 1 point, Part B 1 point.", "WC")
    requirement(sh, [
        "Applicability: large projects (BUA above 10 lakh sq.ft) need landscape on ground / roof of at least 8% of site area; small projects and individual homes at least 10%. [1st Addendum 2021]",
        "Part A (1 point, both measures): drip irrigation on at least 50% of planting beds, and sprinklers for turf / lawn areas. [Base]",
        "Part B (1 point, any three): central shut-off valve; independent zones for turf and each bed type by watering need; pressure-regulating devices; moisture-based sensor controllers; timer-controlled irrigation; other innovative methods. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    sc = sh.kv("Project size class", "=Size_Class", "calc")
    rq = sh.kv("Minimum landscape share of site for this credit", "=IF(BUA_Total>GV_WC3_LARGE_BUA,GV_WC3_LARGE_LS,GV_WC3_SMALL_LS)", "calc", FMT_PCT)
    ls = sh.kv("Landscape share of site (ground + roof)", '=IF(N(Site_Area)>0,Landscape_Area/Site_Area,"")', "calc", FMT_PCT)
    ap = sh.kv("Credit applicable?", '=IF(ISNUMBER(%s),IF(%s>=%s,"Yes","No – landscape below minimum"),"")' % (ls, ls, rq), "calc")
    sh.blank()
    sh.sub("2.1 Part A")
    dr = sh.kv("Planting beds with drip irrigation (share of bed area)", None, "in", FMT_PCT, key="wc3_drip", note="Enter as a percentage, for example 60%.")
    sp = sh.kv("Sprinkler system for turf / lawn areas?", None, "in", dv="L_YesNoNA", key="wc3_sprinkler", note="N/A if there is no turf.")
    pa = sh.kv("Part A point", '=IF(AND(ISNUMBER(%s),%s>=GV_WC3_DRIP,%s<>"No",%s<>""),1,0)' % (dr, dr, sp, sp), "calc", "0")
    sh.blank()
    sh.sub("2.2 Part B – any three measures")
    fb, lb = yn(sh, ["Central shut-off valve", "Independent zones for turf and each bed type based on watering needs", "Pressure-regulating device(s)",
                     "Moisture-based sensor controllers", "Timer-controlled irrigation", "Other innovative watering method"], "Measure", opts="L_YesNo")
    cnt = sh.kv("Measures provided", '=COUNTIF(%s,"Yes")' % rng(sh, fb, lb), "calc", FMT_INT)
    pb = sh.kv("Part B point", "=IF(%s>=GV_WC3_B_MIN,1,0)" % cnt, "calc", "0")
    result(sh, "WC_3", pts='=IF(LEFT(%s,3)="Yes",%s+%s,0)' % (ap, pa, pb), maxpts=2,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(LEFT(%s,3)<>"Yes","N/A – credit not applicable",IF(%s+%s>0,"Compliant","Not compliant")))' % (ls, ap, pa, pb), heading="3. Result")
    docs(sh, [
        ("Landscape area calculation and narrative on the irrigation system", "Both"),
        ("Landscape plan with drip irrigation and irrigation measures marked; area statement for ground and built-up", "Both"),
        ("Manufacturer cut-sheets of irrigation equipment with purchase invoices", "Certification"),
        ("Long-shot photographs of the installed irrigation", "Certification"),
    ], "4. Documents to submit")
    return sh


def wc4():
    sh = new_credit("WC CR4", "WC Credit 4 – Recycle and Reuse of Wastewater (4 points)",
                    "Treatment 2 points and reuse 2 points. Mixed-use projects: overall project, commercial and residential together.", "WC")
    requirement(sh, [
        "Treatment (2 points): on-site treatment of at least 50% of wastewater generated to the standard for reuse (CPCB / SPCB), with separate plumbing for treated water. 50% = 1 point, 95% = 2 points. [Base]",
        "Reuse (2 points): reuse treated wastewater for flushing, landscaping, car washing or other uses. Base guide: 50% reuse = 1 point, 75% = 2 points. [Base]",
        "Nov 2025 clarification text reads: 'The treated waste water reuse must be 25% of the treated water generated' with table 'Upto 50% = 1, Upto 75% = 2'. This is ambiguous. Base thresholds are used and the ladder on 'Guideline Values' (4c) can be edited once IGBC confirms. [Clarification Nov 2025]",
        "Wastewater means grey and black water. Credit applies only if treated in-situ and reused in-situ. Reused flushing volume may be subtracted from annual water use against the baseline. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    sh.kv("Proposed domestic water demand, overall (kL/day) – from WC CR1", "=WC_Prop_KLD", "calc", FMT_NUM)
    gd = sh.kv("Wastewater generated – direct entry (kL/day)", None, "in", FMT_NUM, key="wc4_gen", note="Use your design basis (water balance).")
    fac = sh.kv("Or: wastewater as a fraction of domestic demand", None, "in", "0.00", key="wc4_factor", note="Used only if no direct entry. State the basis in the narrative.")
    gen = sh.kv("Wastewater generated used (kL/day)", '=IF(ISNUMBER(%s),%s,IF(AND(ISNUMBER(%s),ISNUMBER(WC_Prop_KLD)),WC_Prop_KLD*%s,""))' % (gd, gd, fac, fac), "calc", FMT_NUM)
    cap = sh.kv("STP capacity (kL/day)", None, "in", FMT_NUM, key="wc4_cap")
    tr = sh.kv("Wastewater treated on site (kL/day)", '=IF(AND(ISNUMBER(%s),N(%s)>0),MIN(%s,%s),"")' % (gen, cap, gen, cap), "calc", FMT_NUM)
    tp = sh.kv("Share of wastewater treated", '=IF(AND(ISNUMBER(%s),N(%s)>0),%s/%s,"")' % (tr, gen, tr, gen), "calc", FMT_PCT)
    add_name("WC4_Treat", sh.title, tp)
    q1 = sh.kv("Treated water meets CPCB / SPCB reuse standards?", None, "in", dv="L_YesNo", key="wc4_cpcb")
    q2 = sh.kv("Separate plumbing lines for treated water (flushing)?", None, "in", dv="L_YesNo", key="wc4_dual")
    ptr = sh.kv("Points – treatment", '=IF(AND(%s="Yes",%s="Yes",ISNUMBER(%s)),IF(%s>=GV_WC4_MIN_TREAT,%s,0),0)' % (q1, q2, tp, tp, ladder_pts(tp, "LAD_WC4_TREAT_T", "LAD_WC4_TREAT_P")), "calc", "0")
    sh.blank()
    sh.sub("2.1 Reuse of treated water")
    fl = sh.kv("Flushing demand (kL/day)", "=WC_Flush_KLD", "calc", FMT_NUM, note="From the proposed case in WC CR1. Overwrite on that tab's inputs, not here.")
    ld = sh.kv("Landscape irrigation demand met by treated water (kL/day)", None, "in", FMT_NUM, key="wc4_land")
    cw = sh.kv("Car washing and other uses (kL/day)", None, "in", FMT_NUM, key="wc4_other")
    ru = sh.kv("Treated water reused (kL/day)", '=IF(ISNUMBER(%s),MIN(%s,N(%s)+N(%s)+N(%s)),"")' % (tr, tr, fl, ld, cw), "calc", FMT_NUM)
    rp = sh.kv("Share of treated water reused", '=IF(AND(ISNUMBER(%s),N(%s)>0),%s/%s,"")' % (ru, tr, ru, tr), "calc", FMT_PCT)
    add_name("WC4_Reuse", sh.title, rp)
    pru = sh.kv("Points – reuse", '=IF(AND(%s="Yes",%s="Yes",ISNUMBER(%s)),%s,0)' % (q1, q2, rp, ladder_pts(rp, "LAD_WC4_REUSE_T", "LAD_WC4_REUSE_P")), "calc", "0")
    result(sh, "WC_4", pts="=MIN(4,%s+%s)" % (ptr, pru), maxpts=4,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s+%s>0,"Compliant","Not compliant"))' % (tp, ptr, pru), heading="3. Result")
    docs(sh, [
        ("Narrative on the on-site wastewater treatment system with quality standards for treated water", "Both"),
        ("Annual water balance for the entire project (wastewater generated and treated; demand for flushing, landscape and other uses; treated water reused)", "Both"),
        ("Site plan showing the STP location; schematic of dual plumbing lines", "Both"),
        ("Work order / purchase invoice showing STP capacity; test report of treated water", "Certification"),
        ("Geotagged and timestamped photographs of the installed system", "Certification"),
    ], "4. Documents to submit")
    return sh


def wc5():
    sh = new_credit("WC CR5", "WC Credit 5 – Water Quality (1 point)",
                    "Two routes: municipal supply only (test report) or water treatment plant (WTP) for mixed sources.", "WC")
    requirement(sh, [
        "Install a water treatment plant designed for 95% of dwelling units (or total occupancy); potable water meets the CPCB criteria. [Base]",
        "Projects with water from only the municipal source may submit a test report meeting CPCB norms. Projects with several sources (ground water, tanker water) must install a WTP. [1st Addendum 2021]",
        "CPCB norms listed in the guide: total coliform 5000 MPN/100 ml or less; pH between 6 and 9; dissolved oxygen 4 mg/l or more; BOD (5 days, 20 deg C) 3 mg/l or less. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    src = sh.kv("Water sources for the project", None, "in", dv=["Municipal source only", "Multiple sources (ground / tanker water)"], key="wc5_src")
    sh.sub("2.1 Water quality test values")
    sh.header(["Parameter", "Limit", "Test value", "Meets?"])
    rows = [("Total coliform (MPN/100 ml) – at most", 5000, "<="), ("pH – minimum", 6, ">="), ("pH – maximum", 9, "<="), ("Dissolved oxygen (mg/l) – at least", 4, ">="), ("BOD 5 days at 20 deg C (mg/l) – at most", 3, "<=")]
    f = sh.r
    for lab, lim, op in rows:
        r = sh.r
        sh.cell("B%d" % r, lab, border=True)
        sh.cell("C%d" % r, lim, "in", FMT_NUM, align="center")
        sh.cell("D%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("E%d" % r, '=IF(ISNUMBER(D%d),IF(D%d%sC%d,"Yes","No"),"")' % (r, r, op, r), "calc", align="center")
        sh.r += 1
    l = sh.r - 1
    allq = sh.kv("All parameters meet CPCB norms?", '=IF(COUNT(D%d:D%d)<ROWS(D%d:D%d),"Enter data",IF(COUNTIF(E%d:E%d,"Yes")=ROWS(E%d:E%d),"Yes","No"))' % (f, l, f, l, f, l, f, l), "calc")
    sh.blank()
    nc = sh.kv("Municipal NOC / supply confirmation available? (municipal route)", None, "in", dv="L_YesNoNA", key="wc5_noc")
    wtp = sh.kv("WTP installed? (multiple-source route)", None, "in", dv="L_YesNoNA", key="wc5_wtp")
    cov = sh.kv("Share of dwelling units / occupancy served by the WTP", None, "in", FMT_PCT, key="wc5_cov")
    ok = ('=IF(%s="","Enter data",IF(%s="Enter data","Enter data",IF(LEFT(%s,5)="Munic",IF(AND(%s="Yes",%s="Yes"),1,0),IF(AND(%s="Yes",N(%s)>=GV_WC5_COVER,%s="Yes"),1,0))))') % (src, allq, src, nc, allq, wtp, cov, allq)
    hp = sh.kv("Point calculation (1 = earned)", ok, "calc", "0")
    result(sh, "WC_5", pts='=IF(ISNUMBER(%s),%s,0)' % (hp, hp), maxpts=1,
           stat='=IF(%s="Enter data","Enter data",IF(%s=1,"Compliant","Not compliant"))' % (hp, hp), heading="3. Result")
    docs(sh, [
        ("Narrative indicating the water source(s) for the site and total water requirement per day", "Both"),
        ("Municipal route: NOC of water connection from the municipal body; water test report of the supplied water", "Both"),
        ("WTP route: plan showing WTP location; treatment details meeting CPCB norms; work order / purchase invoice showing WTP capacity", "Both"),
        ("Geotagged and timestamped photographs of the WTP", "Certification"),
    ], "4. Documents to submit")
    return sh


def wc7():
    sh = new_credit("WC CR7", "WC Credit 7 – Water Metering (3 points)",
                    "Dwelling-unit metering up to 2 points and other-area meters 1 point.", "WC")
    requirement(sh, [
        "Dwelling-unit meters on kitchen and toilets: 75% of dwelling-unit consumption = 1 point; 100% = 2 points. [Base]",
        "Other area meters (any three of: STP treated water, landscape water, clubhouse water, captured rainwater reuse) = 1 point. [Base]",
        "A municipal water meter cannot be used for credit compliance. [SOP Nov 2025]",
    ])
    sh.section("2. Inputs and calculation")
    d = sh.kv("Share of dwelling-unit consumption metered (kitchen and toilets)", None, "in", FMT_PCT, key="wc7_du")
    pd_ = sh.kv("Points – dwelling-unit meters", "=" + ladder_pts(d, "LAD_WC7_DU_T", "LAD_WC7_DU_P"), "calc", "0")
    sh.blank()
    fb, lb = yn(sh, ["Meter on STP treated water", "Meter on landscape water consumption", "Meter on clubhouse water consumption", "Meter on captured rainwater reuse"], "Other-area meter", opts="L_YesNo")
    cnt = sh.kv("Other-area meters provided", '=COUNTIF(%s,"Yes")' % rng(sh, fb, lb), "calc", FMT_INT)
    po = sh.kv("Points – other areas", "=IF(%s>=GV_WC7_OTHER_MIN,1,0)" % cnt, "calc", "0")
    result(sh, "WC_7", pts="=MIN(3,%s+%s)" % (pd_, po), maxpts=3,
           stat='=IF(AND(NOT(ISNUMBER(%s)),COUNTBLANK(%s)=ROWS(%s)),"Enter data",IF(%s+%s>0,"Compliant","Not compliant"))' % (d, rng(sh, fb, lb), rng(sh, fb, lb), pd_, po), heading="3. Result")
    docs(sh, [
        ("Developer declaration for water meters in all dwelling units and other applications (precertification)", "Precert"),
        ("Narrative listing the metering system; single-line diagram of the water metering system", "Both"),
        ("Technical cut-sheets of all meters with purchase invoices", "Certification"),
        ("Photographs of meters with proper signage", "Certification"),
    ], "4. Documents to submit")
    return sh
