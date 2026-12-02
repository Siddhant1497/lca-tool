"""NB V4 stage 1: Guideline Values and Lists."""
import lib
from lib import *
import cities as _c

V4 = "NB V4.0 (Nov 2025)"
ECSBC = "ECSBC 2024 (as quoted in V4.0)"


def gv_sheet():
    sh = S("Guideline Values", widths={"A": 2, "B": 12, "C": 54, "D": 14, "E": 12, "F": 30, "G": 60}, standard=False)
    sh.span_end = "G"
    sh.cpl = 150
    sh.head("Guideline Values – IGBC Green New Buildings V4.0",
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
    # ---------------- General ----------------
    gv_table(sh, "1. General", [
        ("GV_FTE_HRS", "General", "Hours per day for one full-time-equivalent (FTE) occupant", 8, (FMT_INT, "h/day"), V4, "Part-time occupants: hours per day divided by 8."),
        ("GV_MALE_SHARE", "General", "Default male share of occupants (female = remainder)", 0.5, FMT_PCT, V4, "WC MR2 / CR3 notes: default 50% male and female."),
        ("GV_BIG_BUA", "SSP MR1", "Built-up area above which an Environmental Clearance certificate or EIA report is required", 20000, (FMT_INT, "m2"), V4, ""),
        ("GV_AC_CRITICAL", "EE", "Non-air-conditioned building: AC allowed only for critical areas up to this share of regularly occupied area", 0.10, FMT_PCT, V4, "EE MR2 Option 2; EE CR2 Option 2."),
        ("GV_RISK_MARGIN", "Review", "Review Checks: flag a result that is less than this margin above the threshold it relies on (relative)", 0.05, FMT_PCT, "Workbook setting", "5% means a 20% threshold needs 21% or more to clear the flag. Not a guideline value."),
        ("GV_OCC_SHARE", "General", "Share of built-up area that defines owner- or tenant-occupied", 0.50, FMT_PCT, V4, "At least 50% of BUA owner-occupied = owner-occupied; at least 50% tenants = tenant-occupied."),
        ("GV_COMM_SMALL", "EE MR3 / CR4", "Air-conditioned building area below which the owner or designer may submit the commissioning plan", 2000, (FMT_INT, "m2 BUA"), V4, ""),
    ])
    gv_ladder(sh, "2. Certification levels (total points, owner- and tenant-occupied)", "LAD_LEVEL", "General",
              "Certified 50-59, Silver 60-69, Gold 70-79, Platinum 80-100 (of 100 points).",
              [(50, "Certified"), (60, "Silver"), (70, "Gold"), (80, "Platinum")], FMT_INT, V4, "", "Level", text_points=True)

    # ---------------- SSP ----------------
    gv_table(sh, "3. Site Selection and Planning (SSP)", [
        ("GV_SSP3_ACC_100", "SSP MR3", "Accessible parking spaces when total parking is up to 100", 4, FMT_INT, V4, "NBC 2016 Part 3 Annex B."),
        ("GV_SSP3_ACC_200", "SSP MR3", "Accessible parking spaces when total parking is up to 200", 6, FMT_INT, V4, ""),
        ("GV_SSP3_ACC_EXTRA", "SSP MR3", "Accessible spaces for every additional 100 spaces above 200", 1, FMT_INT, V4, "Counted for each started 100."),
        ("GV_SSP3_PARK_W", "SSP MR3", "Accessible parking space clear width (including 1500 mm transfer zone)", 3.9, (FMT_NUM, "m"), V4, ""),
        ("GV_SSP3_PARK_L", "SSP MR3", "Accessible parking space clear length", 5.4, (FMT_NUM, "m"), V4, ""),
        ("GV_SSP3_PARK_DIST", "SSP MR3", "Accessible parking within this walking distance of the entrance or lobby", 30, (FMT_INT, "m"), V4, ""),
        ("GV_SSP3_SIGN_H", "SSP MR3", "Accessible parking signage, minimum height", 2.1, (FMT_NUM, "m"), V4, ""),
        ("GV_SSP3_DOOR", "SSP MR3", "Entrance clear door width, minimum", 900, (FMT_INT, "mm"), V4, ""),
        ("GV_SSP3_LIFT_OPEN", "SSP MR3", "Lift opening, minimum", 900, (FMT_INT, "mm"), V4, ""),
        ("GV_SSP3_LIFT_CAR", "SSP MR3", "Lift car size, minimum (both sides)", 1500, (FMT_INT, "mm"), V4, "1500 x 1500 mm."),
        ("GV_SSP1_N", "SSP CR1", "Option 1: basic amenities required within walking distance", 7, FMT_INT, V4, "Each amenity counted once; list of 13 on the credit tab."),
        ("GV_SSP1_DIST", "SSP CR1", "Walking distance from building entrance", 800, (FMT_INT, "m"), V4, "Applies to amenities and to public transport."),
        ("GV_SSP1_SHUTTLE", "SSP CR1", "Option 2 (shuttle): share of occupants served, minimum", 0.20, FMT_PCT, V4, "Non-fossil-fuel shuttle plus preferred parking."),
        ("GV_SSP2_PCT", "SSP CR2", "EV charging / EV-ready share of 2W + 4W parking capacity (excluding visitor parking), at least", 0.10, FMT_PCT, V4, "Guide prints underlined > (at least 10%)."),
        ("GV_SSP2_EX", "SSP CR2", "Exemplary performance: EV charging equipment, at least", 0.20, FMT_PCT, V4, ""),
        ("GV_SSP2_4W_SLOW", "SSP CR2", "4-wheeler EVs served per slow / moderate charger", 3, FMT_INT, V4, "1 charger per 3 EVs."),
        ("GV_SSP2_4W_FAST", "SSP CR2", "4-wheeler EVs served per fast charger", 10, FMT_INT, V4, ""),
        ("GV_SSP2_2W_SLOW", "SSP CR2", "2-wheeler EVs served per slow / moderate charger", 2, FMT_INT, V4, ""),
        ("GV_SSP2_2W_FAST", "SSP CR2", "2-wheeler EVs served per fast charger", 10, FMT_INT, V4, ""),
        ("GV_SSP3_RET_VEG", "SSP CR3 Case A", "Retain existing vegetated area undisturbed, at least", 0.20, FMT_PCT, V4, "One of three routes: 20% vegetation / 100% water bodies and natural rocks / 75% existing trees."),
        ("GV_SSP3_RET_TREES", "SSP CR3 Case A", "Preserve existing trees, at least", 0.75, FMT_PCT, V4, ""),
        ("GV_SSP3_TREE_AREA", "SSP CR3 Case B Opt 2", "One tree sapling for every this much site area", 80, (FMT_INT, "m2"), V4, "Native / adaptive, not in pots, in place at occupancy."),
        ("GV_SSP3_TURF", "SSP CR3 Case B Opt 3", "Turf share of total landscaped area, at most", 0.20, FMT_PCT, V4, ""),
        ("GV_SSP3_NATIVE", "SSP CR3 Case B Opt 3", "Drought-tolerant / native / adaptive share of landscaped area, at least", 0.60, FMT_PCT, V4, ""),
        ("GV_SSP3_SLOPE", "SSP CR3 Case B Opt 3", "Maximum slope of turf areas", 0.25, FMT_PCT, V4, ""),
        ("GV_SSP3_EX_VEG", "SSP CR3", "Exemplary performance: vegetation, at least", 0.40, FMT_PCT, V4, "Or no turf and more than 80% native / drought tolerant."),
        ("GV_SSP3_EX_NAT", "SSP CR3", "Exemplary performance (alternative): native share, with no turf, above", 0.80, FMT_PCT, V4, ""),
        ("GV_SSP4_SRI_MIN", "SSP CR4", "Hardscape SRI, minimum", 29, FMT_INT, V4, "ASTM, tested by a NABL laboratory."),
        ("GV_SSP4_SRI_MAX", "SSP CR4", "Hardscape SRI, maximum", 64, FMT_INT, V4, ""),
        ("GV_SSP4_ROOF_SRI_LOW", "SSP CR4", "Roof SRI minimum, low-sloped roof (slope < 2:12)", 82, FMT_INT, V4, ""),
        ("GV_SSP4_ROOF_SRI_STEEP_MIN", "SSP CR4", "Roof SRI minimum, steep-sloped roof (slope > 2:12)", 29, FMT_INT, V4, "Podium and basement roofs: SRI 29 to 64."),
        ("GV_SSP4_ROOF_SRI_STEEP_MAX", "SSP CR4", "Roof SRI maximum, steep-sloped roof", 64, FMT_INT, V4, ""),
        ("GV_SSP4_ROOF_HI", "SSP CR4 Opt 2", "Roof: high-reflective share of exposed roof, more than", 0.95, FMT_PCT, V4, "1 point."),
        ("GV_SSP4_ROOF_VEG", "SSP CR4 Opt 2", "Roof: vegetation share of exposed roof, more than", 0.75, FMT_PCT, V4, "1 point."),
        ("GV_SSP4_EX", "SSP CR4", "Exemplary performance: non-roof treated, or roof vegetation, at least", 0.95, FMT_PCT, V4, ""),
        ("GV_SSP5_ULR", "SSP CR5", "Upward light ratio, maximum", 0.005, "0.0%", V4, "0.5%."),
        ("GV_SSP5_CCT", "SSP CR5", "Correlated colour temperature, maximum", 3000, (FMT_INT, "K"), V4, ""),
        ("GV_SSP5_TILT", "SSP CR5", "Fixture adjustment allowed from fixed position, maximum", 10, (FMT_INT, "degrees"), V4, "Plus or minus 10 degrees."),
        ("GV_SSP6_MEET", "SSP CR6 Opt 1", "Integrated design meetings at different stages, minimum", 3, FMT_INT, V4, ""),
    ])
    gv_ladder(sh, "3a. SSP CR3 Case B Option 1 – vegetation over ground and built structures (share of site area)", "LAD_SSP3", "SSP CR3",
              "Native / adaptive / drought-tolerant planting. Existing landscape is not counted.", [(0.20, 1), (0.30, 2)], FMT_PCT, V4, "Guide prints underlined > (at least).")
    gv_ladder(sh, "3b. SSP CR4 Option 1 – non-roof impervious area treated", "LAD_SSP4", "SSP CR4",
              "Share of exposed non-roof impervious area with tree shade, open-grid / grass pavers or hardscape SRI 29-64.",
              [(0.50, 1), (0.75, 2)], FMT_PCT, V4, "Guide prints underlined > (at least).")

    # ---------------- WC ----------------
    gv_table(sh, "4. Water Conservation (WC)", [
        ("GV_WC_DESIGN_P", "WC MR2 / CR3", "Design flowing pressure for fixture flow rates", 4.1, (FMT_NUM, "bar"), V4, "The guide's conversion note says 4 bar; the tables say 4.1 bar. See Guideline Log."),
        ("GV_WC3_SHOWER_P", "WC CR3", "Design pressure used for showerhead flow rates", 4.1, (FMT_NUM, "bar"), V4, "The CR3 table shows showerhead flow at 4.1 bar; the CR3 note says submit showerheads at 5.5 bar. Set 5.5 here if IGBC confirms the note."),
        ("GV_WC_SHOWER_RES", "WC MR2 / CR3", "Showerhead uses per occupant per day where the space is residential-type (hostel, service apartment, guest rooms)", 1, FMT_NUM, V4, "Otherwise 0.1 per FTE."),
        ("GV_WC1_PCT", "WC CR1", "Construction potable water reduction, at least", 0.10, FMT_PCT, V4, "No exemplary performance."),
        ("GV_WC4_BASE_EFF", "WC CR4", "Irrigation efficiency in the base case (flood)", 0.65, FMT_NUM, V4, ""),
        ("GV_WC4_BASE_PF", "WC CR4", "Plant factor in the base case (lawn, all areas)", 0.85, FMT_NUM, V4, ""),
        ("GV_WC4_EX", "WC CR4", "Exemplary performance: potable irrigation savings above", 0.40, FMT_PCT, V4, "The ID exemplary list prints 35%. See Guideline Log."),
        ("GV_WC5_PCT", "WC CR5", "Share of wastewater (grey + black) treated on site to CPCB / SPCB reuse standards", 1.00, FMT_PCT, V4, ""),
        ("GV_WC6_EX", "WC CR6", "Exemplary performance: water performance ratio, at least", 0.65, FMT_PCT, V4, "The ID exemplary list prints 70%. See Guideline Log."),
        ("GV_WC7_OPT1", "WC CR7", "Option 1: sub-meters needed (from the list of 8)", 3, FMT_INT, V4, "1 point."),
        ("GV_WC7_OPT2", "WC CR7", "Option 2: smart / IoT meters integrated with a smart water management system, at least", 4, FMT_INT, V4, "Smart monitoring 1 point + automated management 1 point."),
    ])
    sh.section("4a. Rainwater harvesting – one-day rainfall as % of average peak-month rainfall")
    sh.text(["Look up the band of the average peak-month rainfall (mm). MR1 = mandatory capture. CR2 columns = capture needed for 2 / 3 / 4 points (the guide prints no 1-point column). Exemplary = capture for the ID credit."], bullet=False, italic=True)
    sh.header(["Credit", "Peak-month rainfall band (mm)", "From (mm)", "WC MR1", "WC CR2 2 pts", "WC CR2 3 pts", "WC CR2 4 pts", "Exemplary"], height=32)
    bands = [("Up to 250", 0, 0.09, 0.12, 0.15, 0.18, 0.21), ("251 - 350", 251, 0.075, 0.10, 0.125, 0.15, 0.175), ("351 - 500", 351, 0.06, 0.08, 0.10, 0.12, 0.14),
             ("501 - 700", 501, 0.045, 0.06, 0.075, 0.09, 0.105), ("701 and above", 701, 0.03, 0.04, 0.05, 0.06, 0.07)]
    first = sh.r
    for lab, lo, mr, p2, p3, p4, ex in bands:
        r = sh.r
        sh.cell("B%d" % r, "WC MR1 / CR2", border=True)
        sh.cell("C%d" % r, lab, border=True)
        sh.cell("D%d" % r, lo, "in", FMT_INT, align="center")
        for col, v in zip("EFGHI", (mr, p2, p3, p4, ex)):
            sh.cell("%s%d" % (col, r), v, "in", "0.0%", align="center")
        sh.r += 1
    last = sh.r - 1
    for nm, col in (("RWH_T", "D"), ("RWH_MR", "E"), ("RWH_P2", "F"), ("RWH_P3", "G"), ("RWH_P4", "H"), ("RWH_EX", "I")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, first, col, last))
    sh.ws.column_dimensions["I"].width = 14
    gv_ladder(sh, "4c. WC CR3 – points for savings below the enhanced flow rates", "LAD_WC3", "WC CR3",
              "Savings in aggregate (all fixtures) below the enhanced rates (or the MR2 baseline, depending on the basis switch on the credit tab).",
              [(0.15, 1), (0.20, 2), (0.25, 3), (0.30, 4), (0.35, 5)], FMT_PCT, V4, "Header of the guide table reads 'less than enhanced rates'.")
    gv_ladder(sh, "4d. WC CR4 – irrigation water savings", "LAD_WC4", "WC CR4", "Potable irrigation water savings over the base case.",
              [(0.20, 1), (0.30, 2)], FMT_PCT, V4, "")
    gv_ladder(sh, "4e. WC CR6 Option 1 – water performance ratio (alternate water / total water)", "LAD_WC6", "WC CR6", "",
              [(0.25, 1), (0.35, 2), (0.50, 3)], FMT_PCT, V4, "Guide prints underlined > (at least).")

    # fixture baseline table
    sh.section("4f. WC MR2 baseline and WC CR3 enhanced rates (design values at 4.1 bar)")
    sh.text(["Baseline = WC MR2. Enhanced = WC CR3. Daily uses are per full-time-equivalent occupant. Flow rates at 4.1 bar are the compliance values; the 3 bar columns are printed in the guide so cutsheets at 3 bar can be matched. "
             "Duration for faucets 15 s = 0.25 min, showerhead 8 min."], bullet=False, italic=True)
    sh.header(["Fixture", "MR2 baseline at 4.1 bar", "CR3 enhanced at 4.1 bar", "Unit", "Duration (min)", "Uses per male FTE", "Uses per female FTE", "MR2 baseline at 3 bar", "CR3 enhanced at 3 bar"], height=47)
    fx = [("WC - full flush", 6, 4.8, "L/flush", 1, 1, 1, 6, 4.8),
          ("WC - half flush", 3, 2.8, "L/flush", 1, 0, 2, 3, 2.8),
          ("Urinal", 3, 2, "L/flush", 1, 2, 0, 3, 2),
          ("Faucet / tap", 8, 6, "L/min", 0.25, 4, 4, 6.8, 5.13),
          ("Health faucet", 6, 5, "L/min", 0.25, 1, 1, 5.13, 4.2),
          ("Kitchen faucet", 8, 6, "L/min", 0.25, 1, 1, 6.8, 5.13),
          ("Showerhead / hand-held spray", 10, 8, "L/min", 8, 0.1, 0.1, 8.55, 6.8)]
    first = sh.r
    for nm, b, e, un, du, um, uf, b3, e3 in fx:
        r = sh.r
        sh.cell("B%d" % r, nm, border=True)
        sh.cell("C%d" % r, b, "in", FMT_NUM, align="center")
        sh.cell("D%d" % r, e, "in", FMT_NUM, align="center")
        sh.cell("E%d" % r, un, border=True, align="center")
        sh.cell("F%d" % r, du, "in", FMT_NUM, align="center")
        sh.cell("G%d" % r, um, "in", FMT_NUM, align="center")
        sh.cell("H%d" % r, uf, "in", FMT_NUM, align="center")
        sh.cell("I%d" % r, b3, "in", FMT_NUM, align="center")
        sh.cell("J%d" % r, e3, "in", FMT_NUM, align="center")
        sh.r += 1
    last = sh.r - 1
    for nm, col in (("FX_NAME", "B"), ("FX_BASE", "C"), ("FX_ENH", "D"), ("FX_UNIT", "E"), ("FX_DUR", "F"), ("FX_USE_M", "G"), ("FX_USE_F", "H"), ("FX_BASE3", "I"), ("FX_ENH3", "J")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, first, col, last))
    sh.ws.column_dimensions["H"].width = 14
    sh.ws.column_dimensions["I"].width = 14
    sh.ws.column_dimensions["J"].width = 14
    sh.note_row("MR2 table print: the 3 bar and 4.1 bar columns are reversed in the MR2 header relative to the CR3 header. Reading the values against the conversion Q2 = Q1 x sqrt(P2/P1) shows 8 LPM is the 4.1 bar value and 6.8 LPM the 3 bar value, so the workbook uses 8 / 6 / 8 / 10 LPM at 4.1 bar. Logged as an open point.")

    # plant factors
    sh.section("4g. WC CR4 – plant factors (FAO) and irrigation efficiencies")
    sh.header(["Credit", "Planting type", "Plant factor", "Unit", "Source", "Note"])
    pf = [("Lawn / turf", 0.85), ("Native shrubs", 0.5), ("Exotic shrubs (newly planted)", 0.7), ("Native trees on ground", 0.5),
          ("Fully grown existing native trees", 0.2), ("Native trees on podium", 1.2), ("Exotic trees on podium", 1.3), ("Other (enter on credit tab)", None)]
    f = sh.r
    for nm, v in pf:
        r = sh.r
        sh.cell("B%d" % r, "WC CR4", border=True)
        sh.cell("C%d" % r, nm, border=True)
        sh.cell("D%d" % r, v, "in", FMT_NUM, align="center")
        sh.cell("F%d" % r, V4 + "; FAO", border=True)
        sh.r += 1
    l = sh.r - 1
    add_name("PF_NAME", sh.title, "C%d:C%d" % (f, l))
    add_name("PF_VAL", sh.title, "D%d:D%d" % (f, l))
    sh.header(["Credit", "Irrigation system", "Efficiency", "Unit", "Source", "Note"])
    ef = [("Flood (base case)", 0.65), ("Drip", 0.90), ("Sprinkler", 0.85), ("Other (enter on credit tab)", None)]
    f = sh.r
    for nm, v in ef:
        r = sh.r
        sh.cell("B%d" % r, "WC CR4", border=True)
        sh.cell("C%d" % r, nm, border=True)
        sh.cell("D%d" % r, v, "in", FMT_NUM, align="center")
        sh.cell("F%d" % r, V4, border=True)
        sh.r += 1
    l = sh.r - 1
    add_name("EFF_NAME", sh.title, "C%d:C%d" % (f, l))
    add_name("EFF_VAL", sh.title, "D%d:D%d" % (f, l))

    # ---------------- EE ----------------
    gv_table(sh, "5. Energy Efficiency (EE)", [
        ("GV_EE1_GWP", "EE MR1", "HFC refrigerant global warming potential, less than", 2100, FMT_INT, V4, "Halon-free / no ODS fire suppression."),
        ("GV_EE_LAT", "EE MR2 / CR2", "Latitude dividing the north-facing SHGC limits", 15, (FMT_INT, "deg N"), V4, ""),
        ("GV_EE_AC_UNIT_KW", "EE MR2 / CR2", "Unitary AC capacity dividing star-rating and EER limits", 10.5, (FMT_NUM, "kW"), V4, ""),
        ("GV_EE2_UNIT_STAR_MR", "EE MR2 Opt 2", "Unitary AC below 10.5 kW: BEE star rating, minimum", 3, FMT_INT, V4, ""),
        ("GV_EE2_WC_EER_MR", "EE MR2 Opt 2", "Unitary AC above 10.5 kW, water cooled: EER, minimum", 3.3, FMT_NUM, V4, ""),
        ("GV_EE2_AC_EER_MR", "EE MR2 Opt 2", "Unitary AC above 10.5 kW, air cooled: EER, minimum", 2.8, FMT_NUM, V4, ""),
        ("GV_EE2_VRF40_MR", "EE MR2 Opt 2", "VRF below 40 kW: ISEER, minimum", 5.4, FMT_NUM, V4, ""),
        ("GV_EE2_VRF70_MR", "EE MR2 Opt 2", "VRF 40 to 70 kW: ISEER, minimum", 5.5, FMT_NUM, V4, ""),
        ("GV_EE2_VRFHI_MR", "EE MR2 Opt 2", "VRF 70 kW and above: ISEER, minimum", 5.6, FMT_NUM, V4, ""),
        ("GV_EE2_FAN_STAR_MR", "EE MR2 Opt 2", "Fans: BEE star rating, minimum", 3, FMT_INT, V4, ""),
        ("GV_EE2_UNIT_STAR_EN", "EE CR2 Opt 2", "Unitary AC below 10.5 kW: BEE star rating, minimum", 4, FMT_INT, V4, ""),
        ("GV_EE2_WC_EER_EN", "EE CR2 Opt 2", "Unitary AC above 10.5 kW, water cooled: EER, minimum", 3.7, FMT_NUM, V4, ""),
        ("GV_EE2_AC_EER_EN", "EE CR2 Opt 2", "Unitary AC above 10.5 kW, air cooled: EER, minimum", 3.2, FMT_NUM, V4, ""),
        ("GV_EE2_VRF40_EN", "EE CR2 Opt 2", "VRF below 40 kW: ISEER, minimum", 6.4, FMT_NUM, V4, ""),
        ("GV_EE2_VRF70_EN", "EE CR2 Opt 2", "VRF 40 to 70 kW: ISEER, minimum", 6.5, FMT_NUM, V4, ""),
        ("GV_EE2_VRFHI_EN", "EE CR2 Opt 2", "VRF 70 kW and above: ISEER, minimum", 6.6, FMT_NUM, V4, ""),
        ("GV_EE2_FAN_STAR_EN", "EE CR2 Opt 2", "Fans (non-AC owner-occupied): BEE star rating, minimum", 5, FMT_INT, V4, "Or BLDC fans."),
        ("GV_EE2_LPD1", "EE CR2 Opt 2", "Interior LPD reduction below ECSBC Table 7.2 / 7.5: 1 point at", 0.20, FMT_PCT, V4, "Exterior against Table 7.8."),
        ("GV_EE2_LPD2", "EE CR2 Opt 2", "Interior LPD reduction: 2 points at", 0.30, FMT_PCT, V4, ""),
        ("GV_EE2_MAX", "EE CR2 Opt 2", "Maximum points under the prescriptive route", 10, FMT_INT, V4, "Envelope 3 + lighting 2 + controls 1 + space conditioning 2 + low energy comfort 1 + hot water 1 + fans 2 = 12 available, capped at 10."),
        ("GV_EE2_EX_ASH_O", "EE CR2 Opt 1", "Exemplary performance (ASHRAE): owner-occupied above", 0.055, "0.0%", V4, ""),
        ("GV_EE2_EX_ASH_T", "EE CR2 Opt 1", "Exemplary performance (ASHRAE): tenant-occupied above", 0.07, "0.0%", V4, ""),
        ("GV_EE2_EX_ASH_R", "EE CR2 Opt 1", "Exemplary performance (ASHRAE): major renovation above", 0.065, "0.0%", V4, ""),
        ("GV_EE2_EX_EC_O", "EE CR2 Opt 1", "Exemplary performance (ECSBC): owner-occupied above", 0.24, FMT_PCT, V4, ""),
        ("GV_EE2_EX_EC_T", "EE CR2 Opt 1", "Exemplary performance (ECSBC): tenant-occupied above", 0.30, FMT_PCT, V4, ""),
        ("GV_EE2_EX_EC_R", "EE CR2 Opt 1", "Exemplary performance (ECSBC): major renovation above", 0.28, FMT_PCT, V4, ""),
        ("GV_EE3_EX_O", "EE CR3", "Exemplary performance: on-site RE, owner-occupied, at least", 0.22, FMT_PCT, V4, "Credit text and ID list agree for owner."),
        ("GV_EE3_EX_T", "EE CR3", "Exemplary performance: on-site RE, tenant-occupied, at least", 0.08, FMT_PCT, V4, "Credit text prints 8%; the ID exemplary list prints 11%. See Guideline Log."),
        ("GV_EE3_HYDRO", "EE CR3", "Hydro accepted as renewable up to", 25, (FMT_INT, "MW"), V4, ""),
        ("GV_EE5_OPT1", "EE CR5", "Option 1: sub-metered end uses needed (from the list of 10)", 5, FMT_INT, V4, "1 point."),
        ("GV_EE5_OPT2", "EE CR5", "Option 2: BMS monitors and controls at least this many systems (of 6)", 3, FMT_INT, V4, "1 point."),
        ("GV_EE5_CO2", "EE CR5", "CO2 control: maintain differential above outdoor", 530, (FMT_INT, "ppm"), V4, ""),
        ("GV_EE_CR1_ASHRAE", "EE CR1", "Case A: passive-design saving for 1 point, more than", 0.02, FMT_PCT, V4, ""),
        ("GV_EE_CR1_B", "EE CR1", "Case B: measures per point", 2, FMT_INT, V4, "1 point per two measures, maximum 2 points."),
        ("GV_EE_CR1_SHADE", "EE CR1 Case B", "Shaded corridors / openings with projection factor: share of surface or openings", 0.75, FMT_PCT, V4, ""),
        ("GV_EE_CR1_PF", "EE CR1 Case B", "Projection factor of exterior openings, minimum", 0.3, FMT_NUM, V4, ""),
        ("GV_EE_CR1_XV", "EE CR1 Case B", "Cross ventilation of unconditioned regularly occupied spaces, at least", 0.50, FMT_PCT, V4, ""),
    ])
    gv_ladder(sh, "5a. EE CR1 Case A – passive design saving over baseline", "LAD_EE1", "EE CR1", "Annual energy saving from passive strategies alone.",
              [(0.02, 1), (0.04, 2)], FMT_PCT, V4, "Guide prints underlined > (at least).")
    # CR2 ladders
    ec_o = [(0.06 + 0.02 * i, i + 1) for i in range(10)]
    ec_t = [(0.04 + 0.02 * i, i + 1) for i in range(13)]
    ec_r = [(0.02 + 0.02 * i, i + 1) for i in range(13)]
    as_o = [(0.01 + 0.005 * i, i + 1) for i in range(10)]
    as_t = [(0.005 + 0.005 * i, i + 1) for i in range(13)]
    as_r = [(0.005 + 0.005 * i, i + 2) for i in range(12)]
    for nm, hd, st, note in (("LAD_EE2_EC_O", "5b. EE CR2 Opt 1 – ECSBC 2024 base case, owner-occupied (10 points)", ec_o, ""),
                              ("LAD_EE2_EC_T", "5c. EE CR2 Opt 1 – ECSBC 2024 base case, tenant-occupied (13 points)", ec_t, ""),
                              ("LAD_EE2_EC_R", "5d. EE CR2 Opt 1 – ECSBC 2024 base case, major renovation (13 points)", ec_r, ""),
                              ("LAD_EE2_AS_O", "5e. EE CR2 Opt 1 – ASHRAE 90.1-2022 App G, owner-occupied (10 points)", as_o, ""),
                              ("LAD_EE2_AS_T", "5f. EE CR2 Opt 1 – ASHRAE 90.1-2022 App G, tenant-occupied (13 points)", as_t, ""),
                              ("LAD_EE2_AS_R", "5g. EE CR2 Opt 1 – ASHRAE 90.1-2022 App G, major renovation (13 points)", as_r, "The guide prints no entry for 1 point; 0.5% = 2 points.")):
        gv_ladder(sh, hd, nm, "EE CR2", "Percentage saving of annual energy over the base case (verified from page images of the guide).", st, "0.0%", V4, note)
    # EE CR3
    gv_ladder(sh, "5h. EE CR3 – on-site renewable energy, owner-occupied", "LAD_EE3_ON_O", "EE CR3", "On-site RE as share of total annual energy.",
              [(0.02 * (i + 1), i + 1) for i in range(10)], FMT_PCT, V4, "")
    gv_ladder(sh, "5i. EE CR3 – on-site renewable energy, tenant-occupied", "LAD_EE3_ON_T", "EE CR3",
              "Tenant: no points below 1%; 1% = 4 points up to 7% = 10 points (verified from page image). The guide header prints 'Points: 6-10', which does not match the table.",
              [(0.01 * (i + 1), i + 4) for i in range(7)], FMT_PCT, V4, "")
    gv_ladder(sh, "5j. EE CR3 – off-site renewable energy, owner-occupied", "LAD_EE3_OFF_O", "EE CR3", "", [(0.50, 2), (0.65, 4), (0.80, 6), (0.95, 8)], FMT_PCT, V4, "")
    gv_ladder(sh, "5k. EE CR3 – off-site renewable energy, tenant-occupied", "LAD_EE3_OFF_T", "EE CR3", "", [(0.10, 2), (0.20, 4), (0.30, 6), (0.40, 8)], FMT_PCT, V4, "")
    gv_ladder(sh, "5l. EE CR3 – combination of on-site and off-site, owner-occupied", "LAD_EE3_COM_O", "EE CR3", "",
              [(0.10 * (i + 1), i + 1) for i in range(9)] + [(0.95, 10)], FMT_PCT, V4, "")
    gv_ladder(sh, "5m. EE CR3 – combination of on-site and off-site, tenant-occupied", "LAD_EE3_COM_T", "EE CR3", "",
              [(0.05 * (i + 1), i + 1) for i in range(10)], FMT_PCT, V4, "")
    # prescriptive envelope tables
    Z = lambda *v: list(v)
    gv_zone_table(sh, "5n. EE MR2 Option 2 – prescriptive envelope (mandatory, ECSBC 2024 Ch. 5)", "ENVM", "EE MR2", [
        ("FEN_U", "Vertical fenestration, maximum U-value (W/m2K)", Z(2.20, 2.20, 2.20, 3.00, 1.80), "0.00"),
        ("SHGC_NN", "Vertical fenestration, maximum SHGC – non-north", Z(0.25, 0.25, 0.25, 0.25, 0.62), "0.00"),
        ("SHGC_N_HI", "Vertical fenestration, maximum SHGC – north, latitude 15 deg N or more", Z(0.50, 0.50, 0.50, 0.50, 0.62), "0.00"),
        ("SHGC_N_LO", "Vertical fenestration, maximum SHGC – north, latitude below 15 deg N", Z(0.25, 0.25, 0.25, 0.25, 0.62), "0.00"),
        ("WALL_ALL", "Wall, maximum U-value – all building types (W/m2K)", Z(0.40, 0.40, 0.40, 0.55, 0.34), "0.00"),
        ("WALL_HOTEL", "Wall – no-star hotel, under 10,000 m2 above-grade area", Z(0.63, 0.63, 0.63, 0.63, 0.40), "0.00"),
        ("WALL_BUS", "Wall – business, under 10,000 m2 above-grade area", Z(0.63, 0.63, 0.63, 0.63, 0.40), "0.00"),
        ("WALL_SCH", "Wall – school, under 10,000 m2 above-grade area", Z(0.85, 0.85, 0.85, 1.00, 0.40), "0.00"),
        ("ROOF_ALL", "Roof, maximum U-value – all building types (W/m2K)", Z(0.26, 0.26, 0.26, 0.26, 0.20), "0.00"),
        ("ROOF_ASM", "Roof – assembly and hospitality above 10,000 m2", Z(0.20, 0.20, 0.20, 0.20, 0.20), "0.00"),
    ], V4)
    gv_zone_table(sh, "5o. EE CR2 Option 2 – enhanced prescriptive envelope", "ENVE", "EE CR2", [
        ("FEN_U", "Vertical fenestration, maximum U-value (W/m2K)", Z(1.80, 1.80, 1.80, 2.20, 1.80), "0.00"),
        ("SHGC_NN", "Vertical fenestration, maximum SHGC – non-north", Z(0.20, 0.20, 0.20, 0.20, 0.62), "0.00"),
        ("SHGC_N_HI", "Vertical fenestration, maximum SHGC – north, latitude 15 deg N or more", Z(0.50, 0.50, 0.50, 0.50, 0.62), "0.00"),
        ("SHGC_N_LO", "Vertical fenestration, maximum SHGC – north, latitude below 15 deg N", Z(0.20, 0.20, 0.20, 0.20, 0.62), "0.00"),
        ("WALL_ALL", "Wall, maximum U-value – all building types (W/m2K)", Z(0.34, 0.34, 0.34, 0.55, 0.22), "0.00"),
        ("WALL_HOTEL", "Wall – no-star hotel, under 10,000 m2 above-grade area", Z(0.44, 0.44, 0.44, 0.44, 0.34), "0.00"),
        ("WALL_BUS", "Wall – business, under 10,000 m2 above-grade area", Z(0.44, 0.44, 0.44, 0.55, 0.34), "0.00"),
        ("WALL_SCH", "Wall – school, under 10,000 m2 above-grade area", Z(0.63, 0.63, 0.63, 0.75, 0.44), "0.00"),
        ("ROOF_ALL", "Roof, maximum U-value – all building types (W/m2K)", Z(0.20, 0.20, 0.20, 0.20, 0.20), "0.00"),
    ], V4)

    # ---------------- BMR ----------------
    gv_table(sh, "6. Building Materials and Resources (BMR)", [
        ("GV_BMR2_PCT", "BMR MR2 / CR3", "On-site treatment of organic (kitchen) waste, at least", 0.50, FMT_PCT, V4, "BMR MR2 mandatory."),
        ("GV_BMR_FOOD", "BMR MR2 / CR3", "Food waste generation per person per day", 0.06, (FMT_NUM, "kg"), V4, "Or local bye-law if stricter."),
        ("GV_BMR_FOOD_KIT", "BMR MR2 / CR3", "Food waste per person per day where a kitchen caters (hotel, restaurant, food court)", 0.18, (FMT_NUM, "kg"), V4, "For occupants catered."),
        ("GV_BMR_LAND", "BMR CR3", "Landscape waste generation", 0.2, (FMT_NUM, "kg/m2/day"), V4, "Or local bye-law."),
        ("GV_BMR_OWC_KW", "BMR MR2 / CR3", "Organic waste converter specific energy, less than", 0.06, (FMT_NUM, "kW/kg"), V4, "Guide: must be < 0.06 kW/kg."),
        ("GV_BMR_SMALL_BUA", "BMR MR2", "Below this BUA, wet waste may be handed over to the local body if collection exists", 5000, (FMT_INT, "m2"), V4, ""),
        ("GV_BMR1_REUSE_S", "BMR CR1", "Material reuse (major renovation): structural retained, at least", 0.50, FMT_PCT, V4, "By area."),
        ("GV_BMR1_REUSE_N", "BMR CR1", "Material reuse (major renovation): non-structural retained, at least", 0.25, FMT_PCT, V4, "Interiors. Either test earns the point."),
        ("GV_BMR1_EX_S", "BMR CR1", "Exemplary performance: structural retained, at least", 0.75, FMT_PCT, V4, "Or non-structural at least 50%."),
        ("GV_BMR1_EX_N", "BMR CR1", "Exemplary performance: non-structural retained, at least", 0.50, FMT_PCT, V4, ""),
        ("GV_BMR1_PROD", "BMR CR1", "Certified green products per point", 2, FMT_INT, V4, "Civil: 2 products = 1 pt, 4 = 2, 6 = 3. E&M systems: 2 products = 1 pt. Other categories: 2 products = 1 pt."),
        ("GV_BMR1_MAX_NEW", "BMR CR1", "Procurement points, new building (max)", 5, FMT_INT, V4, ""),
        ("GV_BMR1_MAX_RENO", "BMR CR1", "Procurement points, major renovation (max)", 4, FMT_INT, V4, "Plus 1 point for material reuse."),
        ("GV_BMR4_DIV", "BMR CR4", "Construction waste diverted from landfill, at least", 0.75, FMT_PCT, V4, "1 point."),
        ("GV_BMR4_EX", "BMR CR4", "Exemplary performance: diversion, at least", 0.95, FMT_PCT, V4, ""),
    ])
    gv_ladder(sh, "6a. BMR CR3 – organic and landscape waste treated on site", "LAD_BMR3_LS", "BMR CR3",
              "Landscape waste treated, given 100% of organic waste is treated on site.", [(0.50, 1), (0.95, 2)], FMT_PCT, V4, "Option 2 (biogas for 100% organic + landscape waste) earns 2 points.")
    gv_ladder(sh, "6b. BMR CR1 – civil-material green products (count of certified products)", "LAD_BMR1_CIV", "BMR CR1", "",
              [(2, 1), (4, 2), (6, 3)], FMT_INT, V4, "")

    # ---------------- IEQ ----------------
    gv_table(sh, "7. Indoor Environmental Quality (IEQ)", [
        ("GV_IEQ1_NV_SMALL", "IEQ MR1 Opt 2", "Openable area as share of carpet area – regularly occupied space under 100 m2", 0.08, FMT_PCT, V4, "Only the openable area counts."),
        ("GV_IEQ1_NV_LARGE", "IEQ MR1 Opt 2", "Openable area as share of carpet area – space of 100 m2 or more", 0.12, FMT_PCT, V4, ""),
        ("GV_IEQ1_NV_CUT", "IEQ MR1 Opt 2", "Space-size dividing the two openable-area limits", 100, (FMT_INT, "m2"), V4, ""),
        ("GV_IEQ1_UNITARY", "IEQ MR1 Opt 1", "Unitary AC regularly occupied area allowed to use Option 2 instead, below", 0.10, FMT_PCT, V4, ""),
        ("GV_IEQ1_INTAKE", "IEQ MR1 / MR2", "Fresh-air intake distance from exhaust, cooling tower, smoking area", 7.6, (FMT_NUM, "m"), V4, ""),
        ("GV_IEQ1_EXH_H", "IEQ MR1 Opt 1", "Exhaust outlet height above ground, minimum", 3, (FMT_NUM, "m"), V4, ""),
        ("GV_IEQ1_VEL_MIN", "IEQ MR1 Opt 1", "AHU louver face velocity, minimum", 2.0, (FMT_NUM, "m/s"), V4, ""),
        ("GV_IEQ1_VEL_MAX", "IEQ MR1 Opt 1", "AHU louver face velocity, maximum", 2.5, (FMT_NUM, "m/s"), V4, ""),
        ("GV_IEQ1_TENANT", "IEQ MR1 Opt 1", "Tenant-occupied: fresh air installed and operational in regularly occupied area, at least", 0.50, FMT_PCT, V4, "Lease must mandate ASHRAE 62.1-2022."),
        ("GV_IEQ2_LEASE", "EE MR2 / IEQ MR1", "Tenant-occupied: signed lease agreements for this share of space (by area), at least", 0.50, FMT_PCT, V4, ""),
        ("GV_IEQ2_SMOKE_DIST", "IEQ MR2", "Outdoor smoking area distance from outdoor air intakes, at least", 7.6, (FMT_NUM, "m"), V4, ""),
        ("GV_IEQ2_PCT", "IEQ CR2", "Low-VOC paints and coatings: share of interior wall and ceiling area", 0.95, FMT_PCT, V4, ""),
        ("GV_IEQ2_CARPET", "IEQ CR2 Opt 3", "Carpet option eligible only if carpet is at least this share of total carpet / floor area", 0.10, FMT_PCT, V4, ""),
        ("GV_IEQ2_ANY", "IEQ CR2", "Options to meet (any of 3); 1 point each, maximum 2", 2, FMT_INT, V4, ""),
        ("GV_IEQ3_SPACES", "IEQ CR3", "Share of regularly occupied spaces monitored, at least", 0.50, FMT_PCT, V4, ""),
        ("GV_IEQ3_MEAS", "IEQ CR3 Opt 1", "Share of measurements within the threshold, at least", 0.80, FMT_PCT, V4, ""),
        ("GV_IEQ3_THERM_HRS", "IEQ CR3 Opt 2", "Share of operating hours within the thermal band, at least", 0.75, FMT_PCT, V4, ""),
        ("GV_IEQ4_ENTRY", "IEQ CR4", "Entryway system length at main entrances, at least", 2, (FMT_NUM, "m"), V4, ""),
        ("GV_IEQ4_NEG", "IEQ CR4", "Chemical storage negative pressure, at least", 5, (FMT_INT, "Pa"), V4, ""),
        ("GV_IEQ4_MIN", "IEQ CR4", "Measures needed (of 4, as applicable)", 2, FMT_INT, V4, ""),
        ("GV_IEQ5_LUX_MIN", "IEQ CR5 Opt 1", "Daylight illuminance at work plane, minimum", 100, (FMT_INT, "lux"), V4, "UDI band 100-2000 lux."),
        ("GV_IEQ5_LUX_MAX", "IEQ CR5 Opt 1", "Daylight illuminance at work plane, maximum", 2000, (FMT_INT, "lux"), V4, ""),
        ("GV_IEQ5_HOURS", "IEQ CR5 Opt 1", "Share of potential daylight hours for which the band is met, at least", 0.90, FMT_PCT, V4, "Analysis for 8 continuous hours a day, 1 m2 grid, 0.8 m work plane."),
        ("GV_IEQ5_EX", "IEQ CR5", "Exemplary performance (owner-occupied): floor area, at least", 0.60, FMT_PCT, V4, ""),
        ("GV_IEQ5_SENS_AREA", "IEQ CR5 Opt 2", "Daylight sensor: maximum area per sensor, spaces up to 1000 m2", 250, (FMT_INT, "m2"), V4, "Spaces above 1000 m2: 1000 m2 per sensor."),
        ("GV_IEQ5_SENS_AREA_L", "IEQ CR5 Opt 2", "Daylight sensor: maximum area per sensor, spaces above 1000 m2", 1000, (FMT_INT, "m2"), V4, ""),
        ("GV_IEQ6_SHARE", "IEQ CR6", "Regularly occupied spaces with a direct line of sight to vision glazing, at least", 0.75, FMT_PCT, V4, "Vision glazing 0.9 to 2.1 m above floor."),
        ("GV_IEQ6_DIST", "IEQ CR6", "View distance without obstruction, at least (or access to sky / flora / fauna)", 8, (FMT_INT, "m"), V4, ""),
        ("GV_IEQ7_OCC", "IEQ CR7", "Well-being facilities cater to this share of occupants at one time, at least", 0.05, FMT_PCT, V4, ""),
        ("GV_IEQ7_MIN", "IEQ CR7", "Facility types needed (of 8)", 2, FMT_INT, V4, ""),
    ])
    gv_ladder(sh, "7a. IEQ CR5 Option 1 – daylit area (UDI 100-2000 lux), owner-occupied", "LAD_IEQ5_O", "IEQ CR5", "Share of regularly occupied area.",
              [(0.40, 1), (0.45, 2), (0.50, 3)], FMT_PCT, V4, "")
    gv_ladder(sh, "7b. IEQ CR5 Option 1 – daylit area, tenant-occupied", "LAD_IEQ5_T", "IEQ CR5", "", [(0.40, 1), (0.50, 2)], FMT_PCT, V4, "")
    gv_ladder(sh, "7c. IEQ CR5 Option 2 – daylight sensors (owner-occupied only)", "LAD_IEQ5_SENS", "IEQ CR5", "Share of regularly occupied area with sensors.",
              [(0.25, 1), (0.50, 2)], FMT_PCT, V4, "")

    # VOC limits
    sh.section("7d. IEQ CR2 – VOC limits (g/L, less water)")
    sh.header(["Credit", "Material type", "VOC limit", "Group", "Source", "Note"])
    voc = [("Paint – interior non-flat", 150, "Paint"), ("Paint – interior flat", 50, "Paint"), ("Paint – exterior flat", 200, "Paint"), ("Paint – exterior non-flat", 100, "Paint"),
           ("Metallic / anti-corrosive coating", 250, "Paint"), ("Varnish", 350, "Paint"), ("Lacquer", 550, "Paint"), ("Floor coating", 100, "Paint"),
           ("Adhesive – glazing", 100, "Adhesive"), ("Adhesive – ceramic tile", 65, "Adhesive"), ("Adhesive – drywall and panel", 50, "Adhesive"),
           ("Adhesive – wood substrate", 30, "Adhesive"), ("Adhesive – wood flooring", 100, "Adhesive"), ("Adhesive – HVAC duct insulation", 350, "Adhesive"),
           ("Adhesive – indoor carpet", 50, "Adhesive"), ("Adhesive – multipurpose construction", 70, "Adhesive")]
    first = sh.r
    for nm, lim, grp in voc:
        r = sh.r
        sh.cell("B%d" % r, "IEQ CR2", border=True)
        sh.cell("C%d" % r, nm, border=True)
        sh.cell("D%d" % r, lim, "in", FMT_INT, align="center")
        sh.cell("E%d" % r, grp, border=True, align="center")
        sh.cell("F%d" % r, V4, border=True)
        sh.cell("G%d" % r, "NB V3.0 printed 850 g/L for HVAC duct insulation adhesive; V4.0 prints 350 g/L." if "duct" in nm else None, border=True, italic=True)
        sh.r += 1
    last = sh.r - 1
    add_name("VOC_TYPE", sh.title, "C%d:C%d" % (first, last))
    add_name("VOC_LIMIT", sh.title, "D%d:D%d" % (first, last))
    add_name("VOC_GROUP", sh.title, "E%d:E%d" % (first, last))

    # IAQ thresholds
    sh.section("7e. IEQ CR3 Option 1 – IAQ thresholds by class (points: Class C = 1, B = 2, A = 3)")
    sh.header(["Credit", "Parameter", "Class A (3 pts)", "Class B (2 pts)", "Class C (1 pt)", "Note"])
    iaq = [("CO2 – rise above ambient (ppm)", 350, 500, 700), ("PM2.5 (ug/m3), less than", 15, 25, 25), ("PM10 (ug/m3), less than", 50, 100, 100), ("CO in parking (ppm), less than", 2, 9, 9)]
    first = sh.r
    for nm, a, b, c in iaq:
        r = sh.r
        sh.cell("B%d" % r, "IEQ CR3", border=True)
        sh.cell("C%d" % r, nm, border=True)
        for col, v in zip("DEF", (a, b, c)):
            sh.cell("%s%d" % (col, r), v, "in", FMT_INT, align="center")
        sh.r += 1
    for i, nm in enumerate(["CO2", "PM25", "PM10", "CO"]):
        add_name("IAQ_%s" % nm, sh.title, "D%d:F%d" % (first + i, first + i))

    gv_table(sh, "7f. IEQ CR3 Option 2 – thermal comfort bands", [
        ("GV_TC_LOW_SUM", "IEQ CR3", "Low activity (offices, conference, workstations, cafeteria, common, reception): summer set-point", 24.5, (FMT_NUM, "deg C"), V4, ""),
        ("GV_TC_LOW_SUM_TOL", "IEQ CR3", "Low activity summer tolerance (+/-)", 2.5, (FMT_NUM, "deg C"), V4, ""),
        ("GV_TC_LOW_WIN", "IEQ CR3", "Low activity winter set-point", 23.0, (FMT_NUM, "deg C"), V4, ""),
        ("GV_TC_LOW_WIN_TOL", "IEQ CR3", "Low activity winter tolerance (+/-)", 3.0, (FMT_NUM, "deg C"), V4, ""),
        ("GV_TC_MED_SUM", "IEQ CR3", "Medium activity (retail, malls): summer set-point", 23.0, (FMT_NUM, "deg C"), V4, ""),
        ("GV_TC_MED_SUM_TOL", "IEQ CR3", "Medium activity summer tolerance (+/-)", 3.0, (FMT_NUM, "deg C"), V4, ""),
        ("GV_TC_MED_WIN", "IEQ CR3", "Medium activity winter set-point", 19.0, (FMT_NUM, "deg C"), V4, ""),
        ("GV_TC_MED_WIN_TOL", "IEQ CR3", "Medium activity winter tolerance (+/-)", 4.0, (FMT_NUM, "deg C"), V4, ""),
        ("GV_TC_RH_LO", "IEQ CR3", "Relative humidity, lower limit", 0.30, FMT_PCT, V4, ""),
        ("GV_TC_RH_HI", "IEQ CR3", "Relative humidity, upper limit", 0.70, FMT_PCT, V4, ""),
    ])

    # ---------------- ID ----------------
    gv_table(sh, "8. Innovation and Decarbonisation (ID)", [
        ("GV_ID1_MAX", "ID CR1", "Maximum points (innovation + exemplary performance)", 4, FMT_INT, V4, ""),
        ("GV_ID2_PCT", "ID CR2 Opt 1", "Decarbonisation roadmap: reduce GHG emission intensity over the next 3 years by at least", 0.05, FMT_PCT, V4, ""),
        ("GV_ID2_LIFE", "ID CR2 Opt 1", "LCA study period", 50, (FMT_INT, "years"), V4, "Modules A1-A3, A4, B4, B6."),
        ("GV_ID3_MIN", "ID CR3", "Measures needed (of 10, 1 point each)", 4, FMT_INT, V4, "Maximum 4 points."),
        ("GV_ID3_GL", "ID CR3.5", "Green lease: measures needed (of 5)", 4, FMT_INT, V4, ""),
        ("GV_ID3_SS", "ID CR3.6", "Basic facilities for service staff: measures needed (of 5)", 3, FMT_INT, V4, ""),
        ("GV_ID3_BEYOND_KM", "ID CR3.7", "Green measures beyond the fence, within", 250, (FMT_INT, "km"), V4, "Implemented within the last 3 years of registration."),
        ("GV_ID4_AP", "ID CR4", "IGBC Accredited Professionals from different teams, at least", 3, FMT_INT, V4, "Developer team, green building consultant, MEP team."),
    ])
    sh.freeze("A4")
    return sh


