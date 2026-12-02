"""Verification cases for IGBC Green New Buildings V4.0. Expected values are typed from the printed guide (page numbers are the
printed page numbers). Each ladder is tested at every threshold and just below it, so 'at least' versus 'more than' is checked."""
RATING = "IGBC Green New Buildings V4.0"
G = "V4.0 guide p."
OWN = {}
TEN = {"Is_Tenant": 1, "Is_Reno": 0, "EE_LeaseChk": "Compliant"}
REN = {"Is_Reno": 1, "Is_Tenant": 0}
ASH = {"EE_Std": "ASHRAE 90.1-2022"}
EPS = 0.0001
CASES = []


def ladder(credit, label, metric, out, steps, src, glob=OWN, extra=None, below=True, lo=0):
    """steps: [(threshold, points)] in ascending order. Adds a case at each threshold and just below it."""
    prev = lo
    for t, p in steps:
        if below:
            CASES.append((credit, "%s: %s just below %s" % (label, metric, fmt(t)), src, glob, dict({metric: round(t - EPS, 6)}, **(extra or {})), {out: prev}))
        CASES.append((credit, "%s: %s at %s" % (label, metric, fmt(t)), src, glob, dict({metric: t}, **(extra or {})), {out: p}))
        prev = p


def one(credit, label, sets, expect, src, glob=OWN):
    CASES.append((credit, label, src, glob, sets, expect))


def fmt(t):
    return ("%g%%" % round(t * 100, 4)) if isinstance(t, float) and t < 1.5 else str(t)


# ---------------- Sustainable Site Planning ----------------
ladder("SSP CR2", "Equipment", "SSP2_Share", "SSP2_P1", [(0.10, 1)], G + "9 (underlined >, at least 10%)")
ladder("SSP CR2", "EV-ready", "SSP2_ReadyShare", "SSP2_P2", [(0.10, 1)], G + "9")
one("SSP CR2 Ex", "Exemplary at 20%", {"SSP2_Share": 0.20}, {"Ex_SSP2": "Yes"}, G + "10")
one("SSP CR2 Ex", "Exemplary just below 20%", {"SSP2_Share": 0.1999}, {"Ex_SSP2": "No"}, G + "10")
ladder("SSP CR3", "Option 1 vegetation", "SSP3_VegPct", "SSP3_P1", [(0.20, 1), (0.30, 2)], G + "11 (underlined >)")
one("SSP CR3 Opt3", "Turf 20% and native 60% (both at limit)", {"SSP3_TurfPct": 0.20, "SSP3_NatPct": 0.60}, {"SSP3_P3": 1}, G + "13 (turf at most 20%, native at least 60%)")
one("SSP CR3 Opt3", "Turf just above 20%", {"SSP3_TurfPct": 0.2001, "SSP3_NatPct": 0.70}, {"SSP3_P3": 0}, G + "13")
one("SSP CR3 Opt3", "Native just below 60%", {"SSP3_TurfPct": 0.10, "SSP3_NatPct": 0.5999}, {"SSP3_P3": 0}, G + "13")
one("SSP CR3 Ex", "Exemplary: vegetation at 40%", {"SSP3_VegPct": 0.40}, {"Ex_SSP3": "Yes"}, G + "13")
one("SSP CR3 Ex", "Exemplary: vegetation just below 40% (turf present)", {"SSP3_VegPct": 0.3999}, {"Ex_SSP3": "No"}, G + "13")
ladder("SSP CR4", "Option 1 non-roof", "SSP4_NRPct", "SSP4_P1", [(0.50, 1), (0.75, 2)], G + "14 (underlined >)")
one("SSP CR4 Opt2", "Roof high-reflective at exactly 95% (plain >)", {"SSP4_HiPct": 0.95, "SSP4_VegPct": 0.10}, {"SSP4_P2": 0}, G + "14 (plain >, more than 95%)")
one("SSP CR4 Opt2", "Roof high-reflective just above 95%", {"SSP4_HiPct": 0.9501, "SSP4_VegPct": 0.10}, {"SSP4_P2": 1}, G + "14")
one("SSP CR4 Opt2", "Roof vegetation at exactly 75% (plain >)", {"SSP4_HiPct": 0.10, "SSP4_VegPct": 0.75}, {"SSP4_P2": 0}, G + "15 (plain >, more than 75%)")
one("SSP CR4 Opt2", "Roof vegetation just above 75%", {"SSP4_HiPct": 0.10, "SSP4_VegPct": 0.7501}, {"SSP4_P2": 1}, G + "15")
one("SSP CR4 Ex", "Exemplary: non-roof at 95%", {"SSP4_NRPct": 0.95, "SSP4_VegPct": 0.10}, {"Ex_SSP4": "Yes"}, G + "15")
one("SSP CR4 Ex", "Exemplary: non-roof just below 95%", {"SSP4_NRPct": 0.9499, "SSP4_VegPct": 0.10}, {"Ex_SSP4": "No"}, G + "15")
# accessible parking (SSP MR3) and construction toilets (SSP CR... workforce)
one("SSP Access", "Accessible parking: 100 spaces = 4", {"Park_Total": 100}, {"SSP3_ParkReq": 4}, G + "5")
one("SSP Access", "Accessible parking: 101 spaces = 6", {"Park_Total": 101}, {"SSP3_ParkReq": 6}, G + "5")
one("SSP Access", "Accessible parking: 200 spaces = 6", {"Park_Total": 200}, {"SSP3_ParkReq": 6}, G + "5")
one("SSP Access", "Accessible parking: 201 spaces = 7", {"Park_Total": 201}, {"SSP3_ParkReq": 7}, G + "5")
one("SSP Access", "Accessible parking: 540 spaces = 10", {"Park_Total": 540}, {"SSP3_ParkReq": 10}, G + "5")
one("SSP Workers", "Toilet seats: 100 workers = 3", {"SSP2_Workers": 100}, {"SSP2_SeatReq": 3}, G + "4")
one("SSP Workers", "Toilet seats: 250 workers = 5", {"SSP2_Workers": 250}, {"SSP2_SeatReq": 5}, G + "4")
one("SSP Trees", "Tree saplings: 10,000 m2 site = 125", {"Site_Area": 10000}, {"SSP3_TreeReq": 125}, G + "12 (one per 80 m2)")

