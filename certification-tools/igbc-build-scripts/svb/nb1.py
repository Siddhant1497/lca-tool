"""Service Buildings (Pilot) stage 1: Guideline Values and Lists."""
import lib
from lib import *
import cities as _c

FV = "SVC Pilot (May 2020)"


def gv_sheet():
    sh = S("Guideline Values", widths={"A": 2, "B": 12, "C": 54, "D": 14, "E": 12, "F": 30, "G": 60}, standard=False)
    sh.span_end = "G"
    sh.cpl = 150
    sh.head("Guideline Values – IGBC Green Service Buildings (Pilot Version, May 2020)",
            "Every threshold, baseline and condition used by the credit tabs lives here once. Change a value here (yellow) and every calculation follows. "
            "The Source column states where the value comes from; where the guide is unclear or inconsistent the point is logged in 'Guideline Log'.")
    return sh


def gv_table(sh, heading, rows):
    sh.section(heading)
    sh.header(["Credit", "Parameter", "Value", "Unit / basis", "Source", "Note"])
    for name, credit, desc, val, fmt, src, note in rows:
        r = sh.r
        sh.cell("B%d" % r, credit, border=True)
        sh.cell("C%d" % r, desc, border=True)
        unit = None
        if isinstance(fmt, tuple):
            fmt, unit = fmt
        sh.cell("D%d" % r, val, "in", fmt, align="center")
        sh.cell("E%d" % r, unit, border=True, align="center")
        sh.cell("F%d" % r, src, border=True)
        sh.cell("G%d" % r, note, border=True, italic=True)
        sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(desc) / 54), math.ceil(len(src or "") / 30), math.ceil(len(note or "") / 62))
        add_name(name, sh.title, "D%d" % r)
        sh.r += 1


def gv_ladder(sh, heading, name, credit, desc, steps, fmt_thr, src, note="", pts_label="Points", text_points=False, strict=False):
    """steps: list of (threshold, points). Writes a leading 0->0 row. Names <name>_T and <name>_P."""
    sh.section(heading)
    sh.text([desc + (" Thresholds are 'more than' (strictly greater)." if strict else " Thresholds are 'at least'.")], bullet=False, italic=True)
    sh.header(["Credit", "Step", "Threshold", pts_label, "Source", "Note"])
    first = sh.r
    rows = [(0, "" if text_points else 0)] + list(steps)
    for i, (t, p) in enumerate(rows):
        t = round(t, 6) if isinstance(t, float) else t
        r = sh.r
        sh.cell("B%d" % r, credit, border=True)
        sh.cell("C%d" % r, "Below first threshold" if i == 0 else "Step %d" % i, border=True)
        sh.cell("D%d" % r, t, "in" if i else "calc", fmt_thr if i else None, align="center")
        sh.cell("E%d" % r, p, "in" if i else "calc", align="center")
        sh.cell("F%d" % r, src if i == 1 else None, border=True)
        sh.cell("G%d" % r, note if i == 1 else None, border=True, italic=True)
        sh.r += 1
    last = sh.r - 1
    add_name(name + "_T", sh.title, "D%d:D%d" % (first, last))
    add_name(name + "_P", sh.title, "E%d:E%d" % (first, last))


ZONES = ["Composite", "Hot-Dry", "Warm-Humid", "Temperate", "Cold"]


def gv_zone_table(sh, heading, prefix, credit, rows, src, note=""):
    """rows: (key, label, [5 values], fmt). Names <prefix>_<key> (row of 5) and <prefix>_ZONES."""
    sh.section(heading)
    sh.header(["Credit", "Parameter"] + ZONES + ["Source"], height=32)
    hdr = sh.r - 1
    add_name(prefix + "_ZONES", sh.title, "D%d:H%d" % (hdr, hdr))
    for key, label, vals, fmt in rows:
        r = sh.r
        sh.cell("B%d" % r, credit, border=True)
        sh.cell("C%d" % r, label, border=True)
        for i, v in enumerate(vals):
            sh.cell("%s%d" % ("DEFGH"[i], r), v, "in", fmt, align="center")
        sh.cell("I%d" % r, src, border=True)
        sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(label) / 54))
        add_name("%s_%s" % (prefix, key), sh.title, "D%d:H%d" % (r, r))
        sh.r += 1
    if note:
        sh.note_row(note)
    sh.ws.column_dimensions["H"].width = 14
    sh.ws.column_dimensions["I"].width = 28


