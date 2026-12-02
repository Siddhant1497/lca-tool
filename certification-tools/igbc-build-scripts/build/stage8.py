"""Stage 8: Innovation tab, Scorecard, Narrative Facts, Guideline Log, README."""
from common import *
import lib
from lib import *


def id_sheet():
    sh = new_credit("ID", "Innovation and Design – ID Credit 1 (2), ID Credit 2 (2), ID Credit 3 (1)",
                    "Innovation points, exemplary performance points and the IGBC Accredited Professional point. The category is capped at 5 points.", "ID")
    requirement(sh, [
        "ID CR1 (1.1, 1.2): innovation in a category not addressed by the rating system. Needs a quantified baseline-vs-design comparison, a comprehensive strategy (more than one product or process), and a strategy that is voluntary and significantly better than standard practice. [Base]",
        "ID CR2 (2.1, 2.2): exemplary performance, generally for doubling the credit requirement or reaching the next threshold; eligibility is defined in each credit (listed below, computed from your data). [Base]",
        "Green housekeeping chemicals were withdrawn as an innovation under the Addendum of 14 June 2024: it is already covered under Green Education & Awareness (SD CR8) and certified green products (MR CR3). Even if awarded at precertification it will not be awarded at certification. [Addendum 14 Jun 2024]",
        "The Nov 2025 clarification labels these as ID CR 1.1 to 1.4 (innovation and exemplary performance). Documentation for innovations: narrative on intent, requirements, strategies and technologies; tentative quantitative improvement against a baseline; supporting drawings, cut-sheets and test reports. [Clarification Nov 2025]",
        "ID CR3: at least one principal participant of the project team is an IGBC Accredited Professional. [Base]",
    ])
    sh.section("2. Exemplary performance eligibility (computed from the credit tabs)")
    sh.header(["Base credit", "Eligible by calculation?", "Threshold"])
    elig = [("SD CR1 – Natural Topography & Vegetation", "Ex_SD1", "More than 50% of site vegetated (ground + built)"),
            ("SD CR2 – Heat Island Effect", "Ex_SD2", "Tree cover or 100% of non-roof / roof area with vegetation"),
            ("WC CR1 – Water Efficient Plumbing Fixtures", "Ex_WC1", "Water use 40% below baseline"),
            ("WC CR2 – Landscape Design", "Ex_WC2", "More than 85% native / adaptive species"),
            ("WC CR6 – Enhanced Rainwater Harvesting", "Ex_WC6", "8-24% (Case A) / 6-18% (Case B) of peak-month rainfall by band"),
            ("EE CR1 – Enhanced Energy Performance", "Ex_EE1", "RETV 12.0, roof U 0.8, 40% LPD saving; or 30% simulation improvement"),
            ("MR CR3 – Certified Green Products", "Ex_MR3", "30% of material cost"),
            ("MR CR4 – Local Materials", "Ex_MR4", "More than 95% of material cost"),
            ("MR CR5 – Eco-friendly Wood", "Ex_MR5", "More than 95% of wood cost"),
            ("MR CR6 – Alternative Construction Materials", "Ex_MR6", "At least 15% of construction cost")]
    f = sh.r
    for lab, nm, th in elig:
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
    sh.section("3. Claims")
    sh.sub("3.1 ID CR1 – Innovation (1 point each)")
    sh.header(["Innovation strategy (short name)", "Claimed?", "Intent and measured benefit (one line)"])
    f1 = sh.r
    for i in range(2):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.ws.merge_cells("D%d:I%d" % (r, r))
        sh.cell("D%d" % r, None, "in")
        sh.r += 1
    sh.dv_list("C%d:C%d" % (f1, sh.r - 1), "L_YesNo")
    p1 = sh.kv("Innovation points", '=MIN(2,COUNTIF(C%d:C%d,"Yes"))' % (f1, sh.r - 1), "calc", "0")
    sh.blank()
    sh.sub("3.2 ID CR2 – Exemplary performance (1 point each)")
    sh.header(["Base credit claimed for exemplary performance", "Claimed?", "Eligible by calculation?"])
    f2 = sh.r
    for i in range(2):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in", align="center")
        sh.cell("D%d" % r, '=IF(B%d="","",IFERROR(INDEX(EX_FLAG,MATCH(B%d,EX_NAME,0)),"Enter data"))' % (r, r), "calc", align="center")
        sh.r += 1
    l2 = sh.r - 1
    sh.dv_list("B%d:B%d" % (f2, l2), "EX_NAME")
    sh.dv_list("C%d:C%d" % (f2, l2), "L_YesNo")
    p2 = sh.kv("Exemplary performance points", '=MIN(2,COUNTIFS(C%d:C%d,"Yes",D%d:D%d,"Yes"))' % (f2, l2, f2, l2), "calc", "0")
    sh.blank()
    sh.sub("3.3 ID CR3 – IGBC Accredited Professional")
    ap = sh.kv("A principal participant is an IGBC Accredited Professional?", None, "in", dv="L_YesNo", key="id_ap")
    sh.kv("Name and certificate number", None, "in", key="id_ap_name")
    p3 = sh.kv("Accredited Professional point", '=IF(%s="Yes",1,0)' % ap, "calc", "0")
    result(sh, "ID_1", pts="=%s" % p1, maxpts=2, stat='=IF(%s>0,"Compliant","N/A – not claimed")' % p1, heading="4. Result – ID CR1")
    result(sh, "ID_2", pts="=%s" % p2, maxpts=2, stat='=IF(%s>0,"Compliant","N/A – not claimed")' % p2, heading="5. Result – ID CR2")
    result(sh, "ID_3", pts="=%s" % p3, maxpts=1, stat='=IF(%s>0,"Compliant","N/A – not claimed")' % p3, heading="6. Result – ID CR3")
    docs(sh, [
        ("ID CR1: narrative on intent, requirements, strategies and technologies; quantified baseline-vs-design improvement; drawings, cut-sheets, test reports", "Both"),
        ("ID CR2: narrative on the strategies for exemplary performance in the base credit; calculations supporting the claim (for material credits)", "Both"),
        ("ID CR3: copy of the IGBC AP certificate of the principal participant", "Both"),
    ], "7. Documents to submit")
    return sh