# ---------------- Water Conservation ----------------
ladder("WC CR3", "Fixture savings", "WC3_Sav", "R_WC_3_PTS", [(0.15, 1), (0.20, 2), (0.25, 3), (0.30, 4), (0.35, 5)], G + "29")
ladder("WC CR4", "Irrigation savings", "WC4_Sav", "R_WC_4_PTS", [(0.20, 1), (0.30, 2)], G + "30")
one("WC CR4 Ex", "Exemplary at exactly 40% (text: more than 40%)", {"WC4_PotSav": 0.40}, {"Ex_WC4": "No"}, G + "31")
one("WC CR4 Ex", "Exemplary just above 40%", {"WC4_PotSav": 0.4001}, {"Ex_WC4": "Yes"}, G + "31")
ladder("WC CR6", "Water performance ratio", "WC6_Ratio", "WC6_P1", [(0.25, 1), (0.35, 2), (0.50, 3)], G + "33 (underlined >)")
one("WC CR6 Ex", "Exemplary at 65%", {"WC6_Ratio": 0.65}, {"Ex_WC6": "Yes"}, G + "34")
one("WC CR6 Ex", "Exemplary just below 65%", {"WC6_Ratio": 0.6499}, {"Ex_WC6": "No"}, G + "34")

# ---------------- Energy Efficiency ----------------
ladder("EE CR1", "Case A passive saving", "EE1_Sav", "EE1_PA", [(0.02, 1), (0.04, 2)], G + "46 (underlined >)")
EC_O = [(0.06, 1), (0.08, 2), (0.10, 3), (0.12, 4), (0.14, 5), (0.16, 6), (0.18, 7), (0.20, 8), (0.22, 9), (0.24, 10)]
EC_T = [(0.04, 1), (0.06, 2), (0.08, 3), (0.10, 4), (0.12, 5), (0.14, 6), (0.16, 7), (0.18, 8), (0.20, 9), (0.22, 10), (0.24, 11), (0.26, 12), (0.28, 13)]
EC_R = [(0.02, 1), (0.04, 2), (0.06, 3), (0.08, 4), (0.10, 5), (0.12, 6), (0.14, 7), (0.16, 8), (0.18, 9), (0.20, 10), (0.22, 11), (0.24, 12), (0.26, 13)]
AS_O = [(0.01, 1), (0.015, 2), (0.02, 3), (0.025, 4), (0.03, 5), (0.035, 6), (0.04, 7), (0.045, 8), (0.05, 9), (0.055, 10)]
AS_T = [(0.005, 1), (0.01, 2), (0.015, 3), (0.02, 4), (0.025, 5), (0.03, 6), (0.035, 7), (0.04, 8), (0.045, 9), (0.05, 10), (0.055, 11), (0.06, 12), (0.065, 13)]
AS_R = [(0.005, 2), (0.01, 3), (0.015, 4), (0.02, 5), (0.025, 6), (0.03, 7), (0.035, 8), (0.04, 9), (0.045, 10), (0.05, 11), (0.055, 12), (0.06, 13)]
ladder("EE CR2", "ECSBC owner", "EE_Sav", "EE2_P1", EC_O, G + "49")
one("EE CR2", "ECSBC owner capped at 10 (26% saving)", {"EE_Sav": 0.26}, {"EE2_P1": 10}, G + "49")
one("EE CR2", "Tenant without lease clauses: no Option 1 points (10% saving)", {"EE_Sav": 0.10}, {"EE2_P1": 0}, G + "49 and EE MR2 (lease agreements for tenant-occupied)", glob={"Is_Tenant": 1, "Is_Reno": 0})
ladder("EE CR2", "ECSBC tenant", "EE_Sav", "EE2_P1", EC_T, G + "49", glob=TEN)
ladder("EE CR2", "ECSBC major renovation", "EE_Sav", "EE2_P1", EC_R, G + "49", glob=REN)
ladder("EE CR2", "ASHRAE owner", "EE_Sav", "EE2_P1", AS_O, G + "49-50", glob=ASH)
ladder("EE CR2", "ASHRAE tenant", "EE_Sav", "EE2_P1", AS_T, G + "49-50", glob=dict(ASH, **TEN))
ladder("EE CR2", "ASHRAE major renovation", "EE_Sav", "EE2_P1", AS_R, G + "49-50", glob=dict(ASH, **REN))
one("EE CR2 Ex", "Exemplary ECSBC owner at exactly 24% (text: more than)", {"EE_Sav": 0.24}, {"Ex_EE2": "No"}, G + "53")
one("EE CR2 Ex", "Exemplary ECSBC owner above 24%", {"EE_Sav": 0.2401}, {"Ex_EE2": "Yes"}, G + "53")
ON_O = [(0.02 * (i + 1), i + 1) for i in range(10)]
ON_T = [(0.01 * (i + 1), i + 4) for i in range(7)]
ladder("EE CR3", "On-site RE owner", "EE3_OnPct", "EE3_P1", [(round(t, 4), p) for t, p in ON_O], G + "54 (underlined >)")
ladder("EE CR3", "On-site RE tenant", "EE3_OnPct", "EE3_P1", [(round(t, 4), p) for t, p in ON_T], G + "54", glob=TEN)
ladder("EE CR3 Com", "Combination owner", "EE3_ComPct", "EE3_P3", [(0.10, 1), (0.20, 2), (0.30, 3), (0.40, 4), (0.50, 5), (0.60, 6), (0.70, 7), (0.80, 8), (0.90, 9), (0.95, 10)], G + "55")
ladder("EE CR3 Com", "Combination tenant", "EE3_ComPct", "EE3_P3", [(0.05 * (i + 1), i + 1) for i in range(10)], G + "55", glob=TEN)
one("EE CR3 Ex", "Exemplary owner at 22%", {"EE3_OnPct": 0.22}, {"Ex_EE3": "Yes"}, G + "56")
one("EE CR3 Ex", "Exemplary owner just below 22%", {"EE3_OnPct": 0.2199}, {"Ex_EE3": "No"}, G + "56")

