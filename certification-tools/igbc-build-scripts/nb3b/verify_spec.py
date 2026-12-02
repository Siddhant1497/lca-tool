"""Verification cases for IGBC Green New Buildings V3.0 (Addendum 5). Expected values typed from the guide; page numbers are PDF pages of
v3_main_fifth.pdf. Every points table prints an underlined > (at least), checked on the page images."""
RATING = "IGBC Green New Buildings V3.0"
G = "V3.0 guide PDF p."
EPS = 0.0001
CASES = []
TEN = {"Is_Tenant": 1, "Is_Reno": 0}
REN = {"Is_Reno": 1, "Is_Tenant": 0}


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


ladder("SA CR3", "Passive saving (Option 1)", "SA3_Sav", "SA3_P1", [(0.02, 1), (0.04, 2)], G + "28")
ladder("SSP CR4 O1", "Retained vegetation", "SSP4_RetPct", "SSP4_P1", [(0.15, 1), (0.20, 2)], G + "38")
ladder("SSP CR4 O2", "Vegetation ground + structures", "SSP4_VegPct", "SSP4_P2", [(0.30, 1), (0.40, 2)], G + "39")
one("SSP CR4 Ex", "Exemplary: 25% undisturbed", {"SSP4_RetPct": 0.25, "SSP4_VegPct": 0.2}, {"Ex_SSP4": "Yes"}, G + "132")
one("SSP CR4 Ex", "Exemplary: just below 25% undisturbed and 50% restored", {"SSP4_RetPct": 0.2499, "SSP4_VegPct": 0.4999}, {"Ex_SSP4": "No"}, G + "132")
one("SSP CR5", "Saplings: site of exactly 1 acre needs 8", {"Site_Area": 4046.86}, {"SSP5_Req": 8}, G + "40 (underlined < 1 acre)")
one("SSP CR5", "Saplings: 10,000 m2 site needs 12 per acre = 30", {"Site_Area": 10000}, {"SSP5_Req": 30}, G + "40")
ladder("SSP CR6 O1", "Non-roof treated", "SSP6_NRPct", "SSP6_P1", [(0.50, 1), (0.75, 2)], G + "42")
ladder("SSP CR6 O2", "Covered parking", "SSP6_ParkPct", "SSP6_P2", [(0.50, 1), (0.75, 2)], G + "43")
ladder("SSP CR7 O1", "High-SRI roof", "SSP7_HiPct", "SSP7_P1", [(0.75, 1), (0.95, 2)], G + "44")
ladder("SSP CR7 O2", "Vegetated roof", "SSP7_VegPct", "SSP7_P2", [(0.50, 1), (0.75, 2)], G + "45")
ladder("SSP CR7 O3", "SRI + vegetation", "SSP7_ComPct", "SSP7_P3", [(0.75, 1), (0.95, 2)], G + "45")
one("SSP CR9", "Preferred parking: 100 spaces = 1", {"Park_Total": 100}, {"SSP9_Req": 1}, G + "50")
one("SSP CR9", "Preferred parking: 101 spaces = 2", {"Park_Total": 101}, {"SSP9_Req": 2}, G + "50")
one("SSP CR9", "Preferred parking: 350 spaces = 2", {"Park_Total": 350}, {"SSP9_Req": 2}, G + "50")
one("SSP CR9", "Preferred parking: 351 spaces = 3", {"Park_Total": 351}, {"SSP9_Req": 3}, G + "50")
one("SSP CR10", "Seats: 100 workers = 3", {"SSP10_Workers": 100}, {"SSP10_Req": 3}, G + "51")
one("SSP CR10", "Seats: 250 workers = 5", {"SSP10_Workers": 250}, {"SSP10_Req": 5}, G + "51")
ladder("WC CR1", "Turf share (at most 30%)", "WC1_NatPct", "WC1_P2", [(0.30, 1)], G + "61 (underlined >= 30% native)")
one("WC CR1 T", "Turf share at 30% earns the turf point", {"WC1_TurfPct": 0.30}, {"WC1_P1": 1}, G + "61 (underlined <= 30%)")
one("WC CR1 T", "Turf share just above 30% loses it", {"WC1_TurfPct": 0.3001}, {"WC1_P1": 0}, G + "61")
ladder("WC CR4", "Fixture savings", "WC4_Sav", "R_WC_4_PTS", [(0.08, 1), (0.12, 2), (0.16, 3), (0.20, 4), (0.24, 5)], G + "68")
one("WC CR4 Ex", "Exemplary at 28%", {"WC2_SavBase": 0.28}, {"Ex_WC4": "Yes"}, G + "132")
one("WC CR4 Ex", "Exemplary just below 28%", {"WC2_SavBase": 0.2799}, {"Ex_WC4": "No"}, G + "132")
ladder("WC CR5", "Reuse share", "WC5_Reuse", "WC5_P2", [(0.25, 1), (0.50, 2), (0.75, 3)], G + "69")
one("WC CR6", "Building meters: 3 = 1 point", {"WC6_N": 3}, {"R_WC_6_PTS": 1}, G + "71")
one("WC CR6", "Building meters: 2 = 0", {"WC6_N": 2}, {"R_WC_6_PTS": 0}, G + "71")
one("EE CR1", "Refrigerant index exactly 13 complies", {"EE1_Val": 13}, {"R_EE_1_PTS": 1}, G + "81 (underlined <= 13)")
one("EE CR1", "Refrigerant index 13.01 fails", {"EE1_Val": 13.01}, {"R_EE_1_PTS": 0}, G + "81")
O = [(0.06 + 0.02 * i, i + 1) for i in range(15)]
T = [(0.04 + 0.02 * i, i + 1) for i in range(15)]
ladder("EE CR2", "Owner", "EE_Sav", "EE2_PA", [(round(t, 4), p) for t, p in O], G + "83-84")
one("EE CR2", "Owner capped at 15 (40% saving)", {"EE_Sav": 0.40}, {"EE2_PA": 15}, G + "84")
ladder("EE CR2", "Tenant", "EE_Sav", "EE2_PA", [(round(t, 4), p) for t, p in T], G + "83-84", glob=TEN)
ladder("EE CR2", "Major renovation", "EE_Sav", "EE2_PA", [(round(t, 4), p) for t, p in T], G + "83-84", glob=REN)
one("EE CR2 Ex", "Exemplary owner at exactly 36% (credit text: more than)", {"EE_Sav": 0.36}, {"Ex_EE2": "No"}, G + "86")
one("EE CR2 Ex", "Exemplary owner above 36%", {"EE_Sav": 0.3601}, {"Ex_EE2": "Yes"}, G + "86")
ladder("EE CR3", "On-site RE owner", "EE3_OnPct", "R_EE_3_PTS", [(0.01, 2), (0.02, 3), (0.03, 4), (0.04, 5), (0.05, 6)], G + "87")
ladder("EE CR3", "On-site RE tenant", "EE3_OnPct", "R_EE_3_PTS", [(round(0.02 + 0.01 * i, 4), 2 + i) for i in range(7)], G + "88", glob=TEN)
one("EE CR3 Ex", "Exemplary owner at 6%", {"EE3_OnPct": 0.06}, {"Ex_EE3": "Yes"}, G + "132")
one("EE CR3 Ex", "Exemplary owner just below 6%", {"EE3_OnPct": 0.0599}, {"Ex_EE3": "No"}, G + "132")
ladder("EE CR4 I", "Off-site investment", "EE4_InvPct", "R_EE_4_PTS", [(0.50, 1), (1.0, 2)], G + "90", extra={"EE4_RECPct": 0})
ladder("EE CR4 R", "RECs", "EE4_RECPct", "R_EE_4_PTS", [(0.25, 1), (0.50, 2)], G + "91", extra={"EE4_InvPct": 0})
one("EE CR4 Ex", "Exemplary RECs at 75%", {"EE4_RECPct": 0.75}, {"Ex_EE4": "Yes"}, G + "132")
ladder("BMR CR1 S", "Salvaged", "BMR1_Salv", "BMR1_P2", [(0.025, 1), (0.05, 2)], G + "100")
ladder("BMR CR1 R", "Recycled content", "BMR1_Rec", "BMR1_P3", [(0.10, 1), (0.20, 2)], G + "100")
ladder("BMR CR1 L", "Local", "BMR1_Loc", "BMR1_P4", [(0.20, 1), (0.30, 2)], G + "101")
ladder("BMR CR1 W", "Certified wood", "BMR1_Wood", "BMR1_P5", [(0.50, 1), (0.75, 2)], G + "102")
one("BMR CR1 U", "Reuse: renovation, 50% structural and 25% non-structural = 2", {"BMR1_S": 0.50, "BMR1_N": 0.25}, {"BMR1_P1": 2}, G + "99", glob=REN)
one("BMR CR1 U", "Reuse: renovation, just below both = 0", {"BMR1_S": 0.4999, "BMR1_N": 0.2499}, {"BMR1_P1": 0}, G + "99", glob=REN)
one("BMR CR1 C", "Credit capped at 8", {"BMR1_P1": 2, "BMR1_P2": 2, "BMR1_P3": 2, "BMR1_P4": 2, "BMR1_P5": 2}, {"R_BMR_1_PTS": 8}, G + "99")
ladder("BMR CR2", "Organic waste treated", "BMR_OrgPct", "R_BMR_2_PTS", [(0.50, 1), (0.95, 2)], G + "104")
one("BMR CR3", "Construction waste 75% = 1", {"BMR3_Div": 0.75}, {"R_BMR_3_PTS": 1}, G + "105")
one("BMR CR3", "Construction waste just below 75% = 0", {"BMR3_Div": 0.7499}, {"R_BMR_3_PTS": 0}, G + "105")
one("BMR CR4", "Five certified products = 5", {"PR_Count": 5}, {"R_BMR_4_PTS": 5}, G + "106")
one("BMR CR4", "Seven certified products capped at 5", {"PR_Count": 7}, {"R_BMR_4_PTS": 5}, G + "106")
ladder("IEQ CR2", "Daylit share", "IEQ2_Pct", "R_IEQ_2_PTS", [(0.75, 1), (0.95, 2)], G + "114")
one("IEQ CR3", "Views 75% = 1", {"IEQ3_Pct": 0.75}, {"R_IEQ_3_PTS": 1}, G + "116")
one("IEQ CR3", "Views just below 75% = 0", {"IEQ3_Pct": 0.7499}, {"R_IEQ_3_PTS": 0}, G + "116")
one("IEQ CR3 Ex", "Exemplary views at 95%", {"IEQ3_Pct": 0.95}, {"Ex_IEQ3": "Yes"}, G + "132")
one("IEQ CR6", "Well-being 5% (owner) = 1", {"IEQ6_Pct": 0.05}, {"R_IEQ_6_PTS": 1}, G + "122")
one("IEQ CR6", "Well-being 5% (tenant) = 0", {"IEQ6_Pct": 0.05}, {"R_IEQ_6_PTS": 0}, G + "122", glob=TEN)
for tot, lev in ((39, "Below Certified (needs 40)"), (40, "Certified"), (49, "Certified"), (50, "Silver"), (59, "Silver"), (60, "Gold"), (74, "Gold"), (75, "Platinum"), (100, "Platinum")):
    one("Level", "%d points" % tot, {"Total_Points": tot}, {"Cert_Level": lev}, G + "23")
