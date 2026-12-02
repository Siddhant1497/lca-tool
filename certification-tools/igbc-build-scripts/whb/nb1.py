"""Logistics Parks & Warehouses V1.0 stage 1: Guideline Values and Lists."""
import lib
from lib import *
import cities as _c

FV = "LPW V1.0 (Oct 2020)"


def gv_sheet():
    sh = S("Guideline Values", widths={"A": 2, "B": 12, "C": 54, "D": 14, "E": 12, "F": 30, "G": 60}, standard=False)
    sh.span_end = "G"
    sh.cpl = 150
    sh.head("Guideline Values – IGBC Green Logistics Parks and Warehouses V1.0",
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
        ("GV_MALE_SHARE", "General", "Default male share of occupants", 0.5, FMT_PCT, FV, "WC MR2: 50% male and female by default."),
        ("GV_SQFT", "General", "Square feet per square metre", 10.7639, "0.0000", "Unit conversion", "Docking bay criteria are printed per sq ft."),
        ("GV_RISK_MARGIN", "Review", "Review Checks: flag a result within this relative margin of its threshold", 0.05, FMT_PCT, "Workbook setting", "Not a guideline value."),
    ])
    sh.section("2. Certification levels (owner-occupied, tenant-occupied, interior fit-out; same for new and existing)")
    sh.text(["Owner-occupied (of 100): Certified 40, Silver 50, Gold 60, Platinum 75. Tenant-occupied (of 90): 36 / 45 / 54 / 63. Interior fit-out (of 75): 30 / 37 / 45 / 56. [LPW V1.0 p19 and the checklists]"], bullet=False, italic=True)
    sh.header(["Credit", "Level", "Owner-occupied from", "Tenant-occupied from", "Interior fit-out from", "Used for this project", "Source"])
    lv = [("Below Certified", 0, 0, 0), ("Certified", 40, 36, 30), ("Silver", 50, 45, 37), ("Gold", 60, 54, 45), ("Platinum", 75, 63, 56)]
    f = sh.r
    for i, (nm, o, t, fo) in enumerate(lv):
        r = sh.r
        sh.cell("B%d" % r, "General", border=True)
        sh.cell("C%d" % r, "" if i == 0 else nm, "calc" if i == 0 else None, border=True)
        for col, v in zip("DEF", (o, t, fo)):
            sh.cell("%s%d" % (col, r), v, "in" if i else "calc", FMT_INT, align="center")
        sh.cell("G%d" % r, "=CHOOSE(WH_Cat,D%d,E%d,F%d)" % (r, r, r), "calc", FMT_INT, align="center")
        sh.cell("H%d" % r, FV if i == 1 else None, border=True)
        sh.r += 1
    l = sh.r - 1
    add_name("LAD_LEVEL_T", sh.title, "G%d:G%d" % (f, l))
    add_name("LAD_LEVEL_P", sh.title, "C%d:C%d" % (f, l))

    gv_table(sh, "3. Park Planning and Design (PPD)", [
        ("GV_PPD1_LAND", "PPD CR1 B / C", "Cases B and C apply only if landscape covers at least this share of site", 0.10, FMT_PCT, FV, ""),
        ("GV_PPD1_SAPLINGS", "PPD CR1 B Opt 1", "Tree saplings per acre (existing and transplanted trees count)", 25, FMT_INT, FV, ""),
        ("GV_ACRE", "PPD CR1 B", "Square metres per acre", 4046.86, FMT_AREA, "Unit conversion", ""),
        ("GV_PPD1_PRESERVE", "PPD CR1 B Opt 2", "Existing fully grown trees preserved or transplanted, at least", 0.75, FMT_PCT, FV, ""),
        ("GV_PPD1_TREES_ACRE", "PPD CR1 B Opt 2", "Option 2 applies only with at least this many grown trees per acre", 15, FMT_INT, FV, ""),
        ("GV_PPD1_TURF", "PPD CR1 C", "Turf share of landscape area, at most", 0.50, FMT_PCT, FV, ""),
        ("GV_PPD1_EX", "PPD CR1", "Exemplary: natural topography / green cover, more than", 0.175, FMT_PCT, FV, "Table 7 prints at least 17.5%; the credit text says more than."),
        ("GV_PPD2_SRI_LOW", "PPD CR2", "Roof SRI minimum, low-sloped roof (below 2:12)", 78, FMT_INT, FV, ""),
        ("GV_PPD2_SRI_STEEP_MIN", "PPD CR2", "Roof SRI minimum, steep-sloped roof", 29, FMT_INT, FV, ""),
        ("GV_PPD2_SRI_STEEP_MAX", "PPD CR2", "Roof SRI maximum, steep-sloped roof", 64, FMT_INT, FV, ""),
        ("GV_PPD2_PARK", "PPD CR2 B", "Uncovered parking areas treated, more than", 0.30, FMT_PCT, FV, "Plain > on p46."),
        ("GV_PPD2_ROAD", "PPD CR2 C", "Roads and pathways treated, more than", 0.25, FMT_PCT, FV, "Plain > on p47."),
        ("GV_PPD2_EX_ROOF", "PPD CR2", "Exemplary: roof treated, more than (not fit-outs)", 0.95, FMT_PCT, FV, ""),
        ("GV_PPD2_EX_PARK", "PPD CR2", "Exemplary: uncovered parking treated, more than", 0.60, FMT_PCT, FV, ""),
        ("GV_PPD2_EX_ROAD", "PPD CR2", "Exemplary: roads and pathways treated, more than", 0.50, FMT_PCT, FV, ""),
        ("GV_PPD3_DIST", "PPD CR3", "Walking distance to public transport, at most", 1000, (FMT_INT, "m"), FV, ""),
        ("GV_PPD3_SHUTTLE", "PPD CR3", "Shuttle service for at least this share of occupants", 0.50, FMT_PCT, FV, ""),
        ("GV_PPD4_LUX_MIN", "PPD CR4", "Pedestrian network illuminance, minimum (NBC 2016 Part 8)", 30, (FMT_INT, "lux"), FV, ""),
        ("GV_PPD4_LUX_MAX", "PPD CR4", "Pedestrian network illuminance, maximum", 100, (FMT_INT, "lux"), FV, ""),
        ("GV_PPD5_SQFT1", "PPD CR5 A Opt 2", "Storage area per docking bay – 1 point", 12000, (FMT_INT, "sq ft"), FV, ""),
        ("GV_PPD5_SQFT2", "PPD CR5 A Opt 2", "Storage area per docking bay – 2 points (tenant-occupied)", 10000, (FMT_INT, "sq ft"), FV, ""),
        ("GV_PPD5_FOS", "PPD CR5 A Opt 1", "Default factor of safety on the docking-bay formula", 0.25, FMT_PCT, FV, "Bays = (T x H / W) x (1 + factor of safety)."),
        ("GV_PPD5_LEV", "PPD CR5 B", "Docking bays with EN 1398 dock levellers, at least", 0.25, FMT_PCT, FV, ""),
        ("GV_PPD5_EX_O", "PPD CR5", "Exemplary: bays with compliant levellers, owner and fit-out", 0.50, FMT_PCT, FV, ""),
        ("GV_PPD5_EX_T", "PPD CR5", "Exemplary: bays with compliant levellers, tenant-occupied", 0.25, FMT_PCT, FV, ""),
    ])
    gv_ladder2(sh, "3a. PPD CR1 Case A – natural topography and green cover (share of site)", "LAD_PPD1", "PPD CR1", "", [(0.125, 1, True), (0.15, 2, True)], FMT_PCT, FV + " p42")
    gv_ladder2(sh, "3b. PPD CR2 Case A – roof treated, logistics parks and warehouses", "LAD_PPD2_R", "PPD CR2", "", [(0.50, 1, True), (0.75, 2, True)], FMT_PCT, FV + " p45")
    gv_ladder2(sh, "3c. PPD CR2 Case A – roof treated, interior fit-outs", "LAD_PPD2_RF", "PPD CR2", "", [(0.75, 1, True), (0.95, 2, True)], FMT_PCT, FV + " p46")

    gv_table(sh, "4. Park Facilities and Operations (PFO)", [
        ("GV_PFO2_YEARS", "PFO CR2", "Tenancy, at least", 3, (FMT_INT, "years"), FV, ""),
        ("GV_PFO4_MH", "PFO CR4 A", "Indoor material handling by electric vehicles", 1.0, FMT_PCT, FV, "Hand-operated vehicles excluded."),
        ("GV_PFO4_EV_O", "PFO CR4 B Opt 1", "EVs for occupants – owner-occupied and fit-outs, at least", 0.05, FMT_PCT, FV, "Excluding visitors."),
        ("GV_PFO4_EV_T", "PFO CR4 B Opt 1", "EVs for occupants – tenant-occupied, at least", 0.50, FMT_PCT, FV, "Excluding tenants and visitors."),
        ("GV_PFO4_CHG", "PFO CR4 B Opt 2", "E-charging for this share of combined 4W + 2W parking (excluding visitors)", 0.20, FMT_PCT, FV, ""),
        ("GV_PFO6_PLAN", "PFO CR6 B", "Action plan: emission-intensity reduction over the next year, at least", 0.05, FMT_PCT, FV, ""),
    ])
    gv_ladder2(sh, "4a. PFO CR1 Case A – registered BUA of green warehouses (fit-out rating)", "LAD_PFO1_REG", "PFO CR1", "", [(0.30, 1, False), (0.60, 2, False)], FMT_PCT, FV + " p55", "Table prints plain values; read as at least.")
    gv_ladder2(sh, "4b. PFO CR1 Case B – certified BUA of green warehouses (fit-out rating)", "LAD_PFO1_CERT", "PFO CR1", "", [(0.15, 1, False), (0.30, 2, False)], FMT_PCT, FV + " p55")
    gv_ladder2(sh, "4c. PFO CR6 Case B (existing) – annual reduction in emission intensity", "LAD_PFO6", "PFO CR6", "", [(0.025, 1, False), (0.05, 2, False)], FMT_PCT, FV + " p63")

    gv_table(sh, "5. Transport Efficiency (TE)", [
        ("GV_TE1_HWY", "TE CR1", "Travel distance to a national / state highway, at most", 25, (FMT_INT, "km"), FV, ""),
        ("GV_TE1_RAIL", "TE CR1", "Travel distance to a railway siding, at most", 50, (FMT_INT, "km"), FV, ""),
        ("GV_TE1_PORT", "TE CR1", "Travel distance to a port / CFS / ICD / airport / manufacturing hub, at most", 100, (FMT_INT, "km"), FV, ""),
        ("GV_TE3_LEAD", "TE CR3 (existing)", "Reduction in transportation lead time, at least", 0.05, FMT_PCT, FV, ""),
        ("GV_TE4_FUEL", "TE CR4", "Fleet share on each cleaner fuel, at least", 0.05, FMT_PCT, FV, "Short-haul or last-mile operations within 50 km."),
        ("GV_TE4_BS", "TE CR4", "Road fleet meeting BS IV or later, at least", 0.75, FMT_PCT, FV, ""),
        ("GV_TE4_EX", "TE CR4", "Exemplary: cleaner-fuel share of fleet, at least", 0.10, FMT_PCT, FV, ""),
        ("GV_TE5_ZONE", "TE CR5 A Opt 1", "Service parking zone as share of site area, at least", 0.10, FMT_PCT, FV, "Docking bays can be counted."),
    ])

    gv_table(sh, "6. Energy Efficiency (EE)", [
        ("GV_EE_LPD_MR", "EE MR1 Opt 1", "LPD reduction (interior and exterior) over ECBC 2017 / ASHRAE 90.1-2013, at least", 0.10, FMT_PCT, FV, ""),
        ("GV_EE_AC_MIN", "EE MR1 / CR1", "AC measures apply when AC spaces are at least this share of warehouse and office area", 0.10, FMT_PCT, FV, ""),
        ("GV_EE_AC_SIM", "EE MR1 / MR2 / CR1", "Simulation route (and EE MR2) applies when AC area is at least", 0.50, FMT_PCT, FV, ""),
        ("GV_EE1_TEN_LPD", "EE CR1 (tenant)", "Interior LPD reduction counted with a lease clause, at most", 0.30, FMT_PCT, FV, ""),
        ("GV_EE1_TEN_LPD0", "EE CR1 (tenant)", "Interior LPD reduction counted without a lease clause, at most", 0.10, FMT_PCT, FV, ""),
        ("GV_EE1_PRECOOL", "EE CR1", "Spaces with pre-cooling / low-energy cooling, at least", 0.25, FMT_PCT, FV, ""),
        ("GV_EE1_DG_SFC1", "EE CR1", "DG specific fuel consumption below (1 point)", 272, (FMT_INT, "g/kWh"), FV, "Or BEE 3-star."),
        ("GV_EE1_DG_SFC2", "EE CR1", "DG specific fuel consumption below (2 points)", 220, (FMT_INT, "g/kWh"), FV, "Or BEE 5-star."),
        ("GV_EE1_PUMP", "EE CR1", "Pump efficiency, at least (or BEE 5-star / IE3)", 0.70, FMT_PCT, FV, ""),
        ("GV_EE1_MOTOR", "EE CR1", "Motor efficiency, at least (or BEE 5-star / IE3)", 0.85, FMT_PCT, FV, ""),
        ("GV_EE1_APPL", "EE CR1 (fit-out)", "Rated power of BEE 3-star (or better) appliances, at least", 0.50, FMT_PCT, FV, ""),
        ("GV_EE1_ENV_MAX", "EE CR1", "Envelope points, maximum", 5, FMT_INT, FV, "Naturally ventilated parks / warehouses only."),
        ("GV_EE1_EX_INT_O", "EE CR1", "Exemplary LPD, owner: interior reduction, at least", 0.40, FMT_PCT, FV, "Together with exterior 60%."),
        ("GV_EE1_EX_EXT", "EE CR1", "Exemplary LPD: exterior reduction, at least (owner and tenant)", 0.60, FMT_PCT, FV, ""),
        ("GV_EE1_EX_INT_F", "EE CR1", "Exemplary LPD, fit-out: interior reduction, at least", 0.35, FMT_PCT, FV, ""),
        ("GV_EE1_EX_AC", "EE CR1", "Exemplary: VRF / chiller efficiency over baseline, at least", 0.075, FMT_PCT, FV, ""),
        ("GV_EE1_EX_SIM_N", "EE CR1", "Exemplary simulation saving: new parks / warehouses, at least", 0.38, FMT_PCT, FV, ""),
        ("GV_EE1_EX_SIM_E", "EE CR1", "Exemplary simulation saving: existing parks / warehouses, at least", 0.32, FMT_PCT, FV, ""),
        ("GV_EE1_EX_SIM_FN", "EE CR1", "Exemplary simulation saving: new fit-outs, at least", 0.22, FMT_PCT, FV, ""),
        ("GV_EE1_EX_SIM_FE", "EE CR1", "Exemplary simulation saving: existing fit-outs, at least", 0.20, FMT_PCT, FV, ""),
        ("GV_EE1_EX_SEC_O", "EE CR1", "Exemplary SEC reduction: existing owner-occupied, at least", 0.32, FMT_PCT, FV, ""),
        ("GV_EE1_EX_SEC_T", "EE CR1", "Exemplary SEC reduction: existing tenant-occupied, at least", 0.28, FMT_PCT, FV, ""),
        ("GV_EE1_EX_SEC_F", "EE CR1", "Exemplary SEC reduction: existing fit-outs, at least", 0.20, FMT_PCT, FV, ""),
        ("GV_EE2_EX_ON_O", "EE CR2", "Exemplary on-site RE: owner-occupied and fit-outs, at least", 0.30, FMT_PCT, FV, ""),
        ("GV_EE2_EX_ON_T", "EE CR2", "Exemplary on-site RE: tenant-occupied, at least", 1.50, FMT_PCT, FV, ""),
        ("GV_EE2_EX_OFF_O", "EE CR2", "Exemplary off-site RE: owner-occupied and fit-outs, at least", 2.00, FMT_PCT, FV, ""),
        ("GV_EE2_EX_OFF_T", "EE CR2", "Exemplary off-site RE: tenant-occupied, at least", 3.00, FMT_PCT, FV, ""),
        ("GV_EE2_YEARS", "EE CR2 B", "Off-site RE contract, at least", 5, (FMT_INT, "years"), FV, ""),
    ])
    gv_zone_table(sh, "6a. EE CR1 Option 1 – envelope limits by climate zone (Appendix II)", "ENV", "EE CR1", [
        ("SHGC", "Fixed glazing SHGC, maximum (1 point)", [0.42, 0.42, 0.42, 0.5, 0.8], "0.00"),
        ("SKY", "Skylight SHGC, maximum (1 point)", [0.5, 0.5, 0.5, 0.5, 0.5], "0.00"),
        ("ROOF1", "Roof assembly U-value, maximum (1 point)", [0.8, 0.8, 0.8, 0.8, 0.8], "0.00"),
        ("ROOF2", "Roof assembly U-value, maximum (2 points)", [0.5, 0.5, 0.5, 0.5, 0.5], "0.00"),
        ("WALL1", "Wall assembly U-value, maximum (1 point)", [1.8, 1.8, 1.8, 1.8, 1.5], "0.00"),
        ("WALL2", "Wall assembly U-value, maximum (2 points)", [1.2, 1.2, 1.2, 1.2, 1.0], "0.00"),
    ], FV + " p96 (Appendix II)")
    gv_ladder2(sh, "6b. EE CR1 Option 1 – interior LPD reduction, parks and warehouses", "LAD_EE1_INT", "EE CR1", "", [(0.20, 1, True), (0.30, 2, True)], FMT_PCT, FV + " p87")
    gv_ladder2(sh, "6c. EE CR1 Option 1 – interior LPD reduction, fit-outs", "LAD_EE1_INTF", "EE CR1", "", [(0.20, 1, True), (0.25, 2, True), (0.30, 3, True)], FMT_PCT, FV + " p87")
    gv_ladder2(sh, "6d. EE CR1 Option 1 – exterior and parking LPD reduction", "LAD_EE1_EXT", "EE CR1", "", [(0.40, 1, False), (0.50, 2, False)], FMT_PCT, FV + " p87", "Underlined > on p87 (at least).")
    gv_ladder2(sh, "6e. EE CR1 Option 1 – unitary AC BEE star rating", "LAD_EE1_UNIT", "EE CR1", "", [(4, 1, False), (5, 2, False)], FMT_INT, FV + " p88")
    gv_ladder2(sh, "6f. EE CR1 Option 1 – VRF / chiller efficiency over baseline", "LAD_EE1_EFF", "EE CR1", "", [(0.025, 1, True), (0.05, 2, True)], FMT_PCT, FV + " p88")
    gv_ladder2(sh, "6g. EE CR1 Option 1 – warehouse area with HVLS fans", "LAD_EE1_HVLS", "EE CR1", "", [(0.50, 1, False), (0.75, 2, False)], FMT_PCT, FV + " p89")
    gv_ladder2(sh, "6h. EE CR1 Options 2 / 3 – new projects: energy cost saving", "LAD_EE1_NEW", "EE CR1", "Capped at the maximum for this scheme (owner 15, tenant 13, fit-out 7).",
               [(round(0.08 + 0.02 * k, 4), k + 1, False) for k in range(15)], FMT_PCT, FV + " p91")
    gv_ladder2(sh, "6i. EE CR1 Options 2 / 3 – existing projects: energy cost saving or SEC reduction", "LAD_EE1_EXIST", "EE CR1", "Capped at the maximum for this scheme (owner 13, tenant 11, fit-out 7).",
               [(round(0.06 + 0.02 * k, 4), k + 1, False) for k in range(13)], FMT_PCT, FV + " p92-93")
    gv_ladder2(sh, "6j. EE CR2 Case A – on-site RE, owner-occupied", "LAD_EE2_ON_O", "EE CR2", "Share of total annual energy excluding process loads.",
               [(0.05, 1, False), (0.10, 2, True), (0.15, 3, True), (0.20, 4, True), (0.25, 5, True)], FMT_PCT, FV + " p98")
    gv_ladder2(sh, "6k. EE CR2 Case A – on-site RE, tenant-occupied", "LAD_EE2_ON_T", "EE CR2", "Share of infrastructural and exterior lighting energy.",
               [(0.25, 1, False), (0.40, 2, True), (0.55, 3, True), (0.70, 4, True), (0.85, 5, True), (1.00, 6, True)], FMT_PCT, FV + " p99")
    gv_ladder2(sh, "6l. EE CR2 Case A – on-site RE, interior fit-outs", "LAD_EE2_ON_F", "EE CR2", "Steps 4 and 5 apply to the 5-point column (new fit-outs per the checklist).",
               [(0.05, 1, True), (0.10, 2, True), (0.15, 3, True), (0.20, 4, False), (0.25, 5, True)], FMT_PCT, FV + " p99")
    gv_ladder2(sh, "6m. EE CR2 Case B – off-site RE, owner-occupied and fit-outs", "LAD_EE2_OFF_O", "EE CR2", "", [(0.50, 1, True), (1.00, 2, True), (1.50, 3, True)], FMT_PCT, FV + " p100-101")
    gv_ladder2(sh, "6n. EE CR2 Case B – off-site RE, tenant-occupied", "LAD_EE2_OFF_T", "EE CR2", "", [(1.50, 1, False), (2.00, 2, False), (2.50, 3, True)], FMT_PCT, FV + " p100")

    gv_table(sh, "7. Water Conservation (WC)", [
        ("GV_WC_DESIGN_P", "WC MR2 / CR2", "Reporting pressure for flow fixtures", 3, (FMT_NUM, "bar"), FV, ""),
        ("GV_WC3_SHOWER_P", "WC MR2 / CR2", "Reporting pressure for showerheads", 3, (FMT_NUM, "bar"), FV, ""),
        ("GV_WC_SHOWER_RES", "WC MR2", "Shower uses per occupant per day (all occupants)", 0.1, FMT_NUM, FV, ""),
        ("GV_WC_MR_ROOF", "WC MR1", "Capture of one-day roof run-off volume, at least", 0.15, FMT_PCT, FV, "And / or the non-roof value."),
        ("GV_WC_MR_NONROOF", "WC MR1", "Capture of one-day non-roof run-off volume, at least", 0.20, FMT_PCT, FV, ""),
        ("GV_WC1_A_ROOF", "WC CR1 Case A", "Roof run-off captured, at least (2 points)", 0.30, FMT_PCT, FV, ""),
        ("GV_WC1_A_NONROOF", "WC CR1 Case A", "Non-roof run-off captured, at least (2 points)", 0.40, FMT_PCT, FV, ""),
        ("GV_WC1_B_ROOF", "WC CR1 Case B", "High water table: roof run-off captured, at least (2 points)", 0.15, FMT_PCT, FV, ""),
        ("GV_WC1_B_NONROOF", "WC CR1 Case B", "High water table: non-roof run-off captured, at least (2 points)", 0.20, FMT_PCT, FV, ""),
        ("GV_WC1_EXA_ROOF", "WC CR1", "Exemplary Case A: roof, at least", 0.45, FMT_PCT, FV, ""),
        ("GV_WC1_EXA_NONROOF", "WC CR1", "Exemplary Case A: non-roof, at least", 0.60, FMT_PCT, FV, ""),
        ("GV_WC1_EXB_ROOF", "WC CR1", "Exemplary Case B: roof, at least", 0.30, FMT_PCT, FV, ""),
        ("GV_WC1_EXB_NONROOF", "WC CR1", "Exemplary Case B: non-roof, at least", 0.40, FMT_PCT, FV, ""),
        ("GV_WC2_TEN", "WC CR2 (tenant)", "Saving counted when fixtures are in tenant scope with a lease clause, at most", 0.25, FMT_PCT, FV, ""),
        ("GV_WC2_TEN0", "WC CR2 (tenant)", "Saving counted when fixtures are in tenant scope without a lease clause, at most", 0.05, FMT_PCT, FV, ""),
        ("GV_WC2_EX", "WC CR2", "Exemplary: saving over baseline, more than", 0.30, FMT_PCT, FV, ""),
        ("GV_WC3_FEAT", "WC CR3", "Irrigation features needed", 4, FMT_INT, FV, "Landscape at least 10% of site."),
        ("GV_WC4_LAND_LPD", "WC CR4", "Landscape water demand", 6, (FMT_INT, "L/m2/day"), FV, "300 days."),
        ("GV_WC4_DAYS", "WC CR4", "Watering days per year", 300, FMT_INT, FV, ""),
        ("GV_WC4_EX", "WC CR4", "Exemplary: reuse share, at least", 0.75, FMT_PCT, FV, ""),
    ])
    sh.section("7a. One-day rainfall – % of average peak-month rainfall (Table 4)")
    sh.header(["Credit", "Peak-month rainfall band (mm)", "From (mm)", "One-day rainfall"], height=32)
    bands = [("Up to 250", 0, 0.09), ("251 - 350", 251, 0.075), ("351 - 500", 351, 0.06), ("501 - 700", 501, 0.045), ("701 and above", 701, 0.03)]
    first = sh.r
    for nm, frm, v in bands:
        r = sh.r
        sh.cell("B%d" % r, "WC MR1 / CR1", border=True)
        sh.cell("C%d" % r, nm, border=True)
        sh.cell("D%d" % r, frm, "in", FMT_INT, align="center")
        sh.cell("E%d" % r, v, "in", "0.0%", align="center")
        sh.r += 1
    add_name("RWH_T", sh.title, "D%d:D%d" % (first, sh.r - 1))
    add_name("RWH_DAY", sh.title, "E%d:E%d" % (first, sh.r - 1))
    gv_ladder2(sh, "7b. WC CR2 – fixture saving over baseline", "LAD_WC2", "WC CR2", "", [(0.10, 1, False), (0.15, 2, False), (0.20, 3, False), (0.25, 4, False)], FMT_PCT, FV + " p115", "Printed as 'x% less than baseline'; read as at least.")
    gv_ladder2(sh, "7c. WC CR4 – share of demand met by treated wastewater", "LAD_WC4", "WC CR4", "", [(0.25, 1, False), (0.50, 2, False)], FMT_PCT, FV + " p117")
    sh.section("7d. WC MR2 / CR2 baseline (Table 6, at 3 bar)")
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

    gv_table(sh, "8. Resource Management (RM)", [
        ("GV_RM1_RED", "RM CR1 A (existing)", "Reduction in tertiary packaging intensity, at least", 0.10, FMT_PCT, FV, ""),
        ("GV_RM1_CERT", "RM CR1 B (existing)", "Certified / renewable / recycled / biodegradable packaging, share of cost, at least", 0.10, FMT_PCT, FV, ""),
        ("GV_RM1_EX", "RM CR1", "Exemplary: reduction or certified packaging, at least", 0.15, FMT_PCT, FV, ""),
        ("GV_RM4_FOOD_KIT", "RM CR4", "Food waste per person per day, with kitchen", 0.25, (FMT_NUM, "kg"), FV, "Or the bye-law, whichever is more stringent."),
        ("GV_RM4_FOOD", "RM CR4", "Food waste per person per day, without kitchen", 0.10, (FMT_NUM, "kg"), FV, ""),
        ("GV_RM4_GARDEN_RATE", "RM CR4", "Garden waste per m2 of landscape per day", 0.2, (FMT_NUM, "kg"), FV, ""),
        ("GV_RM4_GARDEN", "RM CR4", "Garden waste treated, more than (1 point)", 0.25, FMT_PCT, FV, "Plain > on p131."),
        ("GV_RM5_DIV", "RM CR5", "Construction and demolition waste diverted, more than", 0.75, FMT_PCT, FV, "Plain > on p133."),
    ])
    sh.section("8a. RM CR3 (new) – eco-labelled products")
    sh.header(["Credit", "Points", "Applications, at least", "Share of total product cost, at least", "Source"])
    f = sh.r
    for p, n, sv in ((1, 3, 0.05), (2, 4, 0.10), (3, 5, 0.15)):
        r = sh.r
        sh.cell("B%d" % r, "RM CR3", border=True)
        sh.cell("C%d" % r, p, "calc", align="center")
        sh.cell("D%d" % r, n, "in", FMT_INT, align="center")
        sh.cell("E%d" % r, sv, "in", FMT_PCT, align="center")
        sh.cell("F%d" % r, FV + " p127", border=True)
        sh.r += 1
    add_name("RM3_P", sh.title, "C%d:C%d" % (f, sh.r - 1))
    add_name("RM3_N", sh.title, "D%d:D%d" % (f, sh.r - 1))
    add_name("RM3_S", sh.title, "E%d:E%d" % (f, sh.r - 1))
    gv_ladder2(sh, "8b. RM CR4 – food waste treated, parks and warehouses", "LAD_RM4_FOOD", "RM CR4", "", [(0.50, 1, False), (0.95, 2, True)], FMT_PCT, FV + " p131")
    gv_ladder2(sh, "8c. RM CR4 – food waste treated, interior fit-outs", "LAD_RM4_FOODF", "RM CR4", "", [(0.50, 1, True), (0.95, 2, True)], FMT_PCT, FV + " p131")

    gv_table(sh, "9. Health and Well-being (HWB)", [
        ("GV_IEQ1_NV_SMALL", "HWB MR2", "Openings to floor area, naturally ventilated spaces, at least", 0.04, FMT_PCT, FV, "Or at least 3 air changes per hour."),
        ("GV_IEQ1_NV_LARGE", "HWB MR2", "Same limit for large spaces (one limit in this rating)", 0.04, FMT_PCT, FV, ""),
        ("GV_IEQ1_NV_CUT", "HWB MR2", "Space size dividing the limits (not used: one limit)", 100, FMT_INT, FV, ""),
        ("GV_HWB_MR_ACH", "HWB MR2", "Air changes per hour, at least", 3, FMT_INT, FV, ""),
        ("GV_HWB1_NV", "HWB CR1", "Openings to floor area, at least", 0.08, FMT_PCT, FV, ""),
        ("GV_HWB1_ACH", "HWB CR1", "Air changes per hour, at least", 6, FMT_INT, FV, ""),
        ("GV_HWB1_MV", "HWB CR1", "Fresh air above ASHRAE 62.1-2013, at least", 0.10, FMT_PCT, FV, ""),
        ("GV_HWB2_FO", "HWB CR2", "Daylit regularly occupied area, fit-outs, at least (1 point)", 0.50, FMT_PCT, FV, "Underlined > on p142."),
        ("GV_HWB2_EX", "HWB CR2", "Exemplary daylight: parks and warehouses, more than", 0.95, FMT_PCT, FV, ""),
        ("GV_HWB2_EX_FO", "HWB CR2", "Exemplary daylight: fit-outs, more than", 0.75, FMT_PCT, FV, ""),
        ("GV_HWB3_DRIVERS", "HWB CR3", "Drivers per bathroom, toilet seat and urinal, and per resting space", 15, FMT_INT, FV, ""),
        ("GV_HWB3_MAX", "HWB CR3", "Maximum points", 3, FMT_INT, FV, "Amenity points add up to 6; the credit is capped at 3."),
        ("GV_SSP10_SEATS", "HWB CR4", "Toilet seats and urinals for the first 100 workers", 3, FMT_INT, FV, ""),
        ("GV_SSP10_CRECHE", "HWB CR4", "Creche needed when female workers exceed", 50, FMT_INT, FV, ""),
    ])
    gv_ladder2(sh, "9a. HWB CR2 – daylit regularly occupied area, parks and warehouses", "LAD_HWB2", "HWB CR2", "", [(0.50, 1, True), (0.75, 2, True)], FMT_PCT, FV + " p142")

    gv_table(sh, "10. Innovation in Design and Operation (IDO)", [
        ("GV_IDO1_INNOV", "IDO CR1", "Innovation points, maximum", 2, FMT_INT, FV, ""),
        ("GV_IDO1_EXEMP", "IDO CR1", "Exemplary performance points, maximum", 2, FMT_INT, FV, ""),
        ("GV_IDO3_RED", "IDO CR3 (existing)", "Energy and water reduction from the baseline year, at least", 0.05, FMT_PCT, FV, ""),
    ])
    sh.freeze("A4")
    return sh