SC = [
    ("Sustainable Design", [
        ("SD MR1", "Local Building Regulations", None, None, "R_SD_MR1_MR"),
        ("SD MR2", "Soil Erosion Control", None, None, "R_SD_MR2_MR"),
        ("SD CR1", "Natural Topography & Vegetation", 4, "R_SD_1", None),
        ("SD CR2", "Heat Island Effect, Roof & Non-roof", 4, "R_SD_2", None),
        ("SD CR3", "Passive Architecture", 2, "R_SD_3", None),
        ("SD CR4", "Universal Design", 2, "R_SD_4", None),
        ("SD CR5", "Green Parking Facility", 4, "R_SD_5", None),
        ("SD CR6", "Access to Amenities", 2, "R_SD_6", None),
        ("SD CR7", "Basic Facilities for Construction Workforce", 1, "R_SD_7", None),
        ("SD CR8", "Green Education & Awareness", 1, "R_SD_8", None)]),
    ("Water Conservation", [
        ("WC MR1", "Water Efficient Plumbing Fixtures", None, None, "R_WC_1_MR"),
        ("WC MR2", "Rainwater Harvesting", None, None, "R_WC_6_MR"),
        ("WC CR1", "Water Efficient Plumbing Fixtures", 6, "R_WC_1", None),
        ("WC CR2", "Landscape Design", 3, "R_WC_2", None),
        ("WC CR3", "Management of Irrigation System", 2, "R_WC_3", None),
        ("WC CR4", "Recycle & Reuse of Waste Water", 4, "R_WC_4", None),
        ("WC CR5", "Water Quality", 1, "R_WC_5", None),
        ("WC CR6", "Enhanced Rainwater Harvesting", 4, "R_WC_6", None),
        ("WC CR7", "Water Metering", 3, "R_WC_7", None)]),
    ("Energy Efficiency", [
        ("EE MR1", "HCFC Free Equipment", None, None, "R_EE_MR1_MR"),
        ("EE MR2", "Minimum Energy Performance", None, None, "R_EE_1_MR"),
        ("EE CR1", "Enhanced Energy Performance", 10, "R_EE_1", None),
        ("EE CR2", "Alternate Water Heating System", 3, "R_EE_2", None),
        ("EE CR3", "On-site Renewable Energy - Common Area Lighting", 4, "R_EE_3", None),
        ("EE CR4", "Energy Efficiency in Common Area Equipment", 1, "R_EE_4", None),
        ("EE CR5", "Integrated Energy Monitoring System", 2, "R_EE_5", None)]),
    ("Materials & Resources", [
        ("MR MR1", "Separation of Household Waste", None, None, "R_MR_MR1_MR"),
        ("MR CR1", "Green Procurement Policy", 1, "R_MR_1", None),
        ("MR CR2", "Optimisation of Structural Design", 1, "R_MR_2", None),
        ("MR CR3", "Certified Green Products", 5, "R_MR_3", None),
        ("MR CR4", "Local Materials", 2, "R_MR_4", None),
        ("MR CR5", "Eco-friendly Wood Based Materials", 2, "R_MR_5", None),
        ("MR CR6", "Alternative Construction Materials", 2, "R_MR_6", None),
        ("MR CR7", "Handling of Construction & Demolition Waste", 2, "R_MR_7", None),
        ("MR CR8", "Organic Waste Treatment, Post-occupancy", 3, "R_MR_8", None)]),
    ("Resident Health & Wellbeing", [
        ("RHW MR1", "Minimum Daylighting", None, None, "R_RHW_1_MR"),
        ("RHW MR2", "Ventilation Design", None, None, "R_RHW_2_MR"),
        ("RHW MR3", "No Smoking Policy", None, None, "R_RHW_MR3_MR"),
        ("RHW CR1", "Enhanced Daylighting", 2, "R_RHW_1", None),
        ("RHW CR2", "Enhanced Ventilation Design", 2, "R_RHW_2", None),
        ("RHW CR3", "Cross Ventilation", 4, "R_RHW_3", None),
        ("RHW CR4", "Connectivity to Exteriors", 2, "R_RHW_4", None),
        ("RHW CR5", "Low VOC Materials, Paints & Adhesives", 2, "R_RHW_5", None),
        ("RHW CR6", "Facility for Physical Wellbeing", 2, "R_RHW_6", None)]),
    ("Innovation & Design", [
        ("ID CR1", "Innovation", 2, "R_ID_1", None),
        ("ID CR2", "Exemplary Performance", 2, "R_ID_2", None),
        ("ID CR3", "IGBC Accredited Professional", 1, "R_ID_3", None)]),
]


