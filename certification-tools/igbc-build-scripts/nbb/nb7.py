"""NB V4 stage 7: Innovation and Decarbonisation, Scorecard, Narrative Facts, Guideline Log, README."""
from common import *
import lib
from lib import *

EX_ROWS = [("SSP CR2 – EV charging equipment", "Ex_SSP2", "EV charging equipment for at least 20% of 2W + 4W parking"),
           ("SSP CR3 – Sustainable landscape", "Ex_SSP3", "Vegetation on at least 40% of site, or no turf and more than 80% native / drought tolerant"),
           ("SSP CR4 – Heat island reduction", "Ex_SSP4", "Non-roof treatment 95%, or roof vegetation 95%"),
           ("WC MR1 / CR2 – Rainwater harvesting", "Ex_WC2", "Capture 21 / 17.5 / 14 / 10.5 / 7% of peak-month rainfall by band"),
           ("WC CR3 – Plumbing fixtures", "Ex_WC3", "Water use 40% below baseline"),
           ("WC CR4 – Irrigation", "Ex_WC4", "Potable irrigation saving above 40% (ID list prints 35%)"),
           ("WC CR5 – Wastewater treatment", "Ex_WC5", "Black and grey water treated separately"),
           ("WC CR6 – Alternate water", "Ex_WC6", "Water performance ratio of at least 65% (ID list prints 70%)"),
           ("EE CR2 – Enhanced energy efficiency", "Ex_EE2", "Owner above 24% (ECSBC) / 5.5% (ASHRAE); tenant 30% / 7%; major renovation 28% / 6.5%"),
           ("EE CR3 – Renewable energy", "Ex_EE3", "On-site RE of at least 22% (owner) / 8% (tenant; ID list prints 11%)"),
           ("BMR CR1 – Material reuse", "Ex_BMR1", "Retain at least 75% structural and / or 50% non-structural"),
           ("BMR CR4 – Zero waste to landfill", "Ex_BMR4", "At least 95% of construction waste diverted"),
           ("IEQ CR5 – Daylighting", "Ex_IEQ5", "Owner-occupied: UDI above 60% of floor area")]

ID3 = [("3.1 Sustainable supply chain framework", "ESG criteria for suppliers; sustainability KPIs in procurement; supplier audits; disclosure (aligned with UNGC / OECD / ISO 20400 / GRI 308, 414 / CDP)", 4),
       ("3.2 Climate resilience", "Any 3 of structural, thermal, water, energy, material, operational, social resilience features, plus a climate risk and opportunity assessment", 4),
       ("3.3 Green finance framework", "Use of proceeds, project evaluation, management of proceeds, reporting (ICMA GBP / SLBP, LMA GLP / SLLP, UNEP FI)", 4),
       ("3.4 Assurance", "Third-party ESG assurance statement (limited, reasonable or comprehensive) published in the last 2 years", 1),
       ("3.5 Green lease", "At least 4 of 5: utility accountability; energy and water sub-metering; disclosure; tenant fit-out meets EE MR2; water efficiency beyond WC MR2", 4),
       ("3.6 Basic facilities for service staff", "At least 3 of 5: rest area, toilets, changing / lockers, drinking water, dining / pantry", 3),
       ("3.7 Green measures beyond the fence", "Within 250 km and in the last 3 years: at least 1 of RWH in a public building (100% roof), STP maintained for 1 year, RE equal to the building's annual use, basic facilities (solar street light, bio-toilet, OWC); not reused across projects", 1),
       ("3.8 In-house canteen nutrition", "Healthy options, no trans fats, nutrition facts displayed", 3),
       ("3.9 Crèche", "On-site or accredited within 500 m; children 6 months to 6 years; staff ratio (for example 1:10)", 3),
       ("3.10 Safety and security", "Outdoor lighting, CCTV with signage and control room, access control with visitor management and emergency access, trained security", 4)]


