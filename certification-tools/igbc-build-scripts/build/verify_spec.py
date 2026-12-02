"""Verification cases for IGBC Green Homes V3.0 (Abridged reference guide). Expected values are typed from the guide; page
numbers are PDF page numbers of homes_v3_main.pdf. The guide prints an underlined > (at least) in its points tables."""
RATING = "IGBC Green Homes V3.0"
G = "Homes V3.0 guide, PDF p."
EPS = 0.0001
CASES = []
SIM = {"EE_Approach": "Simulation"}


def ladder(credit, label, metric, out, steps, src, glob=None, extra=None, lo=0):
    prev = lo
    for t, p in steps:
        CASES.append((credit, "%s: %s just below %s" % (label, metric, pc(t)), src, glob or {}, dict({metric: round(t - EPS, 6)}, **(extra or {})), {out: prev}))
        CASES.append((credit, "%s: %s at %s" % (label, metric, pc(t)), src, glob or {}, dict({metric: t}, **(extra or {})), {out: p}))
        prev = p


def one(credit, label, sets, expect, src, glob=None):
    CASES.append((credit, label, src, glob or {}, sets, expect))


def pc(t):
    return "%g%%" % round(t * 100, 4)


# Sustainable Design
ladder("SD CR5", "EV charging", "SD5_EVPct", "SD5_EVPts", [(0.20, 1), (0.30, 2)], G + "37")
one("SD CR1 Ex", "Exemplary at exactly 50% (text: more than 50%)", {"SD1_PctB": 0.50}, {"Ex_SD1": "No"}, G + "29")
one("SD CR1 Ex", "Exemplary just above 50%", {"SD1_PctB": 0.5001}, {"Ex_SD1": "Yes"}, G + "29")
# Water Conservation
ladder("WC CR1", "Fixture savings", "WC1_Savings", "R_WC_1_PTS", [(0.10, 1), (0.15, 2), (0.20, 3), (0.25, 4), (0.30, 5), (0.35, 6)], G + "54 (table prints '< 10 % less than baseline'; read with the 'at least 10% lower' compliance text on p.53)")
one("WC CR1 Ex", "Exemplary at 40%", {"WC1_Savings": 0.40}, {"Ex_WC1": "Yes"}, G + "54")
one("WC CR1 Ex", "Exemplary just below 40%", {"WC1_Savings": 0.3999}, {"Ex_WC1": "No"}, G + "54")
ladder("WC CR4 T", "Wastewater treated (reuse fixed at 36% = 0 pts)", "WC4_Treat", "R_WC_4_PTS", [(0.50, 1), (0.95, 2)], G + "60", extra={"WC4_Reuse": 0.36})
ladder("WC CR4 R", "Treated water reused (treatment fixed at 100% = 2 pts)", "WC4_Reuse", "R_WC_4_PTS", [(0.50, 3), (0.75, 4)], G + "60", extra={"WC4_Treat": 1}, lo=2)
# Energy Efficiency
ladder("EE CR1 LPD", "Lighting power density reduction", "EE1_LPDRed", "EE1_LPDPts", [(0.25, 1), (0.30, 2)], G + "77")
ladder("EE CR1 Sim", "Simulation: improvement over mandatory", "EE_SimSaving", "R_EE_1_PTS", [(0.025 * k, k) for k in range(1, 11)], G + "79", glob=SIM)
ladder("EE CR2", "Alternate water heating", "EE2_Pct", "R_EE_2_PTS", [(0.50, 1), (0.75, 2), (0.95, 3)], G + "83")
ladder("EE CR3", "Renewable energy for common area lighting", "EE3_Pct", "R_EE_3_PTS", [(0.25, 1), (0.50, 2), (0.75, 3), (0.95, 4)], G + "85")
# Materials & Resources
ladder("MR CR3", "Green certified products", "MR3_Pct", "R_MR_3_PTS", [(0.05, 1), (0.10, 2), (0.15, 3), (0.20, 4), (0.25, 5)], G + "95")
ladder("MR CR4", "Local materials", "MR4_Pct", "R_MR_4_PTS", [(0.50, 1), (0.75, 2)], G + "97")
ladder("MR CR5", "Eco-friendly wood", "MR5_Pct", "R_MR_5_PTS", [(0.50, 1), (0.75, 2)], G + "99")
ladder("MR CR6", "Alternative construction materials", "MR6_Pct", "R_MR_6_PTS", [(0.05, 1), (0.10, 2)], G + "101")
ladder("MR CR7", "Construction waste diverted", "MR7_Div", "R_MR_7_PTS", [(0.50, 1), (0.95, 2)], G + "103")
ladder("MR CR8", "Organic waste treated", "MR8_Treat", "R_MR_8_PTS", [(0.50, 1), (0.75, 2), (0.95, 3)], G + "105")
one("MR CR3 Ex", "Exemplary at 30%", {"MR3_Pct": 0.30}, {"Ex_MR3": "Yes"}, G + "95")
one("MR CR3 Ex", "Exemplary just below 30%", {"MR3_Pct": 0.2999}, {"Ex_MR3": "No"}, G + "95")
one("MR CR4 Ex", "Exemplary at exactly 95% (text: more than 95%)", {"MR4_Pct": 0.95}, {"Ex_MR4": "No"}, G + "98")
one("MR CR4 Ex", "Exemplary just above 95%", {"MR4_Pct": 0.9501}, {"Ex_MR4": "Yes"}, G + "98")
one("MR CR5 Ex", "Exemplary at exactly 95% (text: more than 95%)", {"MR5_Pct": 0.95}, {"Ex_MR5": "No"}, G + "99")
one("MR CR5 Ex", "Exemplary just above 95%", {"MR5_Pct": 0.9501}, {"Ex_MR5": "Yes"}, G + "99")
one("MR CR6 Ex", "Exemplary at 15%", {"MR6_Pct": 0.15}, {"Ex_MR6": "Yes"}, G + "101")
one("MR CR6 Ex", "Exemplary just below 15%", {"MR6_Pct": 0.1499}, {"Ex_MR6": "No"}, G + "101")
# Resident Health & Wellbeing
ladder("RHW CR1", "Enhanced daylighting (prescriptive)", "RHW1_MinRes", "R_RHW_1_PTS", [(0.75, 1), (0.95, 2)], G + "117")
ladder("RHW CR3", "Cross ventilation", "RHW3_Min", "R_RHW_3_PTS", [(0.25, 1), (0.50, 2), (0.75, 3), (0.95, 4)], G + "124")
ladder("RHW CR4", "Connectivity to exteriors", "RHW4_Min", "R_RHW_4_PTS", [(0.50, 1), (0.75, 2)], G + "126")
ladder("RHW CR6", "Physical wellbeing facilities", "RHW6_Pct", "R_RHW_6_PTS", [(0.025, 1), (0.05, 2)], G + "129")
# Certification levels
for tot, lev in ((49, "Below Certified (needs 50)"), (50, "Certified"), (59, "Certified"), (60, "Silver"), (69, "Silver"), (70, "Gold"), (79, "Gold"), (80, "Platinum"), (100, "Platinum")):
    one("Level", "%d points" % tot, {"Total_Points": tot}, {"Cert_Level": lev}, G + "22")
# Project roll-ups
one("Calc", "Total BUA = residential + commercial", {"BUA_Res": 12345, "BUA_Com": 655}, {"BUA_Total": 13000}, "Project Inputs definition")