def scorecard():
    sh = S("Scorecard", tab="375623", widths={"A": 2, "B": 12, "C": 52, "D": 12, "E": 12, "F": 14, "G": 14, "H": 44}, standard=False)
    sh.span_end = "H"
    sh.cpl = 150
    sh.head("Scorecard – IGBC Green Homes V3.0 (multi-dwelling)",
            "Reads every credit tab. Set 'Attempt?' to No for credits you will not pursue. 'Calculated' is what your data earns; 'Claimed' counts only attempted credits and is capped at the credit maximum.")
    sh.kv("Project", "=Proj_Name", "calc")
    sh.kv("Stage", "=Proj_Stage", "calc")
    sh.blank()
    sh.header(["ID", "Credit", "Maximum points", "Attempt?", "Calculated points", "Claimed points", "Status"])
    first_data = sh.r
    sub_rows = []
    mand_rows = []
    credit_rows = []
    for cat, items in SC:
        r = sh.r
        sh.ws.merge_cells("B%d:H%d" % (r, r))
        c = sh.cell("B%d" % r, cat, "hdr", align="left")
        sh.r += 1
        fr = sh.r
        for cid, name, mx, pn, mn in items:
            r = sh.r
            sh.cell("B%d" % r, cid, border=True, bold=True)
            sh.cell("C%d" % r, name, border=True)
            if mx is None:
                sh.cell("D%d" % r, "Required", border=True, align="center")
                sh.cell("E%d" % r, None, border=True)
                sh.cell("F%d" % r, None, border=True)
                sh.cell("G%d" % r, None, border=True)
                sh.cell("H%d" % r, '=IFERROR(%s,"Enter data")' % mn, "calc")
                mand_rows.append(r)
            else:
                sh.cell("D%d" % r, mx, border=True, align="center")
                sh.cell("E%d" % r, "Yes", "in", align="center")
                sh.cell("F%d" % r, '=IFERROR(N(%s_PTS),0)' % pn, "calc", "0", align="center")
                sh.cell("G%d" % r, '=IF(E%d="Yes",MIN(F%d,D%d),0)' % (r, r, r), "res", "0", align="center")
                sh.cell("H%d" % r, '=IFERROR(%s_STAT,"Enter data")' % pn, "calc")
                credit_rows.append(r)
            sh.r += 1
        lr = sh.r - 1
        sh.dv_list("E%d:E%d" % (fr, lr), "L_YesNo")
        r = sh.r
        sh.cell("B%d" % r, None, border=True)
        sh.cell("C%d" % r, "Subtotal – " + cat, "hdr")
        sh.cell("D%d" % r, "=SUM(D%d:D%d)" % (fr, lr), "hdr", "0", align="center")
        sh.cell("E%d" % r, None, "hdr")
        sh.cell("F%d" % r, "=SUM(F%d:F%d)" % (fr, lr), "hdr", "0", align="center")
        sh.cell("G%d" % r, "=SUM(G%d:G%d)" % (fr, lr), "hdr", "0", align="center")
        sh.cell("H%d" % r, None, "hdr")
        sub_rows.append(r)
        sh.r += 2
    sh.cf_status("H%d:H%d" % (first_data, sh.r))
    sh.section("Total and certification level")
    sh.kv("Total available points", "=" + "+".join("D%d" % x for x in sub_rows), "calc", "0")
    pot = sh.kv("Calculated points (all credits, regardless of attempt)", "=" + "+".join("F%d" % x for x in sub_rows), "calc", "0")
    tot = sh.kv("Claimed points (attempted credits)", "=" + "+".join("G%d" % x for x in sub_rows), "res", "0", name="Total_Points", bold=True)
    lvl = sh.kv("Certification level on claimed points", '=IF(%s<50,"Below Certified (needs 50)",INDEX(LAD_LEVEL_P,MATCH(%s,LAD_LEVEL_T,1)))' % (tot, tot), "res", name="Cert_Level", bold=True)
    sh.kv("Points to next level", '=IF(%s>=80,"Top level reached",INDEX({50,60,70,80},MATCH(%s,{0,50,60,70},1))-%s)' % (tot, tot, tot), "calc", "0")
    sh.blank()
    mc = "+".join('(H%d="Compliant")' % r for r in mand_rows)
    nm = sh.kv("Mandatory requirements met", "=" + mc, "calc", "0")
    sh.kv("Mandatory requirements in total", len(mand_rows), "calc", "0")
    allm = sh.kv("All mandatory requirements met?", '=IF(%s=%d,"Compliant","Not compliant – %d of %d met")' % (nm, len(mand_rows), 0, len(mand_rows)), "res", name="Mandatory_All")
    # make the status text show the true count
    sh.ws[allm].value = '=IF(%s=%d,"Compliant","Not compliant – "&%s&" of %d met")' % (nm, len(mand_rows), nm, len(mand_rows))
    sh.cf_status(allm)
    sh.note_row("The level applies only if every mandatory requirement is met. Precertification points are anticipated until the final submission and site audit.")
    sh.freeze("A%d" % (first_data))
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
        ("Project", 'Proj_Name&" (IGBC registration "&Proj_RegID&") is in "&Proj_City&" ("&Climate_Zone&" climate). Site area is "&TEXT(Site_Area,"#,##0")&" m2, total built-up area "&TEXT(BUA_Total,"#,##0")&" m2, with "&TEXT(Num_DU,"#,##0")&" dwelling units and "&TEXT(Occ_Total,"#,##0")&" occupants."'),
        ("SD CR1", '"Vegetation covers "&TEXT(SD1_PctA,"0.0%")&" of the site on the ground and "&TEXT(SD1_PctB,"0.0%")&" including podium, roof and vertical greenery ("&TEXT(Veg_Total,"#,##0")&" m2 of "&TEXT(Site_Area,"#,##0")&" m2), earning "&R_SD_1_PTS&" of 4 points."'),
        ("SD CR2", '"Heat-island measures treat "&TEXT(SD2_PctNR,"0.0%")&" of the exposed non-roof impervious area and "&TEXT(SD2_PctR,"0.0%")&" of the exposed roof area, earning "&R_SD_2_PTS&" of 4 points."'),
        ("SD CR5", '"The charging facility can serve "&TEXT(SD5_EVPct,"0.0%")&" of the four-wheeler and two-wheeler spaces; the credit earns "&R_SD_5_PTS&" of 4 points in total with ventilation and bicycle parking."'),
        ("WC MR1/CR1", '"The proposed fixtures use "&TEXT(WC_Prop_KLD,"0.00")&" kL/day against a baseline of "&TEXT(WC_Base_KLD,"0.00")&" kL/day, a saving of "&TEXT(WC1_Savings,"0.0%")&", earning "&R_WC_1_PTS&" of 6 points."'),
        ("WC MR2/CR6", '"The average peak-month rainfall of the last five years is "&TEXT(RWH_PeakAvg,"0")&" mm. The mandatory one-day run-off volume is "&TEXT(RWH_Req,"#,##0")&" m3 against "&TEXT(RWH_Prov,"#,##0")&" m3 of harvesting capacity provided; Credit 6 earns "&R_WC_6_PTS&" of 4 points."'),
        ("WC CR4", '"The on-site treatment plant treats "&TEXT(WC4_Treat,"0%")&" of the wastewater generated and "&TEXT(WC4_Reuse,"0%")&" of the treated water is reused, earning "&R_WC_4_PTS&" of 4 points."'),
        ("EE MR2/CR1", '"Energy performance is shown through the "&LOWER(EE_Approach)&" approach. "&IF(EE_Approach="Simulation","The proposed design saves "&TEXT(EE_SimSaving,"0.0%")&" of annual energy cost against the baseline.","The weighted-average RETV is "&TEXT(EE_RETV,"0.0")&" W/m2.")&" Credit 1 earns "&R_EE_1_PTS&" of 10 points."'),
        ("MR CR2", '"The structural design saves "&TEXT(MR2_Save,"0.0%")&" of steel and cement by weight against the baseline."'),
        ("MR CR3", '"Green-certified products make up "&TEXT(MR3_Pct,"0.0%")&" of material cost, earning "&R_MR_3_PTS&" of 5 points."'),
        ("MR CR4", '"Materials manufactured within 400 km make up "&TEXT(MR4_Pct,"0.0%")&" of material cost, earning "&R_MR_4_PTS&" of 2 points."'),
        ("MR CR5", '"Eco-friendly wood makes up "&TEXT(MR5_Pct,"0.0%")&" of wood-based product cost, earning "&R_MR_5_PTS&" of 2 points."'),
        ("MR CR6", '"Alternative construction materials make up "&TEXT(MR6_Pct,"0.0%")&" of civil and interior construction cost, earning "&R_MR_6_PTS&" of 2 points."'),
        ("MR CR7", '"The project diverts "&TEXT(MR7_Div,"0.0%")&" of construction and demolition waste (by weight) from landfill, earning "&R_MR_7_PTS&" of 2 points."'),
        ("MR CR8", '"The organic waste converter treats "&TEXT(MR8_Treat,"0%")&" of the organic waste generated, earning "&R_MR_8_PTS&" of 3 points."'),
        ("RHW MR1/CR1", '"The lowest dwelling-unit typology has "&TEXT(RHW1_MinAll,"0%")&" of its regularly occupied spaces meeting the daylight requirement ("&TEXT(RHW1_MinRes,"0%")&" for residential typologies), earning "&R_RHW_1_PTS&" of 2 points."'),
        ("RHW CR3", '"At least "&TEXT(RHW3_Min,"0%")&" of the regularly occupied space in every residential typology is cross ventilated, earning "&R_RHW_3_PTS&" of 4 points."'),
        ("RHW CR4", '"At least "&TEXT(RHW4_Min,"0%")&" of the regularly occupied space in every residential typology has a direct exterior view, earning "&R_RHW_4_PTS&" of 2 points."'),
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
    ("IGBC Green Homes Rating System, Version 3.0 – Abridged Reference Guide for multi-dwelling residential units", "September 2019", "Base document (172 pages)", "Base V3.0 (Sep 2019)"),
    ("Green Homes V3.0 – First Addendum", "June 2021", "Wall U-values, SD CR1/2/5/8, WC MR1/CR1/2/3/5, EE MR2/CR1/CR4, MR CR6, RHW CR3/CR5, Innovation (housekeeping)", "1st Addendum (Jun 2021)"),
    ("IGBC Green Homes and Affordable Housing – Latest Addendum", "14 June 2024", "Redevelopment projects (SD Mandatory Case B); green housekeeping chemicals withdrawn from Innovation", "Addendum 14 Jun 2024"),
    ("Green Homes V3.0 – Addendum on Mixed-use Residential Buildings", "28 June 2025", "SD CR5, WC MR1/CR1, WC CR4, EE MR2/CR1, MR CR8, RHW MR1/CR1, RHW MR2/CR2 for residential projects with under 20% commercial area", "Mixed-use Addendum (Jun 2025)"),
    ("Addendum and Clarifications on IGBC Green Homes Rating System (Version 3.0)", "w.e.f. 1 November 2025", "SD CR4, SD CR5, WC MR1/CR1, WC MR2/CR6, WC CR4, MR CR2, EE MR2/CR1, RHW MR1/CR1, RHW MR2/CR2, RHW CR3, ID", "Clarification Nov 2025"),
    ("SOP for IGBC Facilitators and Assessors, Green Homes V3.0", "w.e.f. 1 November 2025", "Documents required at precertification and certification for every credit; assessor expectations", "SOP Nov 2025"),
    ("Annexure 6 – Procedure for Building Energy Simulation (Green Homes V3.0)", "Undated on the website", "Baselines (U-values, LPD, HVAC), schedules and simulation rules", "Annexure 6"),
    ("IGBC RETV template for Green Homes V3.0 – prescriptive approach", "Last modified 30 April 2024", "RETV calculation per tower; city / latitude / climate-zone list", "RETV template"),
]