def id_sheet():
    sh = new_credit("ID", "ID Credits 1 to 4 – Innovation in Design; GHG Inventorisation and Roadmap; Environmental and Social Impact Drivers; IGBC Accredited Professional (11 points)",
                    "Credit 1 (4): innovation and / or exemplary performance. Credit 2 (2): GHG. Credit 3 (4): at least four measures. Credit 4 (1): accredited professionals.", "ID")
    requirement(sh, [
        "ID CR1 (4 points): Case A innovation in a category the rating system does not address - quantified baseline-versus-design comparison, a comprehensive strategy, voluntary and significantly better than standard practice. Case B exemplary performance as defined in each credit. "
        "Illustrative innovations in the guide: ecological assessment; smart parking for at least 25% of spaces; EV charging at least 25% powered by on-site solar; separate grey and black water treatment; nature-based wastewater treatment; energy storage with time-of-day tariffs; refrigerant GWP below 750; construction workers' wellbeing; circadian lighting (MEDI at least 250 lux at 1.2 m). [V4.0]",
        "ID CR2 (2 points): Option 1 whole-building LCA over a 50-year study (modules A1-A3, A4, B4, B6; embodied carbon in kg CO2e/m2 BUA and operational carbon in kg CO2e per year) plus a decarbonisation roadmap cutting emission intensity by at least 5% over the next 3 years; or Option 2 organisation-level GHG inventory (GHG Protocol / ISO 14064) with net-zero, 2030 and 2050 targets, validation and public disclosure. [V4.0]",
        "ID CR3 (4 points): at least four of the ten measures, 1 point each. ID CR4 (1 point): at least three participants from different teams (developer, green building consultant, MEP team) are IGBC Accredited Professionals. [V4.0]",
    ])
    sh.section("2. Exemplary performance eligibility (computed from the credit tabs)")
    sh.header(["Base credit", "Eligible by calculation?", "Threshold"])
    f = sh.r
    for lab, nm, th in EX_ROWS:
        r = sh.r
        sh.cell("B%d" % r, lab, border=True)
        sh.cell("C%d" % r, '=IF(%s="","Enter data",%s)' % (nm, nm), "calc", align="center")
        sh.ws.merge_cells("D%d:H%d" % (r, r))
        sh.cell("D%d" % r, th, border=True)
        sh.r += 1
    l = sh.r - 1
    add_name("EX_NAME", sh.title, "B%d:B%d" % (f, l))
    add_name("EX_FLAG", sh.title, "C%d:C%d" % (f, l))
    sh.cf_status("C%d:C%d" % (f, l))

    sh.section("3. ID CR1 – claims")
    sh.sub("3.1 Case A – innovation (1 point each)")
    sh.header(["Innovation strategy (short name)", "Claimed?", "Intent and measured benefit (one line)"])
    f1 = sh.r
    for i in range(4):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.ws.merge_cells("D%d:I%d" % (r, r))
        sh.cell("D%d" % r, None, "in")
        sh.r += 1
    l1 = sh.r - 1
    sh.dv_list("C%d:C%d" % (f1, l1), "L_YesNo")
    sh.sub("3.2 Case B – exemplary performance (1 point each)")
    sh.header(["Base credit claimed for exemplary performance", "Claimed?", "Eligible by calculation?"])
    f2 = sh.r
    for i in range(4):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.cell("D%d" % r, '=IF(B%d="","",IFERROR(INDEX(EX_FLAG,MATCH(B%d,EX_NAME,0)),"Enter data"))' % (r, r), "calc", align="center")
        sh.r += 1
    l2 = sh.r - 1
    sh.dv_list("B%d:B%d" % (f2, l2), "EX_NAME")
    sh.dv_list("C%d:C%d" % (f2, l2), "L_YesNo")
    sh.kv("Innovation points", '=COUNTIF(C%d:C%d,"Yes")' % (f1, l1), "calc", "0", name="ID1_PA")
    sh.kv("Exemplary performance points", '=COUNTIFS(C%d:C%d,"Yes",D%d:D%d,"Yes")' % (f2, l2, f2, l2), "calc", "0", name="ID1_PB")
    result(sh, "ID_1", pts="=MIN(GV_ID1_MAX,ID1_PA+ID1_PB)", maxpts=4, stat='=IF(ID1_PA+ID1_PB>0,"Compliant","N/A – not claimed")', heading="Result – ID CR1")

    sh.section("4. ID CR2 – GHG inventorisation and roadmap")
    sh.sub("4.1 Whole-building operational and embodied carbon summary (supports Option 1)")
    sh.kv("Embodied carbon A1-A4 intensity from BMR CR2 (kg CO2e per m2 BUA)", "=EC_Intensity", "calc", FMT_NUM)
    b4 = sh.kv("Replacement of materials, module B4, over the study period (kg CO2e)", None, "in", FMT_INT)
    el = sh.kv("Electricity use (kWh/year)", "=N(EE_PropNet)", "in", FMT_INT, note="Defaults to the proposed-case energy after on-site renewables; overwrite if needed.")
    ef = sh.kv("Grid emission factor (kg CO2e per kWh) – enter and cite the source", None, "in", "0.0000")
    f3, l3 = grid(sh, ["Fuel (diesel, LPG, CNG, petrol)", "Quantity per year", "Emission factor (kg CO2e per unit)"], 3, [dict(kind="in"), dict(kind="in", fmt=FMT_NUM), dict(kind="in", fmt="0.0000")])
    fuel = "SUMPRODUCT(C%d:C%d,D%d:D%d)" % (f3, l3, f3, l3)
    sh.kv("Operational carbon, module B6 (kg CO2e per year)", "=N(%s)*N(%s)+%s" % (el, ef, fuel), "calc", FMT_INT, name="ID2_B6")
    sh.kv("Study period (years)", "=GV_ID2_LIFE", "calc", FMT_INT)
    sh.kv("Whole-life carbon over the study period (kg CO2e per m2 BUA)", '=IF(AND(N(BUA_Total)>0,ISNUMBER(EC_Intensity)),EC_Intensity+(N(%s)+ID2_B6*GV_ID2_LIFE)/BUA_Total,"")' % b4, "res", FMT_NUM, name="ID2_WL")
    sh.sub("4.2 Option 1 – LCA and decarbonisation roadmap")
    fa, la = yn(sh, ["LCA per ISO 14040 with a 50-year study period using a recognised tool", "Modules A1-A3, A4, B4 and B6 included; data source as in BMR CR2",
                     "Embodied carbon reported in kg CO2e per m2 BUA and operational carbon in kg CO2e per year", "Roadmap: goal and scope (for example Net Zero by a stated year)",
                     "Roadmap: strategy (renewables, operational efficiency, green transport, offsets, low-carbon materials)", "Roadmap: action plan cutting emission intensity (Scope 1, 2; Scope 3 optional) by at least 5% over the next 3 years"], "Requirement")
    sh.sub("4.3 Option 2 – organisation-level inventory and targets")
    fb, lb = yn(sh, ["Scope 1 and 2 inventory per GHG Protocol / ISO 14064; Scope 3 relevant categories with reasons for exclusions", "Base year defined; documented methodology and data sources",
                     "Annual tracking of absolute emissions and intensity", "Public disclosure of GHG data (ESG, sustainability or CDP report)", "Net-zero target year defined; policy with 2030 and 2050 goals",
                     "Targets validated, or in progress, by a third party; public disclosure of targets and progress"], "Requirement")
    p2 = '=IF(OR(COUNTIF(C%d:C%d,"Yes")=%d,COUNTIF(C%d:C%d,"Yes")=%d),2,0)' % (fa, la, la - fa + 1, fb, lb, lb - fb + 1)
    result(sh, "ID_2", pts=p2, maxpts=2, stat='=IF(COUNTBLANK(C%d:C%d)+COUNTBLANK(C%d:C%d)=%d,"Enter data",IF(%s>0,"Compliant","Not compliant"))' % (fa, la, fb, lb, (la - fa + 1) + (lb - fb + 1), p2[1:]), heading="Result – ID CR2")

    sh.section("5. ID CR3 – environmental and social impact drivers (at least four measures)")
    sh.text(["For each measure enter how many of its listed elements are demonstrated and how many are needed. The 'needed' counts are read from the guide and are editable. A measure is claimed when shown is at least needed."], bullet=False, italic=True)
    f4, l4 = grid(sh, ["Measure and what must be shown", "Elements shown", "Elements needed", "Claimed?"], len(ID3), [
        dict(kind="label", v=lambda r, i: ID3[i][0] + " – " + ID3[i][1]),
        dict(kind="in", fmt=FMT_INT), dict(kind="in", fmt=FMT_INT, v=lambda r, i: ID3[i][2]),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(NOT(ISNUMBER(C%d)),"",IF(C%d>=D%d,"Yes","No"))' % (r, r, r)),
    ], height=32)
    for r in range(f4, l4 + 1):
        sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(ID3[r - f4][0] + ID3[r - f4][1]) / 44))
    sh.kv("Measures claimed", '=COUNTIF(E%d:E%d,"Yes")' % (f4, l4), "calc", "0", name="ID3_N")
    result(sh, "ID_3", pts="=IF(ID3_N>=GV_ID3_MIN,4,0)", maxpts=4, stat='=IF(COUNT(C%d:C%d)=0,"Enter data",IF(ID3_N>=GV_ID3_MIN,"Compliant","Not compliant – "&ID3_N&" of "&GV_ID3_MIN&" measures"))' % (f4, l4), heading="Result – ID CR3")

    sh.section("6. ID CR4 – IGBC Accredited Professional")
    f5, l5 = grid(sh, ["Team", "Name", "IGBC AP certificate no.", "Is IGBC AP?"], 3, [
        dict(kind="label", v=lambda r, i: ["Developer team", "Green building consultant", "MEP team"][i]), dict(kind="in"), dict(kind="in"), dict(kind="in", align="center", dv="L_YesNo")])
    result(sh, "ID_4", pts='=IF(COUNTIF(E%d:E%d,"Yes")>=GV_ID4_AP,1,0)' % (f5, l5), maxpts=1, stat='=IF(COUNTBLANK(E%d:E%d)=3,"Enter data",IF(COUNTIF(E%d:E%d,"Yes")>=GV_ID4_AP,"Compliant","Not compliant"))' % (f5, l5, f5, l5), heading="Result – ID CR4")
    docs(sh, [
        ("CR1: narrative on intent, requirements, strategies and technologies; quantified baseline-versus-design improvement; drawings, cut-sheets, test reports; exemplary performance: calculations supporting each claim", "Both"),
        ("CR2 Option 1: LCA report with embodied and operational carbon; decarbonisation roadmap. Option 2: organisation GHG inventory, methodology, disclosure, targets and validation evidence", "Both"),
        ("CR3: evidence for each claimed measure (policy documents, assurance statement, lease clauses, facility plans, photographs, agreements)", "Both"),
        ("CR4: copies of IGBC AP certificates of three participants from different teams", "Both"),
    ], "7. Documents to submit")
    return sh


