"""Verification cases for IGBC Green Service Buildings (Pilot Version, May 2020). Expected values typed from the guide; page numbers are PDF pages
of svc_pilot.pdf (printed page + 5). Every points table prints an underlined > (at least), checked on the page images."""
RATING = "IGBC Green Service Buildings (Pilot)"
G = "SVC Pilot guide PDF p."
EPS = 0.0001
CASES = []
EXI = {"SV_Age": "Existing"}


def ladder(credit, label, metric, out, steps, src, glob=None, extra=None, lo=0):
    prev = lo
    for t, p in steps:
        CASES.append((credit, "%s: %s just below %s" % (label, metric, pc(t)), src, glob or {}, dict({metric: round(t - EPS, 6)}, **(extra or {})), {out: prev}))
        CASES.append((credit, "%s: %s at %s" % (label, metric, pc(t)), src, glob or {}, dict({metric: t}, **(extra or {})), {out: p}))
        prev = p


def one(credit, label, sets, expect, src, glob=None):
    CASES.append((credit, label, src, glob or {}, sets, expect))


def pc(t):
    return "%g%%" % round(t * 100, 4) if t < 1.5 else str(t)


ladder("SPD CR2 A", "Natural topography and vegetation", "SPD2_Pct", "SPD2_PA", [(0.125, 1), (0.15, 2)], G + "21")
one("SPD CR2 Ex", "Exemplary: exactly 17.5% (credit says more than)", {"SPD2_Pct": 0.175}, {"Ex_SPD2": "No"}, G + "22")
one("SPD CR2 B", "Saplings: 4,000 m2 site needs 32", {"Site_Area": 4000}, {"SPD2_Req": 32}, G + "22")
one("SPD CR2 B", "Saplings: 4,001 m2 site needs 36", {"Site_Area": 4001}, {"SPD2_Req": 36}, G + "22")
one("SPD CR3 A", "Non-roof 50% = 1", {"SPD3_NR": 0.50, "SPD3_Roof": 0}, {"R_SPD_3_PTS": 1}, G + "23")
one("SPD CR3 A", "Non-roof 49.99% = 0", {"SPD3_NR": 0.4999, "SPD3_Roof": 0}, {"R_SPD_3_PTS": 0}, G + "23")
one("SPD CR3 B", "Roof 95% = 1", {"SPD3_NR": 0, "SPD3_Roof": 0.95}, {"R_SPD_3_PTS": 1}, G + "24")
one("SPD CR3 B", "Roof 94.99% = 0", {"SPD3_NR": 0, "SPD3_Roof": 0.9499}, {"R_SPD_3_PTS": 0}, G + "24")
for avg, mr, a2, a4 in ((250, 0.09, 0.12, 0.18), (251, 0.075, 0.10, 0.15), (351, 0.06, 0.08, 0.12), (501, 0.045, 0.06, 0.09), (701, 0.03, 0.04, 0.06)):
    one("WC MR1 %d" % avg, "Mandatory capture at %d mm = %g%%" % (avg, mr * 100), {"RWH_Avg": avg}, {"RWH_ReqPct": mr}, G + "28")
    one("WC CR1 A%d" % avg, "Case A at %d mm: %g%% = 2" % (avg, a2 * 100), {"RWH_Avg": avg, "RWH_Ach": a2}, {"RWH_Pts": 2}, G + "32")
    one("WC CR1 B%d" % avg, "Case A at %d mm: just below %g%% = 0" % (avg, a2 * 100), {"RWH_Avg": avg, "RWH_Ach": round(a2 - EPS, 6)}, {"RWH_Pts": 0}, G + "32")
    one("WC CR1 C%d" % avg, "Case A at %d mm: %g%% = 4 (new)" % (avg, a4 * 100), {"RWH_Avg": avg, "RWH_Ach": a4}, {"RWH_Pts": 4}, G + "32")
    one("WC CR1 X%d" % avg, "Case A at %d mm: %g%% = 3 (existing, no 4-point column)" % (avg, a4 * 100), {"RWH_Avg": avg, "RWH_Ach": a4}, {"RWH_Pts": 3}, G + "32", glob=EXI)
