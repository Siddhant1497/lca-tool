"""Logistics Parks & Warehouses V1.0 stage 2: Project Inputs, Space Register."""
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
    sh.kv("Rating system and version", "IGBC Green Logistics Parks and Warehouses Rating System, Version 1.0", "calc", span=4)
    ca = sh.kv("Project city", None, "in", dv="CITY_LIST", key="city", name="Proj_City",
               note="Pick the nearest city. Choose 'Other' and fill the zone override below if your city is missing.")
    sh.kv("Climate zone from city list", '=IFERROR(INDEX(CITY_ZONE,MATCH(%s,CITY_LIST,0)),"")' % ca, "calc", name="Climate_Auto")
    sh.kv("Climate zone override (optional)", None, "in", dv='"Composite,Hot-Dry,Warm-Humid,Temperate,Cold"', key="zone_override", name="Climate_Override")
    sh.kv("Climate zone used", '=IF(Climate_Override<>"",Climate_Override,Climate_Auto)', "res", name="Climate_Zone",
          note="Cold climate changes the SHGC limit in EE MR2 / CR2 (Annexure I climate map).")
    sh.kv("Submission stage", "Precertification", "in", dv="L_Stage", name="Proj_Stage", key="stage")

    sh.section("2. Project classification (these switches change thresholds, point tables and maximum points)")
    sh.kv("Project category", "Warehouse (up to 3 warehouses)", "in", dv='"Logistics park (4 or more warehouses),Warehouse (up to 3 warehouses),Interior fit-out (tenant)"', name="WH_Category", span=3,
          note="Logistics parks and warehouses share one checklist; interior fit-outs have their own.")
    sh.kv("Occupancy (logistics parks and warehouses)", "Owner-occupied", "in", dv='"Owner-occupied,Tenant-occupied"', name="WH_Occ",
          note="Single tenant with a lease of 10 years or more, or built-to-suit with the developer's consent, may use owner-occupied.")
    sh.kv("New or existing", "New", "in", dv='"New,Existing"', name="WH_Type", note="New includes major renovation and projects operating for less than one year.")
    sh.kv("Daylighting assessment basis for multi-building projects", "Each building independently (lowest building)", "in", dv='"Each building independently (lowest building),Whole project (aggregate)"', name="IEQ_Basis", span=3,
          note="The guide asks each warehouse / building to meet the daylight criteria independently.")
    sh.kv("Scheme (1 owner, 2 tenant, 3 interior fit-out)", '=IF(LEFT(WH_Category,8)="Interior",3,IF(WH_Occ="Tenant-occupied",2,1))', "calc", "0", name="WH_Cat")
    sh.kv("Is existing (1/0)", '=IF(WH_Type="Existing",1,0)', "calc", "0", name="Is_Existing")
    sh.kv("Is tenant-occupied park / warehouse (1/0)", '=IF(WH_Cat=2,1,0)', "calc", "0", name="Is_Tenant")
    sh.kv("Is interior fit-out (1/0)", '=IF(WH_Cat=3,1,0)', "calc", "0", name="Is_FitOut")
    sh.kv("Checklist column used", '=CHOOSE(WH_Cat,"Owner-occupied","Tenant-occupied","Interior fit-out")&" – "&WH_Type', "res", name="WH_Column", span=3)

    sh.section("3. Area statement")
    sh.kv("Total site area", None, "in", FMT_AREA, key="site_area", name="Site_Area", note="Use the same site area in every credit.")
    sh.kv("Total built-up area (BUA)", None, "in", FMT_AREA, key="bua", name="BUA_Total")
    sh.kv("Air-conditioned built-up area", None, "in", FMT_AREA, key="bua_ac", name="BUA_AC")
    sh.kv("Non-air-conditioned built-up area", '=MAX(0,N(BUA_Total)-N(BUA_AC))', "calc", FMT_AREA, name="BUA_NonAC")
    sh.kv("Regularly occupied area (carpet) – project total", None, "in", FMT_AREA, name="RO_Area_Input",
          note="Overridden by the Space Register total once that sheet is filled.")
    sh.kv("Building footprint", None, "in", FMT_AREA, name="Footprint")
    sh.kv("Highest block – floors above ground", None, "in", FMT_INT, name="Max_Floors")
    sh.kv("Basement and podium parking area", None, "in", FMT_AREA, name="Area_Basement_Park")
    sh.kv("Share of BUA air-conditioned", '=IF(N(BUA_Total)>0,N(BUA_AC)/BUA_Total,"")', "calc", FMT_PCT, name="AC_Share",
          note="At least 10%: AC measures apply; at least 50%: simulation route and EE MR2 commissioning apply.")
    sh.kv("Warehousing (storage) area", None, "in", FMT_AREA, name="WH_Storage", note="For docking bays (PPD CR5).")
    sh.kv("Docking bays", None, "in", FMT_INT, name="WH_Docks")
    sh.kv("Dedicated service-vehicle parking spaces (trucks / trailers)", None, "in", FMT_INT, name="WH_SvcPark")
    sh.kv("Drivers to plan amenities for (service parking spaces + docking bays)", "=N(WH_SvcPark)+N(WH_Docks)", "calc", FMT_INT, name="WH_Drivers")
    sh.kv("Highest number of trucks / trailers serviced per day", None, "in", FMT_INT, name="WH_TrucksDay")

    sh.sub("3.1 Parking")
    sh.kv("Four-wheeler parking spaces – regular (non-visitor)", None, "in", FMT_INT, key="p4w", name="Park_4W")
    sh.kv("Two-wheeler parking spaces – regular (non-visitor)", None, "in", FMT_INT, key="p2w", name="Park_2W")
    sh.kv("Visitor parking spaces – four-wheeler", None, "in", FMT_INT, name="Park_V4W", note="Excluded from the e-charging base (PFO CR4).")
    sh.kv("Visitor parking spaces – two-wheeler", None, "in", FMT_INT, name="Park_V2W")
    sh.kv("Total parking spaces", "=N(Park_4W)+N(Park_2W)+N(Park_V4W)+N(Park_V2W)", "calc", FMT_INT, name="Park_Total")
    sh.kv("Parking capacity excluding visitors", "=N(Park_4W)+N(Park_2W)", "calc", FMT_INT, name="Park_EVBase")

    sh.sub("3.2 Buildings / blocks on the project")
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
    sh.text(["Break the whole site into surface types. This table feeds PPD CR1 (green cover), PPD CR2 (heat island), WC MR1 / CR1 (run-off) and the landscape-based water credits. "
             "Roofs include podium, covered parking, docking canopies, utility blocks and PV-covered roofs exposed to the sky. Use 'Other' rows with your own run-off coefficient where the guide table has no match."])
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
          note="Roofs covered with PV or solar water heaters are counted (PPD CR2 notes), so do not exclude them.")
    sh.kv("Exposed roof area (for heat island)", "=MAX(0,Sum_Roof+Sum_GreenRoof-N(Roof_Excl))", "calc", FMT_AREA, name="Roof_Exposed")
    sh.kv("Vertical landscaping on external walls (trees / shrubs; creepers excluded)", None, "in", FMT_AREA, name="Veg_Vertical")
    sh.kv("Natural features retained (exposed rock, water bodies)", None, "in", FMT_AREA, name="Nat_Features")
    sh.kv("Turf that is native / adaptive and counts as green cover (usually nil)", None, "in", FMT_AREA, name="Turf_Native",
          note="Turf, grass pavers and grass medians count as disturbed area for PPD CR1 Case A by default.")
    sh.kv("Natural topography and green cover (PPD CR1 Case A)", "=Sum_Veg+N(Veg_Vertical)+N(Nat_Features)+MIN(Sum_Turf,N(Turf_Native))", "calc", FMT_AREA, name="Green_Cover")
    sh.kv("Landscaped area (turf, planting, green roof, vertical)", "=Sum_Turf+Sum_Veg+Sum_GreenRoof+N(Veg_Vertical)", "calc", FMT_AREA, name="Landscape_Area")
    sh.kv("Landscaped share of site", '=IF(N(Site_Area)>0,Landscape_Area/Site_Area,"")', "calc", FMT_PCT, name="Landscape_Pct",
          note="PPD CR1 Cases B and C and WC CR3 need at least 10% of the site landscaped.")
    sh.freeze("A4")
    return sh


