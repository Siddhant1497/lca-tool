"""NB V3 stage 1: Guideline Values and Lists."""
import lib
from lib import *
import cities as _c

V3 = "NB V3.0 with Addendum 5 (Sep 2016)"
ECBC = "ECBC 2007 (as quoted in V3.0 Annexures)"


def gv_sheet():
    sh = S("Guideline Values", widths={"A": 2, "B": 12, "C": 54, "D": 14, "E": 12, "F": 30, "G": 60}, standard=False)
    sh.span_end = "G"
    sh.cpl = 150
    sh.head("Guideline Values – IGBC Green New Buildings V3.0 (with Addendum 5)",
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
        ("GV_FTE_HRS", "General", "Hours per day for one full-time-equivalent (FTE) occupant", 8, (FMT_INT, "h/day"), V3, "Part-time occupants: hours per day divided by 8."),
        ("GV_MALE_SHARE", "General", "Default male share of occupants (female = remainder)", 0.5, FMT_PCT, V3, "WC MR2 notes: 50% male and 50% female by default."),
        ("GV_BIG_BUA", "SSP MR1", "Built-up area at or above which an Environmental Clearance / EIA approved by MoEF or SEIAA is needed", 20000, (FMT_INT, "m2"), V3, ""),
        ("GV_AC_CRITICAL", "EE", "Non-air-conditioned building: AC allowed only for critical areas up to this share of regularly occupied area", 0.10, FMT_PCT, V3, "EE MR2 Case B."),
        ("GV_RISK_MARGIN", "Review", "Review Checks: flag a result that is less than this margin above the threshold it relies on (relative)", 0.05, FMT_PCT, "Workbook setting", "Not a guideline value."),
        ("GV_OCC_SHARE", "General", "Share of built-up area that defines owner- or tenant-occupied", 0.50, FMT_PCT, V3, "At least 50% of BUA."),
        ("GV_COMM_SMALL", "EE MR3", "Air-conditioned area below which the owner or designer may prepare the commissioning plan", 2000, (FMT_INT, "m2"), V3, "Non-air-conditioned buildings: owner or designer as well."),
    ])
    gv_ladder(sh, "2. Certification levels (total points, owner- and tenant-occupied)", "LAD_LEVEL", "General",
              "Certified 40-49, Silver 50-59, Gold 60-74, Platinum 75-100 (of 100 points).",
              [(40, "Certified"), (50, "Silver"), (60, "Gold"), (75, "Platinum")], FMT_INT, V3, "", "Level", text_points=True)

    gv_table(sh, "3. Sustainable Architecture and Design (SA)", [
        ("GV_SA1_MEET", "SA CR1", "Documented project meetings at different stages, minimum", 3, FMT_INT, V3, "Multi-disciplinary team."),
        ("GV_SA2_TOPO", "SA CR2", "Retain existing topography / landscape undisturbed, at least (share of site)", 0.10, FMT_PCT, V3, "1 point each measure, maximum 2."),
        ("GV_SA2_TREES", "SA CR2", "Preserve existing trees, at least", 0.75, FMT_PCT, V3, ""),
        ("GV_SA2_ROCKS", "SA CR2", "Retain natural rocks (by surface area, excluding building footprint), at least", 0.50, FMT_PCT, V3, ""),
        ("GV_SA2_CONTOUR", "SA CR2", "Retain site contour (including footprint) on sites sloping 25% or more, at least", 0.50, FMT_PCT, V3, ""),
        ("GV_SA2_MAX", "SA CR2", "Maximum points", 2, FMT_INT, V3, ""),
        ("GV_SA3_OPEN", "SA CR3 Opt 2", "Exterior openings shaded with projection factor of at least 0.5, share at least", 0.80, FMT_PCT, V3, ""),
        ("GV_SA3_PF", "SA CR3 Opt 2", "Projection factor, minimum", 0.5, FMT_NUM, V3, ""),
        ("GV_SA3_DAY", "SA CR3 Opt 2", "Regularly occupied spaces at 110-2,200 lux (clear sky, 21 Sep, 12 noon), at least", 0.50, FMT_PCT, V3, ""),
        ("GV_SA3_SKY_U_CURB", "SA CR3 Opt 2", "Skylight U-value with curb, maximum (ECBC 2007 Table 4.6)", 11.24, (FMT_NUM, "W/m2K"), V3, ""),
        ("GV_SA3_SKY_U_NOCURB", "SA CR3 Opt 2", "Skylight U-value without curb, maximum", 7.71, (FMT_NUM, "W/m2K"), V3, ""),
        ("GV_SA3_SKY_SHGC1", "SA CR3 Opt 2", "Skylight SHGC, 0-2% skylight-roof ratio, composite / hot-dry / warm-humid", 0.40, FMT_NUM, V3, "Moderate and cold: 0.61."),
        ("GV_SA3_SKY_SHGC2", "SA CR3 Opt 2", "Skylight SHGC, 2.1-5% skylight-roof ratio, composite / hot-dry / warm-humid", 0.25, FMT_NUM, V3, "Moderate and cold: 0.40."),
        ("GV_SA3_MAX", "SA CR3", "Maximum points", 2, FMT_INT, V3, ""),
    ])
    gv_ladder(sh, "3a. SA CR3 Option 1 – energy saving from passive measures (simulation)", "LAD_SA3", "SA CR3", "Share of total annual energy saved by passive measures alone.",
              [(0.02, 1), (0.04, 2)], FMT_PCT, V3, "Guide prints underlined > (at least).")

    gv_table(sh, "4. Site Selection and Planning (SSP)", [
        ("GV_SSP1_N", "SSP CR1", "Basic amenities required within walking distance", 7, FMT_INT, V3, "List of 13 on the credit tab."),
        ("GV_SSP1_DIST", "SSP CR1", "Walking distance for amenities", 1000, (FMT_INT, "m"), V3, "1 km."),
        ("GV_SSP2_DIST", "SSP CR2", "Walking distance to public transport", 800, (FMT_INT, "m"), V3, ""),
        ("GV_SSP2_SHUTTLE", "SSP CR2 Opt 2", "Shuttle service for at least this share of occupants", 0.25, FMT_PCT, V3, ""),
        ("GV_SSP3_PCT", "SSP CR3", "Low-emitting vehicles / charging, share of occupants (Opt 1) or parking capacity excluding visitors (Opt 2), at least", 0.05, FMT_PCT, V3, ""),
        ("GV_SSP3_CNG_KM", "SSP CR3 Opt 1B", "CNG station within", 5, (FMT_INT, "km"), V3, ""),
        ("GV_SSP4_EX1", "SSP CR4", "Exemplary: undisturbed share of site (Option 1), at least", 0.25, FMT_PCT, V3, "Exhibit B prints underlined >."),
        ("GV_SSP4_EX2", "SSP CR4", "Exemplary: restored share of site (Option 2), at least", 0.50, FMT_PCT, V3, ""),
        ("GV_SSP5_TREES", "SSP CR5 Case A", "Existing fully grown trees preserved or transplanted, at least", 0.75, FMT_PCT, V3, "Fruit-harvest trees excluded."),
        ("GV_SSP5_ACRE", "SSP CR5 Case B", "Site area of 1 acre", 4046.86, (FMT_NUM, "m2"), "Conversion", "1 acre = 4,046.86 m2."),
        ("GV_SSP5_SMALL", "SSP CR5 Case B", "Saplings needed on sites up to 1 acre", 8, FMT_INT, V3, "Guide prints underlined < for 1 acre."),
        ("GV_SSP5_PER_ACRE", "SSP CR5 Case B", "Saplings per acre on sites above 1 acre", 12, FMT_INT, V3, "Pro-rata allowed."),
        ("GV_SSP6_SRI_MIN", "SSP CR6", "Non-roof hardscape SRI, minimum", 29, FMT_INT, V3, ""),
        ("GV_SSP6_SRI_MAX", "SSP CR6", "Non-roof hardscape SRI, maximum", 64, FMT_INT, V3, ""),
        ("GV_SSP6_EX", "SSP CR6", "Exemplary: non-roof treated or parking covered, at least", 0.95, FMT_PCT, V3, ""),
        ("GV_SSP7_SRI_LOW", "SSP CR7", "Roof SRI minimum, low-sloped roof (slope up to 2:12)", 78, FMT_INT, V3, "Guide prints underlined < 2:12."),
        ("GV_SSP7_SRI_STEEP_MIN", "SSP CR7", "Roof SRI minimum, steep-sloped roof (slope above 2:12)", 29, FMT_INT, V3, ""),
        ("GV_SSP7_SRI_STEEP_MAX", "SSP CR7", "Roof SRI maximum, steep-sloped roof", 64, FMT_INT, V3, ""),
        ("GV_SSP7_EX", "SSP CR7", "Exemplary: roof vegetation, at least", 0.95, FMT_PCT, V3, ""),
        ("GV_SSP8_UP", "SSP CR8 Opt 1", "Fixture lumens emitted at or above 90 degrees from nadir, maximum", 0.05, FMT_PCT, V3, ""),
        ("GV_SSP8_LPD", "SSP CR8", "Facade and exterior LPD reduction against ASHRAE 90.1-2010 Section 9.4.3, at least", 0.30, FMT_PCT, V3, "Tradable and non-tradable."),
        ("GV_SSP9_PARK_FIRST", "SSP CR9", "Preferred car park: one space for the first 100 spaces", 1, FMT_INT, V3, "Or the local bye-law."),
        ("GV_SSP9_PARK_EVERY", "SSP CR9", "Then one more for every", 250, (FMT_INT, "spaces"), V3, ""),
        ("GV_SSP10_SEATS", "SSP CR10", "Toilet seats and urinals for the first 100 workers (each)", 3, FMT_INT, V3, "Plus one each per further 100; separate for men and women."),
        ("GV_SSP10_CRECHE", "SSP CR10", "Crèche needed when women workers exceed", 50, FMT_INT, V3, ""),
    ])
    gv_ladder(sh, "4a. SSP CR4 Option 1 – natural topography / vegetation retained on ground (share of site)", "LAD_SSP4A", "SSP CR4", "Native / adaptive vegetation on the ground only.",
              [(0.15, 1), (0.20, 2)], FMT_PCT, V3, "Guide prints underlined > (at least).")
    gv_ladder(sh, "4b. SSP CR4 Option 2 – vegetation over built structures and ground (share of site)", "LAD_SSP4B", "SSP CR4", "Includes the development footprint; vertical landscaping allowed.",
              [(0.30, 1), (0.40, 2)], FMT_PCT, V3, "")
    gv_ladder(sh, "4c. SSP CR6 – heat island, non-roof (treated share) and covered parking (share covered)", "LAD_SSP6", "SSP CR6", "Same steps for Option 1 and Option 2.",
              [(0.50, 1), (0.75, 2)], FMT_PCT, V3, "")
    gv_ladder(sh, "4d. SSP CR7 Options 1 and 3 – high-SRI roof, or SRI + vegetation (share of exposed roof)", "LAD_SSP7A", "SSP CR7", "", [(0.75, 1), (0.95, 2)], FMT_PCT, V3, "")
    gv_ladder(sh, "4e. SSP CR7 Option 2 – vegetated roof (share of exposed roof)", "LAD_SSP7B", "SSP CR7", "", [(0.50, 1), (0.75, 2)], FMT_PCT, V3, "")

    gv_table(sh, "5. Water Conservation (WC)", [
        ("GV_WC_DESIGN_P", "WC MR2 / CR4", "Reporting pressure for flow fixtures", 3, (FMT_NUM, "bar"), V3, "Flow rates are submitted at 3 bar."),
        ("GV_WC3_SHOWER_P", "WC MR2 / CR4", "Reporting pressure for showerheads", 3, (FMT_NUM, "bar"), V3, ""),
        ("GV_WC_SHOWER_RES", "WC MR2 / CR4", "Showerhead uses per occupant per day for residential-type space", 0.1, FMT_NUM, V3, "V3 gives 0.1 for all occupants; set 1 only if IGBC confirms for hostels."),
        ("GV_WC1_LAND", "WC CR1 / CR2", "Credits apply only if landscaped area (including over built structures) is at least this share of site", 0.10, FMT_PCT, V3, ""),
        ("GV_WC1_TURF", "WC CR1", "Turf share of landscaped area, at most", 0.30, FMT_PCT, V3, "Guide prints underlined <."),
        ("GV_WC1_NATIVE", "WC CR1", "Drought-tolerant / native / adaptive share, at least", 0.30, FMT_PCT, V3, ""),
        ("GV_WC1_SLOPE", "WC CR1", "Turf slope, maximum", 0.25, FMT_PCT, V3, ""),
        ("GV_WC1_EX", "WC CR1", "Exemplary: no turf and drought-tolerant species at least", 0.60, FMT_PCT, V3, ""),
        ("GV_WC2_FEAT", "WC CR2", "Irrigation management features needed (of 7)", 4, FMT_INT, V3, ""),
        ("GV_WC2_DRIP", "WC CR2", "Planting beds on drip, at least (one of the features)", 0.75, FMT_PCT, V3, ""),
        ("GV_WC5_TREAT_PTS", "WC CR5", "Points for treating 100% of wastewater on site", 2, FMT_INT, V3, "CPCB / SPCB reuse standards."),
        ("GV_WC5_LAND_LPD", "WC CR5", "Landscape water demand", 6, (FMT_INT, "L/m2/day"), V3, "For at least 300 days, or justify."),
        ("GV_WC5_DAYS", "WC CR5", "Irrigation days per year", 300, FMT_INT, V3, ""),
        ("GV_WC5_EX", "WC CR5", "Exemplary: reuse share, at least", 0.95, FMT_PCT, V3, ""),
        ("GV_WC4_EX", "WC CR4", "Exemplary: savings below baseline, at least", 0.28, FMT_PCT, V3, ""),
        ("GV_WC6_BLD", "WC CR6", "Building-level sub-meters needed (of 7)", 3, FMT_INT, V3, "1 point; tenant-level metering 1 more point (tenant-occupied only)."),
    ])
    sh.section("5a. Rainwater harvesting – one-day rainfall as % of average peak-month rainfall")
    sh.text(["MR1 = mandatory capture (roof and non-roof). CR3 Case A = roof and non-roof; Case B = high ground water. Columns give the capture needed for 2 / 3 / 4 points and exemplary performance. [V3.0 WC MR1, WC CR3]"], bullet=False, italic=True)
    sh.header(["Credit", "Peak-month rainfall band (mm)", "From (mm)", "WC MR1", "A: 2 pts", "A: 3 pts", "A: 4 pts", "A: exemplary", "B: 2 pts", "B: 3 pts", "B: 4 pts", "B: exemplary"], height=32)
    bands = [("Up to 250", 0, 0.09, 0.12, 0.15, 0.18, 0.21, 0.06, 0.09, 0.12, 0.15), ("251 - 350", 251, 0.075, 0.10, 0.125, 0.15, 0.175, 0.05, 0.075, 0.10, 0.125),
             ("351 - 500", 351, 0.06, 0.08, 0.10, 0.12, 0.14, 0.04, 0.06, 0.08, 0.10), ("501 - 700", 501, 0.045, 0.06, 0.075, 0.09, 0.105, 0.03, 0.045, 0.06, 0.075),
             ("701 and above", 701, 0.03, 0.04, 0.05, 0.06, 0.07, 0.02, 0.03, 0.04, 0.05)]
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
    gv_ladder(sh, "5b. WC CR4 – fixture savings below the baseline (aggregate)", "LAD_WC4", "WC CR4", "Same baseline as WC MR2.",
              [(0.08, 1), (0.12, 2), (0.16, 3), (0.20, 4), (0.24, 5)], FMT_PCT, V3, "")
    gv_ladder(sh, "5c. WC CR5 – treated wastewater reused for landscaping, flushing and cooling-tower make-up", "LAD_WC5", "WC CR5", "Share of that demand met by treated wastewater.",
              [(0.25, 1), (0.50, 2), (0.75, 3)], FMT_PCT, V3, "Guide prints underlined > (at least).")
    sh.section("5d. WC MR2 / CR4 baseline (Table 5, reported at 3 bar)")
    sh.text(["Daily uses are per FTE occupant. Faucet duration 15 s = 0.25 min; showerhead 8 min. V3 has no separate kitchen-faucet row; the 'Kitchen faucet' row is kept at zero uses so kitchen taps can be listed under 'Faucet / tap'."], bullet=False, italic=True)
    sh.header(["Fixture", "Baseline", "Unused (V4 enhanced column)", "Unit", "Duration (min)", "Uses per male FTE", "Uses per female FTE"], height=32)
    fx = [("WC - full flush", 6, "L/flush", 1, 1, 1), ("WC - half flush", 3, "L/flush", 1, 0, 2), ("Urinal", 4, "L/flush", 1, 2, 0),
          ("Faucet / tap", 6, "L/min", 0.25, 4, 4), ("Health faucet", 6, "L/min", 0.25, 1, 1), ("Kitchen faucet", 6, "L/min", 0.25, 0, 0),
          ("Showerhead / hand-held spray", 10, "L/min", 8, 0.1, 0.1)]
    first = sh.r
    for nm, b, un, du, um, uf in fx:
        r = sh.r
        sh.cell("B%d" % r, nm, border=True)
        sh.cell("C%d" % r, b, "in", FMT_NUM, align="center")
        sh.cell("D%d" % r, b, "calc", FMT_NUM, align="center")
        sh.cell("E%d" % r, un, border=True, align="center")
        sh.cell("F%d" % r, du, "in", FMT_NUM, align="center")
        sh.cell("G%d" % r, um, "in", FMT_NUM, align="center")
        sh.cell("H%d" % r, uf, "in", FMT_NUM, align="center")
        sh.r += 1
    last = sh.r - 1
    for nm, col in (("FX_NAME", "B"), ("FX_BASE", "C"), ("FX_ENH", "D"), ("FX_UNIT", "E"), ("FX_DUR", "F"), ("FX_USE_M", "G"), ("FX_USE_F", "H")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, first, col, last))

    gv_table(sh, "6. Energy Efficiency (EE)", [
        ("GV_EE_AC_UNIT_COP_MR", "EE MR2 Case B", "Unitary AC: BEE 3-star, or COP at least", 3.1, FMT_NUM, V3, "EER 10.58."),
        ("GV_EE_HP_COP_MR", "EE MR2 Case B", "Heat pump COP at least (where HDD18 above 150)", 2.5, FMT_NUM, V3, "EER 8.53."),
        ("GV_EE_LPD_MR", "EE MR2 Case B", "Lighting power density reduction over ECBC, at least", 0.10, FMT_PCT, V3, "Interior, exterior and parking."),
        ("GV_EE_STAR_MR", "EE MR2 Case B", "Fans, pumps and motors: BEE star rating, at least", 3, FMT_INT, V3, ""),
        ("GV_EE_HDD", "EE MR2 / CR2", "Heating applies above this many heating degree days (base 18 C)", 150, FMT_INT, V3, ""),
        ("GV_EE_CR2_AC_COP", "EE CR2 Case B", "Unitary AC: BEE 5-star, or COP at least (1 point)", 3.5, FMT_NUM, V3, "EER 11.95."),
        ("GV_EE_CR2_HP_IMP", "EE CR2 Case B", "Heat pump efficiency above COP 2.5, at least (1 point)", 0.10, FMT_PCT, V3, ""),
        ("GV_EE_CR2_STAR", "EE CR2 Case B", "Fans (2 points), pumps and motors (1 point): BEE star rating", 5, FMT_INT, V3, ""),
        ("GV_EE_CR2_ENV_N", "EE CR2 Case B", "Envelope: measures meeting Annexure III, at least (3 points)", 3, FMT_INT, V3, "Of SHGC, window U, wall U, roof U."),
        ("GV_EE_CR2_B_MAX", "EE CR2 Case B", "Maximum points, non-air-conditioned prescriptive", 8, FMT_INT, V3, ""),
        ("GV_EE_WWR", "EE MR2 / CR2", "Window-to-wall ratio dividing the SHGC / U limits", 0.40, FMT_PCT, V3, "Up to 40% uses the first column (guide prints underlined <)."),
        ("GV_EE1_LIMIT", "EE CR1", "LCGWP + LCODP x 100,000, weighted by capacity, at most", 13, FMT_NUM, V3, "Guide prints underlined <."),
        ("GV_EE1_LR", "EE CR1", "Default annual leakage rate", 0.02, FMT_PCT, V3, "Range 0.5-2%."),
        ("GV_EE1_MR", "EE CR1", "Default end-of-life refrigerant loss", 0.10, FMT_PCT, V3, "Range 2-10%."),
        ("GV_EE1_LIFE", "EE CR1", "Default equipment life", 10, (FMT_INT, "years"), V3, ""),
        ("GV_EE1_SMALL", "EE CR1", "Units with less refrigerant than this are excluded", 0.25, (FMT_NUM, "kg"), V3, ""),
        ("GV_EE2_EX_O", "EE CR2", "Exemplary: owner-occupied saving, more than", 0.36, FMT_PCT, V3, "Credit text 'more than'; Exhibit B prints underlined >. See Guideline Log."),
        ("GV_EE2_EX_T", "EE CR2", "Exemplary: tenant-occupied / major renovation saving, more than", 0.34, FMT_PCT, V3, ""),
        ("GV_EE3_EX_O", "EE CR3", "Exemplary: on-site RE, owner-occupied (of total energy), at least", 0.06, FMT_PCT, V3, ""),
        ("GV_EE3_EX_T", "EE CR3", "Exemplary: on-site RE, tenant-occupied (of lighting energy), at least", 0.09, FMT_PCT, V3, ""),
        ("GV_EE4_EX", "EE CR4", "Exemplary: RECs, at least", 0.75, FMT_PCT, V3, ""),
        ("GV_EE4_YEARS", "EE CR4", "Off-site RE contract / REC validity, minimum", 2, (FMT_INT, "years"), V3, ""),
        ("GV_EE6_METERS", "EE CR6 Case A", "Sub-meters needed (of 9-10 listed)", 5, FMT_INT, V3, ""),
    ])
    ec_o = [(0.06 + 0.02 * i, i + 1) for i in range(15)]
    ec_t = [(0.04 + 0.02 * i, i + 1) for i in range(15)]
    gv_ladder(sh, "6a. EE CR2 Case A – energy cost saving over ASHRAE 90.1-2010 App G, owner-occupied (15 points)", "LAD_EE2_O", "EE CR2", "", ec_o, FMT_PCT, V3, "")
    gv_ladder(sh, "6b. EE CR2 Case A – tenant-occupied (15 points)", "LAD_EE2_T", "EE CR2", "", ec_t, FMT_PCT, V3, "")
    gv_ladder(sh, "6c. EE CR2 Case A – major renovation (15 points)", "LAD_EE2_R", "EE CR2", "", ec_t, FMT_PCT, V3, "Same steps as tenant-occupied.")
    gv_ladder(sh, "6d. EE CR2 Case B – lighting power density reduction over ECBC", "LAD_EE2_LPD", "EE CR2", "", [(0.20, 1), (0.30, 2)], FMT_PCT, V3, "")
    gv_ladder(sh, "6e. EE CR3 – on-site RE, owner-occupied (share of total annual energy)", "LAD_EE3_O", "EE CR3", "",
              [(0.01, 2), (0.02, 3), (0.03, 4), (0.04, 5), (0.05, 6)], FMT_PCT, V3, "Guide prints underlined > (at least).")
    gv_ladder(sh, "6f. EE CR3 – on-site RE, tenant-occupied (share of annual lighting energy incl. tenant and exterior)", "LAD_EE3_T", "EE CR3", "",
              [(0.02 + 0.01 * i, 2 + i) for i in range(7)], FMT_PCT, V3, "")
    gv_ladder(sh, "6g. EE CR4 Option 1 – off-site RE investment", "LAD_EE4_INV", "EE CR4", "Of total annual energy (tenant: of lighting energy).", [(0.50, 1), (1.00, 2)], FMT_PCT, V3, "")
    gv_ladder(sh, "6h. EE CR4 Option 2 – renewable energy certificates", "LAD_EE4_REC", "EE CR4", "", [(0.25, 1), (0.50, 2)], FMT_PCT, V3, "")
    gv_zone_table(sh, "6i. EE MR2 Case B – envelope (Annexure II, ECBC 2007 based)", "ENVM", "EE MR2", [
        ("SHGC_LO", "Fenestration SHGC, maximum (WWR up to 40%)", [0.42, 0.42, 0.42, 0.48, 0.8], FMT_NUM),
        ("SHGC_HI", "Fenestration SHGC, maximum (WWR above 40%)", [0.36, 0.36, 0.36, 0.40, 0.8], FMT_NUM),
        ("GLZ_U", "Glazing U-value, maximum (only where WWR above 40%)", [5.7, 5.7, 5.7, 5.7, 5.7], FMT_NUM),
        ("WALL", "Overall wall assembly U-value, maximum", [2.5, 2.5, 2.5, 2.5, 1.1], FMT_NUM),
        ("ROOF", "Overall roof assembly U-value, maximum", [1.2, 1.2, 1.2, 1.8, 1.2], FMT_NUM),
    ], V3 + " Annexure II", "Columns: Composite, Hot-Dry, Warm-Humid, Temperate, Cold.")
    gv_zone_table(sh, "6j. EE CR2 Case B – envelope (Annexure III)", "ENVE", "EE CR2", [
        ("SHGC_LO", "Fenestration SHGC, maximum (WWR up to 40%)", [0.32, 0.32, 0.32, 0.40, 0.8], FMT_NUM),
        ("SHGC_HI", "Fenestration SHGC, maximum (WWR above 40%)", [0.27, 0.27, 0.27, 0.30, 0.8], FMT_NUM),
        ("GLZ_U_LO", "Glazing U-value, maximum (WWR up to 40%)", [3.3, 3.3, 3.3, 5.7, 3.3], FMT_NUM),
        ("GLZ_U_HI", "Glazing U-value, maximum (WWR above 40%)", [2.8, 2.8, 2.8, 3.3, 2.8], FMT_NUM),
        ("WALL", "Overall wall assembly U-value, maximum", [1.8, 1.8, 1.8, 1.8, 0.8], FMT_NUM),
        ("ROOF", "Overall roof assembly U-value, maximum", [0.5, 0.5, 0.5, 0.75, 0.5], FMT_NUM),
    ], V3 + " Annexure III", "The guide labels the glazing columns 'WWW'; read as WWR.")

    gv_table(sh, "7. Building Materials and Resources (BMR)", [
        ("GV_BMR1_MATSHARE", "BMR CR1", "Default material cost share of total cost when labour and installation is unknown", 0.60, FMT_PCT, V3, ""),
        ("GV_BMR1_LOCAL_KM", "BMR CR1.4", "Local material: manufactured within", 400, (FMT_INT, "km"), V3, ""),
        ("GV_BMR1_REUSE_S", "BMR CR1.1", "Building reuse: structural elements retained (by area), at least (1 point)", 0.50, FMT_PCT, V3, ""),
        ("GV_BMR1_REUSE_N", "BMR CR1.1", "Building reuse: non-structural (interiors) retained, at least (1 point)", 0.25, FMT_PCT, V3, ""),
        ("GV_BMR1_MAX", "BMR CR1", "Maximum points", 8, FMT_INT, V3, ""),
        ("GV_BMR1_EX_S", "BMR CR1", "Exemplary: structural retained, at least", 0.75, FMT_PCT, V3, ""),
        ("GV_BMR1_EX_N", "BMR CR1", "Exemplary: non-structural retained, at least", 0.50, FMT_PCT, V3, ""),
        ("GV_BMR1_EX_SALV", "BMR CR1", "Exemplary: salvaged, at least", 0.075, FMT_PCT, V3, ""),
        ("GV_BMR1_EX_REC", "BMR CR1", "Exemplary: recycled content, at least", 0.30, FMT_PCT, V3, ""),
        ("GV_BMR1_EX_LOC", "BMR CR1", "Exemplary: local, at least", 0.40, FMT_PCT, V3, ""),
        ("GV_BMR1_EX_WOOD", "BMR CR1", "Exemplary: certified / rapidly renewable wood, at least", 0.95, FMT_PCT, V3, ""),
        ("GV_BMR_FOOD", "BMR CR2", "Food waste per person per day", 0.1, (FMT_NUM, "kg"), V3, "Or the local bye-law if stricter."),
        ("GV_BMR3_DIV", "BMR CR3", "Construction waste diverted, at least", 0.75, FMT_PCT, V3, "Weight or volume, used consistently."),
        ("GV_BMR3_EX", "BMR CR3", "Exemplary: diverted, at least", 0.95, FMT_PCT, V3, ""),
        ("GV_BMR4_MAX", "BMR CR4", "Certified products: 1 point each, maximum", 5, FMT_INT, V3, ""),
    ])
    gv_ladder(sh, "7a. BMR CR1.2 – salvaged / reused / refurbished materials (share of material cost)", "LAD_BMR1_SALV", "BMR CR1", "", [(0.025, 1), (0.05, 2)], FMT_PCT, V3, "")
    gv_ladder(sh, "7b. BMR CR1.3 – recycled content (share of material cost)", "LAD_BMR1_REC", "BMR CR1", "", [(0.10, 1), (0.20, 2)], FMT_PCT, V3, "")
    gv_ladder(sh, "7c. BMR CR1.4 – local materials (share of material cost)", "LAD_BMR1_LOC", "BMR CR1", "", [(0.20, 1), (0.30, 2)], FMT_PCT, V3, "")
    gv_ladder(sh, "7d. BMR CR1.5 – rapidly renewable / certified wood (share of new wood-based cost)", "LAD_BMR1_WOOD", "BMR CR1", "", [(0.50, 1), (0.75, 2)], FMT_PCT, V3, "")
    gv_ladder(sh, "7e. BMR CR2 – organic waste treated on site", "LAD_BMR2", "BMR CR2", "", [(0.50, 1), (0.95, 2)], FMT_PCT, V3, "")

    gv_table(sh, "8. Indoor Environmental Quality (IEQ)", [
        ("GV_IEQ1_NV_SMALL", "IEQ MR1 Case B", "Openable area as share of carpet area – regularly occupied space under 100 m2", 0.08, FMT_PCT, V3, ""),
        ("GV_IEQ1_NV_LARGE", "IEQ MR1 Case B", "Openable area as share of carpet area – space of 100 m2 or more", 0.12, FMT_PCT, V3, ""),
        ("GV_IEQ1_NV_CUT", "IEQ MR1 Case B", "Space size dividing the two limits", 100, (FMT_INT, "m2"), V3, ""),
        ("GV_IEQ1_UNITARY", "IEQ MR1", "Unitary AC area below which Case B may be used, share of regularly occupied area", 0.10, FMT_PCT, V3, ""),
        ("GV_IEQ2_SMOKE_DIST", "IEQ MR2", "Outdoor smoking area / smoking-room exhaust distance from intakes and openings, at least", 7.6, (FMT_NUM, "m"), V3, ""),
        ("GV_IEQ2_SMOKE_PA", "IEQ MR2 Case C", "Smoking room negative pressure, at least", 5, (FMT_INT, "Pa"), V3, ""),
        ("GV_IEQ_CO2", "IEQ CR1", "CO2 differential (indoor minus outdoor), maximum", 530, (FMT_INT, "ppm"), V3, ""),
        ("GV_IEQ3_VIEW", "IEQ CR3", "Regularly occupied spaces with views, at least", 0.75, FMT_PCT, V3, ""),
        ("GV_IEQ3_EX", "IEQ CR3", "Exemplary: views, at least", 0.95, FMT_PCT, V3, ""),
        ("GV_IEQ4_MIN", "IEQ CR4", "Pollutant-control measures needed (of 4)", 2, FMT_INT, V3, ""),
        ("GV_IEQ5_PAINT", "IEQ CR5", "Low-VOC paint coverage of interior wall and ceiling area, at least", 0.95, FMT_PCT, V3, ""),
        ("GV_IEQ5_MIN", "IEQ CR5", "Low-emitting material categories needed (1 point each, maximum 3)", 3, FMT_INT, V3, ""),
        ("GV_IEQ6_PCT", "IEQ CR6", "Well-being facilities for at least this share of occupants", 0.05, FMT_PCT, V3, "Owner-occupied only."),
        ("GV_IEQ7_AREA", "IEQ CR7", "IAQ sampling: one point per", 2500, (FMT_INT, "m2"), V3, "Per ventilation system or contiguous floor area."),
        ("GV_IEQ7_HCHO", "IEQ CR7", "Formaldehyde, maximum (ISO 16000-3)", 27, (FMT_INT, "ppb"), V3, ""),
        ("GV_IEQ7_PM10", "IEQ CR7", "PM10, maximum (ISO 7708)", 50, (FMT_INT, "ug/m3"), V3, ""),
        ("GV_IEQ7_TVOC", "IEQ CR7", "TVOC, maximum (ISO 16000-6)", 500, (FMT_INT, "ug/m3"), V3, ""),
        ("GV_IEQ7_PCH", "IEQ CR7", "4-PCH, maximum (only with SBR latex-backed carpet)", 6.5, (FMT_NUM, "ug/m3"), V3, ""),
        ("GV_IEQ7_CO", "IEQ CR7", "Carbon monoxide, maximum (ISO 4224)", 9, (FMT_INT, "ppm"), V3, "And no more than 2 ppm above outdoor."),
        ("GV_IEQ7_CO_OUT", "IEQ CR7", "Carbon monoxide above outdoor, maximum", 2, (FMT_INT, "ppm"), V3, ""),
    ])
    gv_ladder(sh, "8a. IEQ CR2 – regularly occupied area at 110-2,200 lux", "LAD_IEQ2", "IEQ CR2", "Clear sky, 21 September, 12 noon, work plane.", [(0.75, 1), (0.95, 2)], FMT_PCT, V3, "")
    sh.section("8b. IEQ CR5 – VOC limits (g/L, less water)")
    sh.header(["Product", "Limit (g/L)", "Category"])
    voc = [("Paint – non-flat", 150, "Paint"), ("Paint – flat", 50, "Paint"), ("Anti-corrosive / anti-rust paint", 250, "Paint"), ("Clear wood finish – varnish", 350, "Paint"),
           ("Clear wood finish – lacquer", 550, "Paint"), ("Floor coating", 100, "Paint"),
           ("Glazing adhesive", 100, "Adhesive"), ("Ceramic tile adhesive", 65, "Adhesive"), ("Drywall and panel adhesive", 50, "Adhesive"), ("Wood substrate adhesive", 30, "Adhesive"),
           ("Wood flooring adhesive", 100, "Adhesive"), ("HVAC duct insulation adhesive", 850, "Adhesive"), ("Indoor carpet adhesive", 50, "Adhesive"), ("Multipurpose construction adhesive", 70, "Adhesive")]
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
    sh.note_row("V3 prints 850 g/L for HVAC duct insulation adhesive; V4.0 prints 350. The V3 value is used here.")
    gv_table(sh, "9. Innovation and Development (ID)", [
        ("GV_ID1_MAX", "ID CR1", "Maximum points (innovation and / or exemplary performance)", 4, FMT_INT, V3, ""),
        ("GV_ID2_PCT", "ID CR2", "Steel and cement saving by weight, at least", 0.05, FMT_PCT, V3, "Developmental credit."),
        ("GV_ID3_PCT", "ID CR3", "Potable water for construction reduced, at least", 0.10, FMT_PCT, V3, "Developmental credit."),
    ])
    sh.freeze("A4")
    return sh