# ---------------- Building Materials & Resources ----------------
one("BMR CR3", "Landscape waste 50% with all organic waste = 1", {"BMR_LandPct": 0.50, "BMR_OrgPct": 1}, {"BMR3_P1": 1}, G + "70")
one("BMR CR3", "Landscape waste just below 50% = 0", {"BMR_LandPct": 0.4999, "BMR_OrgPct": 1}, {"BMR3_P1": 0}, G + "70")
one("BMR CR3", "Landscape waste 95% = 2", {"BMR_LandPct": 0.95, "BMR_OrgPct": 1}, {"BMR3_P1": 2}, G + "70")
one("BMR CR3", "Landscape waste just below 95% = 1", {"BMR_LandPct": 0.9499, "BMR_OrgPct": 1}, {"BMR3_P1": 1}, G + "70")
one("BMR CR3", "Organic waste below 100% = 0", {"BMR_LandPct": 0.95, "BMR_OrgPct": 0.99}, {"BMR3_P1": 0}, G + "70")

# ---------------- IEQ ----------------
ladder("IEQ CR5", "UDI owner", "IEQ5_Pct", "IEQ5_P1", [(0.40, 1), (0.45, 2), (0.50, 3)], G + "84")
ladder("IEQ CR5", "UDI tenant", "IEQ5_Pct", "IEQ5_P1", [(0.40, 1), (0.50, 2)], G + "84", glob=TEN)
ladder("IEQ CR5 Sens", "Daylight sensors", "IEQ5_SensPct", "IEQ5_P2", [(0.25, 1), (0.50, 2)], G + "85")
one("IEQ CR5 Ex", "Exemplary owner at 60%", {"IEQ5_Pct": 0.60}, {"Ex_IEQ5": "Yes"}, G + "85")
one("IEQ CR5 Ex", "Exemplary owner just below 60%", {"IEQ5_Pct": 0.5999}, {"Ex_IEQ5": "No"}, G + "85")

