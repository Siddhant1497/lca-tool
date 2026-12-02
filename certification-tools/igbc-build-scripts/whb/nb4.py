"""LPW V1.0 stage 4: Park Facilities and Operations; Transport Efficiency credit tabs."""
from common import *
import lib
from lib import *
from whmax import mx, cap, na, stat

V = "[LPW V1.0]"


def pfo12():
    sh = new_credit("PFO CR1-2", "PFO Credits 1 and 2 – Certified Green Warehouses (4, existing tenant-occupied); Tenancy in Green Logistics Park or Warehouses (fit-outs: 3 existing / 5 new)", "", "PFO")
    requirement(sh, [
        "CR1 (existing tenant-occupied parks and warehouses only): Case A – built-up area of individual warehouses registered under the IGBC Green Warehouse (Interior Fit-out) rating: 30% = 1, 60% = 2; Case B – certified: 15% = 1, 30% = 2. " + V,
        "CR2 (interior fit-outs only): the tenant occupies a fit-out in a park or warehouse registered and / or certified under this rating system, with a tenancy of at least 3 years. " + V,
    ])
    sh.section("2. PFO CR1 – Certified Green Warehouses")
    sh.kv("Total built-up area of warehouses (m2)", "=BUA_Total", "in", FMT_AREA, name="PFO1_BUA")
    rg = sh.kv("BUA of warehouses registered under the fit-out rating (m2)", None, "in", FMT_AREA)
    ce = sh.kv("BUA of warehouses certified under the fit-out rating (m2)", None, "in", FMT_AREA)
    sh.kv("Registered share", '=IF(N(PFO1_BUA)>0,N(%s)/PFO1_BUA,"")' % rg, "res", FMT_PCT, name="PFO1_Reg")
    sh.kv("Certified share", '=IF(N(PFO1_BUA)>0,N(%s)/PFO1_BUA,"")' % ce, "res", FMT_PCT, name="PFO1_Cert")
    raw = "%s+%s" % (ladder_pts("PFO1_Reg", "LAD_PFO1_REG_T", "LAD_PFO1_REG_P"), ladder_pts("PFO1_Cert", "LAD_PFO1_CERT_T", "LAD_PFO1_CERT_P"))
    result(sh, "PFO_1", pts="=" + cap("PFO CR1", raw), maxpts=4, stat=stat("PFO CR1", "R_PFO_1_PTS>0", "OR(ISNUMBER(PFO1_Reg),ISNUMBER(PFO1_Cert))"), heading="Result – PFO CR1")
    sh.section("3. PFO CR2 – Tenancy in a Green Logistics Park or Warehouse")
    pk = sh.kv("Park / warehouse registered or certified under this rating system?", None, "in", dv="L_YesNo", name="PFO2_Reg")
    yr = sh.kv("Tenancy period (years)", None, "in", FMT_NUM, name="PFO2_Years")
    result(sh, "PFO_2", pts='=IF(AND(PFO2_Reg="Yes",N(PFO2_Years)>=GV_PFO2_YEARS),%s,0)' % mx("PFO CR2"), maxpts="3 existing / 5 new fit-outs",
           stat=stat("PFO CR2", "R_PFO_2_PTS>0", 'PFO2_Reg<>""'), heading="Result – PFO CR2")
    docs(sh, [("CR1: list of warehouses with BUA and IGBC registration / certification letters", "Both"),
              ("CR2: IGBC registration or certificate of the park / warehouse; lease agreement showing the tenancy period", "Both")], "4. Documents to submit")
    return sh


