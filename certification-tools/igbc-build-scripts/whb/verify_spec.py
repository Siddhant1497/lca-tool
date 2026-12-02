"""Verification cases for IGBC Green Logistics Parks and Warehouses V1.0. Expected values typed from the guide; page numbers are PDF pages of
wh_v1.pdf. The guide mixes plain > (more than) and underlined > (at least) step by step; each step below states which, read from the page images."""
RATING = "IGBC Green Logistics Parks and Warehouses V1.0"
G = "LPW V1.0 guide PDF p."
EPS = 0.0001
CASES = []
TEN = {"WH_Occ": "Tenant-occupied"}
FIT = {"WH_Category": "Interior fit-out (tenant)"}
EXI = {"WH_Type": "Existing"}


def lad(credit, label, metric, out, steps, src, glob=None, extra=None, lo=0):
    """steps: (threshold, points, strict). At least: just below -> previous, at -> points. More than: at -> previous, just above -> points."""
    prev = lo
    for t, p, st in steps:
        if st:
            CASES.append((credit, "%s: %s at %s (needs more than)" % (label, metric, pc(t)), src, glob or {}, dict({metric: t}, **(extra or {})), {out: prev}))
            CASES.append((credit, "%s: %s just above %s" % (label, metric, pc(t)), src, glob or {}, dict({metric: round(t + EPS, 6)}, **(extra or {})), {out: p}))
        else:
            CASES.append((credit, "%s: %s just below %s" % (label, metric, pc(t)), src, glob or {}, dict({metric: round(t - EPS, 6)}, **(extra or {})), {out: prev}))
            CASES.append((credit, "%s: %s at %s" % (label, metric, pc(t)), src, glob or {}, dict({metric: t}, **(extra or {})), {out: p}))
        prev = p


def one(credit, label, sets, expect, src, glob=None):
    CASES.append((credit, label, src, glob or {}, sets, expect))


def pc(t):
    return "%g%%" % round(t * 100, 4) if t < 5 else str(t)