LOG_ROWS = [
    ("SD CR1", "Points table", "The base guide's text lists Case A (15%) and Case B (30%) only; the points table sits in an image on p.27: 15% = 1, 25% = 2 (ground); 30% = 3, 40% = 4 (ground + built). The 1st Addendum title confirms 15 / 25 / 30 / 40.", "Uses the image table.", "Resolved"),
    ("SD CR1", "Exclusions (1st Addendum)", "Creepers on built structures and tree canopy over hardscape do not count.", "Shown as guidance; not subtracted automatically. Enter only qualifying areas.", "Resolved"),
    ("SD CR2", "SRI and concrete flooring", "Paver blocks SRI 29 to 64; grass pavers and tree shade count; monolithic concrete flooring does not.", "Implemented as inputs and notes.", "Resolved"),
    ("SD CR4", "Accessible parking size", "Base: 3.6 m x 6.0 m. Clarification Nov 2025: 3900 x 5400 mm; two shared slots 6300 x 5400 mm.", "Uses the Nov 2025 size.", "Resolved – latest used"),
    ("SD CR5", "EV chargers", "Base: 20% / 30% of vehicles. 1st Addendum: rapid chargers use 12 h/day. Nov 2025: MBBL equivalence (4W 1 slow charger per 3 EVs; 1 fast per 10; 2W 1 slow per 2) and dedicated charger = 1 EV.", "Slow chargers use the MBBL equivalence; rapid chargers use 12 h / charging time; dedicated chargers count 1 each. Confirm the preferred method with the assessor.", "Resolved – confirm in review"),
    ("SD CR5", "Required ACH for basements", "Guide refers to NBC 2016 Part 8 Section 3 without a number.", "The ACH is an input; the template does not assume a value.", "OPEN – enter NBC value"),
    ("SD CR6", "Common toilet count", "Guide: one up to 250 DUs, then one per 250 additional DUs 'or' one per block / tower.", "Requirement taken as the lower of the two.", "OPEN – confirm"),
    ("WC MR1/CR1", "Daily uses", "Base table: WC 6 LPF = 1 use and 3 LPF = 1 use. 1st Addendum and Mixed-use Addendum: 3 LPF = 4 uses.", "Uses 1 + 4.", "Resolved – latest used"),
    ("WC MR1/CR1", "Urinal in residential", "Base and 1st Addendum list a urinal (2 uses). The June 2025 residential table has none.", "Residential urinal uses set to 0 on Guideline Values; commercial uses set per Table 2. A fixture is compared only if installed.", "Resolved – editable"),
    ("WC MR1/CR1", "Points symbols", "Ladder is printed '< 10%' with an underline in the base guide and '<= 10%' in the Mixed-use Addendum.", "Read as 'at least'.", "OPEN – low risk"),
    ("WC MR1/CR1", "4 bar pressure", "Cutsheet at 3 bar is acceptable with Q2 = Q1 x sqrt(P2/P1).", "Built into the fixture schedule.", "Resolved"),
    ("WC CR2/CR3", "Applicability", "1st Addendum: CR2 only if 15% of site is vegetated; CR3 needs landscape of 8% (large) or 10% (small projects).", "Applied automatically.", "Resolved"),
    ("WC CR3", "Large project threshold", "1st Addendum: BUA above 10 lakh sq.ft. SOP: '10 lakh sq.ft / 10,000 sq.m' (these differ by about 9x).", "Uses 10 lakh sq.ft = 92,903 m2. Edit on Guideline Values if IGBC says otherwise.", "OPEN – confirm"),
    ("WC CR4", "Reuse thresholds", "Base: reuse 50% = 1, 75% = 2. Nov 2025 text: 'must be 25% of the treated water generated' and 'Upto 50% = 1, Upto 75% = 2'.", "Uses the base thresholds; the ladder is editable.", "OPEN – confirm with IGBC"),
    ("WC MR2/CR6", "Credit reference in Exhibit B", "Exemplary list says 'WC Credit 4 Rain Water Harvesting'; the credit is WC CR6.", "Treated as CR6.", "Resolved"),
    ("WC MR2/CR6", "Run-off coefficient table", "Table 2 prints 'Vegetation, Hilly (1-3% slope)' for 0.25.", "Read as 3-10% slope.", "Resolved"),
    ("WC MR2/CR6", "Desilting and oil / grease pits", "Nov 2025: exclude from harvesting capacity.", "Noted on the input.", "Resolved"),
    ("EE MR2", "Wall U-value", "Base: 2.5 W/m2K. 1st Addendum: 1.8 (Composite, Hot-Dry), 2.0 (Warm-Humid), 2.2 (Temperate); Annexure 6 adds Cold 1.1. Nov 2025: Mivan / RCC walls exceed 2.8 so must use simulation.", "Uses the 1st Addendum / Annexure 6 values.", "Resolved – latest used"),
    ("EE MR2", "Non-residential interior LPD", "Base: 5 W/m2. Annexure 6: 10.8 W/m2.", "Uses Annexure 6.", "OPEN – low risk"),
    ("EE MR2", "RETV limit", "Base guide has no RETV in the mandatory text; the Nov 2025 clarification requires the RETV calculation; the IGBC RETV template checks against 15 W/m2.", "Uses 15 W/m2 for the mandatory test.", "OPEN – confirm"),
    ("EE MR2", "Simulation minimum", "SOP: at least 1% overall saving over the base case for the mandatory requirement. Base guide is silent.", "Uses 1%.", "Resolved – SOP"),
    ("EE CR1", "Renewable energy offset", "Annexure 6: do not model renewables. Base, Nov 2025 clarification and SOP: on-site renewables may be subtracted in the energy-saving calculation.", "Offset allowed (newer documents).", "Resolved – latest used"),
    ("EE MR2/CR1", "Mixed-use baselines", "Commercial blocks follow IGBC New Buildings V3.0 EE MR1 baselines; residential follows Green Homes.", "The commercial baseline is not computed here. Enter the commercial baseline and proposed energy from the simulation report.", "Info"),
    ("MR CR2", "Steel and cement saving", "'2.5% by weight of steel and cement' does not say combined or each.", "Uses combined weight and shows each.", "OPEN – low risk"),
    ("MR CR3", "10% note vs 5% table", "Text says 'at least 10% of total cost'; the table starts at 5% = 1 point.", "Uses the table.", "OPEN – low risk"),
    ("MR CR6", "Recycled content", "Base examples include fly ash and ready-mix concrete; the 1st Addendum says recycled-content materials do not qualify.", "Follows the 1st Addendum.", "Resolved – latest used"),
    ("MR CR8", "Organic waste rate", "Residential 0.25 kg per person per day; mixed-use commercial 0.1 kg per person per day; local bye-law if stricter.", "Applied; bye-law overrides are inputs.", "Resolved"),
    ("RHW MR1", "Maximum lux in simulation", "SOP: 110-2000 lux. Clarification: 110-2200 lux. Both w.e.f. 1 Nov 2025.", "Uses 2000 lux (the safer limit).", "OPEN – confirm"),
    ("RHW MR2/CR2", "Floors threshold", "'Less than 5 floors' and 'more than 5 floors'; exactly 5 floors is not defined.", "5 floors is treated as 'more than'.", "OPEN – confirm"),
    ("RHW MR1/CR1/CR3/CR4", "Measuring share", "'Regularly occupied spaces' (daylight, views) vs 'by area' (cross ventilation).", "Area by default; switch to Count on Guideline Values.", "OPEN – low risk"),
    ("RHW CR2", "Documentation reference", "Base text refers to 'IEQ Mandatory Requirement 3'.", "Uses RHW MR2 documents.", "Resolved"),
    ("RHW CR5", "VOC route", "Base: GreenPro / eco-label. 1st Addendum: VOC limits table (g/L less water) and 100% of interior paint area.", "Both accepted.", "Resolved"),
    ("ID", "Innovation items", "June 2024: green housekeeping chemicals withdrawn. Nov 2025 numbers innovation and exemplary credits as ID CR 1.1-1.4.", "Housekeeping noted as not eligible; credits kept as ID CR1 (2) and CR2 (2).", "Resolved"),
    ("General", "Submission formats", "1st Addendum: common declaration letter from developer for precertification and certification; drawings in CAD and PDF. SOP: signed authorisation letter for consultant representation.", "Listed on the README.", "Resolved"),
]