SC = [
    ("Site Selection and Planning", [
        ("SSP MR1", "Local Building Regulations", None, None, None, "R_SSP_MR1_MR"),
        ("SSP MR2", "Site Management During Construction", None, None, None, "R_SSP_MR2_MR"),
        ("SSP MR3", "Differently Abled Friendly Design", None, None, None, "R_SSP_MR3_MR"),
        ("SSP CR1", "Access to Amenities and Transport", 2, 2, "R_SSP_1", None),
        ("SSP CR2", "Electric Vehicle Charging", 2, 2, "R_SSP_2", None),
        ("SSP CR3", "Sustainable Landscape", 5, 5, "R_SSP_3", None),
        ("SSP CR4", "Heat Island Reduction, Roof and Non-roof", 3, 3, "R_SSP_4", None),
        ("SSP CR5", "Outdoor Light Pollution Reduction", 1, 1, "R_SSP_5", None),
        ("SSP CR6", "Sustainability Initiatives", 2, 2, "R_SSP_6", None)]),
    ("Water Conservation", [
        ("WC MR1", "Rainwater Harvesting, Roof and Non-roof", None, None, None, "R_WC_MR1_MR"),
        ("WC MR2", "Water Efficient Plumbing Fixtures", None, None, None, "R_WC_MR2_MR"),
        ("WC CR1", "Water Use Reduction for Construction", 1, 1, "R_WC_1", None),
        ("WC CR2", "Rainwater Harvesting, Roof and Non-roof", 4, 4, "R_WC_2", None),
        ("WC CR3", "Water Efficient Plumbing Fixtures", 5, 5, "R_WC_3", None),
        ("WC CR4", "Irrigation Water Reduction", 2, 2, "R_WC_4", None),
        ("WC CR5", "Wastewater Treatment", 2, 2, "R_WC_5", None),
        ("WC CR6", "Alternate Water Use", 4, 4, "R_WC_6", None),
        ("WC CR7", "Water Metering and Management", 2, 2, "R_WC_7", None)]),
    ("Energy Efficiency", [
        ("EE MR1", "Eco-friendly Refrigerants", None, None, None, "R_EE_MR1_MR"),
        ("EE MR2", "Minimum Energy Efficiency", None, None, None, "R_EE_MR2_MR"),
        ("EE MR3", "Commissioning Plan", None, None, None, "R_EE_MR3_MR"),
        ("EE CR1", "Passive Design", 2, 2, "R_EE_1", None),
        ("EE CR2", "Enhanced Energy Efficiency", 10, 13, "R_EE_2", None),
        ("EE CR3", "Renewable Energy", 10, 10, "R_EE_3", None),
        ("EE CR4", "Enhanced Commissioning", 2, 2, "R_EE_4", None),
        ("EE CR5", "Energy Metering and Management", 2, 2, "R_EE_5", None)]),
    ("Building Materials and Resources", [
        ("BMR MR1", "Waste Management, Post-occupancy", None, None, None, "R_BMR_MR1_MR"),
        ("BMR MR2", "Organic Waste Management, Post-occupancy", None, None, None, "R_BMR_MR2_MR"),
        ("BMR CR1", "Building Reuse and Sustainable Materials Procurement", 5, 5, "R_BMR_1", None),
        ("BMR CR2", "Embodied Carbon Assessment", 4, 4, "R_BMR_2", None),
        ("BMR CR3", "Organic Waste Management, Post-occupancy", 2, 2, "R_BMR_3", None),
        ("BMR CR4", "Towards Zero Waste to Landfill", 2, 2, "R_BMR_4", None)]),
    ("Indoor Environmental Quality", [
        ("IEQ MR1", "Minimum Fresh Air Ventilation", None, None, None, "R_IEQ_MR1_MR"),
        ("IEQ MR2", "Tobacco Smoke Control", None, None, None, "R_IEQ_MR2_MR"),
        ("IEQ CR1", "Air Quality Management During Construction", 1, 1, "R_IEQ_1", None),
        ("IEQ CR2", "Low-emitting Materials", 2, 2, "R_IEQ_2", None),
        ("IEQ CR3", "IEQ Monitoring", 4, 4, "R_IEQ_3", None),
        ("IEQ CR4", "Minimise Indoor and Outdoor Pollutants", 1, 1, "R_IEQ_4", None),
        ("IEQ CR5", "Daylighting and Controls", 5, 2, "R_IEQ_5", None),
        ("IEQ CR6", "Outdoor Views", 1, 1, "R_IEQ_6", None),
        ("IEQ CR7", "Occupant Well-being Facilities", 1, 1, "R_IEQ_7", None)]),
    ("Innovation and Decarbonisation", [
        ("ID CR1", "Innovation in Design", 4, 4, "R_ID_1", None),
        ("ID CR2", "GHG Inventorisation and Roadmap", 2, 2, "R_ID_2", None),
        ("ID CR3", "Environmental and Social Impact Drivers", 4, 4, "R_ID_3", None),
        ("ID CR4", "IGBC Accredited Professional", 1, 1, "R_ID_4", None)]),
]