def space_register():
    sh = S("Space Register", tab="C55A11", widths={"A": 2, "B": 18, "C": 10, "D": 26, "E": 20, "F": 12, "G": 11, "H": 13, "I": 16, "J": 12, "K": 11, "L": 12, "M": 11,
                                                   "N": 12, "O": 10, "P": 10, "Q": 11, "R": 10, "S": 11, "T": 12}, standard=False)
    sh.span_end = "T"
    sh.cpl = 210
    sh.head("Space Register – one row per space (or per typical space x number of identical spaces)",
            "Feeds HWB MR2 (ventilation) and HWB CR2 (daylighting). Blank rows are ignored. Areas in m2. "
            "Use 'Number of identical spaces' for typical floors (for example one row for a typical office floor x 18). "
            "Daylit share = share of the space area at 110-2,200 lux on 21 September at 12 noon, clear sky, work plane (simulation), or the 9 am / 12 noon / 3 pm average on a 10-foot grid (measurement).")
    sumstart = sh.r
    sh.r += 38
    sh.header(["Building / tower", "Floor", "Space name", "Space use", "Area of one space", "Number of identical spaces", "Total area", "Ventilation mode",
               "Openable area of one space", "Required openable share", "Natural vent. compliant?", "Daylit share of space (110-2,200 lux)", "Daylit area", "Vision glazing view?",
               "Daylight sensor?", "Fresh air operational?", "IAQ monitored?", "Thermal monitored?", "Daylit share used (typed or imported)"], height=62)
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
    sh.section("Summary used by the HWB credit tabs – whole project")
    ro = '"Regularly occupied"'
    sh.kv("Regularly occupied area – register total", '=SUMIFS(SR_AREA,SR_USE,%s)' % ro, "calc", FMT_AREA, name="SR_RO_Area")
    sh.kv("Regularly occupied area used (register, or Project Inputs if register is empty)", '=IF(SR_RO_Area>0,SR_RO_Area,N(RO_Area_Input))', "res", FMT_AREA, name="RO_Area")
    sh.kv("Mechanically ventilated regularly occupied area", '=SUMIFS(SR_AREA,SR_USE,%s,SR_MODE,"Mechanical (AC)")' % ro, "calc", FMT_AREA, name="SR_MV_Area")
    sh.kv("Naturally ventilated regularly occupied area", '=SUMIFS(SR_AREA,SR_USE,%s,SR_MODE,"Natural")' % ro, "calc", FMT_AREA, name="SR_NV_Area")
    sh.kv("Naturally ventilated area meeting the openable-area limit", '=SUMIFS(SR_AREA,SR_USE,%s,SR_NVOK,"Yes")' % ro, "calc", FMT_AREA, name="SR_NVOK_Area")
    sh.kv("Daylit area, 110-2,200 lux (regularly occupied)", '=SUMIFS(SR_UDI,SR_USE,%s)' % ro, "calc", FMT_AREA, name="SR_UDI_Area")
    sh.kv("Area with direct view to vision glazing (regularly occupied)", '=SUMIFS(SR_AREA,SR_USE,%s,SR_VIEW,"Yes")' % ro, "calc", FMT_AREA, name="SR_View_Area")
    sh.kv("Area with daylight sensors (regularly occupied)", '=SUMIFS(SR_AREA,SR_USE,%s,SR_SENS,"Yes")' % ro, "calc", FMT_AREA, name="SR_Sens_Area")
    sh.kv("Area with fresh air installed and operational (mechanical)", '=SUMIFS(SR_AREA,SR_USE,%s,SR_MODE,"Mechanical (AC)",SR_FRESH,"Yes")' % ro, "calc", FMT_AREA, name="SR_Fresh_Area")
    sh.kv("Area with IAQ monitored (regularly occupied)", '=SUMIFS(SR_AREA,SR_USE,%s,SR_IAQ,"Yes")' % ro, "calc", FMT_AREA, name="SR_IAQ_Area")
    sh.kv("Area with temperature and humidity monitored (regularly occupied)", '=SUMIFS(SR_AREA,SR_USE,%s,SR_TH,"Yes")' % ro, "calc", FMT_AREA, name="SR_TH_Area")
    sh.kv("Register area compared with project total", '=IF(AND(SR_RO_Area>0,N(RO_Area_Input)>0),IF(ABS(SR_RO_Area-RO_Area_Input)<=0.02*RO_Area_Input,"Meets (within 2%)","Check – register differs from Project Inputs"),"N/A")', "calc", name="SR_Check")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Rows with area but no building name (multi-building projects)", '=IF(Num_Bldg>1,COUNTIFS(SR_AREA,">0",SR_BLD,""),0)', "calc", "0", name="SR_NoBld")
    sh.section("Summary by building (each building is assessed independently)")
    sh.header(["Building", "Regularly occupied area", "Daylit share", "View share", "Sensor share", "Fresh-air share (mechanical)", "Natural-vent. failures"], height=32)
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
