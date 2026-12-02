"""Verification cases for IGBC Green Factory Building V2.0 with the First Addendum (April 2025). Expected values typed from the guide;
page numbers are PDF pages of fac_v2_add1.pdf (consolidated guide). Every points table prints an underlined > (at least), except SSP CR4
(plain >, more than), checked on the page images."""
RATING = "IGBC Green Factory Building V2.0"
G = "Factory V2.0 guide PDF p."
EPS = 0.0001
CASES = []
EXI = {"Fac_Type": "Existing factory"}


def ladder(credit, label, metric, out, steps, src, glob=None, extra=None, lo=0):
    prev = lo
    for t, p in steps:
        CASES.append((credit, "%s: %s just below %s" % (label, metric, pc(t)), src, glob or {}, dict({metric: round(t - EPS, 6)}, **(extra or {})), {out: prev}))
        CASES.append((credit, "%s: %s at %s" % (label, metric, pc(t)), src, glob or {}, dict({metric: t}, **(extra or {})), {out: p}))
        prev = p


def ladder_strict(credit, label, metric, out, steps, src, glob=None, extra=None):
    prev = 0
    for t, p in steps:
        CASES.append((credit, "%s: %s at %s (not more than)" % (label, metric, pc(t)), src, glob or {}, dict({metric: t}, **(extra or {})), {out: prev}))
        CASES.append((credit, "%s: %s just above %s" % (label, metric, pc(t)), src, glob or {}, dict({metric: round(t + EPS, 6)}, **(extra or {})), {out: p}))
        prev = p


def one(credit, label, sets, expect, src, glob=None):
    CASES.append((credit, label, src, glob or {}, sets, expect))


def pc(t):
    return "%g%%" % round(t * 100, 4) if t < 1.5 else str(t)