def scorecard():
    sh = S("Scorecard", tab="375623", widths={"A": 2, "B": 12, "C": 52, "D": 11, "E": 11, "F": 12, "G": 11, "H": 12, "I": 12, "J": 44}, standard=False)
    sh.span_end = "J"
    sh.cpl = 160
    sh.head("Scorecard – IGBC Green New Buildings V4.0",
            "Reads every credit tab. Set 'Attempt?' to No for credits you will not pursue. 'Calculated' is what your data earns; 'Claimed' counts only attempted credits and is capped at the credit maximum for this project (owner or tenant).")
    sh.kv("Project", "=Proj_Name", "calc", span=3)
    sh.kv("Stage", "=Proj_Stage", "calc", span=3)
    sh.kv("Occupancy / building type / air-conditioning", '=Occ_Type&" / "&Bld_Type&" / "&Cond_Type', "calc", span=3)
    sh.blank()
    sh.header(["ID", "Credit", "Max – owner", "Max – tenant", "Max – this project", "Attempt?", "Calculated points", "Claimed points", "Status"], height=32)
    first_data = sh.r
    sub_rows, mand_rows = [], []
    for cat, items in SC:
        r = sh.r
        sh.ws.merge_cells("B%d:J%d" % (r, r))
        sh.cell("B%d" % r, cat, "hdr", align="left")
        sh.r += 1
        fr = sh.r
        for cid, name, mo, mt, pn, mn in items:
            r = sh.r
            sh.cell("B%d" % r, cid, border=True, bold=True)
            sh.cell("C%d" % r, name, border=True)
            if mo is None:
                sh.cell("D%d" % r, "Required", border=True, align="center")
                for col in "EFGHI":
                    sh.cell("%s%d" % (col, r), None, border=True)
                sh.cell("J%d" % r, '=IFERROR(%s,"Enter data")' % mn, "calc")
                mand_rows.append(r)
            else:
                sh.cell("D%d" % r, mo, border=True, align="center")
                sh.cell("E%d" % r, mt, border=True, align="center")
                if cid == "EE CR2":
                    mx = '=IF(OR(Is_Tenant=1,Is_Reno=1),E%d,D%d)' % (r, r)
                else:
                    mx = '=IF(Is_Tenant=1,E%d,D%d)' % (r, r)
                sh.cell("F%d" % r, mx, "calc", "0", align="center")
                sh.cell("G%d" % r, "Yes", "in", align="center")
                sh.cell("H%d" % r, '=IFERROR(N(%s_PTS),0)' % pn, "calc", "0", align="center")
                sh.cell("I%d" % r, '=IF(G%d="Yes",MIN(H%d,F%d),0)' % (r, r, r), "res", "0", align="center")
                sh.cell("J%d" % r, '=IFERROR(%s_STAT,"Enter data")' % pn, "calc")
            sh.r += 1
        lr = sh.r - 1
        sh.dv_list("G%d:G%d" % (fr, lr), "L_YesNo")
        r = sh.r
        sh.cell("B%d" % r, None, border=True)
        sh.cell("C%d" % r, "Subtotal – " + cat, "hdr")
        for col in "DEF":
            sh.cell("%s%d" % (col, r), "=SUM(%s%d:%s%d)" % (col, fr, col, lr), "hdr", "0", align="center")
        sh.cell("G%d" % r, None, "hdr")
        sh.cell("H%d" % r, "=SUM(H%d:H%d)" % (fr, lr), "hdr", "0", align="center")
        sh.cell("I%d" % r, "=SUM(I%d:I%d)" % (fr, lr), "hdr", "0", align="center")
        sh.cell("J%d" % r, None, "hdr")
        sub_rows.append(r)
        sh.r += 2
    sh.cf_status("J%d:J%d" % (first_data, sh.r))
    sh.section("Total and certification level")
    sh.kv("Total available points – this project", "=" + "+".join("F%d" % x for x in sub_rows), "calc", "0", name="Total_Avail", note="Owner and tenant totals are each 100 in the guide. A major-renovation owner project can show 103 because EE CR2 gives 13 points.")
    sh.kv("Calculated points (all credits, regardless of attempt)", "=MIN(100," + "+".join("H%d" % x for x in sub_rows) + ")", "calc", "0")
    tot = sh.kv("Claimed points (attempted credits, capped at 100)", "=MIN(100," + "+".join("I%d" % x for x in sub_rows) + ")", "res", "0", name="Total_Points", bold=True)
    lvl = sh.kv("Certification level on claimed points", '=IF(%s<50,"Below Certified (needs 50)",INDEX(LAD_LEVEL_P,MATCH(%s,LAD_LEVEL_T,1)))' % (tot, tot), "res", name="Cert_Level", bold=True)
    sh.kv("Points to next level", '=IF(%s>=80,"Top level reached",INDEX(LAD_LEVEL_T,MATCH(%s,LAD_LEVEL_T,1)+1)-%s)' % (tot, tot, tot), "calc", "0")
    sh.blank()
    mc = "+".join('(J%d="Compliant")' % r for r in mand_rows)
    nm = sh.kv("Mandatory requirements met", "=" + mc, "calc", "0")
    sh.kv("Mandatory requirements in total", len(mand_rows), "calc", "0")
    allm = sh.kv("All mandatory requirements met?", "x", "res", name="Mandatory_All")
    sh.ws[allm].value = '=IF(%s=%d,"Compliant","Not compliant – "&%s&" of %d met")' % (nm, len(mand_rows), nm, len(mand_rows))
    sh.cf_status(allm)
    sh.note_row("The level applies only if every mandatory requirement is met. Precertification points are anticipated until the final submission. Certified 50-59, Silver 60-69, Gold 70-79, Platinum 80-100.")
    sh.freeze("A%d" % first_data)
    return sh