def build_lists():
    sh = S("Lists", widths={"A": 2, "B": 26, "C": 14, "D": 16, "E": 4, "F": 46, "G": 14, "H": 28, "I": 4, "J": 30}, standard=False)
    sh.span_end = "J"
    sh.head("Lists used by drop-downs (do not delete)",
            "City / climate-zone list is from the IGBC RETV template (Apr 2024) plus cold-zone cities from Annexure 6 of Green Homes (the guide refers to the NBC 2016 climate map in Appendix I). Surface run-off coefficients are from WC MR1 Table 5 (LPW V1.0).")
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
        ("Roof garden", 0.50, "Green roof"),
        ("Turf", 0.35, "Ground softscape - turf"),
        ("Vegetation", 0.25, "Ground softscape - other"),
        ("Concrete pavement", 0.95, "Hardscape"),
        ("Gravel pavement", 0.75, "Hardscape"),
        ("Rammed earth", 0.75, "Hardscape"),
        ("Open-grid concrete pavers", 0.75, "Hardscape"),
        ("Open-grid grass pavers", 0.50, "Hardscape"),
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
    sh.note_row("Table 5 gives one coefficient per surface type (no slope bands). Use 'Other' rows with a justified coefficient for surfaces not listed.")

    lists = {
        "YesNo": ["Yes", "No"],
        "YesNoNA": ["Yes", "No", "N/A"],
        "Stage": ["Precertification", "Certification"],
        "CondType": ["Air-conditioned", "Partly air-conditioned", "Non-air-conditioned"],
                "UseCat": ["Warehouse / storage", "Cold storage", "Distribution centre", "Light manufacturing with warehouse", "Office / administration", "Driver / staff amenities", "Utility / other"],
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
