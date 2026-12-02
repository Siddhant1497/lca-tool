"""Factory V2.0 stage 1: Guideline Values and Lists."""
import lib
from lib import *
import cities as _c

FV = "Factory V2.0 + 1st Addendum (Apr 2025)"


def gv_sheet():
    sh = S("Guideline Values", widths={"A": 2, "B": 12, "C": 54, "D": 14, "E": 12, "F": 30, "G": 60}, standard=False)
    sh.span_end = "G"
    sh.cpl = 150
    sh.head("Guideline Values – IGBC Green Factory Building V2.0 (with First Addendum, April 2025)",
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


def build_gv():
    sh = gv_sheet()
    gv_table(sh, "1. General", [
        ("GV_FTE_HRS", "General", "Hours per day for one FTE occupant", 8, (FMT_INT, "h/day"), FV, "Visitors and part-time: hours per day divided by 8."),
        ("GV_MALE_SHARE", "General", "Default male share of occupants", 0.5, FMT_PCT, FV, "WC MR2: 50% male and female by default."),
        ("GV_RISK_MARGIN", "Review", "Review Checks: flag a result within this relative margin of its threshold", 0.05, FMT_PCT, "Workbook setting", "Not a guideline value."),
    ])
    sh.section("2. Certification levels (new and existing factories)")
    sh.text(["New factory (of 100): Certified 50-59, Silver 60-69, Gold 70-79, Platinum 80-100. Existing factory (of 85): Certified 43-50, Silver 51-58, Gold 59-67, Platinum 68-85. [FV]"], bullet=False, italic=True)
    sh.header(["Credit", "Level", "New factory from", "Existing factory from", "Used for this project", "Source"])
    lv = [("Below Certified", 0, 0), ("Certified", 50, 43), ("Silver", 60, 51), ("Gold", 70, 59), ("Platinum", 80, 68)]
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

    gv_table(sh, "3. Site Selection and Planning (SSP)", [
        ("GV_SSP1_DIST", "SSP CR1", "Walking distance to public transport", 2000, (FMT_INT, "m"), FV, "2.0 km from the main entrance."),
        ("GV_SSP1_SHUTTLE", "SSP CR1 Opt 2", "Shuttle service for at least this share of employees", 0.50, FMT_PCT, FV, ""),
        ("GV_SSP2_DIST", "SSP CR2", "Category 1 amenities within", 2000, (FMT_INT, "m"), FV, "From the factory entrance."),
        ("GV_SSP2_N", "SSP CR2", "Amenities needed in each category", 3, FMT_INT, FV, "1 point per category."),
        ("GV_SSP3_EX", "SSP CR3", "Exemplary: natural topography / landscape on ground, more than", 0.40, FMT_PCT, FV, ""),
        ("GV_SSP4_SRI_LOW", "SSP CR4", "Roof SRI minimum, low-sloped roof (below 2:12)", 78, FMT_INT, FV, ""),
        ("GV_SSP4_SRI_STEEP_MIN", "SSP CR4", "Roof SRI minimum, steep-sloped roof (above 2:12)", 29, FMT_INT, FV, ""),
        ("GV_SSP4_SRI_STEEP_MAX", "SSP CR4", "Roof SRI maximum, steep-sloped roof", 64, FMT_INT, FV, ""),
        ("GV_SSP4_HARD_MIN", "SSP CR4", "Non-roof hardscape SRI, minimum", 29, FMT_INT, FV, ""),
        ("GV_SSP4_HARD_MAX", "SSP CR4", "Non-roof hardscape SRI, maximum", 64, FMT_INT, FV, ""),
        ("GV_SSP4_EX", "SSP CR4", "Exemplary: UHI measures on this share of roof area", 0.95, FMT_PCT, FV, ""),
        ("GV_SSP5_YEARS", "SSP CR5 Opt 2", "Eco-friendly transport agreement, minimum", 3, (FMT_INT, "years"), FV, ""),
        ("GV_SSP7_UP", "SSP CR7", "Fixture lumens at or above 90 degrees from nadir, maximum", 0.05, FMT_PCT, FV, ""),
        ("GV_SSP7_LPD", "SSP CR7", "Facade and exterior LPD reduction against ASHRAE 90.1-2016 Section 9.4.2-2, at least", 0.30, FMT_PCT, FV, ""),
        ("GV_SSP8_N", "SSP CR8", "Green education activities needed (of 3)", 2, FMT_INT, FV, ""),
        ("GV_SSP6_PARK_DIST", "SSP CR6", "Accessible parking within this distance of the entrance", 30, (FMT_INT, "m"), FV, ""),
    ])
    gv_ladder(sh, "3a. SSP CR3 Option 1 – natural topography / landscape on ground (share of site)", "LAD_SSP3A", "SSP CR3", "", [(0.20, 1), (0.30, 2)], FMT_PCT, FV, "Guide prints underlined > (at least).")
    gv_ladder(sh, "3b. SSP CR3 Option 2 – vegetation over built structures and ground (share of site)", "LAD_SSP3B", "SSP CR3", "", [(0.30, 1), (0.40, 2)], FMT_PCT, FV, "")
    gv_ladder(sh, "3c. SSP CR4 – heat island, roof and non-roof (share treated)", "LAD_SSP4", "SSP CR4", "Same steps for roof (2 points) and non-roof (2 points).",
              [(0.50, 1), (0.75, 2)], FMT_PCT, FV, "Guide prints a plain > here (more than).", strict=True)
    gv_ladder(sh, "3d. SSP CR5 Option 1 – EV charging infrastructure (share of total parking capacity)", "LAD_SSP5", "SSP CR5", "", [(0.10, 1), (0.20, 2)], FMT_PCT, FV, "Table prints plain values; read as at least.")

    gv_table(sh, "4. Water Conservation (WC)", [
        ("GV_WC_DESIGN_P", "WC MR2 / CR6", "Reporting pressure for flow fixtures", 4, (FMT_NUM, "bar"), FV, ""),
        ("GV_WC3_SHOWER_P", "WC MR2 / CR6", "Reporting pressure for showerheads", 4, (FMT_NUM, "bar"), FV, ""),
        ("GV_WC_SHOWER_RES", "WC MR2", "Shower uses per occupant per day (all occupants)", 0.1, FMT_NUM, FV, ""),
        ("GV_WC1_LAND", "WC CR1 / CR2", "Credits apply only if landscape covers at least this share of site", 0.15, FMT_PCT, FV, ""),
        ("GV_WC1_TURF1", "WC CR1", "Turf share of landscaped area, at most (1 point)", 0.30, FMT_PCT, FV, ""),
        ("GV_WC1_TURF2", "WC CR1", "Turf share of landscaped area, at most (2 points)", 0.20, FMT_PCT, FV, ""),
        ("GV_WC1_NATIVE", "WC CR1", "Drought-tolerant / native / adaptive share, at least (1 point)", 0.30, FMT_PCT, FV, ""),
        ("GV_WC1_SLOPE", "WC CR1", "Turf slope, maximum", 0.25, FMT_PCT, FV, ""),
        ("GV_WC1_EX", "WC CR1", "Exemplary: drought-tolerant / native share, more than", 0.75, FMT_PCT, FV, "Or 10% of landscape with fruit / vegetable plants."),
        ("GV_WC1_EX_FRUIT", "WC CR1", "Exemplary (alternative): fruit / vegetable-bearing plants, share of landscape", 0.10, FMT_PCT, FV, ""),
        ("GV_WC2_PER_PT", "WC CR2", "Irrigation measures per point (maximum 2 points)", 2, FMT_INT, FV, ""),
        ("GV_WC6_EX", "WC CR6", "Exemplary: savings over baseline, at least", 0.35, FMT_PCT, FV, ""),
        ("GV_WC7_TURF_LPD", "WC CR7", "Landscape water demand – turf", 6, (FMT_INT, "L/m2/day"), FV, ""),
        ("GV_WC7_OTHER_LPD", "WC CR7", "Landscape water demand – other planting", 2, (FMT_INT, "L/m2/day"), FV, ""),
        ("GV_WC7_DAYS", "WC CR7", "Watering days per year", 300, FMT_INT, FV, ""),
        ("GV_WC7_EX", "WC CR7", "Exemplary: water performance ratio, more than", 0.75, FMT_PCT, FV, ""),
    ])
    sh.section("4a. Rainwater harvesting – one-day rainfall as % of average peak-month rainfall")
    sh.text(["MR1 = mandatory capture (Case A). CR3 Case A = roof and non-roof; Case B = high groundwater table. [FV WC MR1, WC CR3, Tables 2, 5, 6, 7]"], bullet=False, italic=True)
    sh.header(["Credit", "Peak-month rainfall band (mm)", "From (mm)", "WC MR1", "A: 2 pts", "A: 3 pts", "A: 4 pts", "A: exemplary", "B: 2 pts", "B: 3 pts", "B: 4 pts", "B: exemplary"], height=32)
    bands = [("Up to 500", 0, 0.06, 0.08, 0.10, 0.12, 0.14, 0.04, 0.06, 0.08, 0.10), ("501 - 700", 501, 0.045, 0.06, 0.075, 0.09, 0.11, 0.03, 0.045, 0.06, 0.08),
             ("701 and above", 701, 0.03, 0.04, 0.05, 0.06, 0.08, 0.02, 0.03, 0.04, 0.06)]
    first = sh.r
    for row in bands:
        r = sh.r
        sh.cell("B%d" % r, "WC MR1 / CR3", border=True)
        sh.cell("C%d" % r, row[0], border=True)
        sh.cell("D%d" % r, row[1], "in", FMT_INT, align="center")
        for col, v in zip("EFGHIJKLM", row[2:]):
            sh.cell("%s%d" % (col, r), v, "in", "0.0%", align="center")
        sh.r += 1
    last = sh.r - 1
    for nm, col in (("RWH_T", "D"), ("RWH_MR", "E"), ("RWH_P2", "F"), ("RWH_P3", "G"), ("RWH_P4", "H"), ("RWH_EX", "I"), ("RWH_B2", "J"), ("RWH_B3", "K"), ("RWH_B4", "L"), ("RWH_BEX", "M")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, first, col, last))
    for c in "IJKLM":
        sh.ws.column_dimensions[c].width = 12
    gv_ladder(sh, "4b. WC CR5 – share of total water consumption metered", "LAD_WC5", "WC CR5", "", [(0.80, 1), (0.90, 2)], FMT_PCT, FV, "")
    gv_ladder(sh, "4c. WC CR6 – potable water savings over the baseline", "LAD_WC6", "WC CR6", "", [(0.15, 1), (0.20, 2), (0.25, 3), (0.30, 4)], FMT_PCT, FV, "")
    gv_ladder(sh, "4d. WC CR7 – water performance ratio (alternate / total water)", "LAD_WC7", "WC CR7", "", [(0.40, 1), (0.50, 2), (0.60, 3), (0.70, 4)], FMT_PCT, FV, "Table prints plain values; read as at least.")
    sh.section("4e. WC MR2 / CR6 baseline (Table 4 / Table 8, at 4 bar)")
    sh.text(["Daily uses per FTE. Faucet 15 s = 0.25 min; shower 8 min. The 'Kitchen faucet' row has zero uses because Table 4 has no separate kitchen row (list kitchen taps under 'Faucet / tap')."], bullet=False, italic=True)
    sh.header(["Fixture", "Baseline", "Baseline (repeat)", "Unit", "Duration (min)", "Uses per male FTE", "Uses per female FTE"], height=32)
    fx = [("WC - full flush", 6, "L/flush", 1, 1, 1), ("WC - half flush", 3, "L/flush", 1, 0, 2), ("Urinal", 3.8, "L/flush", 1, 2, 0),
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
        ("GV_EE_WWR", "EE MR2 / CR2", "Window-to-wall ratio dividing the SHGC limits", 0.40, FMT_PCT, FV, "Below 40% uses the first value."),
        ("GV_EE_MR_ROOF_AC", "EE MR2 Opt 1", "Roof assembly U-value, maximum – air-conditioned spaces", 1.2, (FMT_NUM, "W/m2K"), FV, ""),
        ("GV_EE_MR_ROOF_OT", "EE MR2 Opt 1", "Roof assembly U-value, maximum – other spaces", 1.5, (FMT_NUM, "W/m2K"), FV, ""),
        ("GV_EE_MR_WALL_AC", "EE MR2 Opt 1", "Wall assembly U-value, maximum – air-conditioned spaces", 1.5, (FMT_NUM, "W/m2K"), FV, ""),
        ("GV_EE_MR_WALL_OT", "EE MR2 Opt 1", "Wall assembly U-value, maximum – other spaces", 2.2, (FMT_NUM, "W/m2K"), FV, ""),
        ("GV_EE_MR_SHGC_AC_LO", "EE MR2 Opt 1", "SHGC non-north (all climates except cold), AC spaces, WWR below 40%", 0.40, FMT_NUM, FV, ""),
        ("GV_EE_MR_SHGC_AC_HI", "EE MR2 Opt 1", "SHGC non-north, AC spaces, WWR above 40%", 0.35, FMT_NUM, FV, ""),
        ("GV_EE_MR_SHGC_OT_LO", "EE MR2 Opt 1", "SHGC non-north, other spaces, WWR below 40%", 0.6, FMT_NUM, FV, ""),
        ("GV_EE_MR_SHGC_OT_HI", "EE MR2 Opt 1", "SHGC non-north, other spaces, WWR above 40%", 0.5, FMT_NUM, FV, ""),
        ("GV_EE_SHGC_COLD", "EE MR2 Opt 1", "SHGC, cold climate", 0.8, FMT_NUM, FV, ""),
        ("GV_EE_MR_LPD", "EE MR2 Opt 1", "LPD reduction over ASHRAE 90.1-2016 / NBC 2016, at least", 0.10, FMT_PCT, FV, "Interior, exterior and parking."),
        ("GV_EE_MR_UNIT_KW", "EE MR2 Opt 1", "Unitary / split / packaged capacity dividing the limits", 10.5, (FMT_NUM, "kWr"), FV, ""),
        ("GV_EE_MR_UNIT_STAR", "EE MR2 Opt 1", "Up to 10.5 kWr, air cooled: BEE star rating, at least", 3, FMT_INT, FV, ""),
        ("GV_EE_MR_WC_EER", "EE MR2 Opt 1", "Above 10.5 kWr, water cooled: EER, at least", 3.3, FMT_NUM, FV, ""),
        ("GV_EE_MR_AC_EER", "EE MR2 Opt 1", "Above 10.5 kWr, air cooled: EER, at least", 2.8, FMT_NUM, FV, ""),
        ("GV_EE_MR_CHILLER", "EE MR2 Opt 1", "Chillers: BEE star rating, at least", 2, FMT_INT, FV, ""),
        ("GV_EE1_LIMIT", "EE CR1", "LCGWP + LCODP x 100,000, weighted by capacity, at most", 13, FMT_NUM, FV, "Guide prints underlined <."),
        ("GV_EE1_LR", "EE CR1", "Default annual leakage rate", 0.02, FMT_PCT, FV, ""),
        ("GV_EE1_MR", "EE CR1", "Default end-of-life loss", 0.10, FMT_PCT, FV, ""),
        ("GV_EE1_LIFE", "EE CR1", "Default equipment life", 10, (FMT_INT, "years"), FV, ""),
        ("GV_EE1_SMALL", "EE CR1", "Units with less refrigerant than this are excluded", 0.25, (FMT_NUM, "kg"), FV, ""),
        ("GV_EE1_EX_GWP", "EE CR1", "Exemplary: average refrigerant GWP below", 500, FMT_INT, FV, ""),
        ("GV_EE2_ROOF1_AC", "EE CR2.1", "Roof U-value for 1 point – AC spaces", 0.6, FMT_NUM, FV, ""),
        ("GV_EE2_ROOF1_OT", "EE CR2.1", "Roof U-value for 1 point – other spaces", 1.0, FMT_NUM, FV, ""),
        ("GV_EE2_ROOF2_AC", "EE CR2.1", "Roof U-value for 2 points – AC spaces", 0.3, FMT_NUM, FV, ""),
        ("GV_EE2_ROOF2_OT", "EE CR2.1", "Roof U-value for 2 points – other spaces", 0.5, FMT_NUM, FV, ""),
        ("GV_EE2_WALL_AC", "EE CR2.1", "Wall U-value for 1 point – AC spaces", 0.75, FMT_NUM, FV, ""),
        ("GV_EE2_WALL_OT", "EE CR2.1", "Wall U-value for 1 point – other spaces", 1.5, FMT_NUM, FV, ""),
        ("GV_EE2_SHGC_AC_LO", "EE CR2.1", "SHGC for 1 point – AC spaces, WWR below 40%", 0.3, FMT_NUM, FV, ""),
        ("GV_EE2_SHGC_AC_HI", "EE CR2.1", "SHGC for 1 point – AC spaces, WWR above 40%", 0.25, FMT_NUM, FV, ""),
        ("GV_EE2_SHGC_OT_LO", "EE CR2.1", "SHGC for 1 point – other spaces, WWR below 40%", 0.4, FMT_NUM, FV, ""),
        ("GV_EE2_SHGC_OT_HI", "EE CR2.1", "SHGC for 1 point – other spaces, WWR above 40%", 0.3, FMT_NUM, FV, ""),
        ("GV_EE2_ENV_MAX", "EE CR2.1", "Envelope points, maximum", 3, FMT_INT, FV, ""),
        ("GV_EE2_CTRL", "EE CR2.2", "Lighting load with automatic control, at least (1 point)", 0.50, FMT_PCT, FV, ""),
        ("GV_EE2_HVAC_MAX", "EE CR2.3", "HVAC points, maximum", 4, FMT_INT, FV, ""),
        ("GV_EE2_LEC_PTS", "EE CR2.4", "Low-energy cooling system points", 2, FMT_INT, FV, "Any one listed system."),
        ("GV_EE2_MAX", "EE CR2", "Maximum points", 12, FMT_INT, FV, ""),
        ("GV_EE2_EX_NEW", "EE CR2", "Exemplary: energy cost savings, new factory, over", 0.35, FMT_PCT, FV, ""),
        ("GV_EE2_EX_EXIST", "EE CR2", "Exemplary: energy cost savings, existing factory, over", 0.26, FMT_PCT, FV, ""),
        ("GV_EE4_DG_SHARE", "EE CR4", "Credit applies only if DG sets cater at least this share of total load", 0.50, FMT_PCT, FV, ""),
        ("GV_EE4_BIO", "EE CR4", "Bio-diesel blend, at least", 0.05, FMT_PCT, FV, ""),
        ("GV_EE5_PER_PT", "EE CR5", "Sub-meters per point (maximum 2 points)", 2, FMT_INT, FV, ""),
    ])
    gv_ladder(sh, "5a. EE CR2.2 – interior LPD reduction over ECBC 2017", "LAD_EE2_LPD", "EE CR2.2", "", [(0.30, 1), (0.50, 2)], FMT_PCT, FV, "")
    gv_ladder(sh, "5b. EE CR2.3 Case A – chiller BEE star rating", "LAD_EE2_CH", "EE CR2.3", "", [(3, 1), (4, 2), (5, 4)], FMT_INT, FV, "")
    gv_ladder(sh, "5c. EE CR2.3 Case B – AC BEE star rating", "LAD_EE2_AC", "EE CR2.3", "", [(4, 1), (5, 2)], FMT_INT, FV, "Plus HVLS fans 1 and evaporative cooling 1.")
    gv_ladder(sh, "5d. EE CR2 Option 2 – energy cost savings, new factory", "LAD_EE2_NEW", "EE CR2", "", [(round(0.025 * k, 4), k) for k in range(1, 13)], FMT_PCT, FV, "")
    gv_ladder(sh, "5e. EE CR2 Option 2 – energy cost savings, existing factory", "LAD_EE2_EXIST", "EE CR2", "", [(round(0.02 * k, 4), k) for k in range(1, 13)], FMT_PCT, FV, "")
    gv_ladder(sh, "5f. EE CR3 – renewable energy share of non-process energy", "LAD_EE3", "EE CR3", "", [(round(0.30 + 0.10 * k, 4), k + 1) for k in range(8)], FMT_PCT, FV, "")

    gv_table(sh, "6. Materials and Resources (MR)", [
        ("GV_MAT_SHARE", "MR CR4-7", "Default material cost share of total cost when labour and installation is unknown", 0.60, FMT_PCT, FV, ""),
        ("GV_MR5_KM", "MR CR5", "Local material: manufactured within", 400, (FMT_INT, "km"), FV, ""),
        ("GV_MR4_EX", "MR CR4", "Exemplary: recycled content, at least", 0.30, FMT_PCT, FV, ""),
        ("GV_MR6_EX", "MR CR6", "Exemplary: salvaged, at least", 0.10, FMT_PCT, FV, ""),
    ])
    gv_ladder(sh, "6a. MR CR1 – eco-labelled products (share of construction cost), new factory", "LAD_MR1", "MR CR1", "", [(0.10, 1), (0.20, 2)], FMT_PCT, FV, "")
    gv_ladder(sh, "6b. MR CR3 – construction waste diverted", "LAD_MR3", "MR CR3", "", [(0.75, 1), (0.95, 2)], FMT_PCT, FV, "")
    gv_ladder(sh, "6c. MR CR4 – recycled content (share of material cost)", "LAD_MR4", "MR CR4", "", [(0.05, 1), (0.15, 2), (0.25, 3)], FMT_PCT, FV, "")
    gv_ladder(sh, "6d. MR CR5 – local materials (share of material cost)", "LAD_MR5", "MR CR5", "", [(0.25, 1), (0.50, 2), (0.75, 3)], FMT_PCT, FV, "")
    gv_ladder(sh, "6e. MR CR6 – salvaged materials (share of material cost)", "LAD_MR6", "MR CR6", "", [(0.025, 1), (0.05, 2)], FMT_PCT, FV, "")
    gv_ladder(sh, "6f. MR CR7 – eco-friendly wood (share of wood-based products)", "LAD_MR7", "MR CR7", "", [(0.75, 1), (0.95, 2)], FMT_PCT, FV, "")
    gv_table(sh, "6g. MR CR2 – organic waste", [
        ("GV_MR2_FOOD", "MR CR2", "Food waste treated on site, at least (1 point)", 0.75, FMT_PCT, FV, ""),
        ("GV_MR2_GARDEN", "MR CR2", "Garden waste treated on site, at least (1 point)", 0.25, FMT_PCT, FV, ""),
    ])

    gv_table(sh, "7. Indoor Environment Quality (IEQ)", [
        ("GV_IEQ1_NV_SMALL", "IEQ MR2", "Openable area as share of carpet area (non-AC regularly occupied spaces), at least", 0.02, FMT_PCT, FV, ""),
        ("GV_IEQ1_NV_LARGE", "IEQ MR2", "Same limit for large spaces (the factory guide has one limit)", 0.02, FMT_PCT, FV, ""),
        ("GV_IEQ1_NV_CUT", "IEQ MR2", "Space size dividing the limits (not used: one limit)", 100, (FMT_INT, "m2"), FV, ""),
        ("GV_IEQ_CEIL", "IEQ MR2", "Maximum ceiling height for volume calculations", 4.25, (FMT_NUM, "m"), FV, ""),
        ("GV_IEQ_SMOKE_DIST", "IEQ MR1", "Outdoor smoking area / exhaust distance from intakes, at least", 7.6, (FMT_NUM, "m"), FV, ""),
        ("GV_IEQ2_DAYS_NAT", "IEQ CR2 Opt 1", "Natural flush-out duration", 10, (FMT_INT, "days"), FV, ""),
        ("GV_IEQ2_ACH", "IEQ CR2 Opt 2", "Forced flush-out air change rate", 6, (FMT_INT, "ACH"), FV, "24 hours a day for at least 5 days."),
        ("GV_IEQ2_DAYS_FORCED", "IEQ CR2 Opt 2", "Forced flush-out duration, at least", 5, (FMT_INT, "days"), FV, ""),
        ("GV_IEQ3_PAINT", "IEQ CR3", "Interior wall area with compliant paints", 1.0, FMT_PCT, FV, ""),
        ("GV_IEQ5_SHARE", "IEQ CR5 Opt 1", "Measurements within Class C, at least", 0.80, FMT_PCT, FV, "ISHRAE 10001-2019."),
        ("GV_IEQ5_CO2", "IEQ CR5", "Class C CO2 above ambient, at most", 700, (FMT_INT, "ppm"), FV, ""),
        ("GV_IEQ5_PM25", "IEQ CR5", "Class C PM2.5, below", 25, (FMT_INT, "ug/m3"), FV, ""),
        ("GV_IEQ5_CO", "IEQ CR5", "Class C CO, below", 9, (FMT_INT, "ppm"), FV, ""),
        ("GV_IEQ5_TVOC", "IEQ CR5", "Class C TVOC, below", 500, (FMT_INT, "ug/m3"), FV, ""),
        ("GV_IEQ5_DIFF", "IEQ CR5 Opt 2", "CO2 differential, maximum", 530, (FMT_INT, "ppm"), FV, ""),
        ("GV_IEQ6_EX", "IEQ CR6", "Exemplary: regularly occupied area meeting UDI, more than", 0.60, FMT_PCT, FV, ""),
        ("GV_IEQ7_GAMES", "IEQ CR7 Opt 1", "Indoor / outdoor games, at least", 3, FMT_INT, FV, ""),
        ("GV_IEQ7_BREAK", "IEQ CR7 Opt 2", "Break-out spaces for this share of regular employees per shift", 0.05, FMT_PCT, FV, ""),
        ("GV_IEQ7_DIST", "IEQ CR7 Opt 2", "Break-out spaces within", 300, (FMT_INT, "m"), FV, "0.3 km of the shop floor."),
    ])
    gv_ladder(sh, "7a. IEQ CR1 – air-conditioned spaces: fresh air above IEQ MR2", "LAD_IEQ1_AC", "IEQ CR1", "", [(0.15, 1), (0.20, 2), (0.25, 3), (0.30, 4)], FMT_PCT, FV, "")
    gv_ladder(sh, "7b. IEQ CR1 – naturally ventilated spaces: openings to carpet area", "LAD_IEQ1_NV", "IEQ CR1", "", [(0.03, 1), (0.04, 2), (0.05, 3), (0.06, 4)], FMT_PCT, FV, "")
    gv_ladder(sh, "7c. IEQ CR1 – mechanically ventilated spaces: air changes above IEQ MR2", "LAD_IEQ1_MV", "IEQ CR1", "", [(0.15, 1), (0.20, 2), (0.25, 3), (0.30, 4)], FMT_PCT, FV, "")
    gv_ladder(sh, "7d. IEQ CR6 – UDI share, multi-floor", "LAD_IEQ6_MULTI", "IEQ CR6", "", [(0.10, 1), (0.15, 2), (0.20, 3), (0.25, 4), (0.30, 5)], FMT_PCT, FV, "")
    gv_ladder(sh, "7e. IEQ CR6 – UDI share, combination", "LAD_IEQ6_COMBI", "IEQ CR6", "", [(0.20, 1), (0.25, 2), (0.30, 3), (0.35, 4), (0.40, 5)], FMT_PCT, FV, "")
    gv_ladder(sh, "7f. IEQ CR6 – UDI share, single floor", "LAD_IEQ6_SINGLE", "IEQ CR6", "", [(0.30, 1), (0.35, 2), (0.40, 3), (0.45, 4), (0.50, 5)], FMT_PCT, FV, "")
    sh.section("7g. IEQ CR3 – VOC limits (g/L, less water)")
    sh.header(["Product", "Limit (g/L)", "Category"])
    voc = [("Paint – non-flat (glossy)", 150, "Paint"), ("Paint – flat (mat)", 50, "Paint"), ("Anti-corrosive / anti-rust paint", 250, "Paint"), ("Clear wood finish – varnish", 350, "Paint"),
           ("Clear wood finish – lacquer", 550, "Paint"), ("Floor coating", 100, "Paint"),
           ("Glazing adhesive", 100, "Adhesive"), ("Ceramic tile adhesive", 65, "Adhesive"), ("Drywall and panel adhesive", 50, "Adhesive"), ("Wood substrate adhesive", 30, "Adhesive"),
           ("Wood flooring adhesive", 100, "Adhesive"), ("HVAC duct insulation adhesive", 400, "Adhesive"), ("Indoor carpet adhesive", 50, "Adhesive"), ("Multipurpose construction adhesive", 70, "Adhesive")]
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
    gv_table(sh, "8. Innovation in Design and Operation (ID)", [
        ("GV_ID1_MAX_NEW", "ID CR1", "Maximum innovation / exemplary points, new factory", 5, FMT_INT, FV, ""),
        ("GV_ID1_MAX_EXIST", "ID CR1", "Maximum innovation / exemplary points, existing factory", 4, FMT_INT, FV, ""),
    ])
    sh.freeze("A4")
    return sh