def facts():
    sh = S("Narrative Facts", tab="7030A0", widths={"A": 2, "B": 16, "C": 150}, standard=False)
    sh.span_end = "C"
    sh.cpl = 160
    sh.head("Narrative Facts – sentences built from your data",
            "Each sentence rebuilds itself from the credit tabs. Copy the sentence into the narrative template (Word) where a figure is needed. A sentence shows 'Enter data on the credit tab' until its inputs are filled.")
    sh.header(["Credit", "Key facts sentence"])
    G = '"Enter data on the credit tab"'
    rows = [
        ("Project", 'Proj_Name&" (IGBC registration "&Proj_RegID&") is a "&LOWER(Occ_Type)&", "&LOWER(Cond_Type)&" "&LOWER(Bld_Type)&" in "&Proj_City&" ("&Climate_Zone&" climate). Site area is "&TEXT(Site_Area,"#,##0")&" m2 and total built-up area "&TEXT(BUA_Total,"#,##0")&" m2, with "&TEXT(FTE_Total,"#,##0")&" full-time-equivalent occupants including visitors."'),
        ("SSP CR1", '"Within "&GV_SSP1_DIST&" m walking distance there are "&SSP1_N&" basic amenities, earning "&R_SSP_1_PTS&" of 2 points with the transit option."'),
        ("SSP CR2", '"The charging equipment can serve "&TEXT(SSP2_Share,"0.0%")&" of the 2W and 4W parking and "&TEXT(SSP2_ReadyShare,"0.0%")&" of spaces are EV-ready, earning "&R_SSP_2_PTS&" of 2 points."'),
        ("SSP CR3", '"Native and adaptive vegetation covers "&TEXT(SSP3_VegPct,"0.0%")&" of the site ("&TEXT(SSP3_Veg,"#,##0")&" m2 of "&TEXT(Site_Area,"#,##0")&" m2); "&SSP3_Trees&" trees against "&SSP3_TreeReq&" required, earning "&R_SSP_3_PTS&" of 5 points."'),
        ("SSP CR4", '"Heat-island measures treat "&TEXT(SSP4_NRPct,"0.0%")&" of the exposed non-roof impervious area, and "&TEXT(SSP4_HiPct,"0.0%")&" of the exposed roof is high-reflective and "&TEXT(SSP4_VegPct,"0.0%")&" vegetated, earning "&R_SSP_4_PTS&" of 3 points."'),
        ("WC MR1 / CR2", '"The average peak-month rainfall is "&TEXT(RWH_Avg,"0")&" mm. The mandatory one-day run-off volume is "&TEXT(RWH_Req,"#,##0")&" m3 against "&TEXT(RWH_Prov,"#,##0")&" m3 of capacity, which captures "&TEXT(RWH_Ach,"0.0%")&" of the peak-month rainfall; Credit 2 earns "&R_WC_2_PTS&" of 4 points."'),
        ("WC MR2 / CR3", '"The proposed fixtures use "&TEXT(WC2_Prop_KLD,"0.00")&" kL/day against a baseline of "&TEXT(WC2_Base_KLD,"0.00")&" kL/day ("&TEXT(WC2_SavBase,"0.0%")&" saving) and an enhanced rate of "&TEXT(WC2_Enh_KLD,"0.00")&" kL/day; Credit 3 earns "&R_WC_3_PTS&" of 5 points."'),
        ("WC CR4", '"Irrigation demand is "&TEXT(WC4_Prop,"#,##0")&" kL/year against a base case of "&TEXT(WC4_Base,"#,##0")&" kL/year, a saving of "&TEXT(WC4_Sav,"0.0%")&", earning "&R_WC_4_PTS&" of 2 points."'),
        ("WC CR5 / CR6", '"The on-site plant treats "&TEXT(WC5_Share,"0%")&" of the wastewater generated. Alternate water meets "&TEXT(WC6_Ratio,"0.0%")&" of total water consumption, earning "&R_WC_6_PTS&" of 4 points under Credit 6."'),
        ("EE MR2 / CR2", '"Energy performance is shown through "&EE_Route&" against "&EE_Std&". "&IF(EE_Route="Option 1 – Simulation","The proposed design saves "&TEXT(EE_Sav,"0.0%")&" of annual energy against the base case.","The prescriptive checks give "&R_EE_2_PTS&" points.")&" Credit 2 earns "&R_EE_2_PTS&" points."'),
        ("EE CR3", '"On-site renewable energy meets "&TEXT(EE3_OnPct,"0.0%")&" and off-site renewable energy "&TEXT(EE3_OffPct,"0.0%")&" of total annual energy, earning "&R_EE_3_PTS&" of 10 points."'),
        ("BMR MR2 / CR3", '"The organic waste converter treats "&TEXT(BMR_OrgPct,"0%")&" of the "&TEXT(BMR_Org,"#,##0.0")&" kg/day organic waste and "&TEXT(BMR_LandPct,"0%")&" of the landscape waste, earning "&R_BMR_3_PTS&" of 2 points."'),
        ("BMR CR1", '"The project procures "&PR_Civil&" certified civil, "&PR_EM&" electrical / mechanical and "&PR_Other&" other products, earning "&R_BMR_1_PTS&" of 5 points."'),
        ("BMR CR2", '"Embodied carbon (A1-A4) is "&TEXT(BMR2_EC,"#,##0.0")&" kg CO2e per m2 of built-up area, earning "&R_BMR_2_PTS&" of 4 points."'),
        ("BMR CR4", '"The project diverts "&TEXT(BMR4_Div,"0.0%")&" of construction waste from landfill, earning "&R_BMR_4_PTS&" of 2 points."'),
        ("IEQ CR3", '"IAQ is monitored in "&TEXT(IEQ3_IAQCov,"0%")&" of regularly occupied area (class "&IEQ3_Class&"); thermal comfort is monitored in "&TEXT(IEQ3_THCov,"0%")&", earning "&R_IEQ_3_PTS&" of 4 points."'),
        ("IEQ CR5", '"Daylight (UDI 100-2000 lux) reaches "&TEXT(IEQ5_Pct,"0.0%")&" of the regularly occupied area, and daylight sensors serve "&TEXT(IEQ5_SensPct,"0.0%")&", earning "&R_IEQ_5_PTS&" points."'),
        ("IEQ CR6", '"Direct views reach "&TEXT(IEQ6_Pct,"0.0%")&" of the regularly occupied area."'),
        ("ID CR2", '"Whole-life carbon over "&GV_ID2_LIFE&" years is "&TEXT(ID2_WL,"#,##0.0")&" kg CO2e per m2 of built-up area, with operational carbon of "&TEXT(ID2_B6,"#,##0")&" kg CO2e per year."'),
        ("Scorecard", '"The project claims "&Total_Points&" of 100 points, which is "&Cert_Level&". Mandatory requirements: "&Mandatory_All&"."'),
    ]
    for cr, fm in rows:
        r = sh.r
        sh.cell("B%d" % r, cr, border=True, bold=True)
        sh.cell("C%d" % r, '=IFERROR(%s,%s)' % (fm, G), "calc")
        sh.ws.row_dimensions[r].height = 32
        sh.r += 1
    return sh


