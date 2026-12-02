"""NB V4 stage 2: Project Inputs, Space Register, Material Master."""
import lib
from lib import *

N_OCC = 15
N_SURF = 60
N_SPACE = 600
N_PROD = 80
N_BOQ = 150
N_BLD = 10


def build_inputs():
    sh = S("Project Inputs", tab="FFC000", widths={"A": 2, "B": 46, "C": 18, "D": 16, "E": 14, "F": 14, "G": 14, "H": 14, "I": 44, "J": 14, "K": 16, "L": 16})
    sh.head("Project Inputs – enter once, every credit tab reads from here",
            "Yellow = enter data, blue = calculated. Areas in m2 unless stated. Cells carry names (for example Site_Area) that the credit tabs use, so please do not move rows. "
            "If you need more rows in a table, insert them inside the table, not below it, so the ranges grow with it.")

    sh.section("1. Project identification")
    sh.kv("Project name", None, "in", key="proj_name", name="Proj_Name", span=4)
    sh.kv("IGBC registration ID", None, "in", name="Proj_RegID", span=4)
    sh.kv("Developer / owner", None, "in", name="Proj_Developer", span=4)
    sh.kv("Rating system and version", "IGBC Green New Buildings Rating System, Version 4.0 (November 2025)", "calc", span=4)
    ca = sh.kv("Project city", None, "in", dv="CITY_LIST", key="city", name="Proj_City",
               note="Pick the nearest city. Choose 'Other' and fill the zone override below if your city is missing.")
    sh.kv("Climate zone from city list", '=IFERROR(INDEX(CITY_ZONE,MATCH(%s,CITY_LIST,0)),"")' % ca, "calc", name="Climate_Auto")
    sh.kv("Climate zone override (optional)", None, "in", dv='"Composite,Hot-Dry,Warm-Humid,Temperate,Cold"', key="zone_override", name="Climate_Override")
    sh.kv("Climate zone used", '=IF(Climate_Override<>"",Climate_Override,Climate_Auto)', "res", name="Climate_Zone",
          note="Used for the ECSBC 2024 prescriptive envelope values on Guideline Values.")
    sh.kv("Project latitude (degrees north)", None, "in", FMT_NUM, key="lat", name="Proj_Lat", note="Needed to choose the north-facing SHGC limit (15 degrees N).")
    sh.kv("Latitude at or above 15 degrees N?", '=IF(ISNUMBER(Proj_Lat),IF(Proj_Lat>=GV_EE_LAT,"Yes","No"),"")', "calc", name="Lat_Hi")
    sh.kv("Submission stage", "Precertification", "in", dv="L_Stage", name="Proj_Stage", key="stage")

    sh.section("2. Project classification (these switches change thresholds, point tables and maximum points)")
    sh.kv("Occupancy type", "Owner-occupied", "in", dv="L_Occupancy", name="Occ_Type", key="occ_type",
          note="Owner-occupied: at least 50% of built-up area is occupied by the owner. Tenant-occupied: at least 50% by tenants.")
    sh.kv("Share of built-up area occupied by the owner", None, "in", FMT_PCT, name="Owner_Share", key="owner_share")
    sh.kv("Occupancy check", '=IF(NOT(ISNUMBER(Owner_Share)),"Enter data",IF(AND(Occ_Type="Owner-occupied",Owner_Share>=GV_OCC_SHARE),"Meets",IF(AND(Occ_Type="Tenant-occupied",Owner_Share<GV_OCC_SHARE),"Meets","Check – the type chosen does not match the owner share")))',
          "calc", name="Occ_Check")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Building type", "New building", "in", dv="L_BldType", name="Bld_Type", key="bld_type", note="Major renovation changes the EE CR2 tables and BMR CR1 (material reuse).")
    sh.kv("Air-conditioning", "Air-conditioned", "in", dv="L_CondType", name="Cond_Type", key="cond_type",
          note="Non-air-conditioned: AC allowed only for critical areas up to 10% of regularly occupied area.")
    sh.kv("Building typology for the envelope table", "Other / all building types", "in", dv="L_Typology", name="Typology", key="typology",
          note="Used for the wall U-value rows for no-star hotel, business and school buildings under 10,000 m2 above-grade area.")
    sh.kv("Tenant-occupied: high-side AC and equipment commissioning in developer's scope?", "Yes", "in", dv="L_YesNo", name="Dev_Scope_Cx",
          note="If No, EE CR4 cannot be attempted by a tenant-occupied building.")
    sh.kv("IEQ CR5 / CR6 assessment basis for multi-building projects", "Each building independently (lowest building)", "in", dv='"Each building independently (lowest building),Whole project (aggregate)"', name="IEQ_Basis", span=3,
          note="V4.0 says each building is assessed independently; the default scores the project on its weakest building.")
    sh.kv("Is tenant-occupied (1/0)", '=IF(Occ_Type="Tenant-occupied",1,0)', "calc", "0", name="Is_Tenant")
    sh.kv("Is major renovation (1/0)", '=IF(Bld_Type="Major renovation",1,0)', "calc", "0", name="Is_Reno")
    sh.kv("Is air-conditioned (1/0)", '=IF(Cond_Type="Air-conditioned",1,0)', "calc", "0", name="Is_AC")

    sh.section("3. Area statement")
    sh.kv("Total site area", None, "in", FMT_AREA, key="site_area", name="Site_Area", note="Use the same site area in every credit.")
    sh.kv("Total built-up area (BUA)", None, "in", FMT_AREA, key="bua", name="BUA_Total")
    sh.kv("Air-conditioned built-up area", None, "in", FMT_AREA, key="bua_ac", name="BUA_AC")
    sh.kv("Non-air-conditioned built-up area", '=MAX(0,N(BUA_Total)-N(BUA_AC))', "calc", FMT_AREA, name="BUA_NonAC")
    sh.kv("Above-grade area (AGA)", None, "in", FMT_AREA, name="AGA", note="Decides the under-10,000 m2 wall rows for hotel, business and school.")
    sh.kv("Regularly occupied area (carpet) – project total", None, "in", FMT_AREA, name="RO_Area_Input",
          note="Overridden by the Space Register total once that sheet is filled.")
    sh.kv("Building footprint", None, "in", FMT_AREA, name="Footprint")
    sh.kv("Highest block – floors above ground", None, "in", FMT_INT, name="Max_Floors")
    sh.kv("Basement and podium parking area", None, "in", FMT_AREA, name="Area_Basement_Park")

    sh.sub("3.1 Parking")
    sh.kv("Four-wheeler parking spaces – regular (non-visitor)", None, "in", FMT_INT, key="p4w", name="Park_4W")
    sh.kv("Two-wheeler parking spaces – regular (non-visitor)", None, "in", FMT_INT, key="p2w", name="Park_2W")
    sh.kv("Visitor parking spaces – four-wheeler", None, "in", FMT_INT, name="Park_V4W", note="Excluded from the EV percentage (SSP CR2).")
    sh.kv("Visitor parking spaces – two-wheeler", None, "in", FMT_INT, name="Park_V2W")
    sh.kv("Total parking spaces", "=N(Park_4W)+N(Park_2W)+N(Park_V4W)+N(Park_V2W)", "calc", FMT_INT, name="Park_Total")
    sh.kv("Parking capacity for EV percentage (2W + 4W, excluding visitors)", "=N(Park_4W)+N(Park_2W)", "calc", FMT_INT, name="Park_EVBase")

    sh.sub("3.2 Buildings on the project (each building is assessed independently for EE MR2 / CR2, IEQ MR1, CR5 and CR6)")
    sh.text(["List every building or tower, including a common basement if it is modelled separately. Names entered here appear in the drop-downs of the Space Register and the energy tab. A single-building project fills one row."], bullet=False, italic=True)
    hb = sh.header(["Building / tower name", "Primary use", "Built-up area (m2)", "Air-conditioned area (m2)", "Floors above ground", "Remarks"])
    fb = sh.r
    for i in range(N_BLD):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in")
        sh.cell("D%d" % r, None, "in", FMT_AREA, align="center")
        sh.cell("E%d" % r, None, "in", FMT_AREA, align="center")
        sh.cell("F%d" % r, None, "in", FMT_INT, align="center")
        sh.ws.merge_cells("G%d:H%d" % (r, r))
        sh.cell("G%d" % r, None, "in")
        sh.r += 1
    lb = sh.r - 1
    sh.dv_list("C%d:C%d" % (fb, lb), "L_UseCat")
    for nm, col in (("BLD_NAME", "B"), ("BLD_BUA", "D"), ("BLD_AC", "E"), ("BLD_FLOORS", "F")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, fb, col, lb))
    sh.kv("Number of buildings / towers", '=MAX(1,COUNTA(BLD_NAME))', "calc", FMT_INT, name="Num_Bldg")
    sh.kv("Building list against area statement", '=IF(COUNTA(BLD_NAME)=0,"Enter data",IF(ABS(SUM(BLD_BUA)-N(BUA_Total))<=0.01*MAX(N(BUA_Total),1),"Meets (BUA matches)","Check – building BUAs do not add up to total BUA"))', "calc", name="BLD_Check")
    sh.cf_status("C%d" % (sh.r - 1))

    # ---------------- Occupancy / FTE ----------------
    sh.section("4. Occupancy – full-time-equivalent (FTE) occupants")
    sh.text(["One row per occupant group (for example 'Office floors 1-8', 'Retail', 'Service apartments'). FTE = a regular occupant spending 8 hours a day; part-time FTE = hours per day divided by 8. "
             "Visitors are included in FTE. Default split is 50% male and 50% female. Showerhead use is 0.1 per FTE, or 1 per occupant where the space is hostel / residential-type."])
    hdr = sh.header(["Occupant group", "Use category", "Regular FTE occupants", "Visitor FTE", "Male share", "Residential-type showers?", "Total FTE", "Male FTE", "Female FTE",
                     "Shower uses per occupant", "FTE catered by on-site kitchen"], height=47)
    first = sh.r
    for i in range(N_OCC):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in")
        sh.cell("D%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("E%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("F%d" % r, None, "in", FMT_PCT, align="center")
        sh.cell("G%d" % r, None, "in", align="center")
        sh.cell("H%d" % r, "=N(D%d)+N(E%d)" % (r, r), "calc", "#,##0.00;-#,##0.00;", align="center")
        sh.cell("I%d" % r, "=H%d*IF(ISNUMBER(F%d),F%d,GV_MALE_SHARE)" % (r, r, r), "calc", "#,##0.00;-#,##0.00;", align="center")
        sh.cell("J%d" % r, "=H%d-I%d" % (r, r), "calc", "#,##0.00;-#,##0.00;", align="center")
        sh.cell("K%d" % r, '=IF(G%d="Yes",GV_WC_SHOWER_RES,INDEX(FX_USE_M,7))' % r, "calc", "0.0", align="center")
        sh.cell("L%d" % r, None, "in", FMT_NUM, align="center")
        sh.r += 1
    last = sh.r - 1
    sh.dv_list("C%d:C%d" % (first, last), "L_UseCat")
    sh.dv_list("G%d:G%d" % (first, last), "L_YesNo")
    for nm, col in (("OCC_USE", "C"), ("OCC_REG", "D"), ("OCC_VIS", "E"), ("OCC_TOT", "H"), ("OCC_M", "I"), ("OCC_F", "J"), ("OCC_SH", "K"), ("OCC_KIT", "L")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, first, col, last))
    sh.kv("Total FTE occupants (including visitors)", "=SUM(OCC_TOT)", "res", FMT_NUM, name="FTE_Total")
    sh.kv("Male FTE", "=SUM(OCC_M)", "calc", FMT_NUM, name="FTE_M")
    sh.kv("Female FTE", "=SUM(OCC_F)", "calc", FMT_NUM, name="FTE_F")
    sh.kv("FTE catered by an on-site kitchen (hotels, restaurants, food courts)", "=SUM(OCC_KIT)", "calc", FMT_NUM, name="FTE_Kitchen")
    sh.kv("Hostel / residential-type FTE (shower use 1 per occupant)", '=SUMIFS(OCC_TOT,OCC_SH,GV_WC_SHOWER_RES)', "calc", FMT_NUM, name="FTE_ResShower")
    sh.ws.column_dimensions["J"].width = 14

    # ---------------- Surface schedule ----------------
    sh.section("5. Site surface schedule (roof, landscape, hardscape)")
    sh.text(["Break the whole site into surface types. This table feeds SSP CR3 (vegetation), SSP CR4 (heat island), WC MR1/CR2 (run-off) and WC CR4 (landscape). "
             "Roofs include podium and covered surface parking exposed to the sky. Use 'Other' rows with your own run-off coefficient where the guide table has no match."])
    sh.header(["Description (for example 'Central lawn')", "Surface type", "Area (m2)", "Own run-off coefficient (Other rows)", "Coefficient used", "Category", "Run-off area (area x coefficient)"], height=47)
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
    for nm, col in (("SF_DESC", "B"), ("SF_TYPE", "C"), ("SF_AREA", "D"), ("SF_COEF", "F"), ("SF_CAT", "G"), ("SF_RUNOFF", "H")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, f2, col, l2))
    REG["surf_rows"] = (f2, l2)

    sh.sub("5.1 Totals by category")
    sh.kv("Roof (cemented / tiled / other roof)", '=SUMIFS(SF_AREA,SF_CAT,"Roof")', "calc", FMT_AREA, name="Sum_Roof")
    sh.kv("Green roof / podium garden", '=SUMIFS(SF_AREA,SF_CAT,"Green roof")', "calc", FMT_AREA, name="Sum_GreenRoof")
    sh.kv("Ground softscape – turf", '=SUMIFS(SF_AREA,SF_CAT,"Ground softscape - turf")', "calc", FMT_AREA, name="Sum_Turf")
    sh.kv("Ground softscape – other vegetation", '=SUMIFS(SF_AREA,SF_CAT,"Ground softscape - other")', "calc", FMT_AREA, name="Sum_Veg")
    sh.kv("Hardscape (paving, roads, open-grid pavers)", '=SUMIFS(SF_AREA,SF_CAT,"Hardscape")', "calc", FMT_AREA, name="Sum_Hard")
    sh.kv("Water bodies", '=SUMIFS(SF_AREA,SF_CAT,"Water")', "calc", FMT_AREA, name="Sum_Water")
    sh.kv("Total of surface schedule", "=SUM(SF_AREA)", "calc", FMT_AREA, name="Sum_Surface")
    sh.kv("Difference from site area", '=IF(N(Site_Area)>0,Sum_Surface-Site_Area,"")', "calc", FMT_AREA, name="Surf_Diff",
          note="Roofs normally cover the building footprint, so the schedule should add up to the site area.")
    sh.kv("Reconciliation", '=IF(NOT(ISNUMBER(Surf_Diff)),"Enter data",IF(ABS(Surf_Diff)<=0.01*Site_Area,"Meets (within 1%)","Check – schedule differs from site area by more than 1%"))', "calc", name="Surf_Check")
    sh.cf_status("C%d" % (sh.r - 1))

    sh.sub("5.2 Quantities used across credits")
    sh.kv("Roof area excluded (equipment platforms, skylights, driveways, roads, play areas)", None, "in", FMT_AREA, name="Roof_Excl",
          note="Roof PV / SWH mounted in contact with the roof can be counted as mitigation (SSP CR4), so do not exclude them.")
    sh.kv("Exposed roof area (for heat island)", "=MAX(0,Sum_Roof+Sum_GreenRoof-N(Roof_Excl))", "calc", FMT_AREA, name="Roof_Exposed")
    sh.kv("Non-roof hardscape in service areas (DG, transformer, STP) – excluded", None, "in", FMT_AREA, name="Hard_Service")
    sh.kv("Exposed non-roof impervious area (for heat island)", "=MAX(0,Sum_Hard-N(Hard_Service))", "calc", FMT_AREA, name="NonRoof_Exposed")
    sh.kv("Vertical greenery (native evergreen climbers / creepers)", None, "in", FMT_AREA, name="Veg_Vertical",
          note="Allowed under SSP CR3 Case B. Grass pavers, grass medians, jogging tracks, open-air theatres and playgrounds are not vegetation.")
    sh.kv("Existing landscape retained (not counted in SSP CR3 Case B)", None, "in", FMT_AREA, name="Veg_Existing")
    sh.kv("Turf that is native / drought-tolerant and may count in SSP CR3 Option 1 (usually nil)", None, "in", FMT_AREA, name="Turf_Native",
          note="Turf is excluded from SSP CR3 Option 1 by default because the option counts native, adaptive or drought-tolerant planting only.")
    sh.kv("Vegetation on ground + built structures (SSP CR3 Case B)", "=MAX(0,MIN(Sum_Turf,N(Turf_Native))+Sum_Veg+Sum_GreenRoof+N(Veg_Vertical)-N(Veg_Existing))", "calc", FMT_AREA, name="Veg_Total")
    sh.kv("Landscaped area for water credits (WC CR4)", "=Sum_Turf+Sum_Veg+Sum_GreenRoof+N(Veg_Vertical)", "calc", FMT_AREA, name="Landscape_Area")
    sh.freeze("A4")
    return sh