one("WC CR1 CB", "Case B at 600 mm: 3% = 2", {"RWH_Avg": 600, "RWH_Ach": 0.03, "RWH_Case": "Case B – high ground water table"}, {"RWH_Pts": 2}, G + "33")
one("WC CR1 CB4", "Case B at 600 mm: 6% = 4", {"RWH_Avg": 600, "RWH_Ach": 0.06, "RWH_Case": "Case B – high ground water table"}, {"RWH_Pts": 4}, G + "33")
one("WC CR1 Ex", "Exemplary new Case A at 600 mm: 10.5%", {"RWH_Avg": 600, "RWH_Ach": 0.105}, {"Ex_WC1": "Yes"}, G + "34")
one("WC CR1 ExX", "Exemplary existing Case A at 600 mm: 9%", {"RWH_Avg": 600, "RWH_Ach": 0.09}, {"Ex_WC1": "Yes"}, G + "34", glob=EXI)
ladder("WC CR2", "Fixture saving", "WC2_Sav", "R_WC_2_PTS", [(0.20, 1), (0.25, 2), (0.30, 3)], G + "36")
one("WC CR2 Ex", "Exemplary at 35%", {"WC2_Sav": 0.35}, {"Ex_WC2": "Yes"}, G + "36")
ladder("EE CR1", "Passive saving", "EE1_Sav", "EE1_P1", [(0.02, 1), (0.03, 2), (0.04, 3)], G + "43")
one("EE CR1 P", "Prescriptive: 4 passive measures capped at 3", {"EE1_N": 4, "EE_Route": "Option 2 – prescriptive"}, {"EE1_P2": 3}, G + "43")
one("EE CR1 P", "Passive measures do not count on the simulation route", {"EE1_N": 4, "EE_Route": "Option 1 – simulation"}, {"EE1_P2": 0}, G + "43")
ladder("EE CR2 N", "Simulation, new", "EE_Sav", "EE2_PA", [(round(0.14 + 0.02 * k, 4), k + 1) for k in range(10)], G + "48", extra={"EE_SimOK": "Compliant"})
ladder("EE CR2 X", "Simulation, existing", "EE_Sav", "EE2_PA", [(round(0.10 + 0.02 * k, 4), k + 1) for k in range(10)], G + "48", glob=EXI, extra={"EE_SimOK": "Compliant"})
one("EE CR2 Ex", "Exemplary new: exactly 34% (credit says more than)", {"EE_Sav": 0.34, "EE_Route": "Option 1 – simulation"}, {"Ex_EE2": "No"}, G + "51")
ladder("EE CR2 L", "LPD reduction (prescriptive)", "EE2_LPD", "EE2_PB", [(0.20, 1), (0.30, 2), (0.40, 3)], G + "49",
       extra={"EE_PresOK": "Compliant", "EE2_PEnv": 0, "EE2_Ctrl": "No", "EE2_Unit": None, "EE2_VRF": None, "EE2_Chil": None, "EE2_Fan5": 0, "EE2_FanDC": 0, "EE2_HW": "No", "EE2_Pump": "No", "EE2_Motor": "No"})