LOG_SOURCES = [
    ("IGBC Green New Buildings Rating System, Version 4.0", "November 2025", "Base document and only current version for new registrations from 1 May 2026. No addendum or clarification to V4.0 was listed on igbc.in at the time of the check.", "NB V4.0 (Nov 2025)"),
    ("IGBC Green New Buildings Rating System, Version 3.0 (with Addendum 5)", "September 2016", "Closed to new registration on 30 April 2026. Registered V3.0 projects follow the separate V3.0 workbook.", "NB V3.0"),
]

LOG_ROWS = [
    ("General", "Registration window", "V4.0 is mandatory for all new precertification and certification registrations from 1 May 2026. V3.0 closed on 30 April 2026.", "This workbook is V4.0 only. A separate V3.0 workbook is for already-registered projects.", "Resolved"),
    ("General", "Climate-zone table", "V4.0 refers to ECSBC climate zones but prints no city table.", "Uses the city list from the Green Homes RETV template with the five zone names. The climate zone can be overridden on Project Inputs.", "OPEN – verify zone for your city"),
    ("General", "Major renovation total", "The checklist shows owner and tenant columns only (each 100). EE CR2 gives 13 points to major renovation.", "Max for EE CR2 uses 13 for tenant or major renovation. The scorecard total is capped at 100.", "OPEN – confirm with IGBC"),
    ("SSP MR2", "Case A and Case B", "Both cases appear under 'Compliance Options' with 'as applicable' measures.", "Both are treated as required.", "OPEN – confirm"),
    ("SSP CR2", "Threshold wording", "Plain-text copies read 'more than 10%'; the guide page prints an underlined > (at least 10%) for both options.", "Uses 'at least 10%' for both, checked against the printed page.", "Resolved"),
    ("SSP CR3", "Case A scope", "Case A (1 point) is a separate site-preservation route; total credit is 5 points (A 1 + B up to 4).", "Case B options 1 (2), 2 (1) and 3 (1) are added to Case A, capped at 5.", "Resolved"),
    ("SSP CR4", "Slope wording", "Roof SRI minimum: 'below 2:12' = 82; 'above 2:12' = 29-64.", "Exactly 2:12 is not defined; choose the roof type that matches your design.", "OPEN – low risk"),
    ("WC MR1", "Run-off table print", "'Vegetation, Hilly (1-3% slope)' repeats the 'average' slope band; roof garden under 100 mm is 0.5 here (0.95 in Homes and V3).", "Hilly read as 3-10% like turf; 0.5 used for the thin roof garden.", "Resolved"),
    ("WC MR1", "Infiltration table", "Sand is printed as 'less than 30 mm/h' and sandy loam as 20-30 mm/h (overlapping).", "Noted on the credit tab; use a project percolation report when possible.", "OPEN – low risk"),
    ("WC CR2", "1-point column", "The table has columns for 2, 3 and 4 points only; the credit is worth 4 points.", "0 points below the 2-point threshold.", "OPEN – confirm"),
    ("WC MR2 / CR3", "3 bar and 4.1 bar columns", "The MR2 table header lists 3 bar before 4.1 bar and prints 8 | 6.8 LPM for faucets; the CR3 table lists 4.1 bar first and prints 6 | 5.13. The pressure conversion shows 8 LPM is the 4.1 bar value in MR2.", "Uses 4.1 bar values of 8 / 6 / 8 / 10 LPM (faucet / health faucet / kitchen / shower) for MR2.", "OPEN – confirm"),
    ("WC MR2 / CR3", "Design pressure", "Tables say 4.1 bar; the conversion note says 4 bar; the CR3 note says showerheads at 5.5 bar while the CR3 table shows showerhead flow at 4.1 bar.", "Uses 4.1 bar throughout; both pressures are editable on Guideline Values.", "OPEN – confirm"),
    ("WC CR3", "Basis for points", "The points table is headed 'less than enhanced rates'; the compliance text says 'at least 15% less than the baseline criteria'; the enhanced table is itself 12-20% below MR2.", "A switch on the credit tab chooses the basis. Default is the enhanced rates as printed.", "OPEN – confirm"),
    ("WC CR4", "Exemplary threshold", "Credit text: potable saving above 40%. The ID exemplary list prints 35%.", "Uses 40% (credit text).", "OPEN – low risk"),
    ("WC CR6", "Exemplary threshold", "Credit text: ratio of at least 65%. The ID exemplary list prints 70%.", "Uses 65% (credit text).", "OPEN – low risk"),
    ("WC CR6", "In-situ treated water", "Alternate water is described as rainwater, condensate and purchased treated wastewater.", "In-situ treated wastewater is also accepted as alternate water. Delete that column if IGBC excludes it.", "OPEN – confirm"),
    ("EE MR2", "ECSBC reference tables", "The prescriptive route needs LPD values from ECSBC 2024 Tables 7.1, 7.2, 7.4, 7.5, 7.7 and 7.8, which are not reproduced in the V4.0 guide.", "LPD reference values are inputs; enter them from the ECSBC tables.", "Resolved"),
    ("EE CR2", "Space conditioning points", "Two points for space conditioning; no split between unitary and VRF.", "Awarded when all listed equipment meets the enhanced rating.", "OPEN – confirm"),
    ("EE CR2", "Prescriptive maximum", "The prescriptive items add up to 12 against a stated maximum of 10.", "Capped at 10.", "Resolved"),
    ("EE CR3", "Tenant on-site ladder", "The table starts at 1% = 4 points for tenants (verified on the page image); the header prints 'Points 6-10'.", "Uses the table.", "OPEN – confirm"),
    ("EE CR3", "Exemplary threshold (tenant)", "Credit text: on-site RE of at least 8%. ID exemplary list: 11%.", "Uses 8% (credit text).", "OPEN – low risk"),
    ("EE CR3", "Option choice", "On-site, off-site and combination tables are listed separately.", "Highest of the three is awarded, capped at 10.", "OPEN – confirm"),
    ("EE CR2", "Threshold symbols", "ASHRAE and ECSBC percentages are printed without 'more than' or 'at least'.", "Read as 'at least'.", "OPEN – low risk"),
    ("BMR CR1", "Major renovation points", "Procurement 4 points (major renovation) plus reuse 1 point; the split of civil / E&M / other for 4 points is not stated.", "Same counts as new building, capped at 4 for procurement.", "OPEN – confirm"),
    ("BMR CR2", "Cross-references", "ID CR2 refers to 'BMR Credit 3' for embodied carbon; the V4.0 checklist numbers it BMR CR2.", "Treated as BMR CR2.", "Resolved"),
    ("BMR CR2", "No numeric emission factors", "The guide sets no threshold and gives no emission factors.", "Factors are blank inputs; none are assumed by the workbook.", "Resolved"),
    ("IEQ CR2", "HVAC duct insulation adhesive", "V3.0 prints 850 g/L; V4.0 prints 350 g/L.", "Uses 350 g/L.", "Resolved – latest used"),
    ("IEQ CR5", "Owner and tenant", "Option 2 (lighting controls) is not available to tenant-occupied buildings; the maximum falls to 2.", "Implemented.", "Resolved"),
    ("EE MR2 / CR2", "Multi-building projects", "Each building (including a common basement) is assessed independently for the mandatory requirement. The guide does not say whether points use the project total or each building.", "Mandatory: every building must meet its own base case. Points: project total saving.", "OPEN – confirm"),
    ("IEQ CR5 / CR6", "Multi-building projects", "'Each building independently' appears in the credit notes.", "Default scores the weakest building; a switch on Project Inputs allows the whole-project aggregate.", "OPEN – confirm"),
    ("WC CR5", "Wastewater generated", "The guide gives no wastewater generation rate.", "Defaults to the proposed fixture water use; enter the STP design inflow as an override where it differs.", "Resolved"),
    ("ID CR3", "At least four measures", "'At least four measures (1 point each)' with a maximum of 4 points.", "Points are given only when four or more measures are met. Partial credit for fewer is not given.", "OPEN – confirm"),
    ("ID CR3", "Elements needed per measure", "The guide lists the elements of each measure but does not number the required count for every one.", "The counts are editable inputs on the ID tab.", "OPEN – confirm"),
    ("ID CR2", "Points per option", "Each option is worth 2 points; the guide does not split points between inventory and targets.", "2 points when one option is complete.", "OPEN – confirm"),
]