def pfo35():
    sh = new_credit("PFO CR3-5", "PFO Credits 3-5 – Security Facilities (2); Electric Vehicles and E-charging Stations (2; tenant 1); Warehouse Management System (existing 2 / new 1)", "", "PFO")
    requirement(sh, [
        "CR3: Case A – emergency and fire alarm, fence and fence lighting, control room with real-time surveillance and CCTV = 1; Case B – automated access control for vehicles (boom barriers, bollards, RFID, cloud apps) = 1. " + V,
        "CR4: Case A (owner-occupied and fit-outs) – electric vehicles for 100% of indoor material handling (hand-operated excluded) with ventilated charging = 1; Case B – electric vehicles for at least 5% of occupants (owner, fit-out) or 50% (tenant), with preferred parking and charging, or e-charging for at least 20% of combined 4W + 2W parking (excluding visitors) = 1. " + V,
        "CR5 (not tenant-occupied): Option 1 – WMS tracking order fulfilment, inventory, shipping and receiving, space, equipment, labour and picking (existing only) = 1; Option 2 – WMS integrated with ERP and TMS = 2 (existing, fit-outs) / 1 (new). " + V,
    ])
    sh.section("2. PFO CR3 – Security Facilities")
    a = sh.kv("Case A: alarms, fence lighting, control room with CCTV surveillance?", None, "in", dv="L_YesNo", name="PFO3_A")
    b = sh.kv("Case B: automated access control for vehicles?", None, "in", dv="L_YesNo", name="PFO3_B")
    result(sh, "PFO_3", pts='=IF(PFO3_A="Yes",1,0)+IF(PFO3_B="Yes",1,0)', maxpts=2, stat=stat("PFO CR3", "R_PFO_3_PTS>0", 'OR(PFO3_A<>"",PFO3_B<>"")'), heading="Result – PFO CR3")
    sh.section("3. PFO CR4 – Electric Vehicles and E-charging")
    sh.kv("Case A: share of indoor material handling by electric vehicles", None, "in", FMT_PCT, name="PFO4_MH")
    sh.kv("Case B Option 1: share of occupants served by EVs (excluding visitors)", None, "in", FMT_PCT, name="PFO4_EV")
    ch = sh.kv("Case B Option 2: parking spaces with e-charging", None, "in", FMT_INT)
    sh.kv("Case B Option 2: share of 4W + 2W parking excluding visitors", '=IF(N(Park_EVBase)>0,N(%s)/Park_EVBase,"")' % ch, "res", FMT_PCT, name="PFO4_Chg")
    sh.kv("Case A point", '=IF(AND(Is_Tenant=0,N(PFO4_MH)>=GV_PFO4_MH),1,0)', "calc", "0", name="PFO4_PA")
    sh.kv("Case B point", '=IF(OR(N(PFO4_EV)>=IF(Is_Tenant=1,GV_PFO4_EV_T,GV_PFO4_EV_O),N(PFO4_Chg)>=GV_PFO4_CHG),1,0)', "calc", "0", name="PFO4_PB")
    result(sh, "PFO_4", pts="=" + cap("PFO CR4", "PFO4_PA+PFO4_PB"), maxpts="2 (tenant 1)", stat=stat("PFO CR4", "R_PFO_4_PTS>0", "COUNT(PFO4_MH,PFO4_EV,PFO4_Chg)>0"), heading="Result – PFO CR4")
    sh.section("4. PFO CR5 – Warehouse Management System")
    w = sh.kv("WMS in place for the listed operations?", None, "in", dv="L_YesNo", name="PFO5_WMS")
    i = sh.kv("WMS integrated with ERP and TMS?", None, "in", dv="L_YesNo", name="PFO5_Int")
    raw = 'IF(PFO5_WMS<>"Yes",0,IF(PFO5_Int="Yes",IF(Is_Existing=1,2,1),IF(Is_Existing=1,1,0)))'
    result(sh, "PFO_5", pts="=" + cap("PFO CR5", raw), maxpts="existing 2 / new 1", stat=stat("PFO CR5", "R_PFO_5_PTS>0", 'PFO5_WMS<>""'), heading="Result – PFO CR5")
    docs(sh, [("CR3: security layout, CCTV and control room details, access control specifications; photographs", "Both"),
              ("CR4: EV fleet list for material handling and occupants; charging layout; parking statement", "Both"),
              ("CR5: WMS description with screenshots of each module; ERP / TMS integration details", "Both")], "5. Documents to submit")
    return sh