def gv_ladder2(sh, heading, name, credit, desc, steps, fmt_thr, src, note=""):
    """Ladder whose steps can each be 'at least' or 'more than'. steps: (threshold, points, strict).
    Column F holds the threshold actually compared: a 'more than' step adds 0.000000001. Names <name>_T (column F) and <name>_P."""
    sh.section(heading)
    if desc:
        sh.text([desc], bullet=False, italic=True)
    sh.header(["Credit", "Step", "Threshold", "Comparison", "Points", "Threshold compared", "Source"])
    first = sh.r
    rows = [(0, 0, False)] + list(steps)
    for i, (t, p, st) in enumerate(rows):
        t = round(t, 6) if isinstance(t, float) else t
        r = sh.r
        sh.cell("B%d" % r, credit, border=True)
        sh.cell("C%d" % r, "Below first threshold" if i == 0 else "Step %d" % i, border=True)
        sh.cell("D%d" % r, t, "in" if i else "calc", fmt_thr if i else None, align="center")
        sh.cell("E%d" % r, ("more than" if st else "at least") if i else "", "in" if i else "calc", align="center")
        sh.cell("F%d" % r, p, "in" if i else "calc", align="center")
        sh.cell("G%d" % r, '=IF(E%d="more than",D%d+0.000000001,D%d)' % (r, r, r) if i else 0, "calc", fmt_thr, align="center")
        sh.cell("H%d" % r, src if i == 1 else None, border=True)
        sh.r += 1
    last = sh.r - 1
    sh.dv_list("E%d:E%d" % (first + 1, last), ["at least", "more than"])
    if note:
        sh.note_row(note)
    add_name(name + "_T", sh.title, "G%d:G%d" % (first, last))
    add_name(name + "_P", sh.title, "F%d:F%d" % (first, last))