def expand_ids(cr):
    """'WC MR2 / CR3' -> 'WC MR2, WC CR3' so credit look-ups can match each ID."""
    import re
    m = re.match(r"^(SSP|WC|EE|BMR|IEQ|ID) (.*)$", cr)
    if not m:
        return cr
    cat, rest = m.groups()
    parts = [p.strip() for p in re.split(r"/|,|&", rest) if p.strip()]
    if all(re.match(r"^(MR|CR)\d+$", p) for p in parts):
        return ", ".join("%s %s" % (cat, p) for p in parts)
    return cr


def log_sheet():
    sh = S("Guideline Log", tab="7F7F7F", widths={"A": 2, "B": 20, "C": 26, "D": 70, "E": 52, "F": 24}, standard=False)
    sh.span_end = "F"
    sh.cpl = 190
    sh.head("Guideline Log – sources, changes and open points",
            "What this workbook is built from, where the guide is unclear or inconsistent, and which points still need a decision. Checked against the IGBC website (igbc.in/igbcgreennewbuildings) on 23 October 2026.")
    sh.section("1. Source documents used")
    sh.header(["Short name", "Date / version", "Document", "Used for", ""])
    for doc, dt, use, short in LOG_SOURCES:
        r = sh.r
        sh.cell("B%d" % r, short, border=True, bold=True)
        sh.cell("C%d" % r, dt, border=True)
        sh.cell("D%d" % r, doc, border=True)
        sh.cell("E%d" % r, use, border=True)
        sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(doc) / 70), math.ceil(len(use) / 52))
        sh.r += 1
    sh.section("2. Changes, conflicts and open points")
    sh.header(["Credit", "Topic", "What the documents say", "What the template does", "Status"])
    first = sh.r
    for cr, tp, say, does, st in LOG_ROWS:
        r = sh.r
        cr = expand_ids(cr)
        sh.cell("B%d" % r, cr, border=True, bold=True)
        sh.cell("C%d" % r, tp, border=True)
        sh.cell("D%d" % r, say, border=True)
        sh.cell("E%d" % r, does, border=True)
        sh.cell("F%d" % r, st, border=True, bold=True)
        sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(say) / 70), math.ceil(len(does) / 52), math.ceil(len(tp) / 26))
        sh.r += 1
    add_name("LOG_CR", sh.title, "B%d:B%d" % (first, sh.r - 1))
    add_name("LOG_ST", sh.title, "F%d:F%d" % (first, sh.r - 1))
    sh.ws.conditional_formatting.add("F%d:F%d" % (first, sh.r - 1), FormulaRule(formula=['LEFT(F%d,4)="OPEN"' % first], **AMBER_CF))
    sh.ws.conditional_formatting.add("F%d:F%d" % (first, sh.r - 1), FormulaRule(formula=['LEFT(F%d,8)="Resolved"' % first], **GREEN_CF))
    sh.freeze("A4")
    return sh