def build_lists():
    sh = S("Lists", widths={"A": 2, "B": 26, "C": 14, "D": 16, "E": 4, "F": 46, "G": 14, "H": 28, "I": 4, "J": 30}, standard=False)
    sh.span_end = "J"
    sh.head("Lists used by drop-downs (do not delete)",
            "City / climate-zone list is from the IGBC RETV template (Apr 2024) plus cold-zone cities from Annexure 6 of Green Homes (V3 refers to the ECBC climate zone map in Annexure I). Surface run-off coefficients are from WC MR1 Table 4 (V3.0).")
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
    sh.note_row("Check the climate zone against the V3 Annexure I map for your city; use the override on Project Inputs if they differ.")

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
        ("Roof garden / podium garden (<100 mm soil)", 0.50, "Green roof"),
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
        ("Vegetation, steep (>10% slope)", 0.30, "Ground softscape - other"),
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
    sh.note_row("V3 Table 4 prints the slope of 'Vegetation, Hilly' as 1-3%; read as 3-10% like turf.")

    lists = {
        "YesNo": ["Yes", "No"],
        "YesNoNA": ["Yes", "No", "N/A"],
        "Stage": ["Precertification", "Certification"],
        "Occupancy": ["Owner-occupied", "Tenant-occupied"],
        "BldType": ["New building", "Major renovation"],
        "CondType": ["Air-conditioned", "Non-air-conditioned"],
                "UseCat": ["Office / business", "Retail / mall", "Hotel / service apartment", "Hostel / residential-type", "School / institution", "Hospital", "Assembly / auditorium", "Industrial / other"],
        "SpaceUse": ["Regularly occupied", "Not regularly occupied"],
        "VentMode": ["Mechanical (AC)", "Natural"],
        "Activity": ["Low (office, conference, workstation, cafeteria)", "Medium (retail, mall)"],
        "Slope": ["Low-sloped (up to 2:12)", "Steep-sloped (above 2:12)", "Pavers over basement"],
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