def pfo67():
    sh = new_credit("PFO CR6-7", "PFO Credits 6 and 7 – GHG Inventory and Mitigation (existing 3 / new 2); Green Education (2)", "", "PFO")
    requirement(sh, [
        "CR6 existing: Case A – GHG accounting to ISO 14064, the GHG Protocol (Corporate and Scope 3 standards) or a park-level Scope 1-3 study = 1; Case B – mitigation policy with short (3-5 years) and long-term (5-10 years) targets, emission-intensity reduction in the last year of 2.5% = 1 or 5% = 2, and an action plan for a further 5% reduction. " + V,
        "CR6 new: Case A – GHG accounting as above = 1; Case B – mitigation policy and an action plan for a 5% intensity reduction over the next year = 1. Scope 3 optional in the intensity metrics. " + V,
        "CR7 (2 points): sustainability committee; at least two of promotional material, permanent signage, two outreach programmes a year; green guidelines for occupants and tenants (Table 2) and green renovation guidelines for the facilities team. " + V,
    ])
    sh.section("2. PFO CR6 – GHG Inventory and Mitigation")
    sh.text(["Emission factors and activity data for the inventory come from the project's GHG study; this tab records the result only. Enter intensities in the same unit for both years (for example kg CO2e per tonne handled)."], bullet=False, italic=True)
    ac = sh.kv("Case A: GHG accounting completed (ISO 14064 / GHG Protocol / park-level Scope 1-3 study)?", None, "in", dv="L_YesNo", name="PFO6_Acct")
    po = sh.kv("Case B: mitigation policy with short and long-term targets?", None, "in", dv="L_YesNo", name="PFO6_Policy")
    ap = sh.kv("Case B: action plan for at least 5% intensity reduction over the next year?", None, "in", dv="L_YesNo", name="PFO6_Plan")
    i0 = sh.kv("Existing: emission intensity, previous year", None, "in", "#,##0.000")
    i1 = sh.kv("Existing: emission intensity, reporting year", None, "in", "#,##0.000")
    sh.kv("Existing: reduction in emission intensity", '=IF(N(%s)>0,1-N(%s)/%s,"")' % (i0, i1, i0), "res", FMT_PCT, name="PFO6_Red")
    pb = 'IF(AND(PFO6_Policy="Yes",PFO6_Plan="Yes"),IF(Is_Existing=1,%s,1),0)' % ladder_pts("PFO6_Red", "LAD_PFO6_T", "LAD_PFO6_P")
    result(sh, "PFO_6", pts="=" + cap("PFO CR6", 'IF(PFO6_Acct="Yes",1,0)+' + pb), maxpts="existing 3 / new 2",
           stat=stat("PFO CR6", "R_PFO_6_PTS>0", 'PFO6_Acct<>""'), heading="Result – PFO CR6")
    sh.section("3. PFO CR7 – Green Education")
    cm = sh.kv("Sustainability committee / team constituted?", None, "in", dv="L_YesNo", name="PFO7_Comm")
    f, l = yn(sh, ["Promotional materials and information on the organisation portal", "Permanent educational signage in common areas", "At least two outreach / educational programmes a year"], "Activity", opts="L_YesNo")
    sh.kv("Activities provided", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="PFO7_N")
    g1 = sh.kv("Green guidelines for occupants (tenant-occupied: guidelines on the fit-out rating for tenants)?", None, "in", dv="L_YesNo", name="PFO7_Guide")
    g2 = sh.kv("Green renovation guidelines for the facilities team?", None, "in", dv="L_YesNo", name="PFO7_Reno")
    result(sh, "PFO_7", pts='=IF(AND(PFO7_Comm="Yes",PFO7_N>=2,PFO7_Guide="Yes",PFO7_Reno="Yes"),2,0)', maxpts=2,
           stat=stat("PFO CR7", "R_PFO_7_PTS>0", 'PFO7_Comm<>""'), heading="Result – PFO CR7")
    docs(sh, [("CR6: GHG inventory report and verification statement (if any); mitigation policy; intensity calculation for both years; action plan", "Both"),
              ("CR7: committee constitution; copies of material and signage; programme records; green guidelines and renovation guidelines", "Both")], "4. Documents to submit")
    return sh