def build_gv():
    sh = gv_sheet()
    gv_table(sh, "1. General", [
        ("GV_FTE_HRS", "General", "Hours per day for one FTE occupant", 8, (FMT_INT, "h/day"), FV, ""),
        ("GV_MALE_SHARE", "General", "Default male share of occupants", 0.5, FMT_PCT, FV, ""),
        ("GV_SVC_BUA", "Scope", "Service buildings: built-up area per building, below", 2500, FMT_AREA, FV + " p6", "Petro, police, sub, bus and fire stations; 3 habitable floors or fewer."),
        ("GV_OFF_BUA", "Scope", "Offices, banks, OPD healthcare, retail, mixed-use offices: BUA per building, below", 1500, FMT_AREA, FV + " p6", ""),
        ("GV_SCOPE_FLOORS", "Scope", "Habitable floors, at most", 3, FMT_INT, FV + " p6", ""),
        ("GV_TENANT_MAX", "Scope", "Tenant-occupied share of BUA in mixed-use buildings, at most", 0.35, FMT_PCT, FV + " p6", ""),
        ("GV_RISK_MARGIN", "Review", "Review Checks: flag a result within this relative margin of its threshold", 0.05, FMT_PCT, "Workbook setting", "Not a guideline value."),
    ])
    sh.section("2. Certification levels (new and existing buildings)")
    sh.text(["New buildings (of 60): Certified 30, Silver 36, Gold 42, Platinum 51. Existing buildings (of 50): Certified 25, Silver 30, Gold 35, Platinum 43. [SVC Pilot p9, p14]"], bullet=False, italic=True)
    sh.header(["Credit", "Level", "New from", "Existing from", "Used for this project", "Source"])
    lv = [("Below Certified", 0, 0), ("Certified", 30, 25), ("Silver", 36, 30), ("Gold", 42, 35), ("Platinum", 51, 43)]
    f = sh.r
    for i, (nm, n, e) in enumerate(lv):
        r = sh.r
        sh.cell("B%d" % r, "General", border=True)
        sh.cell("C%d" % r, "" if i == 0 else nm, "calc" if i == 0 else None, border=True)
        sh.cell("D%d" % r, n, "in" if i else "calc", FMT_INT, align="center")
        sh.cell("E%d" % r, e, "in" if i else "calc", FMT_INT, align="center")
        sh.cell("F%d" % r, "=IF(Is_Existing=1,E%d,D%d)" % (r, r), "calc", FMT_INT, align="center")
        sh.cell("G%d" % r, FV if i == 1 else None, border=True)
        sh.r += 1
    l = sh.r - 1
    add_name("LAD_LEVEL_T", sh.title, "F%d:F%d" % (f, l))
    add_name("LAD_LEVEL_P", sh.title, "C%d:C%d" % (f, l))

    gv_table(sh, "3. Site Planning and Design (SPD)", [
        ("GV_SPD2_TURF", "SPD CR2", "Turf in the vegetated area, at most", 0.25, FMT_PCT, FV + " p18", ""),
        ("GV_SPD2_SAPLINGS", "SPD CR2 B", "Tree saplings per 500 m2 of site (existing and transplanted count)", 4, FMT_INT, FV + " p19", ""),
        ("GV_SPD2_PER", "SPD CR2 B", "Site area per sapling block", 500, FMT_AREA, FV + " p19", ""),
        ("GV_SPD2_EX", "SPD CR2", "Exemplary: vegetated share of site, more than", 0.175, FMT_PCT, FV + " p19", ""),
        ("GV_SPD3_NONROOF", "SPD CR3 A", "Non-roof impervious area treated, at least", 0.50, FMT_PCT, FV + " p20 (underlined)", ""),
        ("GV_SPD3_ROOF", "SPD CR3 B", "Roof area with high-SRI material and / or vegetation, at least", 0.95, FMT_PCT, FV + " p21 (underlined)", ""),
        ("GV_SPD3_SRI_LOW", "SPD CR3", "Roof SRI minimum, low-sloped roof (up to 2:12)", 78, FMT_INT, FV, ""),
        ("GV_SPD3_SRI_STEEP_MIN", "SPD CR3", "Roof SRI minimum, steep-sloped roof", 29, FMT_INT, FV, ""),
        ("GV_SPD3_SRI_STEEP_MAX", "SPD CR3", "Roof SRI maximum, steep-sloped roof", 64, FMT_INT, FV, ""),
        ("GV_SPD3_EX_NR", "SPD CR3", "Exemplary: non-roof treated, more than", 0.95, FMT_PCT, FV, ""),
        ("GV_SPD3_EX_VEG", "SPD CR3", "Exemplary: roof covered with vegetation only, more than", 0.95, FMT_PCT, FV, ""),
        ("GV_SPD4_N", "SPD CR4", "Green education activities needed (of 3)", 2, FMT_INT, FV, ""),
    ])
    gv_ladder2(sh, "3a. SPD CR2 Case A – natural topography and vegetation (share of site)", "LAD_SPD2", "SPD CR2", "", [(0.125, 1, False), (0.15, 2, False)], FMT_PCT, FV + " p18", "Underlined > on the page (at least).")

    gv_table(sh, "4. Water Conservation (WC)", [
        ("GV_WC_DESIGN_P", "WC MR2 / CR2", "Reporting pressure for flow fixtures", 3, (FMT_NUM, "bar"), FV, ""),
        ("GV_WC3_SHOWER_P", "WC MR2 / CR2", "Reporting pressure for showerheads", 3, (FMT_NUM, "bar"), FV, ""),
        ("GV_WC_SHOWER_RES", "WC MR2", "Shower uses per occupant per day, residential spaces", 1, FMT_NUM, FV, "Other occupants: 0.1."),
        ("GV_WC2_EX", "WC CR2", "Exemplary: saving over baseline, at least", 0.35, FMT_PCT, FV + " p33", ""),
        ("GV_WC3_SUB", "WC CR3", "Sub-meters needed", 2, FMT_INT, FV, "Plus a meter per building and a process meter."),
    ])
    sh.section("4a. Rainwater harvesting, roof – one-day rainfall as % of average peak-month rainfall")
    sh.text(["MR1 = mandatory capture (Case A). CR1 Case A / Case B (high water table): 2, 3 and 4 points (4 points new buildings only). Exemplary for new and existing buildings. [SVC Pilot WC MR1, CR1, Tables 2, 5-8]"], bullet=False, italic=True)
    sh.header(["Credit", "Band (mm)", "From (mm)", "MR1", "A: 2", "A: 3", "A: 4", "B: 2", "B: 3", "B: 4", "Ex A new", "Ex B new", "Ex A existing", "Ex B existing"], height=32)
    bands = [("Up to 250", 0, 0.09, 0.12, 0.15, 0.18, 0.06, 0.09, 0.12, 0.21, 0.15, 0.18, 0.12),
             ("251 - 350", 251, 0.075, 0.10, 0.125, 0.15, 0.05, 0.075, 0.10, 0.175, 0.125, 0.15, 0.10),
             ("351 - 500", 351, 0.06, 0.08, 0.10, 0.12, 0.04, 0.06, 0.08, 0.14, 0.10, 0.12, 0.08),
             ("501 - 700", 501, 0.045, 0.06, 0.075, 0.09, 0.03, 0.045, 0.06, 0.105, 0.075, 0.09, 0.06),
             ("701 and above", 701, 0.03, 0.04, 0.05, 0.06, 0.02, 0.03, 0.04, 0.07, 0.05, 0.06, 0.04)]
    first = sh.r
    for row in bands:
        r = sh.r
        sh.cell("B%d" % r, "WC MR1 / CR1", border=True)
        sh.cell("C%d" % r, row[0], border=True)
        sh.cell("D%d" % r, row[1], "in", FMT_INT, align="center")
        for col, v in zip("EFGHIJKLMNO", row[2:]):
            sh.cell("%s%d" % (col, r), v, "in", "0.0%", align="center")
        sh.r += 1
    last = sh.r - 1
    for nm, col in (("RWH_T", "D"), ("RWH_MR", "E"), ("RWH_P2", "F"), ("RWH_P3", "G"), ("RWH_P4", "H"), ("RWH_B2", "I"), ("RWH_B3", "J"), ("RWH_B4", "K"),
                    ("RWH_EXN", "L"), ("RWH_BEXN", "M"), ("RWH_EXE", "N"), ("RWH_BEXE", "O")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, first, col, last))
    for c in "IJKLMNO":
        sh.ws.column_dimensions[c].width = 11
    gv_ladder2(sh, "4b. WC CR2 – fixture saving over baseline", "LAD_WC2", "WC CR2", "", [(0.20, 1, False), (0.25, 2, False), (0.30, 3, False)], FMT_PCT, FV + " p33", "Printed as 'x% less than baseline'; read as at least.")
    sh.section("4c. WC MR2 / CR2 baseline (Table 4, at 3 bar)")
    sh.header(["Fixture", "Baseline", "Baseline (repeat)", "Unit", "Duration (min)", "Uses per male FTE", "Uses per female FTE"], height=32)
    fx = [("WC - full flush", 6, "L/flush", 1, 1, 1), ("WC - half flush", 3, "L/flush", 1, 0, 2), ("Urinal", 4, "L/flush", 1, 2, 0),
          ("Faucet / tap", 6, "L/min", 0.25, 4, 4), ("Health faucet", 6, "L/min", 0.25, 1, 1), ("Kitchen faucet", 6, "L/min", 0.25, 0, 0),
          ("Showerhead / hand-held spray", 10, "L/min", 8, 0.1, 0.1)]
    first = sh.r
    for nm, b, un, du, um, uf in fx:
        r = sh.r
        sh.cell("B%d" % r, nm, border=True)
        sh.cell("C%d" % r, b, "in", FMT_NUM, align="center")
        sh.cell("D%d" % r, "=C%d" % r, "calc", FMT_NUM, align="center")
        sh.cell("E%d" % r, un, border=True, align="center")
        sh.cell("F%d" % r, du, "in", FMT_NUM, align="center")
        sh.cell("G%d" % r, um, "in", FMT_NUM, align="center")
        sh.cell("H%d" % r, uf, "in", FMT_NUM, align="center")
        sh.r += 1
    last = sh.r - 1
    for nm, col in (("FX_NAME", "B"), ("FX_BASE", "C"), ("FX_ENH", "D"), ("FX_UNIT", "E"), ("FX_DUR", "F"), ("FX_USE_M", "G"), ("FX_USE_F", "H")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, first, col, last))

    gv_table(sh, "5. Energy Efficiency (EE)", [
        ("GV_EE_AC_PRES", "EE MR1 / CR2", "Prescriptive route only if AC area is at most this share of regularly occupied area (non-service buildings)", 0.25, FMT_PCT, FV + " p36", "Service buildings may use either route."),
        ("GV_EE_LPD_MR", "EE MR1 Opt 2", "LPD reduction (interior, exterior, parking) over ASHRAE 90.1-2013 / ECBC 2017, at least", 0.10, FMT_PCT, FV, ""),
        ("GV_EE_MR_UNIT_STAR", "EE MR1 Opt 2", "Unitary / split up to 10.5 kWr air-cooled: BEE star, at least", 3, FMT_INT, FV, ""),
        ("GV_EE_MR_WC_COP", "EE MR1 Opt 2", "Above 10.5 kWr water-cooled: COP, at least", 3.3, FMT_NUM, FV, ""),
        ("GV_EE_MR_AC_COP", "EE MR1 Opt 2", "Above 10.5 kWr air-cooled: COP, at least", 2.8, FMT_NUM, FV, ""),
        ("GV_EE_MR_FAN_STAR", "EE MR1 Opt 2", "Fans: BEE star rating, at least", 3, FMT_INT, FV, ""),
        ("GV_EE_WWR", "EE CR2 Opt 2", "Glazing points not available when WWR is above", 0.40, FMT_PCT, FV, ""),
        ("GV_EE2_ENV_N", "EE CR2 Opt 2", "Envelope measures that must meet Appendix II before envelope points are awarded", 3, FMT_INT, FV, "1 point per measure; maximum 3."),
        ("GV_EE2_PB_MAX", "EE CR2 Opt 2", "Prescriptive points, maximum", 8, FMT_INT, FV, ""),
        ("GV_EE2_FAN", "EE CR2 Opt 2", "Fans at BEE 5-star or with DC motors, share, at least", 0.75, FMT_PCT, FV, "5-star = 1 point; DC motors = 2 points."),
        ("GV_EE2_HP_COP", "EE CR2 Opt 2", "Heat pump COP for hot water, at least", 3.2, FMT_NUM, FV, ""),
        ("GV_EE2_EX_NEW", "EE CR2", "Exemplary simulation saving: new buildings, more than", 0.34, FMT_PCT, FV, ""),
        ("GV_EE2_EX_EXIST", "EE CR2", "Exemplary simulation saving: existing buildings, more than", 0.30, FMT_PCT, FV, ""),
        ("GV_EE2_EX_LPD", "EE CR2", "Exemplary prescriptive: LPD reduction, at least", 0.50, FMT_PCT, FV, ""),
        ("GV_EE3_EX", "EE CR3", "Exemplary on-site RE share, at least", 0.14, FMT_PCT, FV, ""),
        ("GV_EE4_SHARE", "EE CR4", "Appliance rated power at BEE 3-star or better, at least", 0.50, FMT_PCT, FV, ""),
        ("GV_EE5_SUB", "EE CR5", "Energy sub-meters needed", 3, FMT_INT, FV, "Plus a meter per building and a process meter."),
        ("GV_EE1_PRES_MAX", "EE CR1 Opt 2", "Passive measures, 1 point each, maximum", 3, FMT_INT, FV, ""),
    ])
    gv_zone_table(sh, "5a. EE CR2 Option 2 – envelope limits by climate zone (Appendix II, WWR below 40%)", "ENV", "EE CR2", [
        ("SHGC", "Glazing SHGC, maximum", [0.32, 0.32, 0.32, 0.40, 0.8], "0.00"),
        ("GLZ", "Glazing U-value, maximum (W/m2K)", [3.3, 3.3, 3.3, 5.7, 3.3], "0.00"),
        ("WALL", "Wall assembly U-value, maximum (W/m2K)", [1.8, 1.8, 1.8, 1.8, 0.8], "0.00"),
        ("ROOF", "Roof assembly U-value, maximum (W/m2K)", [0.5, 0.5, 0.5, 0.75, 0.5], "0.00"),
    ], FV + " p48")
    gv_ladder2(sh, "5b. EE CR1 Option 1 – energy saved by passive measures", "LAD_EE1", "EE CR1", "", [(0.02, 1, False), (0.03, 2, False), (0.04, 3, False)], FMT_PCT, FV + " p38")
    gv_ladder2(sh, "5c. EE CR2 Option 1 – energy cost saving, new buildings", "LAD_EE2_NEW", "EE CR2", "", [(round(0.14 + 0.02 * k, 4), k + 1, False) for k in range(10)], FMT_PCT, FV + " p43")
    gv_ladder2(sh, "5d. EE CR2 Option 1 – energy cost saving, existing buildings", "LAD_EE2_EXIST", "EE CR2", "", [(round(0.10 + 0.02 * k, 4), k + 1, False) for k in range(10)], FMT_PCT, FV + " p43")
    gv_ladder2(sh, "5e. EE CR2 Option 2 – LPD reduction", "LAD_EE2_LPD", "EE CR2", "", [(0.20, 1, False), (0.30, 2, False), (0.40, 3, False)], FMT_PCT, FV + " p44")
    gv_ladder2(sh, "5f. EE CR2 Option 2 – unitary AC BEE star rating", "LAD_EE2_UNIT", "EE CR2", "", [(4, 1, False), (5, 2, False)], FMT_INT, FV + " p45")
    gv_ladder2(sh, "5g. EE CR2 Option 2 – VRF / chiller efficiency over ECBC 2017", "LAD_EE2_EFF", "EE CR2", "", [(0.05, 1, False), (0.10, 2, False)], FMT_PCT, FV + " p45")
    gv_ladder2(sh, "5h. EE CR3 – on-site RE share of total annual energy", "LAD_EE3", "EE CR3", "", [(0.04, 1, False), (0.06, 2, False), (0.08, 3, False), (0.10, 4, False), (0.12, 5, False)], FMT_PCT, FV + " p49")

    gv_table(sh, "6. Building Materials and Resources (BMR)", [
        ("GV_BMR1_YEARS", "BMR CR1", "Procurement policy validity, at least", 3, (FMT_INT, "years"), FV, ""),
        ("GV_BMR3_TECH", "BMR CR3", "Alternative construction technologies", 2, FMT_INT, FV, "Points."),
        ("GV_BMR3_MAT", "BMR CR3", "Alternative construction materials", 1, FMT_INT, FV, "Points."),
        ("GV_BMR4_WOOD", "BMR CR4", "Alternate wood share of wood cost, at least", 0.50, FMT_PCT, FV + " p57", ""),
        ("GV_BMR4_EX", "BMR CR4", "Exemplary: alternate wood share, more than", 0.75, FMT_PCT, FV, ""),
        ("GV_BMR5_DIV", "BMR CR5", "Construction waste diverted, at least", 0.75, FMT_PCT, FV + " p59", ""),
    ])
    gv_table(sh, "7. Health and Well-being (HWB)", [
        ("GV_IEQ1_NV_SMALL", "HWB MR1", "Openable area share, regularly occupied spaces below 100 m2", 0.08, FMT_PCT, FV + " p61", ""),
        ("GV_IEQ1_NV_LARGE", "HWB MR1", "Openable area share, regularly occupied spaces of 100 m2 or more", 0.12, FMT_PCT, FV + " p61", ""),
        ("GV_IEQ1_NV_CUT", "HWB MR1", "Space size dividing the limits", 100, FMT_AREA, FV, ""),
        ("GV_HWB_AC_UNIT", "HWB MR1", "Unitary AC below this share of regularly occupied area may use the non-AC criteria", 0.25, FMT_PCT, FV, ""),
        ("GV_HWB2_PAINT", "HWB CR2", "Interior wall and ceiling area with compliant paints, at least", 0.95, FMT_PCT, FV, ""),
        ("GV_HWB5_GWP", "HWB CR5", "Refrigerant GWP, below", 750, FMT_INT, FV, "With ODP 0; or HFC."),
        ("GV_HWB5_SMALL", "HWB CR5", "Units with less refrigerant than this are excluded (kg)", 0.25, FMT_NUM, FV, ""),
    ])
    gv_ladder2(sh, "7a. HWB CR1 – daylit regularly occupied area", "LAD_HWB1", "HWB CR1", "", [(0.75, 1, False), (0.95, 2, False)], FMT_PCT, FV + " p64")
    sh.section("7b. HWB CR2 – VOC limits (g/L, less water)")
    sh.header(["Product", "Limit (g/L)", "Category"])
    voc = [("Paint – non-flat (glossy)", 150, "Paint"), ("Paint – flat (mat)", 50, "Paint"), ("Metallic / anti-corrosive / anti-rust paint", 250, "Paint"), ("Clear wood finish – varnish", 350, "Paint"),
           ("Clear wood finish – lacquer", 550, "Paint"), ("Floor coating", 100, "Paint"),
           ("Glazing adhesive", 100, "Adhesive"), ("Ceramic tile adhesive", 65, "Adhesive"), ("Drywall and panel adhesive", 50, "Adhesive"), ("Wood substrate adhesive", 30, "Adhesive"),
           ("Wood flooring adhesive", 100, "Adhesive"), ("HVAC duct insulation adhesive", 350, "Adhesive"), ("Indoor carpet adhesive", 50, "Adhesive"), ("Multipurpose construction adhesive", 70, "Adhesive")]
    f = sh.r
    for nm, v, cat in voc:
        r = sh.r
        sh.cell("B%d" % r, nm, border=True)
        sh.cell("C%d" % r, v, "in", FMT_INT, align="center")
        sh.cell("D%d" % r, cat, border=True)
        sh.r += 1
    l = sh.r - 1
    add_name("VOC_NAME", sh.title, "B%d:B%d" % (f, l))
    add_name("VOC_LIM", sh.title, "C%d:C%d" % (f, l))
    add_name("VOC_CAT", sh.title, "D%d:D%d" % (f, l))
    gv_table(sh, "8. Green Measures and Innovation (GM, IP)", [
        ("GV_GM_KM", "GM CR1", "Measures within this radial distance", 250, (FMT_INT, "km"), FV, ""),
        ("GV_IP1_INNOV", "IP CR1", "Innovation points, maximum", 2, FMT_INT, FV, ""),
        ("GV_IP1_EXEMP", "IP CR1", "Exemplary performance points, maximum", 2, FMT_INT, FV, ""),
    ])
    sh.freeze("A4")
    return sh


