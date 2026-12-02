"""Service Buildings (Pilot) stage 3: Site Planning and Design; Water Conservation credit tabs."""
from common import *
import lib
from lib import *

N_FX = 30
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
V = "[SVC Pilot]"


def spd12():
    sh = new_credit("SPD MR1 & CR1-2", "SPD Mandatory Requirement 1 and Credits 1-2 – Local Building Regulations; Erosion and Sedimentation Control (1); Sustainable Landscape (3)", "", "SPD")
    requirement(sh, [
        "MR1: approved site plan and building plans; occupancy certificate, or completion status / certificate signed by the architect. " + V,
        "CR1 (1 point): erosion control before, during and after construction per NBC 2016 Part 10 Section 1 Chapter 11; topsoil (10-20 cm) stockpiled for reuse or donation (new buildings); desilting chambers and sediment traps after occupancy; oil and grease traps at petrol and bus stations. " + V,
        "CR2 Case A (2 points): natural topography and / or vegetation on the ground, over structures and on walls on at least 12.5% of site = 1, 15% = 2 (native / adaptive species; turf at most 25% of the vegetated area; no grass pavers, potted or artificial plants). Case B (1 point): 4 tree saplings per 500 m2 of site (existing and transplanted trees count). Exemplary: more than 17.5%. " + V,
    ])
    f, l = yn(sh, ["Approved site plan and building plans", "Occupancy certificate, or completion certificate signed by the architect (certification)"], "Requirement")
    result(sh, "SPD_MR1", mr=all_yes(rng(sh, f, l)), heading="Result – SPD MR1")
    sh.section("2. SPD CR1 – Erosion and Sedimentation Control")
    f, l = yn(sh, ["Erosion control before and during construction per NBC 2016 Part 10 (N/A for existing)", "Topsoil stockpiled for reuse or donation, or justification (N/A for existing)",
                   "Post-occupancy measures: desilting chambers, sediment traps", "Oil and grease traps at petrol / bus stations and similar (N/A if none)"], "Measure")
    result(sh, "SPD_1", pts='=IF(%s="Compliant",1,0)' % all_yes(rng(sh, f, l)), maxpts=1, stat="=" + all_yes(rng(sh, f, l)), heading="Result – SPD CR1")
    sh.section("3. SPD CR2 – Sustainable Landscape")
    sh.kv("Case A: natural topography and vegetation (Project Inputs, turf limited to 25%)", "=Green_Cover", "calc", FMT_AREA)
    sh.kv("Case A share of site", '=IF(N(Site_Area)>0,Green_Cover/Site_Area,"")', "res", FMT_PCT, name="SPD2_Pct")
    sh.kv("Case A points", "=" + ladder_pts("SPD2_Pct", "LAD_SPD2_T", "LAD_SPD2_P"), "calc", "0", name="SPD2_PA")
    sh.kv("Case B: saplings required (4 per 500 m2)", '=IF(N(Site_Area)>0,ROUNDUP(Site_Area/GV_SPD2_PER,0)*GV_SPD2_SAPLINGS,"")', "calc", FMT_INT, name="SPD2_Req")
    sh.kv("Case B: tree saplings, existing and transplanted trees on site", None, "in", FMT_INT, name="SPD2_Trees")
    sh.kv("Case B point", '=IF(AND(ISNUMBER(SPD2_Req),N(SPD2_Trees)>=SPD2_Req),1,0)', "calc", "0", name="SPD2_PB")
    sh.kv("Exemplary performance eligible?", '=IF(N(SPD2_Pct)>GV_SPD2_EX,"Yes","No")', "calc", name="Ex_SPD2")
    result(sh, "SPD_2", pts="=SPD2_PA+SPD2_PB", maxpts=3, stat='=IF(N(Site_Area)=0,"Enter data",IF(R_SPD_2_PTS>0,"Compliant","Not compliant"))', heading="Result – SPD CR2")
    docs(sh, [("MR1: approved drawings; occupancy or completion certificate; photographs", "Both"),
              ("CR1: erosion control narrative and drawings; photographs before, during and after construction", "Both"),
              ("CR2: site drawing and calculation of natural topography / vegetation; tree survey and landscape plan with sapling count; photographs", "Both")], "4. Documents to submit")
    return sh