def build_lists():
    sh = S("Lists", widths={"A": 2, "B": 26, "C": 14, "D": 16, "E": 4, "F": 46, "G": 14, "H": 28, "I": 4, "J": 30}, standard=False)
    sh.span_end = "J"
    sh.head("Lists used by drop-downs (do not delete)",
            "City / climate-zone list is from the IGBC RETV template (Apr 2024) plus cold-zone cities from Annexure 6 of Green Homes (the NB V4.0 guide refers to ECSBC climate zones without a city table). Surface run-off coefficients are from WC MR1 (V4.0).")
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
    sh.note_row("Check the climate zone against ECSBC 2024 Annexure for your city; use the override on Project Inputs if they differ.")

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
    sh.note_row("V4.0 prints 0.5 for a roof garden under 100 mm (Homes and V3 used 0.95) and prints the slope of 'Vegetation, Hilly' as 1-3%; read as 3-10% like turf.")

    lists = {
        "YesNo": ["Yes", "No"],
        "YesNoNA": ["Yes", "No", "N/A"],
        "Stage": ["Precertification", "Certification"],
        "Occupancy": ["Owner-occupied", "Tenant-occupied"],
        "BldType": ["New building", "Major renovation"],
        "CondType": ["Air-conditioned", "Non-air-conditioned"],
        "Typology": ["Other / all building types", "Business / office", "School", "No-star hotel", "Assembly / hospitality"],
        "UseCat": ["Office / business", "Retail / mall", "Hotel / service apartment", "Hostel / residential-type", "School / institution", "Hospital", "Assembly / auditorium", "Industrial / other"],
        "SpaceUse": ["Regularly occupied", "Not regularly occupied"],
        "VentMode": ["Mechanical (AC)", "Natural"],
        "Activity": ["Low (office, conference, workstation, cafeteria)", "Medium (retail, mall)"],
        "Slope": ["Low-sloped (<2:12)", "Steep-sloped (>2:12)", "Podium / basement roof"],
        "FixtureCat": ["WC - full flush", "WC - half flush", "WC - single flush", "Urinal", "Faucet / tap", "Health faucet", "Kitchen faucet", "Showerhead / hand-held spray"],
        "PlantType": [],
        "EVType": ["4W - slow / moderate", "4W - fast", "2W - slow / moderate", "2W - fast"],
        "ProdCat": ["Civil", "Electrical / mechanical", "Other (plumbing, housekeeping, wood / furniture)"],
        "Cert": ["GreenPro", "Other Type 1 ecolabel", "None"],
        "LCAGroup": ["Substructure", "Superstructure", "External envelope", "Internal elements", "MEP"],
        "WaterSrc": ["Municipal / potable", "Bore / well", "Treated wastewater (in-situ)", "Rainwater (captive)", "AC condensate", "Purchased treated wastewater"],
        "Tree": ["Existing retained", "Existing transplanted", "New sapling"],
        "Stars": ["3", "4", "5"],
        "Stream": ["Organic", "Dry / recyclable", "Sanitary / medical", "Special care"],
    }
    del lists["PlantType"]
    # AC equipment limits (formulas point at Guideline Values) – columns N:P
    r0 = 5
    for i, hd in enumerate(["AC equipment type (EE MR2 / CR2 Opt 2)", "MR2 minimum", "CR2 minimum"]):
        c = sh.ws.cell(r0, 14 + i)
        c.value = hd
        c.font = fnt(11, True)
        c.fill = F_HDR
        c.border = BORDER
    act = [("Unitary below 10.5 kW (BEE stars)", "UNIT_STAR"), ("Unitary above 10.5 kW water cooled (EER)", "WC_EER"), ("Unitary above 10.5 kW air cooled (EER)", "AC_EER"),
           ("VRF below 40 kW (ISEER)", "VRF40"), ("VRF 40-70 kW (ISEER)", "VRF70"), ("VRF 70 kW and above (ISEER)", "VRFHI")]
    for i, (nm, k) in enumerate(act):
        rr = r0 + 1 + i
        sh.cell("N%d" % rr, nm, border=True)
        sh.cell("O%d" % rr, "=GV_EE2_%s_MR" % k, "calc", FMT_NUM, align="center")
        sh.cell("P%d" % rr, "=GV_EE2_%s_EN" % k, "calc", FMT_NUM, align="center")
    add_name("AC_TYPE", sh.title, "N%d:N%d" % (r0 + 1, r0 + len(act)))
    add_name("AC_MR", sh.title, "O%d:O%d" % (r0 + 1, r0 + len(act)))
    add_name("AC_EN", sh.title, "P%d:P%d" % (r0 + 1, r0 + len(act)))
    sh.ws.column_dimensions["N"].width = 42
    sh.ws.column_dimensions["O"].width = 13
    sh.ws.column_dimensions["P"].width = 13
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