# ---------------- Certification levels ----------------
for tot, lev in ((49, "Below Certified (needs 50)"), (50, "Certified"), (59, "Certified"), (60, "Silver"), (69, "Silver"), (70, "Gold"), (79, "Gold"), (80, "Platinum"), (100, "Platinum")):
    one("Level", "%d points" % tot, {"Total_Points": tot}, {"Cert_Level": lev}, "V4.0 guide, Certification Levels table (introduction, page x)")

# ---------------- Calculations on the worked example (hand-calculated) ----------------
CALC = "Hand calculation of the worked example inputs"
one("Calc", "Fixture baseline water use (kL/day)", {}, {"WC2_Base_KLD": 97.65}, CALC)
one("Calc", "Roof + non-roof run-off area (m2)", {}, {"RWH_RA": 6025}, CALC)
one("Calc", "Rainwater capture required (m3)", {}, {"RWH_Req": 178.9425}, CALC)
one("Calc", "Organic waste (kg/day)", {}, {"BMR_Org": 198}, CALC)
one("Calc", "Landscape waste (kg/day)", {}, {"BMR_Land": 920}, CALC)
one("Calc", "Energy saving over base case", {}, {"EE_Sav": 0.307}, CALC)
one("Calc", "On-site RE generation (kWh/year)", {}, {"EE3_On": 435000}, CALC)
one("Calc", "Embodied carbon A1-A3 (kgCO2e)", {}, {"EC_A13": 14405000}, CALC)
one("Calc", "Embodied carbon A4 transport (kgCO2e)", {}, {"EC_A4": 868935}, CALC)
one("Calc", "Total parking spaces", {}, {"Park_Total": 540}, CALC)