def te13():
    sh = new_credit("TE CR1-3", "TE Credits 1-3 – Access to Multi-modal Transportation (2); Transport Modal Mix (3); Vehicular Routing (2)", "Credits 2 and 3 do not apply to tenant-occupied parks and warehouses.", "TE")
    requirement(sh, [
        "CR1: 1 point each (maximum 2) – within 25 km of a national / state highway; within 50 km of a railway siding; within 100 km of a seaport, CFS, ICD, airport or sector-specific manufacturing hub. " + V,
        "CR2: Case A – tonne-km by waterways > railways > roadways > airways = 1; Case B – sector-specific mix in the IPCC order for waterways, railways, roadways or airways, 1 point each, maximum 2. Existing: last year's data; new: projected next year. " + V,
        "CR3: existing – at least 5% reduction in transportation lead time in the last year through routing strategies and software = 2; new – Case A routing strategies and action plan for 2-3 years = 1, Case B routing software integrated with the TMS = 1. " + V,
    ])
    sh.section("2. TE CR1 – Access to Multi-modal Transportation")
    d1 = sh.kv("Travel distance to the nearest national / state highway (km)", None, "in", FMT_NUM, name="TE1_Hwy")
    d2 = sh.kv("Travel distance to the nearest railway siding (km)", None, "in", FMT_NUM, name="TE1_Rail")
    d3 = sh.kv("Travel distance to the nearest seaport / CFS / ICD / airport / manufacturing hub (km)", None, "in", FMT_NUM, name="TE1_Port")
    raw = 'MIN(2,AND(ISNUMBER(TE1_Hwy),N(TE1_Hwy)<=GV_TE1_HWY)+AND(ISNUMBER(TE1_Rail),N(TE1_Rail)<=GV_TE1_RAIL)+AND(ISNUMBER(TE1_Port),N(TE1_Port)<=GV_TE1_PORT))'
    result(sh, "TE_1", pts="=" + raw, maxpts=2, stat=stat("TE CR1", "R_TE_1_PTS>0", "COUNT(TE1_Hwy,TE1_Rail,TE1_Port)>0"), heading="Result – TE CR1")
    sh.section("3. TE CR2 – Transport Modal Mix (tonne-km)")
    tk = [sh.kv("Tonne-km by %s (per year)" % m, None, "in", FMT_INT, name="TE2_" + k) for m, k in (("waterways", "W"), ("railways", "R"), ("roadways", "Rd"), ("airways", "A"))]
    sh.kv("Case A order met (waterways > railways > roadways > airways)?", '=IF(COUNT(TE2_W,TE2_R,TE2_Rd,TE2_A)<4,"",IF(AND(TE2_W>TE2_R,TE2_R>TE2_Rd,TE2_Rd>TE2_A),"Yes","No"))', "calc", name="TE2_A_OK")
    f, l = yn(sh, ["Waterways: ocean container ship > coastal container ship > Ro-Ro ferry", "Railways: electric > heavy-duty diesel > light-duty diesel",
                   "Roadways: heavy-duty large > light-duty large > light-duty small", "Airways: long-haul cargo > long-haul belly-hold > short-haul cargo"], "Case B sector order met (tonne-km)", opts="L_YesNoNA")
    sh.kv("Case B sectors met", '=COUNTIF(%s,"Yes")' % rng(sh, f, l), "calc", "0", name="TE2_B_N")
    result(sh, "TE_2", pts="=" + cap("TE CR2", 'IF(TE2_A_OK="Yes",1,0)+MIN(2,TE2_B_N)'), maxpts=3, stat=stat("TE CR2", "R_TE_2_PTS>0", "OR(COUNT(TE2_W,TE2_R,TE2_Rd,TE2_A)>0,TE2_B_N>0)"), heading="Result – TE CR2")
    sh.section("4. TE CR3 – Vehicular Routing")
    l0 = sh.kv("Existing: average transportation lead time, previous year (hours)", None, "in", FMT_NUM)
    l1 = sh.kv("Existing: average transportation lead time, reporting year (hours)", None, "in", FMT_NUM)
    sh.kv("Existing: reduction in lead time", '=IF(N(%s)>0,1-N(%s)/%s,"")' % (l0, l1, l0), "res", FMT_PCT, name="TE3_Red")
    pa = sh.kv("New: routing strategies and action plan for 2-3 years?", None, "in", dv="L_YesNo", name="TE3_Plan")
    pb = sh.kv("New: routing software integrated with the TMS?", None, "in", dv="L_YesNo", name="TE3_Soft")
    raw = 'IF(Is_Existing=1,IF(N(TE3_Red)>=GV_TE3_LEAD,2,0),IF(TE3_Plan="Yes",1,0)+IF(TE3_Soft="Yes",1,0))'
    result(sh, "TE_3", pts="=" + cap("TE CR3", raw), maxpts=2, stat=stat("TE CR3", "R_TE_3_PTS>0", 'OR(ISNUMBER(TE3_Red),TE3_Plan<>"")'), heading="Result – TE CR3")
    docs(sh, [("CR1: map with travel routes and distances to each transport node", "Both"),
              ("CR2: tonne-km data by mode and sector (last year or projected), with calculation", "Both"),
              ("CR3: lead-time records for both years and routing software reports (existing); routing strategy, action plan and TMS integration (new)", "Both")], "5. Documents to submit")
    return sh