ladder("SSP CR3 O1", "Natural topography / landscape", "SSP3_RetPct", "SSP3_P1", [(0.20, 1), (0.30, 2)], G + "24")
ladder("SSP CR3 O2", "Vegetation on ground and structures", "SSP3_VegPct", "SSP3_P2", [(0.30, 1), (0.40, 2)], G + "25")
one("SSP CR3 Ex", "Exemplary: exactly 40% (credit says more than 40%)", {"SSP3_RetPct": 0.40}, {"Ex_SSP3": "No"}, G + "25")
one("SSP CR3 Ex", "Exemplary: above 40%", {"SSP3_RetPct": 0.4001}, {"Ex_SSP3": "Yes"}, G + "25")
ladder_strict("SSP CR4 R", "Roof (plain >)", "SSP4_RoofPct", "SSP4_P1", [(0.50, 1), (0.75, 2)], G + "26")
ladder_strict("SSP CR4 N", "Non-roof (plain >)", "SSP4_NRPct", "SSP4_P2", [(0.50, 1), (0.75, 2)], G + "26")
one("SSP CR4", "Roof and non-roof both above 75% = 4", {"SSP4_RoofPct": 0.80, "SSP4_NRPct": 0.80}, {"R_SSP_4_PTS": 4}, G + "26")
one("SSP CR4 Ex", "Exemplary at 95% of roof", {"SSP4_RoofPct": 0.95}, {"Ex_SSP4": "Yes"}, G + "27")
ladder("SSP CR5", "EV charging share of parking", "SSP5_EVPct", "SSP5_P1", [(0.10, 1), (0.20, 2)], G + "28")
one("SSP CR1", "Public transport exactly 2.0 km", {"SSP1_Dist": 2000, "SSP1_Shuttle": None}, {"R_SSP_1_PTS": 1}, G + "22")
one("SSP CR1", "Public transport 2,001 m and no shuttle", {"SSP1_Dist": 2001, "SSP1_Shuttle": None}, {"R_SSP_1_PTS": 0}, G + "22")
one("SSP CR1 S", "Shuttle for 50% of employees", {"SSP1_Dist": None, "SSP1_Shuttle": 0.50}, {"R_SSP_1_PTS": 1}, G + "22")
one("SSP CR2", "Three amenities in each category = 2", {"SSP2_N1": 3, "SSP2_N2": 3}, {"R_SSP_2_PTS": 2}, G + "23")
one("SSP CR2", "Two Category 1 and three Category 2 = 1", {"SSP2_N1": 2, "SSP2_N2": 3}, {"R_SSP_2_PTS": 1}, G + "23")
one("SSP CR8", "Two awareness activities = 1", {"SSP8_N": 2}, {"R_SSP_8_PTS": 1}, G + "31")
one("SSP CR8", "One awareness activity = 0", {"SSP8_N": 1}, {"R_SSP_8_PTS": 0}, G + "31")
one("WC CR1", "Turf 20% = 2 turf points", {"WC1_TurfPct": 0.20, "WC1_App": "Yes"}, {"WC1_P1": 2}, G + "36 (underlined <= 20%)")
one("WC CR1", "Turf 30% = 1 turf point", {"WC1_TurfPct": 0.30, "WC1_App": "Yes"}, {"WC1_P1": 1}, G + "36 (underlined <= 30%)")
one("WC CR1", "Turf just above 30% = 0", {"WC1_TurfPct": 0.3001, "WC1_App": "Yes"}, {"WC1_P1": 0}, G + "36")
one("WC CR1", "Native 30% = 1", {"WC1_NatPct": 0.30, "WC1_App": "Yes"}, {"WC1_P2": 1}, G + "36 (underlined >= 30%)")
one("WC CR1", "Native just below 30% = 0", {"WC1_NatPct": 0.2999, "WC1_App": "Yes"}, {"WC1_P2": 0}, G + "36")
one("WC CR1 A", "Landscape below 15% of site: not applicable", {"WC1_LandPct": 0.1499}, {"WC1_App": "No – less than 15% of site landscaped"}, G + "36")
one("WC CR2", "Three irrigation measures = 1", {"WC2_N": 3, "WC1_App": "Yes"}, {"R_WC_2_PTS": 1}, G + "37")
one("WC CR2", "Four irrigation measures = 2", {"WC2_N": 4, "WC1_App": "Yes"}, {"R_WC_2_PTS": 2}, G + "37")
for avg, band, mr, a2, a3, a4, aex in ((400, "up to 500", 0.06, 0.08, 0.10, 0.12, 0.14), (600, "501-700", 0.045, 0.06, 0.075, 0.09, 0.11), (900, "701 and above", 0.03, 0.04, 0.05, 0.06, 0.08)):
    one("WC MR1", "Mandatory capture, band %s mm = %g%%" % (band, mr * 100), {"RWH_Avg": avg}, {"RWH_ReqPct": mr}, G + "33-34")
    one("WC CR3 A%d" % avg, "Case A band %s: %g%% = 2" % (band, a2 * 100), {"RWH_Avg": avg, "RWH_Ach": a2}, {"RWH_Pts": 2}, G + "38")
    one("WC CR3 B%d" % avg, "Case A band %s: just below %g%% = 2" % (band, a3 * 100), {"RWH_Avg": avg, "RWH_Ach": round(a3 - EPS, 6)}, {"RWH_Pts": 2}, G + "38")
    one("WC CR3 C%d" % avg, "Case A band %s: %g%% = 4" % (band, a4 * 100), {"RWH_Avg": avg, "RWH_Ach": a4}, {"RWH_Pts": 4}, G + "38")
    one("WC CR3 E%d" % avg, "Case A band %s: exemplary at %g%%" % (band, aex * 100), {"RWH_Avg": avg, "RWH_Ach": aex}, {"Ex_WC3": "Yes"}, G + "39")
for avg, b2, b4 in ((400, 0.04, 0.08), (600, 0.03, 0.06), (900, 0.02, 0.04)):
    one("WC CR3 CaseB%d" % avg, "Case B, %d mm: %g%% = 2" % (avg, b2 * 100), {"RWH_Avg": avg, "RWH_Ach": b2, "RWH_Case": "Case B – high water table"}, {"RWH_Pts": 2}, G + "38")
    one("WC CR3 CaseB4%d" % avg, "Case B, %d mm: %g%% = 4" % (avg, b4 * 100), {"RWH_Avg": avg, "RWH_Ach": b4, "RWH_Case": "Case B – high water table"}, {"RWH_Pts": 4}, G + "38")