def build_lists():
    sh = S("Lists", widths={"A": 2, "B": 26, "C": 14, "D": 16, "E": 4, "F": 46, "G": 14, "H": 28, "I": 4, "J": 30}, standard=False)
    sh.span_end = "J"
    sh.head("Lists used by drop-downs (do not delete)",
            "City / climate-zone list is from the IGBC RETV template (Apr 2024) plus cold-zone cities from Annexure 6 of Green Homes (the factory guide refers to the NBC 2016 climate map in Annexure I). Surface run-off coefficients are from WC MR1 Table 3 (Factory V2.0).")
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
        ("Roof garden / podium garden (<100 mm soil)", 0.95, "Green roof"),
        ("Roof garden / podium garden (100-200 mm soil)", 0.30, "Green roof"),
        ("Roof garden / podium garden (201-500 mm soil)", 0.20, "Green roof"),
        ("Roof garden / podium garden (>500 mm soil)", 0.10, "Green roof"),
        ("Turf, flat (0-1% slope)", 0.25, "Ground softscape - turf"),
        ("Turf, average (1-3% slope)", 0.35, "Ground softscape - turf"),
        ("Turf, hilly (3-10% slope)", 0.40, "Ground softscape - turf"),
        ("Turf, steep (>10% slope)", 0.45, "Ground softscape - turf"),
        ("Vegetation, flat (0-1% slope)", 0.10, "Ground softscape - other"),
        ("Vegetation, average (1-3% slope)", 0.20, "Ground softscape - other"),
        ("Vegetation, hilly (3-10% slope)", 0.25, "Ground softscape - other"),
        ("Vegetation, steep (>10% slope)", 0.20, "Ground softscape - other"),
        ("Concrete pavement", 0.95, "Hardscape"),
        ("Gravel pavement", 0.75, "Hardscape"),
        ("Open-grid concrete pavement", 0.75, "Hardscape"),
        ("Open-grid grass pavement", 0.50, "Hardscape"),
        ("Water body, lined (e.g. swimming pool)", 0.95, "Water"),
        ("Water body, un-lined (e.g. pond)", 0.00, "Water"),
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
    sh.note_row("Factory Table 3 prints 0.95 for a roof garden under 100 mm, 0.2 for steep vegetation (below hilly), the hilly vegetation slope as 1-3% and no water-body rows; water-body rows use the NB values. See Guideline Log.")

    lists = {
        "YesNo": ["Yes", "No"],
        "YesNoNA": ["Yes", "No", "N/A"],
        "Stage": ["Precertification", "Certification"],
        "Occupancy": ["Owner-occupied", "Tenant-occupied"],
        "BldType": ["New building", "Major renovation"],
        "CondType": ["Air-conditioned", "Partly air-conditioned", "Non-air-conditioned"],
                "UseCat": ["Office / business", "Retail / mall", "Hotel / service apartment", "Hostel / residential-type", "School / institution", "Hospital", "Assembly / auditorium", "Industrial / other"],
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