def expand_ids(cr):
    """'WC MR1/CR1' -> 'WC MR1, WC CR1' so credit look-ups can match each ID."""
    import re
    m = re.match(r"^(SD|WC|EE|MR|RHW|ID) (.*)$", cr)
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
            "What this workbook is built from, where documents differ, and which points still need a decision. Checked against the IGBC website (igbc.in/igbcgreenhomes) on 23 October 2026.")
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
    sh.note_row("Not used: Green Certified Products addendum (Jan 2018) applies to Green Homes Ver 2 only. Ver 2.0 guides and addenda on the site are superseded by Version 3.0.")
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
    ("Project Inputs", "Project, areas, typologies, occupancy and site surface schedule – fill this first"),
    ("Room Register", "Room-by-room data for daylight, ventilation, cross ventilation and views"),
    ("Simulation Import", "Paste daylight and energy simulation results (DesignBuilder, IES VE, Ladybug); feeds the register and energy tab"),
    ("Material Master", "Material list feeding MR credits 3 to 6"),
    ("SD MR1-2", "Local regulations, soil erosion control"), ("SD CR1", "Natural topography and vegetation"), ("SD CR2", "Heat island effect"), ("SD CR3", "Passive architecture"),
    ("SD CR4", "Universal design"), ("SD CR5", "Green parking facility"), ("SD CR6", "Access to amenities"), ("SD CR7-8", "Workforce facilities; green education"),
    ("WC MR1 & CR1", "Water efficient plumbing fixtures"), ("WC MR2 & CR6", "Rainwater harvesting"), ("WC CR2", "Landscape design"), ("WC CR3", "Irrigation"),
    ("WC CR4", "Wastewater recycle and reuse"), ("WC CR5", "Water quality"), ("WC CR7", "Water metering"),
    ("EE MR1", "HCFC-free equipment"), ("EE MR2 & CR1", "Minimum and enhanced energy performance"), ("EE CR2", "Alternate water heating"), ("EE CR3", "On-site renewable energy"),
    ("EE CR4", "Common area equipment"), ("EE CR5", "Energy monitoring"),
    ("MR MR1 & CR1", "Household waste separation; procurement policy"), ("MR CR2", "Structural design"), ("MR CR3-6", "Green products, local materials, wood, alternative materials"),
    ("MR CR7", "Construction and demolition waste"), ("MR CR8", "Organic waste"),
    ("RHW MR1 & CR1", "Daylighting"), ("RHW MR2 & CR2", "Ventilation design"), ("RHW CR3-4", "Cross ventilation; exterior views"), ("RHW MR3", "No smoking policy"),
    ("RHW CR5", "Low-VOC materials"), ("RHW CR6", "Physical wellbeing"),
    ("ID", "Innovation, exemplary performance, accredited professional"),
    ("Narrative Drafts", "Full first-submission narratives rebuilt live from your data"),
    ("Guideline Values", "Every threshold and baseline (editable)"), ("Guideline Log", "Sources, changes and open points"), ("Verification", "Points logic tested against values typed from the guide (last run)"), ("Lists", "Drop-down lists"),
]