def build_lists():
    sh = S("Lists", widths={"A": 2, "B": 26, "C": 14, "D": 16, "E": 4, "F": 46, "G": 14, "H": 28, "I": 4, "J": 30}, standard=False)
    sh.span_end = "J"
    sh.head("Lists used by drop-downs (do not delete)",
            "City / climate-zone list is from the IGBC RETV template (Apr 2024) plus cold-zone cities from Annexure 6 of Green Homes (the guide refers to the NBC 2016 climate map in Appendix I). Roof run-off coefficients are from WC MR1 Table 3 (SVC Pilot); only roofs count for rainwater harvesting.")
    cities = list(_c.cities)
    cities.sort(key=lambda x: (x[0].startswith("Other"), x[0]))
    sh.header(["City", "Latitude band", "Climate zone"])
    first = sh.r
    for c, lat, z in cities:
        sh.cell("B%d" % sh.r, c, border=True)
        sh.cell("C%d" % sh.r, lat, border=True, align="center")
        sh.cell("D%d" % sh.r, z, border=True, align="center")
        sh.r += 1
    last = sh.r - 1
    add_name("CITY_LIST", sh.title, "B%d:B%d" % (first, last))
    add_name("CITY_ZONE", sh.title, "D%d:D%d" % (first, last))
    sh.note_row("Check the climate zone against the Annexure I map; use the override on Project Inputs if they differ.")

    r = 5
    for i, h in enumerate(["Surface type (WC MR1 table)", "Run-off coefficient", "Category"]):
        c = sh.ws.cell(r, 6 + i)
        c.value = h
        c.font = fnt(11, True)
        c.fill = F_HDR
        c.border = BORDER
        c.alignment = Alignment(wrap_text=True, horizontal="center")
    surfaces = [
        ("Cemented / tiled roof", 0.95, "Roof"),
        ("Corrugated GI sheet roof", 0.95, "Roof"),
        ("Roof garden (<100 mm)", 0.50, "Green roof"),
        ("Roof garden (100-200 mm)", 0.30, "Green roof"),
        ("Roof garden (201-500 mm)", 0.20, "Green roof"),
        ("Roof garden (>500 mm)", 0.10, "Green roof"),
        ("Turf", 0.35, "Ground softscape - turf"),
        ("Vegetation", 0.25, "Ground softscape - other"),
        ("Concrete / paved hardscape", 0.95, "Hardscape"),
        ("Open-grid / grass pavers", 0.50, "Hardscape"),
        ("Water body", 0.00, "Water"),
        ("Other roof (enter coefficient)", None, "Roof"),
        ("Other hardscape (enter coefficient)", None, "Hardscape"),
        ("Other softscape (enter coefficient)", None, "Ground softscape - other"),
    ]
    for i, (n, k, cat) in enumerate(surfaces):
        rr = r + 1 + i
        sh.cell("F%d" % rr, n, border=True)
        sh.cell("G%d" % rr, k, border=True, fmt="0.00", align="center")
        sh.cell("H%d" % rr, cat, border=True)
    f, l = r + 1, r + len(surfaces)
    add_name("SURF_TYPE", sh.title, "F%d:F%d" % (f, l))
    add_name("SURF_COEF", sh.title, "G%d:G%d" % (f, l))
    add_name("SURF_CAT", sh.title, "H%d:H%d" % (f, l))
    sh.note_row("Table 5 gives one coefficient per surface type (no slope bands). Use 'Other' rows with a justified coefficient for surfaces not listed.")

    lists = {
        "YesNo": ["Yes", "No"],
        "YesNoNA": ["Yes", "No", "N/A"],
        "Stage": ["Precertification", "Certification"],
        "CondType": ["Air-conditioned", "Partly air-conditioned", "Non-air-conditioned"],
                "UseCat": ["Office / administration", "Bank", "Retail", "Healthcare (out-patient)", "Petro / gas station", "Police station", "Sub station", "Bus station", "Fire station", "Residential (staff)", "Other"],
        "SpaceUse": ["Regularly occupied", "Not regularly occupied"],
        "VentMode": ["Mechanical (AC)", "Mechanical (non-AC)", "Natural"],
        "Activity": ["Low (office, conference, workstation, cafeteria)", "Medium (retail, mall)"],
        "Slope": ["Low-sloped (below 2:12)", "Steep-sloped (above 2:12)"],
        "FixtureCat": ["WC - full flush", "WC - half flush", "WC - single flush", "Urinal", "Faucet / tap", "Health faucet", "Kitchen faucet", "Showerhead / hand-held spray"],
        "PlantType": [],
                        "Cert": ["GreenPro", "Other Type 1 ecolabel", "None"],
                "WaterSrc": ["Municipal / potable", "Bore / well", "Treated wastewater (in-situ)", "Rainwater (captive)", "AC condensate", "Purchased treated wastewater"],
        "Tree": ["Existing retained", "Existing transplanted", "New sapling"],
        "Stars": ["3", "4", "5"],
        "Stream": ["Organic", "Dry / recyclable", "Sanitary / medical", "Special care"],
    }
    del lists["PlantType"]
    r = 5
    sh.ws.column_dimensions["L"].width = 44
    for nm, items in lists.items():
        c = sh.ws.cell(r, 12)
        c.value = nm
        c.font = fnt(11, True)
        c.fill = F_HDR
        c.border = BORDER
        r += 1
        f = r
        for it in items:
            cc = sh.ws.cell(r, 12)
            cc.value = it
            cc.font = fnt(11)
            cc.border = BORDER
            r += 1
        add_name("L_" + nm, sh.title, "L%d:L%d" % (f, r - 1))
        r += 1
    return sh