one("WC CR4", "CETP route with connection agreement = 1", {"WC4_Route": "Industrial park CETP", "WC4_CETP": "Yes", "WC4_Gen": 50, "WC4_Cap": 0}, {"R_WC_4_PTS": 1}, G + "40 (Addendum 1)")
one("WC CR4", "CETP route without agreement = 0", {"WC4_Route": "Industrial park CETP", "WC4_CETP": "No"}, {"R_WC_4_PTS": 0}, G + "40")
one("WC CR4", "On-site treatment of 90% = 0", {"WC4_Share": 0.9}, {"R_WC_4_PTS": 0}, G + "40")
ladder("WC CR5", "Share metered", "WC5_Pct", "R_WC_5_PTS", [(0.80, 1), (0.90, 2)], G + "41")
ladder("WC CR6", "Savings over baseline", "WC6_Sav", "R_WC_6_PTS", [(0.15, 1), (0.20, 2), (0.25, 3), (0.30, 4)], G + "42")
one("WC CR6 Ex", "Exemplary at 35%", {"WC2_SavBase": 0.35}, {"Ex_WC6": "Yes"}, G + "43")
one("WC CR6 Ex", "Exemplary just below 35%", {"WC2_SavBase": 0.3499}, {"Ex_WC6": "No"}, G + "43")
ladder("WC CR7", "Water performance ratio", "WC7_WPR", "R_WC_7_PTS", [(0.40, 1), (0.50, 2), (0.60, 3), (0.70, 4)], G + "44")
one("WC CR7 Ex", "Exemplary: exactly 75% (credit says more than)", {"WC7_WPR": 0.75}, {"Ex_WC7": "No"}, G + "44")
one("EE CR1", "Refrigerant index exactly 13 complies", {"EE1_Val": 13}, {"R_EE_1_PTS": 1}, G + "52 (underlined <= 13)")
one("EE CR1", "Refrigerant index 13.01 fails", {"EE1_Val": 13.01}, {"R_EE_1_PTS": 0}, G + "52")
one("EE CR1 Ex", "Exemplary: average GWP 499", {"EE1_GWP": 499}, {"Ex_EE1": "Yes"}, G + "53")
one("EE CR1 Ex", "Exemplary: average GWP 500", {"EE1_GWP": 500}, {"Ex_EE1": "No"}, G + "53")
ladder("EE CR2 L", "Interior LPD below ECBC 2017", "EE2_LPDRed", "EE2_PLight", [(0.30, 1), (0.50, 2)], G + "55", extra={"EE2_Ctrl": 0})
one("EE CR2 C", "Automatic control of 50% of lighting load = 1", {"EE2_LPDRed": 0, "EE2_Ctrl": 0.50}, {"EE2_PLight": 1}, G + "55")
for s, p in ((2, 0), (3, 1), (4, 2), (5, 4)):
    one("EE CR2 H%d" % s, "Case A chillers BEE %d-star = %d" % (s, p), {"EE2_HCase": "Case A – chillers", "EE2_ChStar": s}, {"EE2_PHvac": p}, G + "56")