def space_register():
    sh = S("Space Register", tab="C55A11", widths={"A": 2, "B": 18, "C": 10, "D": 26, "E": 20, "F": 12, "G": 11, "H": 13, "I": 16, "J": 12, "K": 11, "L": 12, "M": 11,
                                                   "N": 12, "O": 10, "P": 10, "Q": 11, "R": 10, "S": 11, "T": 12}, standard=False)
    sh.span_end = "T"
    sh.cpl = 210
    sh.head("Space Register – one row per space (or per typical space x number of identical spaces)",
            "Feeds IEQ MR1 (ventilation), CR3 (monitoring), CR5 (daylight and sensors) and CR6 (views). Blank rows are ignored. Areas in m2. "
            "Use 'Number of identical spaces' for typical floors (for example one row for a typical office floor x 18). "
            "UDI share = share of the space area with 100-2000 lux for at least 90% of potential daylight hours, from your simulation.")
    sumstart = sh.r
    sh.r += 38
    sh.header(["Building / tower", "Floor", "Space name", "Space use", "Area of one space", "Number of identical spaces", "Total area", "Ventilation mode",
               "Openable area of one space", "Required openable share", "Natural vent. compliant?", "UDI share of space (%)", "Daylit area", "Vision glazing view?",
               "Daylight sensor?", "Fresh air operational?", "IAQ monitored?", "Thermal monitored?", "UDI share used (typed or imported)"], height=62)
    first = sh.r
    for i in range(N_SPACE):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in")
        sh.cell("D%d" % r, None, "in")
        sh.cell("E%d" % r, None, "in")
        sh.cell("F%d" % r, None, "in", FMT_AREA, align="center")
        sh.cell("G%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("H%d" % r, '=IF(ISNUMBER(F%d),F%d*IF(N(G%d)>0,G%d,1),0)' % (r, r, r, r), "calc", "#,##0.00;-#,##0.00;", align="center")
        sh.cell("I%d" % r, None, "in")
        sh.cell("J%d" % r, None, "in", FMT_AREA, align="center")
        sh.cell("K%d" % r, '=IF(AND(I%d="Natural",ISNUMBER(F%d)),IF(F%d<GV_IEQ1_NV_CUT,GV_IEQ1_NV_SMALL,GV_IEQ1_NV_LARGE),"")' % (r, r, r), "calc", FMT_PCT, align="center")
        sh.cell("L%d" % r, '=IF(OR(I%d<>"Natural",E%d<>"Regularly occupied"),"",IF(AND(ISNUMBER(J%d),ISNUMBER(F%d),F%d>0),IF(J%d/F%d>=K%d,"Yes","No"),"Enter data"))' % (r, r, r, r, r, r, r, r), "calc", align="center")
        sh.cell("M%d" % r, None, "in", FMT_PCT, align="center")
        sh.cell("N%d" % r, '=IF(ISNUMBER(T%d),H%d*MIN(1,T%d),0)' % (r, r, r), "calc", "#,##0.00;-#,##0.00;", align="center")
        sh.cell("T%d" % r, '=IF(ISNUMBER(M%d),M%d,IF(D%d="","",IFERROR(INDEX(IMP_DSH,MATCH(B%d&"|"&D%d,IMP_DKEY,0)),"")))' % (r, r, r, r, r), "calc", FMT_PCT, align="center")
        for col in "OPQRS":
            sh.cell("%s%d" % (col, r), None, "in", align="center")
        sh.r += 1
    last = sh.r - 1
    sh.dv_list("B%d:B%d" % (first, last), "BLD_NAME")
    sh.dv_list("E%d:E%d" % (first, last), "L_SpaceUse")
    sh.dv_list("I%d:I%d" % (first, last), "L_VentMode")
    sh.dv_list("O%d:S%d" % (first, last), "L_YesNo")
    sh.dv_num("M%d:M%d" % (first, last), 0, 1)
    for nm, col in (("SR_BLD", "B"), ("SR_NAME", "D"), ("SR_USE", "E"), ("SR_AREA", "H"), ("SR_MODE", "I"), ("SR_NVOK", "L"), ("SR_UDI", "N"), ("SR_VIEW", "O"),
                    ("SR_SENS", "P"), ("SR_FRESH", "Q"), ("SR_IAQ", "R"), ("SR_TH", "S")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, first, col, last))
    REG["space_rows"] = (first, last)
    save = sh.r
    sh.r = sumstart
    sh.section("Summary used by the IEQ credit tabs – whole project")
    ro = '"Regularly occupied"'
    sh.kv("Regularly occupied area – register total", '=SUMIFS(SR_AREA,SR_USE,%s)' % ro, "calc", FMT_AREA, name="SR_RO_Area")
    sh.kv("Regularly occupied area used (register, or Project Inputs if register is empty)", '=IF(SR_RO_Area>0,SR_RO_Area,N(RO_Area_Input))', "res", FMT_AREA, name="RO_Area")
    sh.kv("Mechanically ventilated regularly occupied area", '=SUMIFS(SR_AREA,SR_USE,%s,SR_MODE,"Mechanical (AC)")' % ro, "calc", FMT_AREA, name="SR_MV_Area")
    sh.kv("Naturally ventilated regularly occupied area", '=SUMIFS(SR_AREA,SR_USE,%s,SR_MODE,"Natural")' % ro, "calc", FMT_AREA, name="SR_NV_Area")
    sh.kv("Naturally ventilated area meeting the openable-area limit", '=SUMIFS(SR_AREA,SR_USE,%s,SR_NVOK,"Yes")' % ro, "calc", FMT_AREA, name="SR_NVOK_Area")
    sh.kv("Daylit area meeting UDI 100-2000 lux (regularly occupied)", '=SUMIFS(SR_UDI,SR_USE,%s)' % ro, "calc", FMT_AREA, name="SR_UDI_Area")
    sh.kv("Area with direct view to vision glazing (regularly occupied)", '=SUMIFS(SR_AREA,SR_USE,%s,SR_VIEW,"Yes")' % ro, "calc", FMT_AREA, name="SR_View_Area")
    sh.kv("Area with daylight sensors (regularly occupied)", '=SUMIFS(SR_AREA,SR_USE,%s,SR_SENS,"Yes")' % ro, "calc", FMT_AREA, name="SR_Sens_Area")
    sh.kv("Area with fresh air installed and operational (mechanical)", '=SUMIFS(SR_AREA,SR_USE,%s,SR_MODE,"Mechanical (AC)",SR_FRESH,"Yes")' % ro, "calc", FMT_AREA, name="SR_Fresh_Area")
    sh.kv("Area with IAQ monitored (regularly occupied)", '=SUMIFS(SR_AREA,SR_USE,%s,SR_IAQ,"Yes")' % ro, "calc", FMT_AREA, name="SR_IAQ_Area")
    sh.kv("Area with temperature and humidity monitored (regularly occupied)", '=SUMIFS(SR_AREA,SR_USE,%s,SR_TH,"Yes")' % ro, "calc", FMT_AREA, name="SR_TH_Area")
    sh.kv("Register area compared with project total", '=IF(AND(SR_RO_Area>0,N(RO_Area_Input)>0),IF(ABS(SR_RO_Area-RO_Area_Input)<=0.02*RO_Area_Input,"Meets (within 2%)","Check – register differs from Project Inputs"),"N/A")', "calc", name="SR_Check")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Rows with area but no building name (multi-building projects)", '=IF(Num_Bldg>1,COUNTIFS(SR_AREA,">0",SR_BLD,""),0)', "calc", "0", name="SR_NoBld")
    sh.section("Summary by building (each building is assessed independently)")
    sh.header(["Building", "Regularly occupied area", "Daylit share (UDI)", "View share", "Sensor share", "Fresh-air share (mechanical)", "Natural-vent. failures"], height=32)
    fp = sh.r
    for i in range(N_BLD):
        r = sh.r
        sh.cell("B%d" % r, '=IF(INDEX(BLD_NAME,%d)="","",INDEX(BLD_NAME,%d))' % (i + 1, i + 1), "calc")
        sh.cell("C%d" % r, '=IF(B%d="",0,SUMIFS(SR_AREA,SR_BLD,B%d,SR_USE,%s))' % (r, r, ro), "calc", "#,##0;-#,##0;", align="center")
        sh.cell("D%d" % r, '=IF(C%d>0,SUMIFS(SR_UDI,SR_BLD,B%d,SR_USE,%s)/C%d,"")' % (r, r, ro, r), "calc", FMT_PCT, align="center")
        sh.cell("E%d" % r, '=IF(C%d>0,SUMIFS(SR_AREA,SR_BLD,B%d,SR_USE,%s,SR_VIEW,"Yes")/C%d,"")' % (r, r, ro, r), "calc", FMT_PCT, align="center")
        sh.cell("F%d" % r, '=IF(C%d>0,SUMIFS(SR_AREA,SR_BLD,B%d,SR_USE,%s,SR_SENS,"Yes")/C%d,"")' % (r, r, ro, r), "calc", FMT_PCT, align="center")
        sh.cell("G%d" % r, '=IF(SUMIFS(SR_AREA,SR_BLD,B%d,SR_USE,%s,SR_MODE,"Mechanical (AC)")>0,SUMIFS(SR_AREA,SR_BLD,B%d,SR_USE,%s,SR_MODE,"Mechanical (AC)",SR_FRESH,"Yes")/SUMIFS(SR_AREA,SR_BLD,B%d,SR_USE,%s,SR_MODE,"Mechanical (AC)"),"")' % (r, ro, r, ro, r, ro), "calc", FMT_PCT, align="center")
        sh.cell("H%d" % r, '=IF(B%d="","",COUNTIFS(SR_BLD,B%d,SR_NVOK,"No"))' % (r, r), "calc", "0", align="center")
        sh.r += 1
    lp = sh.r - 1
    for nm, col in (("PB_NAME", "B"), ("PB_RO", "C"), ("PB_UDI", "D"), ("PB_VIEW", "E"), ("PB_SENS", "F"), ("PB_FRESH", "G")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, fp, col, lp))
    sh.kv("Buildings with regularly occupied area on the register", '=COUNTIF(PB_RO,">0")', "calc", "0", name="PB_N")
    for nm, src, agg in (("PB_UDI_MIN", "PB_UDI", "SR_UDI_Area"), ("PB_VIEW_MIN", "PB_VIEW", "SR_View_Area"), ("PB_SENS_MIN", "PB_SENS", "SR_Sens_Area")):
        lab = {"PB_UDI_MIN": "Lowest building – daylit share", "PB_VIEW_MIN": "Lowest building – view share", "PB_SENS_MIN": "Lowest building – sensor share"}[nm]
        sh.kv(lab, '=IF(PB_N=0,IF(RO_Area>0,%s/RO_Area,""),_xlfn.MINIFS(%s,PB_RO,">0"))' % (agg, src), "res", FMT_PCT, name=nm)
    assert sh.r <= save, "summary block overflow %d > %d" % (sh.r, save)
    sh.r = save
    sh.freeze("E%d" % first)
    return sh