def readme():
    sh = S("README", tab="375623", widths={"A": 2, "B": 30, "C": 100}, standard=False)
    sh.span_end = "C"
    sh.cpl = 125
    sh.head("IGBC Green Homes V3.0 (multi-dwelling) – Calculation Workbook",
            "One workbook for every Green Homes V3.0 calculation, with the latest addenda built in. Built 23 October 2026 from the documents listed on 'Guideline Log'. Re-check igbc.in for newer addenda before each submission.")
    sh.section("1. How to use it")
    sh.text([
        "Start of project: fill 'Project Inputs' (project, areas, typologies, occupancy, surface schedule) and send each consultant their list from 'Data Request'.",
        "As data arrives: fill the 'Room Register', the 'Material Master' and the yellow cells on each credit tab. Blue cells calculate; green cells show results. 'Data Request' ticks itself as each item lands.",
        "Targeting: on the 'Scorecard' set each credit to Yes, Maybe or No, assign a responsible person and an action status. Claimed points count Yes credits; potential points add Maybe credits.",
        "Review: open 'Review Checks' before every submission. It flags inconsistent data, results within the risk margin of a threshold, targeted credits that do not comply, missing documents and credits that depend on an open guideline point.",
        "Documents: track every document on the 'Document Tracker'. It shows only what the current stage needs; each credit tab reads its status from there.",
        "Queries and changes: log every IGBC comment on 'IGBC Queries' (a draft response builds itself), and paste values into 'Snapshots & Timeline' at each submission so changes are flagged for the certification narrative.",
        "Formula cells are locked; only yellow cells can be edited. To change the structure (insert rows inside a table), use Review > Unprotect Sheet – there is no password – and protect it again afterwards.",
        "Narratives: 'Narrative Drafts' rebuilds every narrative from your data. For the Word version, send the filled workbook back and the merge step writes a Word file with every workbook figure highlighted and a confirmation list under each credit.",
    ])
    sh.section("2. Colour code")
    r = sh.r
    sh.cell("B%d" % r, "Yellow", "in")
    sh.cell("C%d" % r, "Input. Type a value or pick from the drop-down.", border=True)
    sh.r += 1
    r = sh.r
    sh.cell("B%d" % r, "Blue", "calc")
    sh.cell("C%d" % r, "Calculated. Do not overwrite.", border=True)
    sh.r += 1
    r = sh.r
    sh.cell("B%d" % r, "Green", "res")
    sh.cell("C%d" % r, "Result: points or compliance status that feeds the Scorecard.", border=True)
    sh.r += 1
    sh.section("3. Rules built into this workbook")
    sh.text([
        "Thresholds live on 'Guideline Values' and every calculation points to them. If IGBC issues an addendum, change the value there once.",
        "Where documents disagree, the latest one is used and the point is on 'Guideline Log'. Rows marked OPEN need a decision from you or a credit interpretation ruling from IGBC.",
        "Blank inputs never count as compliant. A room, fixture or material with no data scores nothing.",
        "Mixed-use projects (commercial below 20% of built-up area): set the switch on 'Project Inputs'. Water, energy, ventilation and organic waste then use separate residential and commercial calculations.",
        "Times New Roman is used throughout. Data grids are set at 10-11 pt to keep the tables on screen; section text is 11 pt.",
    ])
    sh.section("4. General submission requirements (not tied to one credit)")
    sh.text([
        "Common declaration letter from the project developer / owner listing the green measures to be implemented during construction and handover, at both precertification and certification. [1st Addendum 2021]",
        "All relevant drawings in both CAD and PDF formats. [1st Addendum 2021]",
        "Signed 'Authorization Letter for Consultant Representation and Document Submission' on the developer's letterhead. [SOP Nov 2025]",
        "Six-monthly project updates after precertification until final certification; the final award follows a site audit. Precertification and certification are each valid for 3 years. [Base]",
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