INDEX = [
    ("Dashboard", "One-page status for client meetings, with chart and the portfolio summary row"),
    ("Scorecard", "Credit tracker: targets, points, cost per point, mandatory status, level, responsibility, progress, open queries"),
    ("Review Checks", "Automatic review: data consistency, results close to thresholds, credit-by-credit flags"),
    ("Next Points", "Gap to the next point for every ladder credit, ranked to find the easiest points"),
    ("IGBC Queries", "Reviewer comments, draft responses, status, due dates and points at stake"),
    ("Document Tracker", "Every document for every credit, filtered by submission stage, with overdue flags"),
    ("Data Request", "What to ask each consultant; turns Yes when the data is in the workbook"),
    ("Snapshots & Timeline", "Precertification and certification snapshots with change flags; validity and six-monthly update dates"),
    ("Project Inputs", "Project, classification switches, areas, parking, FTE occupancy and site surface schedule – fill this first"),
    ("Space Register", "Space-by-space data for ventilation, daylight, views and monitoring"),
    ("Simulation Import", "Paste daylight and energy simulation results (DesignBuilder, IES VE, Ladybug); feeds the register and energy tab"),
    ("Material Master", "Certified products and the BOQ for embodied carbon"),
    ("Factor Library", "Emission factors and mass conversions with source, reviewer and age check; BOQ lines pick them by ID"),
    ("SSP MR1-3", "Local regulations, site management, accessibility"), ("SSP CR1", "Amenities and transport"), ("SSP CR2", "EV charging"), ("SSP CR3", "Sustainable landscape"),
    ("SSP CR4", "Heat island reduction"), ("SSP CR5-6", "Light pollution; sustainability initiatives"),
    ("WC MR1 & CR2", "Rainwater harvesting"), ("WC MR2 & CR3", "Water efficient plumbing fixtures"), ("WC CR1", "Construction water"), ("WC CR4", "Irrigation"),
    ("WC CR5-6", "Wastewater treatment; alternate water"), ("WC CR7", "Water metering"),
    ("EE MR1 & MR3", "Refrigerants; commissioning plan"), ("EE MR2 & CR2", "Minimum and enhanced energy efficiency"), ("EE CR1", "Passive design"), ("EE CR3", "Renewable energy"),
    ("EE CR4-5", "Enhanced commissioning; energy metering"),
    ("BMR MR1-2 & CR3", "Waste segregation; organic waste"), ("BMR CR1", "Reuse and green products"), ("BMR CR2", "Embodied carbon"), ("BMR CR4", "Zero waste to landfill"),
    ("IEQ MR1-2", "Fresh air; tobacco smoke"), ("IEQ CR1-2", "Construction IAQ; low-emitting materials"), ("IEQ CR3", "IEQ monitoring"), ("IEQ CR4,6,7", "Pollutants; views; well-being"), ("IEQ CR5", "Daylighting and controls"),
    ("ID", "Innovation, GHG, impact drivers, accredited professionals"),
    ("Narrative Drafts", "Full first-submission narratives rebuilt live from your data"),
    ("Guideline Values", "Every threshold and baseline (editable)"), ("Guideline Log", "Sources, changes and open points"), ("Verification", "Points logic tested against values typed from the guide (last run)"), ("Lists", "Drop-down lists"),
]


def readme():
    sh = S("README", tab="375623", widths={"A": 2, "B": 30, "C": 100}, standard=False)
    sh.span_end = "C"
    sh.cpl = 125
    sh.head("IGBC Green New Buildings V4.0 – Calculation Workbook",
            "One workbook for every Green New Buildings V4.0 calculation. Built 23 October 2026 from the November 2025 rating system. Re-check igbc.in for addenda before each submission.")
    sh.section("1. How to use it")
    sh.text([
        "Start of project: fill 'Project Inputs' (switches, areas, building list, parking, FTE, surface schedule) and send each consultant their list from 'Data Request'.",
        "As data arrives: fill the 'Space Register', the 'Material Master' and the yellow cells on each credit tab. Blue cells calculate; green cells show results. 'Data Request' ticks itself as each item lands.",
        "Targeting: on the 'Scorecard' set each credit to Yes, Maybe or No, assign a responsible person and an action status. Claimed points count Yes credits; potential points add Maybe credits.",
        "Review: open 'Review Checks' before every submission. It flags inconsistent data, results within the risk margin of a threshold, targeted credits that do not comply, missing documents and credits that depend on an open guideline point.",
        "Documents: track every document on the 'Document Tracker'. It shows only what the current stage needs; each credit tab reads its status from there.",
        "Queries and changes: log every IGBC comment on 'IGBC Queries' (a draft response builds itself), and paste values into 'Snapshots & Timeline' at each submission so changes are flagged for the certification narrative.",
        "Formula cells are locked; only yellow cells can be edited. To change the structure (insert rows inside a table), use Review > Unprotect Sheet – there is no password – and protect it again afterwards.",
        "Narratives: 'Narrative Drafts' rebuilds every narrative from your data. For the Word version, send the filled workbook back and the merge step writes a Word file with every workbook figure highlighted and a confirmation list under each credit.",
    ])
    sh.section("2. Colour code")
    for lab, kind, txt in (("Yellow", "in", "Input. Type a value or pick from the drop-down."), ("Blue", "calc", "Calculated. Do not overwrite."), ("Green", "res", "Result: points or compliance status that feeds the Scorecard.")):
        r = sh.r
        sh.cell("B%d" % r, lab, kind)
        sh.cell("C%d" % r, txt, border=True)
        sh.r += 1
    sh.section("3. What changes with the project type")
    sh.text([
        "Owner-occupied or tenant-occupied (at least 50% of built-up area): changes EE CR2 and EE CR3 tables, the IEQ CR5 maximum (5 or 2), IEQ MR1 tenant checks, EE MR2 lease checks and the maximum points shown on the Scorecard (EE total 26 or 29; IEQ total 15 or 12).",
        "New building or major renovation: changes the EE CR2 point table and the BMR CR1 material-reuse point.",
        "Air-conditioned or non-air-conditioned: decides whether EE MR2 uses simulation or the prescriptive route, and whether EE CR1 uses Case A or Case B.",
        "Thresholds live on 'Guideline Values' and every calculation points to them. If IGBC issues an addendum, change the value there once.",
        "Where the guide is unclear or inconsistent, the point is on 'Guideline Log'. Rows marked OPEN need a decision from you or an IGBC interpretation.",
        "Blank inputs never count as compliant. A space, fixture or material with no data scores nothing.",
        "Emission factors for embodied and operational carbon are not pre-filled; enter factors from your sources and cite them.",
        "Guideline values that are edited turn orange on 'Guideline Values' and are counted on 'Review Checks', so a changed threshold cannot go unnoticed.",
        "Multi-building projects: list each building on Project Inputs. EE MR2 checks every building against its own base case; IEQ CR5 and CR6 use the weakest building by default (switch on Project Inputs).",
    ])
    sh.section("4. General submission requirements (not tied to one credit)")
    sh.text([
        "Precertification: covering letter with registration number, payment details and owner / consultant contacts; project brief (space types, occupancy and FTE calculations, floors, area statement); drawings in PDF (master / site plan, landscape plan, parking, floor plans, elevations, sections); photographs or renders; checklist of credits attempted; narratives with conceptual drawings, tentative calculations (Excel) and owner declarations for each mandatory requirement and credit. [V4.0]",
        "Certification: the same set updated for as-built conditions with purchase invoices and geotagged photographs. Validity: precertification 3 years (six-monthly progress reports for extension); certification 3 years. [V4.0]",
    ])
    sh.section("5. Sheet index")
    sh.header(["Sheet", "What it does"])
    for name, desc in INDEX:
        r = sh.r
        c = sh.cell("B%d" % r, name, border=True)
        c.hyperlink = "#'%s'!A1" % name
        c.font = Font(name=FN, size=11, color="0563C1", underline="single")
        sh.cell("C%d" % r, desc, border=True)
        sh.r += 1
    return sh