one("EE CR2 HB", "Case B: AC 5-star + HVLS + evaporative = 4", {"EE2_HCase": "Case B – other / non-conditioned", "EE2_ACStar": 5}, {"EE2_PHvac": 4}, G + "56")
one("EE CR2 P", "Prescriptive total capped at 12", {"EE2_PEnv": 3, "EE2_PLight": 3, "EE2_PHvac": 4, "EE2_PLec": 2, "EE_PresOK": "Compliant"}, {"EE2_PB": 12}, G + "54")
ladder("EE CR2 N", "Simulation, new factory", "EE_Sav", "EE2_PA", [(round(0.025 * k, 4), k) for k in range(1, 13)], G + "57")
ladder("EE CR2 X", "Simulation, existing factory", "EE_Sav", "EE2_PA", [(round(0.02 * k, 4), k) for k in range(1, 13)], G + "57", glob=EXI)
one("EE CR2 Ex", "Exemplary new: exactly 35% (credit says more than)", {"EE_Sav": 0.35, "EE_Route": "Option 2 – simulation"}, {"Ex_EE2": "No"}, G + "57")
one("EE CR2 Ex", "Exemplary new: above 35%", {"EE_Sav": 0.3501, "EE_Route": "Option 2 – simulation"}, {"Ex_EE2": "Yes"}, G + "57")
one("EE CR2 Ex", "Exemplary existing: above 26%", {"EE_Sav": 0.2601, "EE_Route": "Option 2 – simulation"}, {"Ex_EE2": "Yes"}, G + "57", glob=EXI)
ladder("EE CR3", "Renewable share of non-process energy", "EE3_Pct", "R_EE_3_PTS", [(round(0.30 + 0.10 * k, 4), k + 1) for k in range(8)], G + "58")
one("EE CR4", "DG sets below 50% of load: not applicable", {"EE4_DGShare": 0.4999}, {"EE4_App": "No – DG sets cater to less than 50% of the load"}, G + "59")
one("EE CR4", "DG sets at 50% of load: applicable", {"EE4_DGShare": 0.50}, {"EE4_App": "Yes"}, G + "59")
one("EE CR5", "Three sub-meters = 1", {"EE5_N": 3}, {"R_EE_5_PTS": 1}, G + "60")
one("EE CR5", "Four sub-meters = 2", {"EE5_N": 4}, {"R_EE_5_PTS": 2}, G + "60")
ladder("MR CR1", "Eco-labelled share, new factory", "MR1_Eco", "R_MR_1_PTS", [(0.10, 1), (0.20, 2)], G + "63", extra={"MR1_Policy": "Yes"})
one("MR CR1 X", "Existing factory with policy = 1", {"MR1_Policy": "Yes", "MR1_Eco": 0}, {"R_MR_1_PTS": 1}, G + "63", glob=EXI)
one("MR CR2", "Food 75% and garden 25% = 2", {"MR2_Food": 0.75, "MR2_Garden": 0.25}, {"R_MR_2_PTS": 2}, G + "64")
one("MR CR2", "Food and garden just below = 0", {"MR2_Food": 0.7499, "MR2_Garden": 0.2499}, {"R_MR_2_PTS": 0}, G + "64")
ladder("MR CR3", "Construction waste diverted", "MR3_Div", "R_MR_3_PTS", [(0.75, 1), (0.95, 2)], G + "65")
one("MR CR3 X", "Existing factory: not applicable", {"MR3_Div": 0.95}, {"R_MR_3_PTS": 0}, G + "65", glob=EXI)
ladder("MR CR4", "Recycled content", "MR4_Pct", "R_MR_4_PTS", [(0.05, 1), (0.15, 2), (0.25, 3)], G + "66")
one("MR CR4 Ex", "Exemplary at 30%", {"MR4_Pct": 0.30}, {"Ex_MR4": "Yes"}, G + "66")
ladder("MR CR5", "Local materials", "MR5_Pct", "R_MR_5_PTS", [(0.25, 1), (0.50, 2), (0.75, 3)], G + "67")
ladder("MR CR6", "Salvaged materials", "MR6_Pct", "R_MR_6_PTS", [(0.025, 1), (0.05, 2)], G + "68")
one("MR CR6 Ex", "Exemplary at 10%", {"MR6_Pct": 0.10}, {"Ex_MR6": "Yes"}, G + "68")
ladder("MR CR7", "Eco-friendly wood", "MR7_Pct", "R_MR_7_PTS", [(0.75, 1), (0.95, 2)], G + "69")
one("MR CR7 X", "Existing factory: not applicable", {"MR7_Pct": 0.95}, {"R_MR_7_PTS": 0}, G + "69", glob=EXI)
ladder("IEQ CR1 A", "AC spaces: fresh air above MR2", "IEQ1_AC", "IEQ1_P", [(0.15, 1), (0.20, 2), (0.25, 3), (0.30, 4)], G + "74", extra={"IEQ1_NV": None, "IEQ1_MV": None})
ladder("IEQ CR1 N", "Naturally ventilated: openings / carpet", "IEQ1_NV", "IEQ1_P", [(0.03, 1), (0.04, 2), (0.05, 3), (0.06, 4)], G + "74", extra={"IEQ1_AC": None, "IEQ1_MV": None})
ladder("IEQ CR1 M", "Mechanically ventilated: air changes above MR2", "IEQ1_MV", "IEQ1_P", [(0.15, 1), (0.20, 2), (0.25, 3), (0.30, 4)], G + "74", extra={"IEQ1_AC": None, "IEQ1_NV": None})
one("IEQ CR5", "80% of measurements in Class C = 1", {"IEQ5_Pct": 0.80}, {"R_IEQ_5_PTS": 2}, G + "79 (plus CO2 sensors in the sample)")
one("IEQ CR5", "Just below 80% = 0 for Option 1", {"IEQ5_Pct": 0.7999}, {"R_IEQ_5_PTS": 1}, G + "79")
ladder("IEQ CR6 M", "UDI, multi floor", "IEQ6_Pct", "R_IEQ_6_PTS", [(0.10, 1), (0.15, 2), (0.20, 3), (0.25, 4), (0.30, 5)], G + "81", extra={"Day_Type": "Multi floor"})
ladder("IEQ CR6 C", "UDI, combination", "IEQ6_Pct", "R_IEQ_6_PTS", [(0.20, 1), (0.25, 2), (0.30, 3), (0.35, 4), (0.40, 5)], G + "81", extra={"Day_Type": "Combination"})
ladder("IEQ CR6 S", "UDI, single floor", "IEQ6_Pct", "R_IEQ_6_PTS", [(0.30, 1), (0.35, 2), (0.40, 3), (0.45, 4), (0.50, 5)], G + "81", extra={"Day_Type": "Single floor"})
one("IEQ CR6 Ex", "Exemplary: exactly 60% (more than needed)", {"IEQ6_Pct": 0.60}, {"Ex_IEQ6": "No"}, G + "81")
one("IEQ CR7", "Three games = 1 (no break-out)", {"IEQ7_Games": 3, "IEQ7_Cap": 0}, {"R_IEQ_7_PTS": 1}, G + "82")
one("IEQ CR7", "Two games = 0 (no break-out)", {"IEQ7_Games": 2, "IEQ7_Cap": 0}, {"R_IEQ_7_PTS": 0}, G + "82")
one("IEQ CR7 B", "Break-out for 5% of a 300-person shift (15) = 1", {"IEQ7_Games": 0, "Shift_Max": 300, "IEQ7_Cap": 15}, {"R_IEQ_7_PTS": 1}, G + "82")
one("IEQ CR7 B", "Break-out for 14 of 300 = 0", {"IEQ7_Games": 0, "Shift_Max": 300, "IEQ7_Cap": 14}, {"R_IEQ_7_PTS": 0}, G + "82")
one("ID CR1", "Existing factory capped at 4", {"ID1_PA": 5, "ID1_PB": 0}, {"R_ID_1_PTS": 4}, G + "84", glob=EXI)
one("ID CR1", "New factory capped at 5", {"ID1_PA": 5, "ID1_PB": 2}, {"R_ID_1_PTS": 5}, G + "84")
for tot, lev in ((49, "Below Certified (needs 50)"), (50, "Certified"), (59, "Certified"), (60, "Silver"), (69, "Silver"), (70, "Gold"), (79, "Gold"), (80, "Platinum"), (100, "Platinum")):
    one("Level", "New factory: %d points" % tot, {"Total_Points": tot}, {"Cert_Level": lev}, G + "14")
for tot, lev in ((42, "Below Certified (needs 43)"), (43, "Certified"), (50, "Certified"), (51, "Silver"), (58, "Silver"), (59, "Gold"), (67, "Gold"), (68, "Platinum"), (85, "Platinum")):
    one("Level X", "Existing factory: %d points" % tot, {"Total_Points": tot}, {"Cert_Level": lev}, G + "14", glob=EXI)