def te45():
    sh = new_credit("TE CR4-5", "TE Credits 4 and 5 – Efficiency and Maintenance of Service Vehicles (existing 4 / new 2); Parking for Service Vehicles (2)", "", "TE")
    requirement(sh, [
        "CR4 existing (owner-occupied, fit-outs): Case A – cleaner fuel for at least 5% of the fleet in short-haul / last-mile operations: EVs with charging, biofuel-compatible vehicles, CNG / LPG / LNG vehicles, 1 point each, maximum 2; Case B – at least 75% of the road fleet at BS IV or later = 1; Case C – periodic servicing and driver awareness = 1. " + V,
        "CR4 new: Case A – one cleaner fuel for at least 5% of the fleet = 1; Case B – 75% BS IV, a servicing plan and driver awareness = 1. Exemplary: at least 10% cleaner fuel. " + V,
        "CR5: Case A (owner, fit-out 1 point; tenant 2 points) – service parking zone of at least 10% of site area (not fit-outs) or spaces for the highest number of trucks serviced per day (docking bays count); Case B (not tenant-occupied, 1 point) – dedicated vehicle service zone for at least one large heavy-duty truck a day (not fit-outs) or a third-party service agency. " + V,
    ])
    sh.section("2. TE CR4 – Service Vehicles")
    ev = sh.kv("Fleet share: electric vehicles (with charging)", None, "in", FMT_PCT, name="TE4_EV")
    bf = sh.kv("Fleet share: biofuel-compatible vehicles", None, "in", FMT_PCT, name="TE4_Bio")
    cg = sh.kv("Fleet share: CNG / LPG / LNG vehicles (new: CNG)", None, "in", FMT_PCT, name="TE4_CNG")
    sh.kv("Fleet share meeting BS IV or later", None, "in", FMT_PCT, name="TE4_BS")
    sv = sh.kv("Periodic servicing of the whole road fleet (new: plan)?", None, "in", dv="L_YesNo", name="TE4_Serv")
    aw = sh.kv("Driver awareness programmes (and posters in rest areas)?", None, "in", dv="L_YesNo", name="TE4_Aware")
    sh.kv("Cleaner fuels meeting 5%", "=(N(TE4_EV)>=GV_TE4_FUEL)+(N(TE4_Bio)>=GV_TE4_FUEL)+(N(TE4_CNG)>=GV_TE4_FUEL)", "calc", "0", name="TE4_NF")
    raw = ('IF(Is_Existing=1,MIN(2,TE4_NF)+IF(N(TE4_BS)>=GV_TE4_BS,1,0)+IF(AND(TE4_Serv="Yes",TE4_Aware="Yes"),1,0),'
           'IF(TE4_NF>0,1,0)+IF(AND(N(TE4_BS)>=GV_TE4_BS,TE4_Serv="Yes",TE4_Aware="Yes"),1,0))')
    sh.kv("Exemplary performance eligible?", '=IF(N(TE4_EV)+N(TE4_Bio)+N(TE4_CNG)>=GV_TE4_EX,"Yes","No")', "calc", name="Ex_TE4")
    result(sh, "TE_4", pts="=" + cap("TE CR4", raw), maxpts="existing 4 / new 2", stat=stat("TE CR4", "R_TE_4_PTS>0", "COUNT(TE4_EV,TE4_Bio,TE4_CNG,TE4_BS)>0"), heading="Result – TE CR4")
    sh.section("3. TE CR5 – Parking for Service Vehicles")
    za = sh.kv("Option 1: dedicated service parking zone including docking bays (m2)", None, "in", FMT_AREA)
    sh.kv("Option 1: share of site area", '=IF(N(Site_Area)>0,N(%s)/Site_Area,"")' % za, "res", FMT_PCT, name="TE5_Zone")
    sh.kv("Option 2: service parking spaces plus docking bays (Project Inputs)", "=N(WH_SvcPark)+N(WH_Docks)", "calc", FMT_INT, name="TE5_Spaces")
    sh.kv("Option 2: highest trucks serviced per day (Project Inputs)", "=WH_TrucksDay", "calc", FMT_INT)
    sh.kv("Case A met?", '=IF(OR(AND(Is_FitOut=0,N(TE5_Zone)>=GV_TE5_ZONE),AND(N(WH_TrucksDay)>0,TE5_Spaces>=N(WH_TrucksDay))),"Yes","No")', "calc", name="TE5_A")
    zs = sh.kv("Case B: dedicated vehicle service zone (1 large heavy-duty truck a day) or third-party service agency?", None, "in", dv="L_YesNo", name="TE5_B")
    raw = 'IF(TE5_A="Yes",IF(Is_Tenant=1,2,1),0)+IF(AND(Is_Tenant=0,TE5_B="Yes"),1,0)'
    result(sh, "TE_5", pts="=" + cap("TE CR5", raw), maxpts=2, stat=stat("TE CR5", "R_TE_5_PTS>0", "OR(N(TE5_Zone)>0,N(WH_TrucksDay)>0)"), heading="Result – TE CR5")
    docs(sh, [("CR4: fleet list with fuel type and emission norm; servicing records or plan; awareness programme records", "Both"),
              ("CR5: site plan marking the service parking zone and spaces; truck movement data; service zone layout or agency agreement", "Both")], "4. Documents to submit")
    return sh
