"""Stage 1: Guideline Values, Lists, Project Inputs."""
import lib
from lib import *

# source tags
BASE = "Base V3.0 (Sep 2019)"
A21 = "1st Addendum (Jun 2021)"
A24 = "Addendum 14 Jun 2024"
MU25 = "Mixed-use Addendum (Jun 2025)"
CL25 = "Addendum & Clarifications (w.e.f. 1 Nov 2025)"
SOP25 = "SOP (w.e.f. 1 Nov 2025)"
AN6 = "Annexure 6 (Energy simulation)"
RETV = "IGBC RETV template (Apr 2024)"

GV_ROWS = []   # (name, credit, description, value, fmt, source, note)


def gv_sheet():
    sh = S("Guideline Values", widths={"A": 2, "B": 12, "C": 52, "D": 14, "E": 12, "F": 34, "G": 60}, standard=False)
    sh.span_end = "G"
    sh.cpl = 150
    sh.head("Guideline Values – IGBC Green Homes V3.0 (Multi-dwelling)",
             "Every threshold, baseline and condition used by the credit tabs lives here once. Change a value here (yellow) and every calculation follows. "
             "The Source column states which document the value comes from; where documents disagree, the latest one is used and the point is logged in 'Guideline Log'.")
    return sh


def gv_table(sh, heading, rows):
    """rows: (name, credit, desc, value, fmt, source, note)"""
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
        sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(desc) / 52), math.ceil(len(src or "") / 34), math.ceil(len(note or "") / 62))
        add_name(name, sh.title, "D%d" % r)
        sh.r += 1


def gv_ladder(sh, heading, name, credit, desc, steps, fmt_thr, src, note="", pts_label="Points", text_points=False):
    """steps: list of (threshold, points); writes a leading 0->0 row. Creates names <name>_T and <name>_P."""
    sh.section(heading)
    sh.text([desc], bullet=False, italic=True)
    sh.header(["Credit", "Step", "Meets at least (threshold)", pts_label, "Source", "Note"])
    first = sh.r
    rows = [(0, "" if text_points else 0)] + list(steps)
    for i, (t, p) in enumerate(rows):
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
    return first, last