lad("PPD CR1 A", "Green cover", "PPD1_Pct", "PPD1_PA", [(0.125, 1, True), (0.15, 2, True)], G + "42")
one("PPD CR1 Ex", "Exemplary: exactly 17.5% (credit says more than)", {"PPD1_Pct": 0.175}, {"Ex_PPD1": "No"}, G + "44")
one("PPD CR1 C", "Turf 50% of landscape = 1", {"PPD1_Turf": 0.50, "Landscape_Pct": 0.15}, {"PPD1_PC": 1}, G + "43")
one("PPD CR1 C", "Turf just above 50% = 0", {"PPD1_Turf": 0.5001, "Landscape_Pct": 0.15}, {"PPD1_PC": 0}, G + "43")
one("PPD CR1 C", "Landscape below 10% of site: Case C not available", {"PPD1_Turf": 0.2, "Landscape_Pct": 0.0999}, {"PPD1_PC": 0}, G + "43")
one("PPD CR1 F", "Fit-out: not applicable", {"PPD1_Pct": 0.5}, {"R_PPD_1_PTS": 0}, G + "42", glob=FIT)
lad("PPD CR2 R", "Roof, parks and warehouses", "PPD2_Roof", "PPD2_PA", [(0.50, 1, True), (0.75, 2, True)], G + "45")
lad("PPD CR2 RF", "Roof, fit-outs", "PPD2_Roof", "PPD2_PA", [(0.75, 1, True), (0.95, 2, True)], G + "46", glob=FIT)
lad("PPD CR2 P", "Uncovered parking", "PPD2_Park", "PPD2_PB", [(0.30, 1, True)], G + "46")
lad("PPD CR2 C", "Roads and pathways", "PPD2_Road", "PPD2_PC", [(0.25, 1, True)], G + "47")
one("PPD CR2 F", "Fit-out capped at 2 even with parking and roads", {"PPD2_PA": 2, "PPD2_PB": 1, "PPD2_PC": 1}, {"R_PPD_2_PTS": 2}, G + "44", glob=FIT)
one("PPD CR3", "Public transport exactly 1 km", {"PPD3_Dist": 1000, "PPD3_Shuttle": None}, {"R_PPD_3_PTS": 1}, G + "49")
one("PPD CR3", "Public transport 1,001 m, no shuttle", {"PPD3_Dist": 1001, "PPD3_Shuttle": None}, {"R_PPD_3_PTS": 0}, G + "49")
one("PPD CR5 T", "Tenant: 1 bay per 10,000 sq ft = 2", {"PPD5_SqFt": 100000, "WH_Docks": 10}, {"PPD5_PA": 2}, G + "52", glob=TEN)
one("PPD CR5 T", "Tenant: 1 bay per 12,000 sq ft = 1", {"PPD5_SqFt": 120000, "WH_Docks": 10}, {"PPD5_PA": 1}, G + "52", glob=TEN)
one("PPD CR5 B", "Dock levellers in 25% of bays = 1 (owner)", {"PPD5_Lev": 0.25}, {"PPD5_PB": 1}, G + "52")
one("PPD CR5 B", "Dock levellers: tenant-occupied gets no Case B point", {"PPD5_Lev": 0.5}, {"PPD5_PB": 0}, G + "52", glob=TEN)
lad("PFO CR1 R", "Registered BUA (tenant existing)", "PFO1_Reg", "R_PFO_1_PTS", [(0.30, 1, False), (0.60, 2, False)], G + "55", glob=dict(TEN, **EXI), extra={"PFO1_Cert": 0})
lad("PFO CR1 C", "Certified BUA (tenant existing)", "PFO1_Cert", "R_PFO_1_PTS", [(0.15, 1, False), (0.30, 2, False)], G + "55", glob=dict(TEN, **EXI), extra={"PFO1_Reg": 0})
one("PFO CR1 N", "Owner-occupied: not applicable", {"PFO1_Reg": 0.9, "PFO1_Cert": 0.9}, {"R_PFO_1_PTS": 0}, G + "55")
one("PFO CR2", "Fit-out new: 5 points", {"PFO2_Reg": "Yes", "PFO2_Years": 3}, {"R_PFO_2_PTS": 5}, G + "56", glob=FIT)
one("PFO CR2 X", "Fit-out existing: 3 points", {"PFO2_Reg": "Yes", "PFO2_Years": 3}, {"R_PFO_2_PTS": 3}, G + "56", glob=dict(FIT, **EXI))
one("PFO CR4 T", "Tenant: EVs for 50% of occupants = 1 (capped at 1)", {"PFO4_EV": 0.5, "PFO4_MH": 1}, {"R_PFO_4_PTS": 1}, G + "58", glob=TEN)
one("PFO CR4 O", "Owner: EVs for 5% of occupants = 1", {"PFO4_EV": 0.05, "PFO4_MH": 0, "PFO4_Chg": 0}, {"PFO4_PB": 1}, G + "58")
one("PFO CR4 C", "E-charging for 20% of parking = 1", {"PFO4_EV": 0, "PFO4_Chg": 0.20}, {"PFO4_PB": 1}, G + "59")
one("PFO CR5", "New: WMS + ERP + TMS = 1", {"PFO5_WMS": "Yes", "PFO5_Int": "Yes"}, {"R_PFO_5_PTS": 1}, G + "60")
one("PFO CR5 X", "Existing: WMS + ERP + TMS = 2", {"PFO5_WMS": "Yes", "PFO5_Int": "Yes"}, {"R_PFO_5_PTS": 2}, G + "60", glob=EXI)
lad("PFO CR6 X", "Existing: intensity reduction", "PFO6_Red", "R_PFO_6_PTS", [(0.025, 2, False), (0.05, 3, False)], G + "63", glob=EXI, extra={"PFO6_Acct": "Yes", "PFO6_Policy": "Yes", "PFO6_Plan": "Yes"}, lo=1)
one("TE CR1", "Highway 25 km, siding 50 km, port 100 km = 2 (max)", {"TE1_Hwy": 25, "TE1_Rail": 50, "TE1_Port": 100}, {"R_TE_1_PTS": 2}, G + "69")
one("TE CR1", "Highway 25.1 km, siding 50.1 km, port 100 km = 1", {"TE1_Hwy": 25.1, "TE1_Rail": 50.1, "TE1_Port": 100}, {"R_TE_1_PTS": 1}, G + "69")
lad("TE CR3 X", "Existing: lead-time reduction", "TE3_Red", "R_TE_3_PTS", [(0.05, 2, False)], G + "72", glob=EXI)
one("TE CR4 X", "Existing: two cleaner fuels at 5%, BS IV 75%, servicing and awareness = 4", {"TE4_EV": 0.05, "TE4_Bio": 0.05, "TE4_CNG": 0, "TE4_BS": 0.75, "TE4_Serv": "Yes", "TE4_Aware": "Yes"}, {"R_TE_4_PTS": 4}, G + "74-75", glob=EXI)
one("TE CR4", "New: one cleaner fuel at 5% and BS IV 75% with servicing plan and awareness = 2", {"TE4_EV": 0.05, "TE4_BS": 0.75, "TE4_Serv": "Yes", "TE4_Aware": "Yes"}, {"R_TE_4_PTS": 2}, G + "75")
one("TE CR4", "New: BS IV at 74.99% loses Case B", {"TE4_EV": 0.05, "TE4_BS": 0.7499, "TE4_Serv": "Yes", "TE4_Aware": "Yes"}, {"R_TE_4_PTS": 1}, G + "75")
one("TE CR4 T", "Tenant: not applicable", {"TE4_EV": 0.5}, {"R_TE_4_PTS": 0}, G + "74", glob=TEN)
one("TE CR5 T", "Tenant: parking zone 10% of site = 2", {"TE5_Zone": 0.10, "WH_TrucksDay": 0}, {"R_TE_5_PTS": 2}, G + "77", glob=TEN)
lad("EE CR1 L", "Interior LPD, parks / warehouses", "EE1_IntUsed", "EE1_PLight", [(0.20, 1, True), (0.30, 2, True)], G + "87", extra={"EE1_ExtLPD": 0, "EE1_Ctrl": "No"})
lad("EE CR1 LF", "Interior LPD, fit-outs", "EE1_IntUsed", "EE1_PLight", [(0.20, 1, True), (0.25, 2, True), (0.30, 3, True)], G + "87", glob=FIT, extra={"EE1_Ctrl": "No"})
lad("EE CR1 E", "Exterior LPD", "EE1_ExtLPD", "EE1_PLight", [(0.40, 1, False), (0.50, 2, False)], G + "87", extra={"EE1_IntUsed": 0, "EE1_Ctrl": "No"})
lad("EE CR1 V", "VRF efficiency over baseline", "EE1_VRF", "EE1_PAC", [(0.025, 1, True), (0.05, 2, True)], G + "88", extra={"EE_ACApp": "Yes", "EE1_Unit": None, "EE1_Chil": None})
lad("EE CR1 H", "HVLS fan coverage", "EE1_HVLS", "EE1_POth", [(0.50, 1, False), (0.75, 2, False)], G + "89", extra={"EE1_Pre": 0, "EE1_Pump": "No", "EE1_Motor": "No", "EE1_Trf": "No", "EE1_PDG": 0, "EE1_Appl": 0})
one("EE CR1 D", "DG SFC 271 g/kWh = 1", {"EE1_DGStar": None, "EE1_DGSFC": 271}, {"EE1_PDG": 1}, G + "89")
one("EE CR1 D", "DG SFC 272 g/kWh = 0 (needs less than)", {"EE1_DGStar": None, "EE1_DGSFC": 272}, {"EE1_PDG": 0}, G + "89")
one("EE CR1 D", "DG 5-star = 2", {"EE1_DGStar": 5, "EE1_DGSFC": None}, {"EE1_PDG": 2}, G + "89")
one("EE CR1 T", "Tenant interior LPD in tenant scope without lease clause counted at 10%", {"EE1_IntLPD": 0.35, "EE1_TenLPD": "Yes", "EE1_TenLease": "No"}, {"EE1_IntUsed": 0.10}, G + "90", glob=TEN)
one("EE CR1 T", "Tenant interior LPD with lease clause counted up to 30%", {"EE1_IntLPD": 0.35, "EE1_TenLPD": "Yes", "EE1_TenLease": "Yes"}, {"EE1_IntUsed": 0.30}, G + "90", glob=TEN)
lad("EE CR1 N", "Simulation, new", "EE_Sav", "EE1_PA", [(round(0.08 + 0.02 * k, 4), k + 1, False) for k in range(15)], G + "91", extra={"EE_SimOK": "Compliant"})
lad("EE CR1 X", "Simulation, existing", "EE_Sav", "EE1_PA", [(round(0.06 + 0.02 * k, 4), k + 1, False) for k in range(13)], G + "92", glob=EXI, extra={"EE_SimOK": "Compliant"})
one("EE CR1 C", "Tenant new capped at 13", {"EE1_PB": 20, "EE_Route": "Option 1 – prescriptive"}, {"R_EE_1_PTS": 13}, G + "86", glob=TEN)
one("EE CR1 C", "Fit-out capped at 7", {"EE1_PB": 12, "EE_Route": "Option 1 – prescriptive"}, {"R_EE_1_PTS": 7}, G + "86", glob=FIT)
one("EE CR1 C", "Owner existing capped at 13", {"EE1_PB": 20, "EE_Route": "Option 1 – prescriptive"}, {"R_EE_1_PTS": 13}, G + "86", glob=EXI)
lad("EE CR2 O", "On-site RE, owner", "EE2_OnPct", "EE2_POn", [(0.05, 1, False), (0.10, 2, True), (0.15, 3, True), (0.20, 4, True), (0.25, 5, True)], G + "98")
lad("EE CR2 T", "On-site RE, tenant", "EE2_OnPct", "EE2_POn", [(0.25, 1, False), (0.40, 2, True), (0.55, 3, True), (0.70, 4, True), (0.85, 5, True), (1.00, 6, True)], G + "99", glob=TEN)
lad("EE CR2 F", "On-site RE, fit-out", "EE2_OnPct", "EE2_POn", [(0.05, 1, True), (0.10, 2, True), (0.15, 3, True), (0.20, 4, False), (0.25, 5, True)], G + "99", glob=FIT)
lad("EE CR2 OO", "Off-site RE, owner", "EE2_OffPct", "EE2_POff", [(0.50, 1, True), (1.00, 2, True), (1.50, 3, True)], G + "100")
lad("EE CR2 OT", "Off-site RE, tenant", "EE2_OffPct", "EE2_POff", [(1.50, 1, False), (2.00, 2, False), (2.50, 3, True)], G + "100", glob=TEN)
one("EE CR2 C", "Fit-out existing capped at 3", {"EE2_POn": 5, "EE2_POff": 3}, {"R_EE_2_PTS": 3}, G + "97", glob=dict(FIT, **EXI))
one("EE CR2 C", "Tenant capped at 6", {"EE2_POn": 6, "EE2_POff": 3}, {"R_EE_2_PTS": 6}, G + "97", glob=TEN)
for avg, pct in ((250, 0.09), (251, 0.075), (350, 0.075), (351, 0.06), (500, 0.06), (501, 0.045), (700, 0.045), (701, 0.03)):
    one("WC MR1 %d" % avg, "One-day rainfall at %d mm = %g%%" % (avg, pct * 100), {"RWH_Avg": avg}, {"RWH_DayPct": pct}, G + "105")