def material_master():
    sh = S("Material Master", tab="7F6000", widths={"A": 2, "B": 30, "C": 26, "D": 18, "E": 16, "F": 16, "G": 16, "H": 16, "I": 16, "J": 16, "K": 16, "L": 16}, standard=False)
    sh.span_end = "L"
    sh.cpl = 190
    sh.head("Material Master – certified green products (BMR CR1) and bill of quantities for embodied carbon (BMR CR2, ID CR2)",
            "Table 1 lists certified products. Table 2 lists the high-impact materials from the BOQ with quantity, mass and emission factors. "
            "Emission factors are not pre-filled. Either pick a confirmed factor from the Factor Library by ID, or type the factor and cite its source (GreenPro / ecolabel data, ISO 14067 or EN 15804 verified EPD, or a peer-reviewed source). The Factor check column flags anything unsourced or unconfirmed.")
    # ---------- Table 1
    sh.section("1. Certified green products (GreenPro or other Type 1 ecolabel)")
    sh.text(["Materials addressed in another credit (for example CRI Green Label carpet in IEQ CR2) cannot be counted here. Tenant-occupied: materials outside the developer's scope cannot be counted."])
    sh.header(["Product (make and model)", "Category", "Certification", "Certificate no. / validity", "Counted elsewhere?", "Qualifies?", "Counts toward BMR CR1?"], height=32)
    f = sh.r
    for i in range(N_PROD):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in")
        sh.cell("D%d" % r, None, "in", align="center")
        sh.cell("E%d" % r, None, "in")
        sh.cell("F%d" % r, "No", "in", align="center")
        sh.cell("G%d" % r, '=IF(B%d="","",IF(OR(D%d="GreenPro",D%d="Other Type 1 ecolabel"),"Yes","No"))' % (r, r, r), "calc", align="center")
        sh.cell("H%d" % r, '=IF(B%d="","",IF(AND(G%d="Yes",F%d<>"Yes"),1,0))' % (r, r, r), "calc", "0", align="center")
        sh.r += 1
    l = sh.r - 1
    sh.dv_list("C%d:C%d" % (f, l), "L_ProdCat")
    sh.dv_list("D%d:D%d" % (f, l), "L_Cert")
    sh.dv_list("F%d:F%d" % (f, l), "L_YesNo")
    add_name("PR_CAT", sh.title, "C%d:C%d" % (f, l))
    add_name("PR_OK", sh.title, "H%d:H%d" % (f, l))
    sh.blank()
    sh.kv("Qualifying products – Civil", '=SUMIFS(PR_OK,PR_CAT,"Civil")', "calc", "0", name="PR_Civil", col="C")
    sh.kv("Qualifying products – Electrical / mechanical systems and equipment", '=SUMIFS(PR_OK,PR_CAT,"Electrical / mechanical")', "calc", "0", name="PR_EM", col="C")
    sh.kv("Qualifying products – Other (plumbing fixtures, housekeeping chemicals, wood / furniture)", '=SUMIFS(PR_OK,PR_CAT,"Other (plumbing, housekeeping, wood / furniture)")', "calc", "0", name="PR_Other", col="C")

    # ---------- Table 2
    sh.section("2. Bill of quantities – embodied carbon (modules A1-A3 and A4 only)")
    sh.text(["Group each line under the building element it belongs to. 'Mass per unit' converts the BOQ unit into kg (for example kg per m3 of concrete) so transport (tonne-km) can be computed. "
             "A1-A3 emission factor is per BOQ unit. Transport emission factor is kg CO2e per tonne-km for the mode you use."])
    sh.header(["Material (BOQ line)", "Material class", "Building element", "Quantity", "BOQ unit", "Mass per unit (kg)", "A1-A3 factor (kg CO2e per unit)", "Transport distance (km)",
               "A4 factor (kg CO2e per t-km)", "A1-A3 (kg CO2e)", "A4 (kg CO2e)", "Source of factors"], height=62)
    f = sh.r
    for i in range(N_BOQ):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in")
        sh.cell("D%d" % r, None, "in")
        sh.cell("E%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("F%d" % r, None, "in", align="center")
        sh.cell("G%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("H%d" % r, None, "in", "#,##0.000", align="center")
        sh.cell("I%d" % r, None, "in", FMT_INT, align="center")
        sh.cell("J%d" % r, None, "in", "0.000", align="center")
        sh.cell("K%d" % r, "=N(E%d)*N(P%d)" % (r, r), "calc", "#,##0;-#,##0;", align="center")
        sh.cell("L%d" % r, "=N(E%d)*N(G%d)/1000*N(I%d)*N(Q%d)" % (r, r, r, r), "calc", "#,##0;-#,##0;", align="center")
        sh.cell("N%d" % r, None, "in")
        sh.cell("O%d" % r, None, "in")
        lk = 'IF(%s="","",IFERROR(IF(INDEX(FL_STAT,MATCH(%s,FL_ID,0))="Confirmed",INDEX(FL_VAL,MATCH(%s,FL_ID,0)),""),""))'
        sh.cell("P%d" % r, '=IF(ISNUMBER(H%d),H%d,%s)' % (r, r, lk % (("N%d" % r,) * 3)), "calc", "#,##0.000", align="center")
        sh.cell("Q%d" % r, '=IF(ISNUMBER(J%d),J%d,%s)' % (r, r, lk % (("O%d" % r,) * 3)), "calc", "0.000", align="center")
        st = 'IFERROR(INDEX(FL_STAT,MATCH(%s,FL_ID,0)),"not in library")'
        sh.cell("R%d" % r, ('=IF(B{r}="","",TRIM(IF(AND(ISNUMBER(H{r}),N{r}<>"")," Typed A1-A3 factor overrides the library;","")'
                            '&IF(AND(N{r}<>"",NOT(ISNUMBER(H{r}))),IF({sn}<>"Confirmed"," A1-A3 library factor "&{sn}&";",""),"")'
                            '&IF(AND(N{r}<>"",IFERROR(INDEX(FL_UNIT,MATCH(N{r},FL_ID,0)),"")<>F{r})," Library unit differs from BOQ unit;","")'
                            '&IF(AND(N{r}<>"",IFERROR(INDEX(FL_TYPE,MATCH(N{r},FL_ID,0)),"")<>"A1-A3 per BOQ unit")," A1-A3 ID points to a non-A1-A3 factor;","")'
                            '&IF(AND(O{r}<>"",NOT(ISNUMBER(J{r}))),IF({so}<>"Confirmed"," A4 library factor "&{so}&";",""),"")'
                            '&IF(AND(ISNUMBER(E{r}),NOT(ISNUMBER(P{r})))," No A1-A3 factor;","")'
                            '&IF(AND(ISNUMBER(E{r}),N(I{r})>0,NOT(ISNUMBER(Q{r})))," No A4 factor;","")'
                            '&IF(AND(ISNUMBER(E{r}),ISNUMBER(H{r}),M{r}="")," Typed factor has no source;","")))').format(r=r, sn=st % ("N%d" % r), so=st % ("O%d" % r)),
                "calc")
        sh.r += 1
    l = sh.r - 1
    sh.ws.column_dimensions["M"].width = 40
    # source column M
    for r in range(f, l + 1):
        sh.cell("M%d" % r, None, "in")
    sh.ws["M%d" % (f - 1)].value = "Source of factors"
    sh.ws["M%d" % (f - 1)].font = fnt(11, True)
    sh.ws["M%d" % (f - 1)].fill = F_HDR
    sh.ws["M%d" % (f - 1)].border = BORDER
    sh.ws["L%d" % (f - 1)].value = "A4 (kg CO2e)"
    sh.ws["K%d" % (f - 1)].value = "A1-A3 (kg CO2e)"
    for col, h, w in (("N", "Library ID – A1-A3 factor", 18), ("O", "Library ID – A4 factor", 18), ("P", "A1-A3 factor used", 14), ("Q", "A4 factor used", 12), ("R", "Factor check", 46)):
        c = sh.ws["%s%d" % (col, f - 1)]
        c.value = h
        c.font = fnt(11, True)
        c.fill = F_HDR
        c.border = BORDER
        c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
        sh.ws.column_dimensions[col].width = w
    sh.dv_list("N%d:O%d" % (f, l), "FL_ID")
    sh.ws["H%d" % (f - 1)].value = "A1-A3 factor typed (kg CO2e per unit) – or use a Library ID"
    sh.ws["J%d" % (f - 1)].value = "A4 factor typed (kg CO2e per t-km) – or use a Library ID"
    sh.dv_list("C%d:C%d" % (f, l), '"Steel,Concrete,Cement,Blocks / bricks,Glass,Aluminium,Gypsum,Metal (other),Wood,Tiles,Stone / marble,UPVC / plastics,Insulation,Metal cladding,Doors / frames / laminates,HVAC,Common lighting,Common plumbing,Other"')
    sh.dv_list("D%d:D%d" % (f, l), "L_LCAGroup")
    for nm, col in (("BQ_CLASS", "C"), ("BQ_ELEM", "D"), ("BQ_A13", "K"), ("BQ_A4", "L"), ("BQ_CHK", "R"), ("BQ_LIBID", "N")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, f, col, l))
    sh.blank()
    sh.kv("BOQ lines with a factor issue (see Factor check)", '=COUNTIF(BQ_CHK,"?*")-COUNTIF(BQ_CHK,"Typed A1-A3 factor overrides the library;")', "calc", "0", name="BQ_Issues", col="C")
    sh.kv("Embodied carbon A1-A3 (kg CO2e)", "=SUM(BQ_A13)", "calc", FMT_INT, name="EC_A13", col="C")
    sh.kv("Embodied carbon A4 (kg CO2e)", "=SUM(BQ_A4)", "calc", FMT_INT, name="EC_A4", col="C")
    sh.kv("Embodied carbon A1-A4 (kg CO2e)", "=EC_A13+EC_A4", "calc", FMT_INT, name="EC_Total", col="C")
    sh.kv("Embodied carbon intensity (kg CO2e per m2 of built-up area)", '=IF(N(BUA_Total)>0,EC_Total/BUA_Total,"")', "res", FMT_NUM, name="EC_Intensity", col="C")
    sh.freeze("A4")
    return sh