def spd34():
    sh = new_credit("SPD CR3-4", "SPD Credits 3 and 4 – Heat Island Reduction, Non-roof and Roof (2); Green Education (1)", "", "SPD")
    requirement(sh, [
        "CR3 Case A (1 point): tree shade (5-8 years), open-grid / grass pavers or hardscape with SRI 29-64 on at least 50% of exposed non-roof impervious area (footpaths, roads, driveways, uncovered parking; service areas excluded). Case B (1 point): high-SRI material and / or vegetation on at least 95% of exposed roof including covered parking, utility blocks and PV-covered areas; SRI 78 for low-sloped, 29-64 for steep roofs. Exemplary: 95% non-roof, or 95% of roof vegetated. " + V,
        "CR4 (1 point): at least two of promotional material, permanent signage and two outreach programmes a year; and a sustainability committee; and green building renovation guidelines. " + V,
    ])
    sh.section("2. SPD CR3 – Non-roof (Case A)")
    sh.kv("Exposed non-roof impervious area (Project Inputs)", "=NonRoof_Exposed", "calc", FMT_AREA)
    a1 = sh.kv("Area under tree shade", None, "in", FMT_AREA)
    a2 = sh.kv("Open-grid / grass pavers", None, "in", FMT_AREA)
    a3 = sh.kv("Hardscape with SRI 29-64", None, "in", FMT_AREA)
    sh.kv("Non-roof share treated", '=IF(N(NonRoof_Exposed)>0,MIN(1,(N(%s)+N(%s)+N(%s))/NonRoof_Exposed),"")' % (a1, a2, a3), "res", FMT_PCT, name="SPD3_NR")
    sh.section("3. SPD CR3 – Roof (Case B)")
    sh.kv("Exposed roof area (Project Inputs)", "=Roof_Exposed", "calc", FMT_AREA)
    f, l = grid(sh, ["Roof finish", "Slope", "Area (m2)", "SRI (test report; china mosaic exempt)", "Meets SRI?"], 8, [
        dict(kind="in"), dict(kind="in", dv="L_Slope"), dict(kind="in", fmt=FMT_AREA), dict(kind="in", fmt=FMT_INT),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(C%d="",NOT(ISNUMBER(E%d))),"",IF(LEFT(C%d,3)="Low",IF(E%d>=GV_SPD3_SRI_LOW,"Yes","No"),IF(AND(E%d>=GV_SPD3_SRI_STEEP_MIN,E%d<=GV_SPD3_SRI_STEEP_MAX),"Yes","No")))' % (r, r, r, r, r, r)),
    ])
    hi = sh.kv("High-SRI roof area", '=SUMIFS(%s,%s,"Yes")' % (colrng(sh, f, l, "D"), colrng(sh, f, l, "F")), "calc", FMT_AREA)
    vg = sh.kv("Vegetated roof area", "=Sum_GreenRoof", "in", FMT_AREA)
    sh.kv("Roof share treated", '=IF(N(Roof_Exposed)>0,MIN(1,(%s+N(%s))/Roof_Exposed),"")' % (hi, vg), "res", FMT_PCT, name="SPD3_Roof")
    sh.kv("Roof share vegetated", '=IF(N(Roof_Exposed)>0,MIN(1,N(%s)/Roof_Exposed),"")' % vg, "calc", FMT_PCT, name="SPD3_Veg")
    sh.kv("Exemplary performance eligible?", '=IF(OR(N(SPD3_NR)>GV_SPD3_EX_NR,N(SPD3_Veg)>GV_SPD3_EX_VEG),"Yes","No")', "calc", name="Ex_SPD3")
    result(sh, "SPD_3", pts="=IF(N(SPD3_NR)>=GV_SPD3_NONROOF,1,0)+IF(N(SPD3_Roof)>=GV_SPD3_ROOF,1,0)", maxpts=2,
           stat='=IF(AND(N(NonRoof_Exposed)=0,N(Roof_Exposed)=0),"Enter data",IF(R_SPD_3_PTS>0,"Compliant","Not compliant"))', heading="Result – SPD CR3")
    sh.section("4. SPD CR4 – Green Education")
    f, l = yn(sh, ["Promotional materials and information portal with green concepts", "Permanent educational signage in common areas", "At least two outreach programmes a year"], "Activity", opts="L_YesNo")
    sh.kv("Activities provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="SPD4_N")
    sh.kv("Sustainability committee constituted?", None, "in", dv="L_YesNo", name="SPD4_Comm")
    sh.kv("Green building renovation guidelines for the facilities team?", None, "in", dv="L_YesNo", name="SPD4_Guide")
    result(sh, "SPD_4", pts='=IF(AND(SPD4_N>=GV_SPD4_N,SPD4_Comm="Yes",SPD4_Guide="Yes"),1,0)', maxpts=1,
           stat='=IF(SPD4_Comm="","Enter data",IF(R_SPD_4_PTS>0,"Compliant","Not compliant"))', heading="Result – SPD CR4")
    docs(sh, [("CR3: site and roof plans with areas, SRI reports, invoices and photographs", "Both"),
              ("CR4: material, signage and programme records; committee list and roles; renovation guidelines", "Both")], "5. Documents to submit")
    return sh


def wc_rwh():
    sh = new_credit("WC MR1 & CR1", "WC Mandatory Requirement 1 and Credit 1 – Rainwater Harvesting, Roof (new 4 / existing 3 points)",
                    "One-day rainfall run-off from roof areas against the capture capacity provided. Roof run-off comes from the surface schedule on 'Project Inputs'.", "WC")
    requirement(sh, [
        "MR1 Case A: capture the one-day rainfall run-off from roof areas: 9% (average peak-month rainfall up to 250 mm), 7.5% (251-350), 6% (351-500), 4.5% (501-700), 3% (701 and above) of the 5-year average peak-month rainfall (IMD CRIS). Case B: justification where recharge is not recommended or the water table is less than 8 m. " + V,
        "CR1 Case A: 12 / 10 / 8 / 6 / 4% = 2, 15 / 12.5 / 10 / 7.5 / 5% = 3, 18 / 15 / 12 / 9 / 6% = 4 (4 points new buildings only). Case B: 6 / 5 / 4 / 3 / 2% = 2, 9 / 7.5 / 6 / 4.5 / 3% = 3, 12 / 10 / 8 / 6 / 4% = 4. Exemplary: new A 21 / 17.5 / 14 / 10.5 / 7%, B 15 / 12.5 / 10 / 7.5 / 5%; existing A 18 / 15 / 12 / 9 / 6%, B 12 / 10 / 8 / 6 / 4%. " + V,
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
        sh.cell("%s%d" % (c, r), '=IF(COUNT(%s%d:%s%d)=0,"",MAX(%s%d:%s%d))' % (c, f, c, l, c, f, c, l), "res", FMT_NUM, align="center")
    sh.r += 1
    sh.kv("Average peak-month rainfall of the 5 years (mm)", '=IF(COUNT(C%d:G%d)=0,"",AVERAGE(C%d:G%d))' % (r, r, r, r), "res", FMT_NUM, name="RWH_Avg")
    sh.kv("Case", "Case A – rainwater harvesting, roof", "in", dv='"Case A – rainwater harvesting, roof,Case B – high ground water table"', name="RWH_Case", span=4)
    sh.kv("Roof run-off area (area x coefficient, m2)", '=SUMIFS(SF_RUNOFF,SF_CAT,"Roof")+SUMIFS(SF_RUNOFF,SF_CAT,"Green roof")', "calc", FMT_AREA, name="RWH_RA")
    sh.kv("Storage tanks and recharge structures for roof run-off (m3)", None, "in", FMT_NUM, name="RWH_Prov")
    sh.kv("Mandatory capture (% of average peak-month rainfall)", '=IF(ISNUMBER(RWH_Avg),INDEX(RWH_MR,MATCH(RWH_Avg,RWH_T,1)),"")', "calc", "0.0%", name="RWH_ReqPct")
    sh.kv("Mandatory capture volume (m3)", '=IF(ISNUMBER(RWH_ReqPct),RWH_RA*RWH_Avg/1000*RWH_ReqPct,"")', "calc", FMT_NUM, name="RWH_Req")
    sh.kv("Capture achieved (% of average peak-month rainfall)", '=IF(AND(ISNUMBER(RWH_Avg),N(RWH_RA)>0),N(RWH_Prov)/(RWH_RA*RWH_Avg/1000),"")', "res", "0.0%", name="RWH_Ach")
    ca = 'IF(LEFT(RWH_Case,6)="Case A",1,2)'
    sh.kv("CR1: 2 points need", '=IF(ISNUMBER(RWH_Avg),INDEX(CHOOSE(%s,RWH_P2,RWH_B2),MATCH(RWH_Avg,RWH_T,1)),"")' % ca, "calc", "0.0%", name="RWH_N2")
    sh.kv("CR1: 3 points need", '=IF(ISNUMBER(RWH_Avg),INDEX(CHOOSE(%s,RWH_P3,RWH_B3),MATCH(RWH_Avg,RWH_T,1)),"")' % ca, "calc", "0.0%", name="RWH_N3")
    sh.kv("CR1: 4 points need (new buildings)", '=IF(ISNUMBER(RWH_Avg),INDEX(CHOOSE(%s,RWH_P4,RWH_B4),MATCH(RWH_Avg,RWH_T,1)),"")' % ca, "calc", "0.0%", name="RWH_N4")
    sh.kv("CR1 points", '=IF(NOT(ISNUMBER(RWH_Ach)),0,IF(AND(Is_Existing=0,RWH_Ach>=RWH_N4),4,IF(RWH_Ach>=RWH_N3,3,IF(RWH_Ach>=RWH_N2,2,0))))', "calc", "0", name="RWH_Pts")
    sh.kv("Exemplary performance eligible?", '=IF(AND(ISNUMBER(RWH_Ach),ISNUMBER(RWH_Avg)),IF(RWH_Ach>=INDEX(IF(Is_Existing=1,CHOOSE(%s,RWH_EXE,RWH_BEXE),CHOOSE(%s,RWH_EXN,RWH_BEXN)),MATCH(RWH_Avg,RWH_T,1)),"Yes","No"),"No")' % (ca, ca), "calc", name="Ex_WC1")
    f3, l3 = yn(sh, ["Case B only: Ground Water Board does not recommend recharge, or water table less than 8 m (hydrology report)", "Filtering media before tanks, water bodies or storm drains"], "Check")
    mr = ('IF(LEFT(RWH_Case,6)="Case B",IF(C%d="Yes","Compliant","Not compliant"),IF(NOT(ISNUMBER(RWH_Req)),"Enter data",IF(AND(N(RWH_Prov)>=RWH_Req,C%d<>"No"),"Compliant","Not compliant")))') % (f3, f3 + 1)
    result(sh, "WC_MR1", mr=mr, heading="3. Result – WC MR1")
    result(sh, "WC_1", pts="=RWH_Pts", maxpts="new 4 / existing 3", stat='=IF(NOT(ISNUMBER(RWH_Ach)),"Enter data",IF(RWH_Pts>0,"Compliant","Not compliant"))', heading="4. Result – WC CR1")
    docs(sh, [("IMD rainfall data; run-off calculation for roof areas; storm-water layout with tank / pit sizes and sections; soil percolation report where used", "Both"),
              ("Case B: third-party hydrology report", "Both"), ("Photographs during and after construction", "Certification")], "5. Documents to submit")
    return sh


def wc_fixtures():
    sh = new_credit("WC MR2 & CR2", "WC Mandatory Requirement 2 and Credit 2 – Water Efficient Plumbing Fixtures (3 points)",
                    "FTE-based daily water use of the proposed fixtures against the Table 4 baseline at 3 bar (mandatory and points).", "WC")
    requirement(sh, [
        "MR2: aggregate fixture water use must not exceed the Table 4 baseline: WC full flush 6 L (1 use per male and female FTE), half flush 3 L (2 per female), urinal 4 L (2 per male), faucets 6 L/min x 15 s (4 uses), health faucet 6 L/min x 15 s (1), showerhead 10 L/min x 8 min (0.1; 1 for residential spaces). Flow rates at 3 bar. FTE includes visitors, 50 / 50 by default. [SVC Pilot]",
        "CR2: saving of at least 20% = 1, 25% = 2, 30% = 3. Exemplary: 35%. Treated wastewater and rainwater are not counted. [SVC Pilot]",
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
    sh.kv("Savings used for CR2 points", "=WC2_SavBase", "res", FMT_PCT, name="WC2_Sav")
    sh.kv("Exemplary performance eligible? (35% or more)", '=IF(AND(ISNUMBER(WC2_Sav),N(WC2_Sav)>=GV_WC2_EX),"Yes","No")', "calc", name="Ex_WC2")
    result(sh, "WC_MR2", mr='IF(NOT(ISNUMBER(WC2_SavBase)),"Enter data",IF(WC2_SavBase>=0,"Compliant","Not compliant"))', heading="3. Result – WC MR2")
    ptsf = "=" + ladder_pts("WC2_Sav", "LAD_WC2_T", "LAD_WC2_P")
    result(sh, "WC_2", pts=ptsf, maxpts=3, stat='=IF(NOT(ISNUMBER(WC2_Sav)),"Enter data",IF(%s>0,"Compliant","Not compliant"))' % ptsf[1:], heading="4. Result – WC CR2")
    docs(sh, [
        ("List of fixtures with make, model and flow rates; FTE occupancy calculation by shift and occupant group; water-use reduction calculation (this tab)", "Both"),
        ("Manufacturer cut-sheets showing flow at 3 bar (or the conversion calculation)", "Both"),
        ("Purchase invoices and photographs of installed fixtures", "Certification"),
    ], "5. Documents to submit")
    return sh



def wc3():
    sh = new_credit("WC CR3", "WC Credit 3 – Water Metering (1 point)", "", "WC")
    requirement(sh, ["Separate water meter for each building on the site, a separate meter for process requirements, and sub-meters for at least two of municipal supply, bore water, landscape, flushing or another major use. " + V])
    m1 = sh.kv("Separate water meter for each building?", None, "in", dv="L_YesNoNA", name="WC3_Bld")
    m2 = sh.kv("Separate water meter for process requirements?", None, "in", dv="L_YesNoNA", name="WC3_Proc")
    f, l = yn(sh, ["Municipal water supply", "Bore water", "Landscape", "Flushing", "Other major use"], "Sub-meter", opts="L_YesNo")
    sh.kv("Sub-meters provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="WC3_N")
    result(sh, "WC_3", pts='=IF(AND(WC3_Bld<>"No",WC3_Proc<>"No",WC3_Bld&WC3_Proc<>"",WC3_N>=GV_WC3_SUB),1,0)', maxpts=1,
           stat='=IF(WC3_Bld="","Enter data",IF(R_WC_3_PTS>0,"Compliant","Not compliant"))', heading="Result")
    docs(sh, [("Water metering schematic with meter list; photographs", "Both")], "Documents to submit")
    return sh
