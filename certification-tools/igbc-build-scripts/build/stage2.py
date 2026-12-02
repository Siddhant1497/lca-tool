"""Stage 2: Project Inputs sheet."""
import lib
from lib import *

N_TYPO = 20
N_SURF = 60


def build_inputs():
    sh = S("Project Inputs", tab="FFC000", widths={"A": 2, "B": 46, "C": 18, "D": 16, "E": 14, "F": 14, "G": 16, "H": 16, "I": 44})
    ws = sh.ws
    sh.head("Project Inputs – enter once, every credit tab reads from here",
             "Yellow = enter data, blue = calculated. Areas in m2 unless stated. Cells carry names (for example Site_Area) that the credit tabs use, so please do not move rows. "
             "If you need more rows in a table, insert them inside the table, not below it, so the ranges grow with it.")

    # ---------------- 1. Identification ----------------
    sh.section("1. Project identification")
    sh.kv("Project name", None, "in", key="proj_name", name="Proj_Name", span=4)
    sh.kv("IGBC registration ID", None, "in", name="Proj_RegID", span=4)
    sh.kv("Developer / owner", None, "in", name="Proj_Developer", span=4)
    sh.kv("Rating system and version", "IGBC Green Homes Rating System, Version 3.0 (multi-dwelling residential units)", "calc", span=4)
    ca = sh.kv("Project city", None, "in", dv="CITY_LIST", key="city", name="Proj_City",
               note="Pick the nearest city in the list. Choose 'Other' and fill the zone override below if your city is missing.")
    sh.kv("Climate zone from city list", '=IFERROR(INDEX(CITY_ZONE,MATCH(%s,CITY_LIST,0)),"")' % ca, "calc", name="Climate_Auto")
    sh.kv("Climate zone override (optional)", None, "in", dv='"Composite,Hot-Dry,Warm-Humid,Temperate,Cold"', key="zone_override", name="Climate_Override")
    sh.kv("Climate zone used", '=IF(Climate_Override<>"",Climate_Override,Climate_Auto)', "res", name="Climate_Zone",
          note="Source: Eco-Niwas Samhita 2018 / ECBC-R climate classification (Annexure 1 and Annexure 6 Exhibit C).")
    sh.kv("Latitude band for RETV", '=IFERROR(INDEX(CITY_LAT,MATCH(%s,CITY_LIST,0)),"")' % ca, "calc", name="Lat_Band",
          note="'<23.5' or '>23.5' degrees N. Used by the RETV template.")
    sh.kv("Annual heating degree days above 150 (HDD18)?", None, "in", dv="L_YesNo", key="hdd", name="HDD_Over150",
          note="Needed only for the space-heating point in EE CR1.")
    sh.kv("Submission stage", "Precertification", "in", dv="L_Stage", name="Proj_Stage", key="stage")
    sh.kv("Mixed-use residential project? (commercial < 20% of BUA)", "No", "in", dv="L_YesNo", name="Mixed_Use", key="mixed",
          note="Yes applies the Mixed-use Addendum (June 2025): separate residential / commercial calculations for water, energy, ventilation and organic waste.")

    # ---------------- 2. Areas ----------------
    sh.section("2. Area statement")
    sh.kv("Total site area", None, "in", FMT_AREA, key="site_area", name="Site_Area",
          note="The same site area must be used in every credit (SD CR1 note 5).")
    sh.kv("Built-up area – residential", None, "in", FMT_AREA, key="bua_res", name="BUA_Res")
    sh.kv("Built-up area – commercial (mixed-use only)", None, "in", FMT_AREA, key="bua_com", name="BUA_Com")
    sh.kv("Total built-up area (BUA)", "=N(BUA_Res)+N(BUA_Com)", "calc", FMT_AREA, name="BUA_Total")
    sh.kv("Commercial share of BUA", '=IF(BUA_Total>0,N(BUA_Com)/BUA_Total,0)', "calc", FMT_PCT, name="Com_Pct")
    sh.kv("Mixed-use check", '=IF(Mixed_Use="Yes",IF(Com_Pct<GV_MIXED_MAX,"Meets (< 20% commercial)","Not compliant – commercial is 20% or more; Mixed-use Addendum does not apply"),IF(N(BUA_Com)>0,"Check – commercial area entered but Mixed-use is set to No","N/A"))',
          "calc", name="Mixed_Check")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Project size class (for WC CR3 landscape threshold)", '=IF(BUA_Total>GV_WC3_LARGE_BUA,"Large (BUA above 10 lakh sq.ft)","Small / individual")', "calc", name="Size_Class")
    sh.kv("Number of towers / blocks", None, "in", FMT_INT, key="towers", name="Num_Towers")
    sh.kv("Highest block – floors above ground", None, "in", FMT_INT, key="floors", name="Max_Floors")
    sh.kv("Building footprint (ground coverage)", None, "in", FMT_AREA, name="Footprint",
          note="For information and for the site-area reconciliation below.")

    sh.sub("2.1 Parking")
    sh.kv("Four-wheeler parking spaces – residential campus", None, "in", FMT_INT, key="p4w", name="Park_4W",
          note="Mixed-use: residential parking only for SD CR5.")
    sh.kv("Two-wheeler parking spaces – residential campus", None, "in", FMT_INT, key="p2w", name="Park_2W")
    sh.kv("Basement parking floor area", None, "in", FMT_AREA, name="Area_Basement_Park")
    sh.kv("Basement clear height (average)", None, "in", FMT_NUM, name="Basement_Height", note="Metres. Used for the ACH volume.")

    sh.sub("2.2 Lit areas in the developer's scope (energy credits)")
    sh.kv("Interior – dwelling units (developer scope)", None, "in", FMT_AREA, name="Area_DU_Int",
          note="Leave blank if interior lighting is not in the developer's scope (tenant/owner fit-out).")
    sh.kv("Interior – non-residential (guest house, hostel, service apartments)", None, "in", FMT_AREA, name="Area_NonRes_Int")
    sh.kv("Exterior illuminated area (landscape, facade, street, paths, signage)", None, "in", FMT_AREA, name="Area_Ext")
    sh.kv("Common areas (corridors, lobbies, staircases, terrace) excluding parking", None, "in", FMT_AREA, name="Area_Common")
    sh.kv("Parking areas (basement, stilt, surface)", None, "in", FMT_AREA, name="Area_Parking")

    # ---------------- 3. Typology / occupancy ----------------
    sh.section("3. Dwelling-unit typologies and occupancy")
    sh.text(["List each distinct dwelling-unit type (for example '2 BHK Type A'), plus the clubhouse and any commercial block that needs its own room data. "
             "The Room Register uses these names. Occupants per dwelling unit follow the guide: two persons for each of the first two bedrooms and one for each additional bedroom."])
    hdr = sh.header(["Typology name", "Use", "Bedrooms", "Number of units", "Carpet area per unit (m2)", "Floors in block", "Occupants per unit", "Floor category (ventilation)"])
    first = sh.r
    for i in range(N_TYPO):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.cell("D%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("E%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("F%d" % r, None, "in", FMT_AREA, align="center")
        sh.cell("G%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("H%d" % r, '=IF(AND(C%d="Residential",ISNUMBER(D%d)),GV_RES_OCC_FIRST2*MIN(D%d,2)+GV_RES_OCC_EXTRA*MAX(D%d-2,0),"")' % (r, r, r, r), "calc", FMT_INT, align="center")
        sh.cell("I%d" % r, '=IF(ISNUMBER(G%d),IF(G%d>=GV_RHW2_FLOORS,"5 floors or more","Below 5 floors"),"")' % (r, r), "calc", align="center")
        REG.setdefault("typo_rows", []).append(r)
        sh.r += 1
    last = sh.r - 1
    sh.dv_list("C%d:C%d" % (first, last), "L_UseType")
    add_name("TYPO_NAME", sh.title, "B%d:B%d" % (first, last))
    add_name("TYPO_USE", sh.title, "C%d:C%d" % (first, last))
    add_name("TYPO_BED", sh.title, "D%d:D%d" % (first, last))
    add_name("TYPO_UNITS", sh.title, "E%d:E%d" % (first, last))
    add_name("TYPO_CARPET", sh.title, "F%d:F%d" % (first, last))
    add_name("TYPO_FLOORS", sh.title, "G%d:G%d" % (first, last))
    add_name("TYPO_OCC", sh.title, "H%d:H%d" % (first, last))
    add_name("TYPO_FLOORCAT", sh.title, "I%d:I%d" % (first, last))
    sh.cell("I%d" % hdr, "Floor category (ventilation)", "hdr")
    sh.ws.column_dimensions["I"].width = 24
    sh.typo_first, sh.typo_last = first, last

    sh.kv("Total dwelling units (residential typologies)", '=SUMIFS(TYPO_UNITS,TYPO_USE,"Residential")', "calc", FMT_INT, name="Num_DU")
    # helper column J for units x occupants
    for r in range(first, last + 1):
        sh.cell("J%d" % r, '=IF(ISNUMBER(H%d),E%d*H%d,0)' % (r, r, r), "calc", "#,##0;-#,##0;", align="center")
    sh.cell("J%d" % hdr, "Occupants (units x per unit)", "hdr")
    sh.ws.column_dimensions["J"].width = 16
    add_name("TYPO_OCC_TOT", sh.title, "J%d:J%d" % (first, last))
    sh.kv("Residential occupants (permanent)", "=SUM(TYPO_OCC_TOT)", "calc", FMT_INT, name="Occ_Res")
    sh.kv("Commercial full-time-equivalent (FTE) occupants – male", None, "in", FMT_NUM, key="fte_m", name="FTE_M",
          note="FTE = a regular occupant spending 8 h/day. Part-time = hours per day / 8. Mixed-use projects only.")
    sh.kv("Commercial full-time-equivalent (FTE) occupants – female", None, "in", FMT_NUM, key="fte_f", name="FTE_F")
    sh.kv("Commercial FTE occupants – total", "=N(FTE_M)+N(FTE_F)", "calc", FMT_NUM, name="Occ_Com")
    sh.kv("Total occupants", "=Occ_Res+Occ_Com", "res", FMT_INT, name="Occ_Total")

    # ---------------- 4. Site surface schedule ----------------
    sh.section("4. Site surface schedule (roof, landscape, hardscape)")
    sh.text(["Break the whole site into surface types. This one table feeds SD CR1 (vegetation), SD CR2 (heat island), WC CR2/CR3 (landscape), WC MR2/CR6 (runoff) and the tree/roof checks. "
             "Roofs include podium and covered surface parking that are exposed to the sky. Use 'Other' rows with your own runoff coefficient where the guide table has no match."])
    hdr2 = sh.header(["Description (for example 'Central lawn')", "Surface type", "Area (m2)", "Own runoff coefficient (Other rows)", "Coefficient used", "Category", "Runoff area (area x coefficient)"])
    f2 = sh.r
    for i in range(N_SURF):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in")
        sh.cell("D%d" % r, None, "in", FMT_AREA, align="center")
        sh.cell("E%d" % r, None, "in", "0.00", align="center")
        sh.cell("F%d" % r, '=IF(C%d="","",IF(ISNUMBER(E%d),E%d,IFERROR(INDEX(SURF_COEF,MATCH(C%d,SURF_TYPE,0)),"")))' % (r, r, r, r), "calc", "0.00", align="center")
        sh.cell("G%d" % r, '=IF(C%d="","",IFERROR(INDEX(SURF_CAT,MATCH(C%d,SURF_TYPE,0)),""))' % (r, r), "calc")
        sh.cell("H%d" % r, '=IF(AND(ISNUMBER(D%d),ISNUMBER(F%d)),D%d*F%d,0)' % (r, r, r, r), "calc", "#,##0.00;-#,##0.00;", align="center")
        sh.r += 1
    l2 = sh.r - 1
    sh.dv_list("C%d:C%d" % (f2, l2), "SURF_TYPE")
    sh.ws.column_dimensions["C"].width = 40
    add_name("SF_DESC", sh.title, "B%d:B%d" % (f2, l2))
    add_name("SF_TYPE", sh.title, "C%d:C%d" % (f2, l2))
    add_name("SF_AREA", sh.title, "D%d:D%d" % (f2, l2))
    add_name("SF_COEF", sh.title, "F%d:F%d" % (f2, l2))
    add_name("SF_CAT", sh.title, "G%d:G%d" % (f2, l2))
    add_name("SF_RUNOFF", sh.title, "H%d:H%d" % (f2, l2))
    REG["surf_rows"] = (f2, l2)

    sh.sub("4.1 Totals by category")
    sh.kv("Roof (cemented / tiled / other roof)", '=SUMIFS(SF_AREA,SF_CAT,"Roof")', "calc", FMT_AREA, name="Sum_Roof")
    sh.kv("Green roof / podium garden", '=SUMIFS(SF_AREA,SF_CAT,"Green roof")', "calc", FMT_AREA, name="Sum_GreenRoof")
    sh.kv("Ground softscape – turf", '=SUMIFS(SF_AREA,SF_CAT,"Ground softscape - turf")', "calc", FMT_AREA, name="Sum_Turf")
    sh.kv("Ground softscape – other vegetation", '=SUMIFS(SF_AREA,SF_CAT,"Ground softscape - other")', "calc", FMT_AREA, name="Sum_Veg")
    sh.kv("Hardscape (paving, roads, open-grid pavers)", '=SUMIFS(SF_AREA,SF_CAT,"Hardscape")', "calc", FMT_AREA, name="Sum_Hard")
    sh.kv("Water bodies", '=SUMIFS(SF_AREA,SF_CAT,"Water")', "calc", FMT_AREA, name="Sum_Water")
    sh.kv("Total of surface schedule", "=SUM(SF_AREA)", "calc", FMT_AREA, name="Sum_Surface")
    sh.kv("Difference from site area", '=IF(N(Site_Area)>0,Sum_Surface-Site_Area,"")', "calc", FMT_AREA, name="Surf_Diff",
          note="Roofs normally cover the building footprint, so the schedule should add up to the site area. A large difference means an area is missing or counted twice.")
    sh.kv("Reconciliation", '=IF(NOT(ISNUMBER(Surf_Diff)),"Enter data",IF(ABS(Surf_Diff)<=0.01*Site_Area,"Meets (within 1%)","Check – schedule differs from site area by more than 1%"))', "calc", name="Surf_Check")
    sh.cf_status("C%d" % (sh.r - 1))

    sh.sub("4.2 Roof and landscape quantities used across credits")
    sh.kv("Roof area excluded (equipment platforms, solar PV / SWH, skylights, pool, driveways, play areas)", None, "in", FMT_AREA, name="Roof_Excl",
          note="SD CR2 note: these are not part of the 'exposed roof area'.")
    sh.kv("Exposed roof area (for heat island)", "=MAX(0,Sum_Roof+Sum_GreenRoof-N(Roof_Excl))", "calc", FMT_AREA, name="Roof_Exposed")
    sh.kv("Vertical greenery (area counted as site-area equivalent)", None, "in", FMT_AREA, name="Veg_Vertical",
          note="Allowed under SD CR1 Case B. Creepers on built structures are not counted (1st Addendum).")
    sh.kv("Natural features retained that count as natural topography (rock outcrop, natural water body)", None, "in", FMT_AREA, name="Natural_Feat",
          note="Not counted in the surface table above. Swimming pools, jogging tracks, open-air theatres, parking and grass pavers do not count.")
    sh.kv("Vegetation on ground (for SD CR1 Case A)", "=Sum_Turf+Sum_Veg+N(Natural_Feat)", "calc", FMT_AREA, name="Veg_Ground")
    sh.kv("Vegetation on ground + built structures (for SD CR1 Case B)", "=Veg_Ground+Sum_GreenRoof+N(Veg_Vertical)", "calc", FMT_AREA, name="Veg_Total")
    sh.kv("Landscaped area for water credits (ground + built vegetation, excluding potted plants)", "=Veg_Total", "calc", FMT_AREA, name="Landscape_Area")
    sh.freeze("A4")
    return sh