def build_gv():
    sh = gv_sheet()
    ws = sh.ws

    # ---------------- General ----------------
    gv_table(sh, "1. General & certification levels", [
        ("GV_RISK_MARGIN", "Review", "Review Checks: flag a result that is less than this margin above the threshold it relies on (relative)", 0.05, FMT_PCT, "Workbook setting", "5% means a 20% threshold needs 21% or more to clear the flag. Not a guideline value."),
        ("GV_MIXED_MAX", "General", "Mixed-use addendum applies where commercial BUA is below", 0.20, FMT_PCT, MU25, "Commercial limited to offices, shops, showrooms, restaurants and service apartments."),
        ("GV_RES_OCC_FIRST2", "General", "Persons counted per bedroom for first two bedrooms", 2, FMT_INT, BASE, "Applies to WC fixtures, organic waste and similar occupancy-based credits."),
        ("GV_RES_OCC_EXTRA", "General", "Persons counted per additional bedroom", 1, FMT_INT, BASE, ""),
        ("GV_DESIGN_PRESSURE", "WC", "Design pressure for flow rates", 4, (FMT_NUM, "bar"), BASE + "; " + CL25, "Cutsheets at 3 bar may be converted: Q2 = Q1 x sqrt(P2/P1)."),
    ])
    gv_ladder(sh, "2. Certification levels (total points)", "LAD_LEVEL", "General",
              "Certified 50-59, Silver 60-69, Gold 70-79, Platinum 80-100 (of 100 points).",
              [(50, "Certified"), (60, "Silver"), (70, "Gold"), (80, "Platinum")], FMT_INT, BASE, "", "Level", text_points=True)

    # ---------------- SD ----------------
    gv_table(sh, "3. Sustainable Design (SD)", [
        ("GV_SD1_A1", "SD CR1", "Case A: ground vegetation, 1 point at", 0.15, FMT_PCT, BASE, "Points table is printed as an image in the guide (p.27)."),
        ("GV_SD1_A2", "SD CR1", "Case A: ground vegetation, 2 points at", 0.25, FMT_PCT, BASE, ""),
        ("GV_SD1_B1", "SD CR1", "Case B: ground + built structures, 3 points at", 0.30, FMT_PCT, BASE, ""),
        ("GV_SD1_B2", "SD CR1", "Case B: ground + built structures, 4 points at", 0.40, FMT_PCT, BASE, ""),
        ("GV_SD1_EX", "SD CR1", "Exemplary performance: vegetated share of site above", 0.50, FMT_PCT, BASE, ""),
        ("GV_SD2_NR1", "SD CR2", "Non-roof: share of exposed non-roof impervious area treated, 1 point at", 0.50, FMT_PCT, BASE, ""),
        ("GV_SD2_NR2", "SD CR2", "Non-roof: 2 points at", 0.75, FMT_PCT, BASE, ""),
        ("GV_SD2_R1", "SD CR2", "Roof: share of exposed roof area treated, 1 point at", 0.75, FMT_PCT, BASE, ""),
        ("GV_SD2_R2", "SD CR2", "Roof: 2 points at", 0.95, FMT_PCT, BASE, ""),
        ("GV_SD2_SRI_MIN", "SD CR2", "Paver / hardscape SRI minimum", 29, FMT_INT, BASE + "; " + A21, "Light-coloured paver blocks: SRI at least 29 and not higher than 64."),
        ("GV_SD2_SRI_MAX", "SD CR2", "Paver / hardscape SRI maximum", 64, FMT_INT, BASE + "; " + A21, ""),
        ("GV_SD2_SRI_LOW", "SD CR2", "Roof SRI minimum, low-sloped roof (slope < 1:6)", 78, FMT_INT, BASE, ""),
        ("GV_SD2_SRI_STEEP", "SD CR2", "Roof SRI minimum, steep-sloped roof (slope > 1:6)", 29, FMT_INT, BASE, ""),
        ("GV_SD3_PF", "SD CR3", "Projection factor of exterior openings, minimum", 0.5, FMT_NUM, BASE, ""),
        ("GV_SD3_PF_SHARE", "SD CR3", "Share of exterior openings that must meet the projection factor", 0.80, FMT_PCT, BASE, ""),
        ("GV_SD3_SKY", "SD CR3", "Skylight / open-to-sky area as share of building roof area, minimum", 0.10, FMT_PCT, BASE, ""),
        ("GV_SD3_DL_SHARE", "SD CR3", "Share of common areas with daylight at the working plane", 0.50, FMT_PCT, BASE, "Clear sky, 21 September, 12 noon."),
        ("GV_SD3_LUX", "SD CR3", "Daylight illuminance in common areas, minimum", 110, (FMT_INT, "lux"), BASE, ""),
        ("GV_SD4_DU_PARK", "SD CR4", "Accessible car park: one space per this many dwelling units", 250, FMT_INT, BASE, ""),
        ("GV_SD4_DU_TOILET", "SD CR4", "Accessible common toilet: one per this many dwelling units", 250, FMT_INT, BASE, ""),
        ("GV_SD4_PARK_W", "SD CR4", "Accessible parking space clear width", 3.9, (FMT_NUM, "m"), CL25, "Base guide said 3.6 m x 6.0 m. Clarification (NBC 2016 B-3.5) now requires 3900 x 5400 mm."),
        ("GV_SD4_PARK_L", "SD CR4", "Accessible parking space clear length", 5.4, (FMT_NUM, "m"), CL25, ""),
        ("GV_SD4_SHARED_W", "SD CR4", "Two shared accessible slots, combined clear width", 6.3, (FMT_NUM, "m"), CL25, "6300 x 5400 mm for two slots."),
        ("GV_SD4_B_MIN", "SD CR4", "Measures needed from Option B list (of 5)", 4, FMT_INT, BASE, ""),
        ("GV_SD5_BIKE", "SD CR5", "Dedicated bicycle parking as share of dwelling units", 0.05, FMT_PCT, BASE, ""),
        ("GV_SD5_RAPID_H", "SD CR5", "Rapid charger operating hours per day", 12, (FMT_INT, "h/day"), A21, "Derive vehicles charged during these 12 hours."),
        ("GV_SD5_EV_4W_SC", "SD CR5", "EVs served per slow/moderate charger – 4-wheeler", 3, FMT_INT, CL25, "MBBL 2016 (Feb 2019) norms."),
        ("GV_SD5_EV_4W_FC", "SD CR5", "EVs served per fast charger – 4-wheeler", 10, FMT_INT, CL25, "Use for visitor/common parking equivalence."),
        ("GV_SD5_EV_2W_SC", "SD CR5", "EVs served per slow/moderate charger – 2-wheeler", 2, FMT_INT, CL25, ""),
        ("GV_SD5_EV_DED", "SD CR5", "EVs counted per dedicated charger in a resident's own slot", 1, FMT_INT, CL25, "A charger in a dedicated slot counts as one EV only."),
        ("GV_SD6_AMEN", "SD CR6", "Basic amenities required within walking distance", 6, FMT_INT, BASE, "Each amenity counted once."),
        ("GV_SD6_DIST", "SD CR6", "Walking distance from building entrance", 1000, (FMT_INT, "m"), BASE, "1 km"),
        ("GV_SD6_TOILET_DU", "SD CR6", "Common toilet for service staff/visitors: threshold dwelling units", 250, FMT_INT, BASE, "One toilet up to 250 DUs; then one per 250 additional DUs or one per block/tower."),
    ])
    gv_ladder(sh, "3a. SD CR5 – electric charging (share of 4W + 2W parking served)", "LAD_SD5_EV", "SD CR5",
              "Share of vehicles in the campus that the common charging facility can serve.",
              [(0.20, 1), (0.30, 2)], FMT_PCT, BASE + "; " + MU25, "Mixed-use: residential parking only.")

    # ---------------- WC ----------------
    gv_table(sh, "4. Water Conservation (WC)", [
        ("GV_WC1_MR", "WC MR1", "Mandatory: savings below baseline, minimum", 0.05, FMT_PCT, BASE, "GreenPro ecolabelled fixtures also meet the mandatory requirement."),
        ("GV_WC1_EX", "WC CR1", "Exemplary performance: savings at least", 0.40, FMT_PCT, BASE, "Treated STP water not considered."),
        ("GV_WC2_APPL", "WC CR2", "Credit applies only if vegetated share of site is at least", 0.15, FMT_PCT, A21, ""),
        ("GV_WC2_TURF", "WC CR2", "Case 1: turf share of landscaped area, maximum", 0.15, FMT_PCT, BASE, ""),
        ("GV_WC2_NATIVE", "WC CR2", "Case 2: native/adaptive species share, minimum", 0.40, FMT_PCT, BASE, ""),
        ("GV_WC2_FRUIT", "WC CR2", "Case 3: fruit/vegetable-bearing plants share, minimum", 0.05, FMT_PCT, BASE, ""),
        ("GV_WC2_EX", "WC CR2", "Exemplary: native/adaptive share above", 0.85, FMT_PCT, BASE, ""),
        ("GV_WC3_LARGE_BUA", "WC CR3", "'Large project' built-up area above", 92903.04, (FMT_INT, "m2"), A21, "10 lakh sq.ft = 92,903 m2. The SOP prints '10,000 sq.m', which is a different number. See Guideline Log, open point."),
        ("GV_WC3_LARGE_LS", "WC CR3", "Landscape on ground/roof for large projects, minimum share of site", 0.08, FMT_PCT, A21, ""),
        ("GV_WC3_SMALL_LS", "WC CR3", "Landscape on ground/roof for small projects and individual homes", 0.10, FMT_PCT, A21, ""),
        ("GV_WC3_DRIP", "WC CR3", "Planting beds with drip irrigation, minimum share", 0.50, FMT_PCT, BASE, ""),
        ("GV_WC3_B_MIN", "WC CR3", "Measures needed from Option B list (of 6)", 3, FMT_INT, BASE, ""),
        ("GV_WC4_MIN_TREAT", "WC CR4", "Wastewater treatment: on-site treatment of at least", 0.50, FMT_PCT, BASE, ""),
        ("GV_WC5_COVER", "WC CR5", "Water treatment plant to cover share of dwelling units / occupancy", 0.95, FMT_PCT, BASE, ""),
        ("GV_WC_WTABLE", "WC MR2", "High ground-water table: depth below which RWH may be waived", 8, (FMT_NUM, "m"), BASE, "Needs authority notification or hydrological report."),
        ("GV_WC7_OTHER_MIN", "WC CR7", "Other-area meters needed (of 4) for the 1 point", 3, FMT_INT, BASE, "Municipal meter does not count (SOP)."),
    ])
    gv_ladder(sh, "4a. WC CR1 – savings below baseline", "LAD_WC1", "WC CR1",
              "Printed as '< 10% less than baseline' etc. with an underline; read as 'at least'. See Guideline Log.",
              [(0.10, 1), (0.15, 2), (0.20, 3), (0.25, 4), (0.30, 5), (0.35, 6)], FMT_PCT, BASE + "; " + MU25, "")
    gv_ladder(sh, "4b. WC CR4 – wastewater treated on site", "LAD_WC4_TREAT", "WC CR4", "Share of wastewater generated that is treated on site.",
              [(0.50, 1), (0.95, 2)], FMT_PCT, BASE, "")
    gv_ladder(sh, "4c. WC CR4 – treated wastewater reused", "LAD_WC4_REUSE", "WC CR4",
              "Share of treated wastewater reused on site. Nov 2025 clarification text also says reuse 'must be 25% of the treated water generated'; "
              "the table reads 'Upto 50% = 1, Upto 75% = 2'. Base guide thresholds are used until IGBC confirms. See Guideline Log.",
              [(0.50, 1), (0.75, 2)], FMT_PCT, BASE + "; " + CL25, "OPEN POINT – confirm reading with IGBC (CIR).")
    gv_ladder(sh, "4d. WC CR7 – dwelling-unit water metering", "LAD_WC7_DU", "WC CR7", "Share of dwelling-unit consumption metered (kitchen and toilets).",
              [(0.75, 1), (1.00, 2)], FMT_PCT, BASE, "")

    # one-day rainfall tables
    sh.section("4e. WC MR2 / CR6 – one-day rainfall as % of average peak-month rainfall")
    sh.text(["Band is picked from the average peak-month rainfall (mm) of the last 5 years. Mandatory column = WC MR2 (Case A). CR6 columns = 1 to 4 points. "
             "Case B (ground-water table < 8 m) and exemplary columns follow."], bullet=False, italic=True)
    hdr = ["Band from (mm)", "Band label", "MR2 (Case A)", "CR6 A: 1 pt", "CR6 A: 2 pt", "CR6 A: 3 pt", "CR6 A: 4 pt"]
    sh.ws.column_dimensions["H"].width = 14
    sh.ws.column_dimensions["I"].width = 14
    sh.ws.column_dimensions["J"].width = 14
    sh.ws.column_dimensions["K"].width = 14
    sh.ws.column_dimensions["L"].width = 14
    sh.ws.column_dimensions["M"].width = 14
    sh.ws.column_dimensions["N"].width = 14
    hdr = ["Band from (mm)", "Band label", "MR2 Case A", "CR6 A 1pt", "CR6 A 2pt", "CR6 A 3pt", "CR6 A 4pt",
           "CR6 B 1pt", "CR6 B 2pt", "CR6 B 3pt", "CR6 B 4pt", "Exemplary A", "Exemplary B"]
    # layout starts in column B so that it aligns with the sections above
    r0 = sh.r
    for i, h in enumerate(hdr):
        c = sh.ws.cell(r0, 2 + i)
        c.value = h
        c.font = fnt(11, True)
        c.fill = F_HDR
        c.border = BORDER
        c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
    sh.ws.row_dimensions[r0].height = 32
    bands = [(0, "Up to 250", 9, [12, 15, 18, 21], [6, 9, 12, 15], 24, 18),
             (251, "251 - 350", 7.5, [10, 12.5, 15, 17.5], [5, 7.5, 10, 12.5], 20, 15),
             (351, "351 - 500", 6, [8, 10, 12, 14], [4, 6, 8, 10], 16, 12),
             (501, "501 - 700", 4.5, [6, 7.5, 9, 10.5], [3, 4.5, 6, 7.5], 12, 9),
             (701, "701 & above", 3, [4, 5, 6, 7], [2, 3, 4, 5], 8, 6)]
    for k, (lo, lab, mr, ca, cb, exa, exb) in enumerate(bands):
        r = r0 + 1 + k
        vals = [lo, lab, mr / 100] + [x / 100 for x in ca] + [x / 100 for x in cb] + [exa / 100, exb / 100]
        for i, v in enumerate(vals):
            c = sh.ws.cell(r, 2 + i)
            c.value = v
            c.font = fnt(11)
            c.border = BORDER
            c.alignment = Alignment(horizontal="center")
            if i >= 2:
                c.number_format = "0.0%"
                c.fill = F_IN
                c.font = fnt(11, False, False, "0000FF")
    first, last = r0 + 1, r0 + 5
    add_name("RAIN_BAND_FROM", sh.title, "B%d:B%d" % (first, last))
    add_name("RAIN_MR2", sh.title, "D%d:D%d" % (first, last))
    add_name("RAIN_A", sh.title, "E%d:H%d" % (first, last))
    add_name("RAIN_B", sh.title, "I%d:L%d" % (first, last))
    add_name("RAIN_EX_A", sh.title, "M%d:M%d" % (first, last))
    add_name("RAIN_EX_B", sh.title, "N%d:N%d" % (first, last))
    sh.r = last + 1
    sh.note_row("Source: " + BASE + " WC MR2 Table 1; WC CR6 Tables 2 and 3. Rainfall data: IMD CRIS (district-wise, last 5 years) per " + CL25 + ".")

    # ---------------- EE ----------------
    gv_table(sh, "5. Energy Efficiency (EE)", [
        ("GV_EE_GLASS_U", "EE MR2", "Glazing U-value, maximum", 5.7, (FMT_NUM, "W/m2K"), BASE + "; " + AN6, ""),
        ("GV_EE_SHGC", "EE MR2", "Equivalent SHGC (SHGCeqv), maximum", 0.50, FMT_NUM, BASE, "Achievable with chajjas/shading, efficient glazing or both."),
        ("GV_EE_ROOF_U", "EE MR2", "Roof assembly U-value, maximum", 1.5, (FMT_NUM, "W/m2K"), BASE + "; " + AN6, "Cold zone: 1.2 (Annexure 6)."),
        ("GV_EE_WALL_COMP", "EE MR2", "Wall U-value maximum – Composite zone", 1.8, (FMT_NUM, "W/m2K"), A21 + "; " + AN6, ""),
        ("GV_EE_WALL_HOTDRY", "EE MR2", "Wall U-value maximum – Hot-Dry zone", 1.8, (FMT_NUM, "W/m2K"), A21 + "; " + AN6, ""),
        ("GV_EE_WALL_WARMHUMID", "EE MR2", "Wall U-value maximum – Warm-Humid zone", 2.0, (FMT_NUM, "W/m2K"), A21 + "; " + AN6, ""),
        ("GV_EE_WALL_TEMPERATE", "EE MR2", "Wall U-value maximum – Temperate zone", 2.2, (FMT_NUM, "W/m2K"), A21 + "; " + AN6, "Base guide printed 2.5 W/m2K for all zones; the 1st Addendum replaced it."),
        ("GV_EE_WALL_COLD", "EE MR2", "Wall U-value maximum – Cold zone", 1.1, (FMT_NUM, "W/m2K"), AN6, ""),
        ("GV_EE_ROOF_U_COLD", "EE MR2", "Roof U-value maximum – Cold zone", 1.2, (FMT_NUM, "W/m2K"), AN6, ""),
        ("GV_EE_RETV_MAX", "EE MR2", "RETV (envelope except roof), maximum", 15.0, (FMT_NUM, "W/m2"), RETV, "The IGBC RETV template checks against 15 W/m2 (ENS 2018). The Nov 2025 clarification requires the RETV calculation for the mandatory requirement."),
        ("GV_EE_LPD_RES", "EE MR2", "Interior LPD, dwelling units (developer scope)", 5.0, (FMT_NUM, "W/m2"), BASE + "; " + AN6, ""),
        ("GV_EE_LPD_NONRES", "EE MR2", "Interior LPD, non-residential (guest house, hostel, service apartments)", 10.8, (FMT_NUM, "W/m2"), AN6, "Base guide printed 5 W/m2 for these spaces. Annexure 6 gives 10.8 W/m2. Annexure 6 used. See Guideline Log."),
        ("GV_EE_LPD_EXT", "EE MR2", "Exterior LPD (landscape, facade, street, pathways, signage)", 2.5, (FMT_NUM, "W/m2"), BASE + "; " + AN6, "Exterior areas illuminated by lighting only."),
        ("GV_EE_LPD_COMMON", "EE MR2", "Common area LPD (corridors, lobbies, staircases, terrace)", 4.0, (FMT_NUM, "W/m2"), BASE + "; " + AN6, "Excludes parking."),
        ("GV_EE_LPD_PARK", "EE MR2", "Parking area LPD (basement, stilt, surface)", 2.5, (FMT_NUM, "W/m2"), BASE + "; " + AN6, ""),
        ("GV_EE_AC_APPL", "EE MR2", "AC rules apply if this share of regularly occupied spaces is air-conditioned", 0.25, FMT_PCT, BASE, "Excluding kitchen and bathroom."),
        ("GV_EE_AC_MIN_STAR", "EE MR2", "Unitary AC minimum BEE star rating", 3, FMT_INT, BASE, "Latest BEE notification applies."),
        ("GV_EE_HDD", "EE CR1", "Space heating credit applies if HDD18 is above", 150, FMT_INT, BASE, ""),
        ("GV_EE_HEAT_EFF", "EE CR1", "Non-electric heating minimum thermal efficiency", 0.70, FMT_PCT, BASE, ""),
        ("GV_EE_SIM_MR", "EE MR2", "Simulation approach: overall energy saving needed for mandatory", 0.01, FMT_PCT, SOP25, "SOP states minimum 1% overall saving over base case."),
        ("GV_EE_EX_RETV", "EE CR1", "Exemplary (prescriptive): RETV at most", 12.0, (FMT_NUM, "W/m2"), BASE, ""),
        ("GV_EE_EX_ROOF", "EE CR1", "Exemplary (prescriptive): roof U-value at most", 0.8, (FMT_NUM, "W/m2K"), BASE, ""),
        ("GV_EE_EX_LPD", "EE CR1", "Exemplary (prescriptive): LPD saving at least", 0.40, FMT_PCT, BASE, ""),
        ("GV_EE_EX_SIM", "EE CR1", "Exemplary (simulation): improvement at least", 0.30, FMT_PCT, BASE, ""),
        ("GV_EE2_LPD", "EE CR2", "Hot water demand per person per day", 20, (FMT_INT, "litres"), BASE, "35-40 deg C."),
        ("GV_EE2_COP", "EE CR2", "Heat pump minimum COP", 3.2, FMT_NUM, BASE, ""),
        ("GV_EE4_MIN", "EE CR4", "Measures needed (of 3)", 2, FMT_INT, BASE, ""),
        ("GV_EE4_PUMP_EFF", "EE CR4", "Pumps above 3 HP: minimum efficiency", 0.70, FMT_PCT, BASE, "ISI certified pumps for others."),
        ("GV_EE4_MOTOR_EFF", "EE CR4", "Motors above 3 HP: minimum efficiency", 0.85, FMT_PCT, BASE, "First Addendum: BEE 4-star or IE3 motors."),
        ("GV_EE5_A_PER_PT", "EE CR5", "Case A: meters per point", 4, FMT_INT, BASE, "Any 4 measures = 1 point, max 2."),
        ("GV_EE5_B_PER_PT", "EE CR5", "Case B: BMS-integrated measures per point", 2, FMT_INT, BASE, "Every 2 measures = 1 point, max 2."),
    ])
    gv_ladder(sh, "5a. EE CR1 – prescriptive: lighting power density saving", "LAD_EE_LPD", "EE CR1",
              "Reduction in interior, exterior, common and parking LPD from baseline (each area separately).",
              [(0.25, 1), (0.30, 2)], FMT_PCT, BASE, "")
    gv_ladder(sh, "5b. EE CR1 – prescriptive: roof U-value (lower is better)", "LAD_EE_ROOF", "EE CR1",
              "Roof assembly U-value at or below. Read with the two rows below; ladder is evaluated in the credit tab.",
              [(1.2, 1), (1.0, 2)], FMT_NUM, BASE, "")
    gv_ladder(sh, "5c. EE CR1 – prescriptive: RETV (lower is better)", "LAD_EE_RETV", "EE CR1",
              "RETV at or below (W/m2). Evaluated in the credit tab.",
              [(15.0, 1), (14.5, 2), (14.0, 3), (13.5, 4), (13.0, 5)], FMT_NUM, BASE, "")
    gv_ladder(sh, "5d. EE CR1 – prescriptive: centralised air-conditioning efficiency above baseline", "LAD_EE_CENT", "EE CR1", "",
              [(0.10, 1), (0.20, 2)], FMT_PCT, BASE, "")
    gv_ladder(sh, "5e. EE CR1 – simulation: improvement over mandatory requirement (energy cost)", "LAD_EE_SIM", "EE CR1",
              "Energy cost saving. On-site renewable generation may be subtracted from the proposed case (Nov 2025 clarification).",
              [(0.025 * k, k) for k in range(1, 11)], "0.0%", BASE + "; " + CL25, "")
    gv_ladder(sh, "5f. EE CR2 – alternate water heating", "LAD_EE2", "EE CR2", "Share of hot-water demand met by gas/LPG, heat pump (COP >= 3.2) or solar.",
              [(0.50, 1), (0.75, 2), (0.95, 3)], FMT_PCT, BASE, "")
    gv_ladder(sh, "5g. EE CR3 – on-site renewable energy for common area lighting", "LAD_EE3", "EE CR3", "Renewable generation as share of annual common area lighting energy.",
              [(0.25, 1), (0.50, 2), (0.75, 3), (0.95, 4)], FMT_PCT, BASE, "")

    # ---------------- MR ----------------
    gv_table(sh, "6. Materials & Resources (MR)", [
        ("GV_MR2_SAVE", "MR CR2", "Steel + cement saving by weight, minimum", 0.025, FMT_PCT, BASE + "; " + CL25, "Monolithic construction: compare structural and non-structural resources with conventional RCC."),
        ("GV_MR_DEFAULT_MAT", "MR CR3-6", "Default material cost as share of component total cost (if labour/installation unknown)", 0.60, FMT_PCT, BASE, "Material cost = total cost - (labour + installation)."),
        ("GV_MR3_EX", "MR CR3", "Exemplary: green certified products at least", 0.30, FMT_PCT, BASE, ""),
        ("GV_MR4_DIST", "MR CR4", "Local material: manufacturing distance within", 400, (FMT_INT, "km"), BASE, ""),
        ("GV_MR4_EX", "MR CR4", "Exemplary: local materials above", 0.95, FMT_PCT, BASE, ""),
        ("GV_MR5_EX", "MR CR5", "Exemplary: certified or rapidly renewable wood products above", 0.95, FMT_PCT, BASE, ""),
        ("GV_MR6_EX", "MR CR6", "Exemplary: alternative materials at least", 0.15, FMT_PCT, BASE, ""),
        ("GV_MR8_RES", "MR CR8", "Organic waste per resident per day (default)", 0.25, (FMT_NUM, "kg"), BASE + "; " + MU25, "Or local bye-law, whichever is more stringent."),
        ("GV_MR8_COM", "MR CR8", "Organic waste per commercial occupant per day (default)", 0.10, (FMT_NUM, "kg"), MU25, "Mixed-use projects only."),
    ])
    gv_ladder(sh, "6a. MR CR3 – certified green products (share of material cost)", "LAD_MR3", "MR CR3",
              "Text note in the guide says 'at least 10%' but the points table starts at 5%. The table is used. See Guideline Log.",
              [(0.05, 1), (0.10, 2), (0.15, 3), (0.20, 4), (0.25, 5)], FMT_PCT, BASE, "")
    gv_ladder(sh, "6b. MR CR4 – local materials (share of material cost)", "LAD_MR4", "MR CR4", "",
              [(0.50, 1), (0.75, 2)], FMT_PCT, BASE, "")
    gv_ladder(sh, "6c. MR CR5 – eco-friendly wood (share of wood-based product cost)", "LAD_MR5", "MR CR5", "",
              [(0.50, 1), (0.75, 2)], FMT_PCT, BASE, "")
    gv_ladder(sh, "6d. MR CR6 – alternative construction materials (share of construction cost)", "LAD_MR6", "MR CR6",
              "Recycled-content materials (fly ash, RMC) do not qualify (First Addendum).",
              [(0.05, 1), (0.10, 2)], FMT_PCT, BASE + "; " + A21, "")
    gv_ladder(sh, "6e. MR CR7 – construction and demolition waste diverted from landfill (by weight)", "LAD_MR7", "MR CR7",
              "Excavated earth/stones and temporary materials excluded.",
              [(0.50, 1), (0.95, 2)], FMT_PCT, BASE, "")
    gv_ladder(sh, "6f. MR CR8 – organic waste treated on site", "LAD_MR8", "MR CR8", "",
              [(0.50, 1), (0.75, 2), (0.95, 3)], FMT_PCT, BASE, "")

    # ---------------- RHW ----------------
    gv_table(sh, "7. Resident Health & Wellbeing (RHW)", [
        ("GV_RHW1_GF_LIV", "RHW MR1", "Glazing factor: living / bedroom", 1, FMT_NUM, BASE, ""),
        ("GV_RHW1_GF_STUDY", "RHW MR1", "Glazing factor: study", 1, FMT_NUM, BASE, ""),
        ("GV_RHW1_GF_KIT", "RHW MR1", "Glazing factor: kitchen", 2, FMT_NUM, BASE, ""),
        ("GV_RHW1_GF_OTHER", "RHW MR1", "Glazing factor: other regularly occupied spaces", 1, FMT_NUM, BASE, ""),
        ("GV_RHW1_K_WALL", "RHW MR1", "Window constant: windows on wall", 0.2, FMT_NUM, BASE, "GF = Window area x VLT x constant x 100 / floor area."),
        ("GV_RHW1_K_SKY", "RHW MR1", "Window constant: skylight", 1.0, FMT_NUM, BASE, ""),
        ("GV_RHW1_ANGLE", "RHW MR1", "Angle of obstruction, maximum", 70, (FMT_INT, "deg"), BASE, "Openings above this angle are not counted. Openings with opaque shutters are not counted (Nov 2025)."),
        ("GV_RHW1_MR", "RHW MR1", "Share of regularly occupied spaces per dwelling unit that must comply (mandatory)", 0.50, FMT_PCT, BASE, ""),
        ("GV_RHW1_LUX_MIN", "RHW MR1", "Simulation: daylight illuminance minimum", 110, (FMT_INT, "lux"), BASE, "Clear sky, 21 September, 12 noon, working plane. 10 fc."),
        ("GV_RHW1_LUX_MAX", "RHW MR1", "Simulation: daylight illuminance maximum", 2000, (FMT_INT, "lux"), SOP25 + " / " + CL25, "SOP says 110-2000 lux, Clarification says 110-2200 lux. Lower value used (safer). See Guideline Log."),
        ("GV_RHW_BASIS", "RHW", "Percent of spaces measured by (Area or Count)", "Area", None, "Template setting", "Guide says 'regularly occupied spaces' (cross-ventilation says 'by area'). Area is used by default."),
        ("GV_RHW2_FLOORS", "RHW MR2", "Floor count at or above which the 'more than 5 floors' limits apply", 5, FMT_INT, BASE, "Guide prints '< 5 floors' and '> 5 floors'; exactly 5 floors is undefined. 5 treated as 'more than'. See Guideline Log."),
        ("GV_RHW2_LIV_L", "RHW MR2", "Openable area, living spaces, below 5 floors – mandatory", 0.10, FMT_PCT, BASE, ""),
        ("GV_RHW2_KIT_L", "RHW MR2", "Openable area, kitchen, below 5 floors – mandatory", 0.08, FMT_PCT, BASE, ""),
        ("GV_RHW2_BATH_L", "RHW MR2", "Openable area, bathroom, below 5 floors – mandatory", 0.04, FMT_PCT, BASE, ""),
        ("GV_RHW2_LIV_H", "RHW MR2", "Openable area, living spaces, 5+ floors – mandatory", 0.08, FMT_PCT, BASE, ""),
        ("GV_RHW2_KIT_H", "RHW MR2", "Openable area, kitchen, 5+ floors – mandatory", 0.06, FMT_PCT, BASE, ""),
        ("GV_RHW2_BATH_H", "RHW MR2", "Openable area, bathroom, 5+ floors – mandatory", 0.04, FMT_PCT, BASE, ""),
        ("GV_RHW2C_LIV_L", "RHW CR2", "Openable area, living spaces, below 5 floors – credit", 0.12, FMT_PCT, BASE, ""),
        ("GV_RHW2C_KIT_L", "RHW CR2", "Openable area, kitchen, below 5 floors – credit", 0.10, FMT_PCT, BASE, ""),
        ("GV_RHW2C_BATH_L", "RHW CR2", "Openable area, bathroom, below 5 floors – credit", 0.05, FMT_PCT, BASE, ""),
        ("GV_RHW2C_LIV_H", "RHW CR2", "Openable area, living spaces, 5+ floors – credit", 0.10, FMT_PCT, BASE, ""),
        ("GV_RHW2C_KIT_H", "RHW CR2", "Openable area, kitchen, 5+ floors – credit", 0.08, FMT_PCT, BASE, ""),
        ("GV_RHW2C_BATH_H", "RHW CR2", "Openable area, bathroom, 5+ floors – credit", 0.05, FMT_PCT, BASE, ""),
        ("GV_RHW2_COM_S", "RHW MR2", "Commercial, naturally ventilated: openable area for regularly occupied area below 100 m2", 0.08, FMT_PCT, MU25, "Owner-occupied, non air-conditioned spaces."),
        ("GV_RHW2_COM_L", "RHW MR2", "Commercial: openable area for regularly occupied area above 100 m2", 0.12, FMT_PCT, MU25, ""),
        ("GV_RHW2_COM_LIM", "RHW MR2", "Commercial: area limit between the two rows above", 100, (FMT_INT, "m2"), MU25, ""),
        ("GV_RHW2_CFM_MR", "RHW MR2", "Air-conditioned dwelling units: fresh air per person – mandatory", 5, (FMT_NUM, "cfm"), BASE + "; " + MU25, ""),
        ("GV_RHW2_CFM_CR", "RHW CR2", "Air-conditioned dwelling units: fresh air per person – credit", 6.5, (FMT_NUM, "cfm"), BASE + "; " + MU25, ""),
        ("GV_RHW2_EXH_CFM", "RHW MR2", "Bathroom exhaust alternative: airflow", 50, (FMT_INT, "cfm"), BASE, "Per 4.6 m2 (50 sq.ft) of bathroom area."),
        ("GV_RHW2_EXH_AREA", "RHW MR2", "Bathroom exhaust alternative: per this floor area", 4.6, (FMT_NUM, "m2"), BASE, ""),
        ("GV_RHW2_ACH_MR", "RHW MR2", "CFD alternative: air changes per hour, mandatory", 6, (FMT_INT, "ACH"), BASE, "Model buildings and contours within 200 m radius."),
        ("GV_RHW3_5H", "RHW CR3", "Cross-ventilation: openings separated by at most this multiple of clear ceiling height", 5, (FMT_INT, "x H"), CL25, ""),
        ("GV_RHW4_VIEW", "RHW CR4", "No obstruction of view from vision glazing for at least", 8, (FMT_INT, "m"), BASE, "Or access to sky / flora and fauna."),
        ("GV_RHW5_PAINT", "RHW CR5", "Low/no-VOC paints on interior walls and ceilings: share of surface area", 1.00, FMT_PCT, A21, ""),
        ("GV_RHW6_1", "RHW CR6", "Physical wellbeing facilities for at least this share of occupants (1 point)", 0.025, FMT_PCT, BASE, ""),
        ("GV_RHW6_2", "RHW CR6", "Physical wellbeing facilities (2 points)", 0.05, FMT_PCT, BASE, ""),
    ])
    gv_ladder(sh, "7a. RHW CR1 – enhanced daylighting", "LAD_RHW1", "RHW CR1",
              "Share of regularly occupied spaces in each dwelling unit complying. Mixed-use: points on residential only.",
              [(0.75, 1), (0.95, 2)], FMT_PCT, BASE + "; " + MU25, "")
    gv_ladder(sh, "7b. RHW CR3 – cross ventilation", "LAD_RHW3", "RHW CR3", "Share of regularly occupied spaces with cross ventilation (by area).",
              [(0.25, 1), (0.50, 2), (0.75, 3), (0.95, 4)], FMT_PCT, BASE, "")
    gv_ladder(sh, "7c. RHW CR4 – connectivity to exteriors", "LAD_RHW4", "RHW CR4", "",
              [(0.50, 1), (0.75, 2)], FMT_PCT, BASE, "")

    # VOC limits
    sh.section("7d. RHW CR5 – VOC limits (g/L, less water)")
    sh.header(["Credit", "Material type", "VOC limit", "Group", "Source", "Note"])
    voc = [("Non-flat (glossy) paint", 150, "Paint"), ("Flat (mat) paint", 50, "Paint"), ("Anti-corrosive / anti-rust paint", 250, "Paint"),
           ("Varnish", 350, "Paint"), ("Glazing adhesive", 100, "Adhesive"), ("Tile adhesive", 65, "Adhesive"),
           ("Wood adhesive", 30, "Adhesive"), ("Wood flooring adhesive", 100, "Adhesive")]
    first = sh.r
    for nm, lim, grp in voc:
        r = sh.r
        sh.cell("B%d" % r, "RHW CR5", border=True)
        sh.cell("C%d" % r, nm, border=True)
        sh.cell("D%d" % r, lim, "in", FMT_INT, align="center")
        sh.cell("E%d" % r, grp, border=True, align="center")
        sh.cell("F%d" % r, A21, border=True)
        sh.r += 1
    last = sh.r - 1
    add_name("VOC_TYPE", sh.title, "C%d:C%d" % (first, last))
    add_name("VOC_LIMIT", sh.title, "D%d:D%d" % (first, last))
    add_name("VOC_GROUP", sh.title, "E%d:E%d" % (first, last))

    # baseline plumbing
    sh.section("8. WC MR1 / CR1 – baseline flow rates and daily uses (UPCI)")
    sh.text(["Residential uses are per person per day (Table 1, Mixed-use Addendum June 2025). Commercial uses are per full-time-equivalent (FTE) occupant per day (Table 2). "
             "Flow rates apply at a design pressure of 4 bar. Duration for taps is 15 seconds = 0.25 min; shower 8 min."], bullet=False, italic=True)
    sh.header(["Fixture", "Baseline flow / capacity", "Unit", "Duration (min)", "Res uses /person /day", "Com uses /male FTE /day", "Com uses /female FTE /day"])
    fixtures = [
        ("WC - full flush", 6, "L/flush", 1, 1, 1, 1),
        ("WC - reduced flush", 3, "L/flush", 1, 4, 0, 2),
        ("Health faucet / bidet / hand-held spray", 6, "L/min", 0.25, 1, 1, 1),
        ("Faucet / tap", 6, "L/min", 0.25, 8, 4, 4),
        ("Kitchen sink tap", 6, "L/min", 0.25, 6, 0, 0),
        ("Showerhead / hand-held spray", 10, "L/min", 8, 1, 0.1, 0.1),
        ("Urinal", 4, "L/flush", 1, 0, 2, 0),
    ]
    first = sh.r
    for nm, fl, un, du, ur, um, uf in fixtures:
        r = sh.r
        sh.cell("B%d" % r, nm, border=True)
        sh.cell("C%d" % r, fl, "in", FMT_NUM, align="center")
        sh.cell("D%d" % r, un, border=True, align="center")
        sh.cell("E%d" % r, du, "in", FMT_NUM, align="center")
        sh.cell("F%d" % r, ur, "in", FMT_NUM, align="center")
        sh.cell("G%d" % r, um, "in", FMT_NUM, align="center")
        sh.cell("H%d" % r, uf, "in", FMT_NUM, align="center")
        sh.r += 1
    last = sh.r - 1
    add_name("FX_NAME", sh.title, "B%d:B%d" % (first, last))
    add_name("FX_FLOW", sh.title, "C%d:C%d" % (first, last))
    add_name("FX_UNIT", sh.title, "D%d:D%d" % (first, last))
    add_name("FX_DUR", sh.title, "E%d:E%d" % (first, last))
    add_name("FX_USE_RES", sh.title, "F%d:F%d" % (first, last))
    add_name("FX_USE_COM_M", sh.title, "G%d:G%d" % (first, last))
    add_name("FX_USE_COM_F", sh.title, "H%d:H%d" % (first, last))
    sh.FX_FIRST = first
    sh.note_row("Residential urinal: the base guide and 1st Addendum list a urinal (2 uses/person/day) but the June 2025 residential table has none. The workbook compares a fixture only if it is installed (quantity > 0), "
                "so a project with no urinals is not penalised. Commercial 'reduced flush' is used by female FTE only, as in Table 2.")
    sh.ws.freeze_panes = "A4"
    return sh