one("EE CR2 E", "Envelope: two measures meet = 0", {"EE2_EnvN": 2}, {"EE2_PEnv": 0}, G + "48")
one("EE CR2 E", "Envelope: three measures meet = 3", {"EE2_EnvN": 3}, {"EE2_PEnv": 3}, G + "48")
one("EE CR2 C", "Prescriptive capped at 8", {"EE_PresOK": "Compliant", "EE2_PEnv": 3, "EE2_LPD": 0.4, "EE2_Ctrl": "Yes", "EE2_Unit": 5, "AC_RO_Share": 0.1, "EE2_FanDC": 0.8, "EE2_HW": "Yes", "EE2_Pump": "Yes", "EE2_Motor": "Yes"}, {"EE2_PB": 8}, G + "48")
one("EE CR2 A", "VRF 5% over ECBC = 1 point AC", {"EE_PresOK": "Compliant", "EE2_PEnv": 0, "EE2_LPD": 0, "EE2_Ctrl": "No", "EE2_Unit": None, "EE2_VRF": 0.05, "EE2_Chil": None, "EE2_Fan5": 0, "EE2_FanDC": 0, "EE2_HW": "No", "EE2_Pump": "No", "EE2_Motor": "No"}, {"EE2_PB": 1}, G + "50")
one("EE CR2 A", "VRF 10% over ECBC = 2 points AC", {"EE_PresOK": "Compliant", "EE2_PEnv": 0, "EE2_LPD": 0, "EE2_Ctrl": "No", "EE2_Unit": None, "EE2_VRF": 0.10, "EE2_Chil": None, "EE2_Fan5": 0, "EE2_FanDC": 0, "EE2_HW": "No", "EE2_Pump": "No", "EE2_Motor": "No"}, {"EE2_PB": 2}, G + "50")
one("EE MR1 R", "Office with 26% AC on the prescriptive route is flagged", {"SV_Type": "Office", "AC_RO_Share": 0.26, "EE_Route": "Option 2 – prescriptive"}, {"EE_RouteChk": "Check – AC on more than 25% of regularly occupied area needs the simulation route"}, G + "39")
one("EE MR1 R", "Fire station with 40% AC may stay prescriptive", {"SV_Type": "Fire station", "AC_RO_Share": 0.40, "EE_Route": "Option 2 – prescriptive"}, {"EE_RouteChk": "OK"}, G + "39")
ladder("EE CR3", "On-site RE", "EE3_Pct", "R_EE_3_PTS", [(0.04, 1), (0.06, 2), (0.08, 3), (0.10, 4), (0.12, 5)], G + "54")
one("EE CR3 Ex", "Exemplary at 14%", {"EE3_Pct": 0.14}, {"Ex_EE3": "Yes"}, G + "54")
one("EE CR4", "Appliances 50% = 1", {"EE4_Pct": 0.50}, {"R_EE_4_PTS": 1}, G + "55")
one("EE CR4", "Appliances 49.99% = 0", {"EE4_Pct": 0.4999}, {"R_EE_4_PTS": 0}, G + "55")
one("EE CR5", "Three sub-meters with building meter = 1", {"EE5_Bld": "Yes", "EE5_Proc": "N/A", "EE5_N": 3}, {"R_EE_5_PTS": 1}, G + "56")
one("EE CR5", "Two sub-meters = 0", {"EE5_Bld": "Yes", "EE5_Proc": "N/A", "EE5_N": 2}, {"R_EE_5_PTS": 0}, G + "56")
one("BMR CR1", "Existing: policy valid 3 years = 1", {"BMR1_Policy": "Yes", "BMR1_Years": 3}, {"R_BMR_1_PTS": 1}, G + "59", glob=EXI)
one("BMR CR1", "New: not applicable", {"BMR1_Policy": "Yes", "BMR1_Years": 3}, {"R_BMR_1_PTS": 0}, G + "59")
one("BMR CR2", "Three products = 3", {"BMR2_N": 3}, {"R_BMR_2_PTS": 3}, G + "60")
one("BMR CR2", "Five products capped at 3", {"BMR2_N": 5}, {"R_BMR_2_PTS": 3}, G + "60")
one("BMR CR2 X", "Existing: not applicable", {"BMR2_N": 3}, {"R_BMR_2_PTS": 0}, G + "60", glob=EXI)
one("BMR CR3", "Technology and material = 3", {"BMR3_Tech": "Yes", "BMR3_Mat": "Yes"}, {"R_BMR_3_PTS": 3}, G + "61")
ladder("BMR CR4", "Alternate wood", "BMR4_Pct", "R_BMR_4_PTS", [(0.50, 1)], G + "62")
ladder("BMR CR5", "Construction waste diverted", "BMR5_Div", "R_BMR_5_PTS", [(0.75, 1)], G + "64")
ladder("HWB CR1", "Daylit share", "HWB1_Pct", "R_HWB_1_PTS", [(0.75, 1), (0.95, 2)], G + "69")
one("HWB CR5", "Existing: refrigerant credit not applicable", {}, {"R_HWB_5_PTS": 0}, G + "75", glob=EXI)
one("IP CR1", "Innovation 2 and exemplary 2 = 4 (maximum)", {"IP1_PA": 2, "IP1_PB": 2}, {"R_IP_1_PTS": 4}, G + "81")
one("IP CR2", "Existing: plan and commitment = 1", {"IP2_Plan": "Yes", "IP2_Commit": "Yes"}, {"R_IP_2_PTS": 1}, G + "83", glob=EXI)
one("IP CR3 X", "Existing: cost analysis not applicable", {"IP3_Matrix": "Yes"}, {"R_IP_3_PTS": 0}, G + "84", glob=EXI)
for tot, lev in ((29, "Below Certified (needs 30)"), (30, "Certified"), (35, "Certified"), (36, "Silver"), (41, "Silver"), (42, "Gold"), (50, "Gold"), (51, "Platinum"), (60, "Platinum")):
    one("Level", "New: %d points" % tot, {"Total_Points": tot}, {"Cert_Level": lev}, G + "12")
for tot, lev in ((24, "Below Certified (needs 25)"), (25, "Certified"), (29, "Certified"), (30, "Silver"), (34, "Silver"), (35, "Gold"), (42, "Gold"), (43, "Platinum"), (50, "Platinum")):
    one("Level X", "Existing: %d points" % tot, {"Total_Points": tot}, {"Cert_Level": lev}, G + "12", glob=EXI)