one("WC MR1", "Roof capture 15% complies", {"RWH_Roof": 0.15, "RWH_Non": 0, "RWH_Depth": 30}, {"R_WC_MR1_MR": "Compliant"}, G + "107-108")
one("WC MR1", "Roof 14.99% and non-roof 19.99% fail", {"RWH_Roof": 0.1499, "RWH_Non": 0.1999, "RWH_Depth": 30}, {"R_WC_MR1_MR": "Not compliant"}, G + "107-108")
one("WC CR1 A", "Case A: roof 30% = 2", {"RWH_Roof": 0.30}, {"RWH_PR": 2}, G + "111")
one("WC CR1 A", "Case A: roof 29.99% = 0", {"RWH_Roof": 0.2999}, {"RWH_PR": 0}, G + "111")
one("WC CR1 A", "Case A: non-roof 40% = 2", {"RWH_Non": 0.40}, {"RWH_PN": 2}, G + "111")
one("WC CR1 B", "Case B: roof 15% = 2", {"RWH_Roof": 0.15, "RWH_Case": "Case B – high ground water table"}, {"RWH_PR": 2}, G + "112")
one("WC CR1 B", "Case B: non-roof 20% = 2", {"RWH_Non": 0.20, "RWH_Case": "Case B – high ground water table"}, {"RWH_PN": 2}, G + "112")
one("WC CR1 F", "Fit-out: non-roof does not count", {"RWH_Non": 0.9}, {"RWH_PN": 0}, G + "111", glob=FIT)
lad("WC CR2", "Fixture saving", "WC2_Sav", "R_WC_2_PTS", [(0.10, 1, False), (0.15, 2, False), (0.20, 3, False), (0.25, 4, False)], G + "115")
one("WC CR2 Ex", "Exemplary: exactly 30% (needs more than)", {"WC2_Sav": 0.30}, {"Ex_WC2": "No"}, G + "116")
one("WC CR2 T", "Tenant scope without lease: saving counted at 5%", {"WC2_SavBase": 0.3, "WC2_TenScope": "Yes", "WC2_TenLease": "No"}, {"WC2_Sav": 0.05}, G + "115", glob=TEN)
lad("WC CR4", "Reuse share", "WC4_Reuse", "R_WC_4_PTS", [(0.25, 3, False), (0.50, 4, False)], G + "118", extra={"WC4_Share": 1, "WC4_Std": "Yes"}, lo=2)
one("WC CR5 T", "Tenant: park and warehouse level = 2", {"WC5_WhMeter": "Yes", "WC5_NP": 3, "WC5_NW": 2}, {"R_WC_5_PTS": 2}, G + "121", glob=TEN)
one("WC CR5", "Owner: park level with 2 sub-meters = 0", {"WC5_WhMeter": "Yes", "WC5_NP": 2}, {"R_WC_5_PTS": 0}, G + "121")
one("RM CR1 X", "Existing: policy, 10% reduction and 10% certified = 2", {"RM1_Policy": "Yes", "RM1_Red": 0.10, "RM1_Cert": 0.10}, {"R_RM_1_PTS": 2}, G + "125-126", glob=EXI)
one("RM CR3", "New: 4 applications and 10% = 2", {"RM3_Apps": 4, "RM3_Share": 0.10}, {"R_RM_3_PTS": 2}, G + "129")
one("RM CR3", "New: 5 applications and 14.99% = 2", {"RM3_Apps": 5, "RM3_Share": 0.1499}, {"R_RM_3_PTS": 2}, G + "129")
one("RM CR3", "New: 5 applications and 15% = 3", {"RM3_Apps": 5, "RM3_Share": 0.15}, {"R_RM_3_PTS": 3}, G + "129")
lad("RM CR4 F", "Food waste, parks / warehouses", "RM4_FoodPct", "R_RM_4_PTS", [(0.50, 1, False), (0.95, 2, True)], G + "131", extra={"RM4_GardenPct": 0})
lad("RM CR4 FF", "Food waste, fit-outs", "RM4_FoodPct", "R_RM_4_PTS", [(0.50, 1, True), (0.95, 2, True)], G + "131", glob=FIT)
one("RM CR4 G", "Garden waste exactly 25% = 0 (needs more than)", {"RM4_FoodPct": 0, "RM4_GardenPct": 0.25}, {"R_RM_4_PTS": 0}, G + "131")
one("RM CR4 G", "Garden waste above 25% = 1", {"RM4_FoodPct": 0, "RM4_GardenPct": 0.2501}, {"R_RM_4_PTS": 1}, G + "131")
lad("RM CR5", "C&D waste diverted", "RM5_Div", "R_RM_5_PTS", [(0.75, 1, True)], G + "133")
one("HWB CR1", "Naturally ventilated 8% openings = 2", {"HWB_NVOpen": 0.08, "HWB_NVACH": None}, {"R_HWB_1_PTS": 2}, G + "138")
one("HWB CR1", "Naturally ventilated 7.99% openings, 5.9 ACH = 0", {"HWB_NVOpen": 0.0799, "HWB_NVACH": 5.9}, {"R_HWB_1_PTS": 0}, G + "138")
one("HWB MR2", "Naturally ventilated 3 ACH complies", {"HWB_NVOpen": None, "HWB_NVACH": 3}, {"R_HWB_MR2_MR": "Compliant"}, G + "136")
lad("HWB CR2", "Daylight, parks / warehouses", "HWB2_Pct", "R_HWB_2_PTS", [(0.50, 1, True), (0.75, 2, True)], G + "142")
lad("HWB CR2 F", "Daylight, fit-outs", "HWB2_Pct", "R_HWB_2_PTS", [(0.50, 1, False)], G + "142", glob=FIT)
one("HWB CR3", "All four amenities capped at 3", {"HWB3_Med": "Yes", "HWB3_Water": "Yes", "HWB3_Req": 2, "HWB3_Toilets": 2, "HWB3_Dorm": 2}, {"R_HWB_3_PTS": 3}, G + "143")
one("IDO CR1", "Fit-out capped at 3", {"IDO1_PA": 2, "IDO1_PB": 2}, {"R_IDO_1_PTS": 3}, G + "147", glob=FIT)
one("IDO CR3 X", "Existing: plan, commitment and 5% reduction = 2", {"IDO3_Plan": "Yes", "IDO3_Commit": "Yes", "IDO3_Red": 0.05}, {"R_IDO_3_PTS": 2}, G + "154", glob=EXI)
for glob, lab, levels in ((None, "Owner", ((39, "Below Certified (needs 40)"), (40, "Certified"), (50, "Silver"), (60, "Gold"), (74, "Gold"), (75, "Platinum"))),
                          (TEN, "Tenant", ((35, "Below Certified (needs 36)"), (36, "Certified"), (45, "Silver"), (54, "Gold"), (62, "Gold"), (63, "Platinum"))),
                          (FIT, "Fit-out", ((29, "Below Certified (needs 30)"), (30, "Certified"), (37, "Silver"), (45, "Gold"), (55, "Gold"), (56, "Platinum")))):
    for tot, lev in levels:
        one("Level " + lab, "%s: %d points" % (lab, tot), {"Total_Points": tot}, {"Cert_Level": lev}, G + "19", glob=glob)