def build_lists():
    sh = S("Lists", widths={"A": 2, "B": 26, "C": 14, "D": 16, "E": 4, "F": 46, "G": 14, "H": 28, "I": 4, "J": 30}, standard=False)
    sh.span_end = "J"
    sh.head("Lists used by drop-downs (do not delete)", "City / climate-zone list is from the IGBC RETV template (Apr 2024) plus cold-zone cities from Annexure 6. Surface runoff coefficients are from WC MR2 Table 2.")
    cities = [('Ahmedabad', '<23.5', 'Hot-Dry'), ('Allahabad', '>23.5', 'Composite'), ('Amritsar', '>23.5', 'Composite'), ('Aurangabad', '<23.5', 'Hot-Dry'), ('Barmer', '>23.5', 'Hot-Dry'), ('Belgaum', '<23.5', 'Warm-Humid'), ('Bengaluru', '<23.5', 'Temperate'), ('Bhagalpur', '>23.5', 'Warm-Humid'), ('Bhopal', '<23.5', 'Composite'), ('Bhubaneshwar', '<23.5', 'Warm-Humid'), ('Bikaner', '>23.5', 'Hot-Dry'), ('Chandigarh', '>23.5', 'Composite'), ('Chennai', '<23.5', 'Warm-Humid'), ('Chitradurga', '<23.5', 'Warm-Humid'), ('Dehradun', '>23.5', 'Composite'), ('Dibrugarh', '>23.5', 'Warm-Humid'), ('Gorakhpur', '>23.5', 'Composite'), ('Guwahati', '>23.5', 'Warm-Humid'), ('Gwalior', '>23.5', 'Composite'), ('Hissar', '>23.5', 'Composite'), ('Hyderabad', '<23.5', 'Composite'), ('Imphal', '>23.5', 'Warm-Humid'), ('Indore', '<23.5', 'Composite'), ('Jabalpur', '<23.5', 'Composite'), ('Jagdelpur', '<23.5', 'Warm-Humid'), ('Jaipur', '>23.5', 'Composite'), ('Jaisalmer', '>23.5', 'Hot-Dry'), ('Jalandhar', '>23.5', 'Composite'), ('Jamnagar', '<23.5', 'Warm-Humid'), ('Jodhpur', '>23.5', 'Hot-Dry'), ('Jorhat', '>23.5', 'Warm-Humid'), ('Kochi', '<23.5', 'Warm-Humid'), ('Kolkata', '<23.5', 'Warm-Humid'), ('Kota', '>23.5', 'Hot-Dry'), ('Kurnool', '<23.5', 'Warm-Humid'), ('Lucknow', '>23.5', 'Composite'), ('Ludhiana', '>23.5', 'Composite'), ('Mangaluru', '<23.5', 'Warm-Humid'), ('Mumbai', '<23.5', 'Warm-Humid'), ('Nagpur', '<23.5', 'Composite'), ('Nellore', '<23.5', 'Warm-Humid'), ('New Delhi', '>23.5', 'Composite'), ('Panjim', '<23.5', 'Warm-Humid'), ('Patna', '>23.5', 'Composite'), ('Pune', '<23.5', 'Warm-Humid'), ('Raipur', '<23.5', 'Composite'), ('Rajkot', '<23.5', 'Composite'), ('Ramagundam', '<23.5', 'Warm-Humid'), ('Ranchi', '<23.5', 'Composite'), ('Ratnagiri', '<23.5', 'Warm-Humid'), ('Raxaul', '>23.5', 'Warm-Humid'), ('Saharanpur', '>23.5', 'Composite'), ('Sholapur', '>23.5', 'Hot-Dry'), ('Surat', '<23.5', 'Hot-Dry'), ('Tezpur', '>23.5', 'Warm-Humid'), ('Tiruchirappalli', '<23.5', 'Warm-Humid'), ('Trivandrum', '<23.5', 'Warm-Humid'), ('Tuticorin', '<23.5', 'Warm-Humid'), ('Vadodara', '<23.5', 'Hot-Dry'), ('Veraval', '<23.5', 'Warm-Humid'), ('Vishakhapatnam', '<23.5', 'Warm-Humid'),
              ('Kullu', '>23.5', 'Cold'), ('Leh', '>23.5', 'Cold'), ('Manali', '>23.5', 'Cold'), ('Shillong', '>23.5', 'Cold'), ('Srinagar', '>23.5', 'Cold'), ('Sundernagar', '>23.5', 'Cold'), ('Udhagamandalam', '<23.5', 'Cold'),
              ('Other (enter zone manually)', '', '')]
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
    add_name("CITY_LAT", sh.title, "C%d:C%d" % (first, last))
    add_name("CITY_ZONE", sh.title, "D%d:D%d" % (first, last))
    sh.note_row("The IGBC RETV template lists Sholapur as '>23.5' latitude although the city lies near 17.7 deg N. Verify the latitude band for borderline cities.")

    # surface types (cols F:H)
    r = 5
    for i, h in enumerate(["Surface type (WC MR2 Table 2)", "Runoff coefficient", "Category"]):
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
    sh.note_row("Table 2 in the guide prints 'Vegetation, Hilly (1-3% slope)' for 0.25; the slope band is read as 3-10% (matches the turf rows). For 'Other' rows enter your own coefficient on Project Inputs.")

    # misc lists in column J
    lists = {
        "YesNo": ["Yes", "No"],
        "YesNoNA": ["Yes", "No", "N/A"],
        "Stage": ["Precertification", "Certification"],
        "UseType": ["Residential", "Clubhouse / common", "Commercial"],
        "SpaceType": ["Living", "Bedroom", "Dining", "Study", "Kitchen", "Bathroom / toilet", "Other regularly occupied", "Non-regularly occupied"],
        "Orientation": ["North", "North-East", "East", "South-East", "South", "South-West", "West", "North-West"],
        "VentMode": ["Natural", "Air-conditioned"],
        "Basis": ["Area", "Count"],
        "WoodType": ["Conventional", "Rapidly renewable", "Composite / agri-based / recycled", "FSC / PEFC certified"],
        "MatCat": ["Civil", "Architectural / interior", "MEP equipment (excluded)", "Furniture / movable (excluded)", "Temporary works (excluded)"],
        "AltMat": ["Curing compound (water-saving)", "GGBS / GGBFS", "Artificial / slag sand or aggregate", "Gypsum plaster", "Other alternative material"],
        "Approach": ["Prescriptive", "Simulation"],
        "ACType": ["Not applicable", "Unitary", "Centralised"],
        "Stars": ["3", "4", "5", "5 / inverter"],
        "WHSys": ["Solar water heater", "Heat pump", "Natural gas / LPG"],
        "FixtureCat": ["WC - full flush", "WC - reduced flush", "WC - single flush", "Health faucet / bidet / hand-held spray", "Faucet / tap", "Kitchen sink tap", "Showerhead / hand-held spray", "Urinal"],
        "FixtureArea": ["Residential", "Commercial"],
        "VOCType": ["Non-flat (glossy) paint", "Flat (mat) paint", "Anti-corrosive / anti-rust paint", "Varnish", "Glazing adhesive", "Tile adhesive", "Wood adhesive", "Wood flooring adhesive"],
        "Floors": ["Below 5 floors", "5 floors or more"],
    }
    col = 12
    r = 5
    sh.ws.column_dimensions["L"].width = 36
    # write all lists stacked in column J
    for nm, items in lists.items():
        c = sh.ws.cell(r, col)
        c.value = nm
        c.font = fnt(11, True)
        c.fill = F_HDR
        c.border = BORDER
        r += 1
        f = r
        for it in items:
            cc = sh.ws.cell(r, col)
            cc.value = it
            cc.font = fnt(11)
            cc.border = BORDER
            r += 1
        add_name("L_" + nm, sh.title, "L%d:L%d" % (f, r - 1))
        r += 1
    return sh
