"""Green Homes V3.0: configuration for the shared layers (trackers, review checks, narrative drafts)."""
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
from common import *
import lib
from lib import *
import layers
from layers import lad
from stage8 import SC as _SC

HERE = os.path.dirname(os.path.abspath(__file__))

# convert (cid, name, max, pts, mr) -> (cid, name, max_owner, max_tenant, pts, mr)
SC = [(cat, [(c, n, m, m, p, r) for (c, n, m, p, r) in items]) for cat, items in _SC]

CREDIT_TAB = {
    "SD MR1": "SD MR1-2", "SD MR2": "SD MR1-2", "SD CR1": "SD CR1", "SD CR2": "SD CR2", "SD CR3": "SD CR3", "SD CR4": "SD CR4", "SD CR5": "SD CR5",
    "SD CR6": "SD CR6", "SD CR7": "SD CR7-8", "SD CR8": "SD CR7-8",
    "WC MR1": "WC MR1 & CR1", "WC CR1": "WC MR1 & CR1", "WC MR2": "WC MR2 & CR6", "WC CR6": "WC MR2 & CR6", "WC CR2": "WC CR2", "WC CR3": "WC CR3",
    "WC CR4": "WC CR4", "WC CR5": "WC CR5", "WC CR7": "WC CR7",
    "EE MR1": "EE MR1", "EE MR2": "EE MR2 & CR1", "EE CR1": "EE MR2 & CR1", "EE CR2": "EE CR2", "EE CR3": "EE CR3", "EE CR4": "EE CR4", "EE CR5": "EE CR5",
    "MR MR1": "MR MR1 & CR1", "MR CR1": "MR MR1 & CR1", "MR CR2": "MR CR2", "MR CR3": "MR CR3-6", "MR CR4": "MR CR3-6", "MR CR5": "MR CR3-6", "MR CR6": "MR CR3-6",
    "MR CR7": "MR CR7", "MR CR8": "MR CR8",
    "RHW MR1": "RHW MR1 & CR1", "RHW CR1": "RHW MR1 & CR1", "RHW MR2": "RHW MR2 & CR2", "RHW CR2": "RHW MR2 & CR2", "RHW CR3": "RHW CR3-4", "RHW CR4": "RHW CR3-4",
    "RHW MR3": "RHW MR3", "RHW CR5": "RHW CR5", "RHW CR6": "RHW CR6",
    "ID CR1": "ID", "ID CR2": "ID", "ID CR3": "ID",
}

GENERAL_DOCS = [
    ("Common declaration letter from the developer listing green measures for construction and handover (1st Addendum 2021)", "Both"),
    ("Signed authorisation letter for consultant representation and document submission, on developer letterhead (SOP Nov 2025)", "Precert"),
    ("Project brief: typologies, dwelling units, occupancy, floors, area statement", "Both"),
    ("All relevant drawings in CAD and PDF formats", "Both"),
    ("Checklist of credits attempted and not attempted", "Both"),
    ("Six-monthly project update after precertification", "Certification"),
]

ST = lambda n: '%s<>"Enter data"' % n
REQ = [
    ("Architect", "Site area and built-up area (area statement)", "Project Inputs", "AND(ISNUMBER(Site_Area),N(BUA_Total)>0)"),
    ("Architect", "Dwelling-unit typologies, bedrooms and unit count", "Project Inputs", "N(Num_DU)>0"),
    ("Architect", "Site surface breakup: roof, hardscape, softscape, water bodies", "Project Inputs, SD CR1-2, WC MR2", "SUM(SF_AREA)>0"),
    ("Architect", "Room-wise window, door and floor areas by typology", "Room Register, RHW credits", ST("R_RHW_1_STAT")),
    ("Architect", "Approved plans, commencement / completion certificates, EC", "SD MR1-2", ST("R_SD_MR1_MR")),
    ("Architect", "Passive architecture measures (shading, skylights, common-area daylight)", "SD CR3", ST("R_SD_3_STAT")),
    ("Architect", "Universal design details (parking, ramps, lifts, toilets)", "SD CR4", ST("R_SD_4_STAT")),
    ("Architect", "Amenities map and on-site amenities", "SD CR6", ST("R_SD_6_STAT")),
    ("Architect", "Hardscape and roof finishes with SRI", "SD CR2", "ISNUMBER(SD2_PctNR)"),
    ("Architect", "Envelope details and RETV calculation per tower", "EE MR2 & CR1", ST("R_EE_1_MR")),
    ("Developer / owner", "Occupancy and mixed-use split", "Project Inputs", "N(Occ_Total)>0"),
    ("Developer / owner", "Green education: handbook, sale-deed / RERA clauses", "SD CR7-8", ST("R_SD_8_STAT")),
    ("Developer / owner", "No-smoking policy", "RHW MR3", ST("R_RHW_MR3_MR")),
    ("Developer / owner", "IGBC AP certificate", "ID", "N(R_ID_3_PTS)>0"),
    ("Contractor", "Soil erosion control measures with photographs", "SD MR1-2", ST("R_SD_MR2_MR")),
    ("Contractor", "Construction workforce facilities", "SD CR7-8", ST("R_SD_7_STAT")),
    ("Contractor", "Construction and demolition waste log", "MR CR7", "ISNUMBER(MR7_Div)"),
    ("Structural consultant", "Steel and cement quantities: baseline and optimised design", "MR CR2", "ISNUMBER(MR2_Save)"),
    ("Contractor / procurement", "Material list with cost, certificates, distance, wood type", "Material Master, MR CR3-6", "ISNUMBER(MR3_Pct)"),
    ("Contractor / procurement", "Paints and adhesives with VOC data", "RHW CR5", ST("R_RHW_5_STAT")),
    ("Landscape consultant", "Landscape plan with species, turf and native share", "WC CR2", ST("R_WC_2_STAT")),
    ("Landscape consultant", "Irrigation system design", "WC CR3", ST("R_WC_3_STAT")),
    ("Plumbing / PHE consultant", "Fixture schedule with flow rates", "WC MR1 & CR1", "ISNUMBER(WC1_Savings)"),
    ("Plumbing / PHE consultant", "Rainfall data and rainwater harvesting design", "WC MR2 & CR6", "N(RWH_Req)>0"),
    ("Plumbing / PHE consultant", "STP capacity and treated-water reuse", "WC CR4", "ISNUMBER(WC4_Treat)"),
    ("Plumbing / PHE consultant", "Water quality / WTP details", "WC CR5", ST("R_WC_5_STAT")),
    ("Plumbing / PHE consultant", "Water meters", "WC CR7", ST("R_WC_7_STAT")),
    ("MEP / electrical consultant", "Refrigerants of AC equipment", "EE MR1", ST("R_EE_MR1_MR")),
    ("MEP / electrical consultant", "Lighting LPD, AC rating or simulation results", "EE MR2 & CR1", ST("R_EE_1_STAT")),
    ("MEP / electrical consultant", "Solar / heat-pump water heating", "EE CR2", ST("R_EE_2_STAT")),
    ("MEP / electrical consultant", "Solar PV for common-area lighting", "EE CR3", ST("R_EE_3_STAT")),
    ("MEP / electrical consultant", "Common-area equipment (pumps, motors, lifts)", "EE CR4", ST("R_EE_4_STAT")),
    ("MEP / electrical consultant", "Energy monitoring system", "EE CR5", ST("R_EE_5_STAT")),
    ("MEP / electrical consultant", "EV chargers, basement ventilation, bicycle parking", "SD CR5", "ISNUMBER(SD5_EVPct)"),
    ("MEP / electrical consultant", "Ventilation design (exhaust, fresh air)", "RHW MR2 & CR2", ST("R_RHW_2_MR")),
    ("Facility manager", "Household waste segregation", "MR MR1 & CR1", ST("R_MR_MR1_MR")),
    ("Facility manager", "Organic waste converter capacity", "MR CR8", "ISNUMBER(MR8_Treat)"),
    ("Facility manager", "Fitness and wellbeing facilities", "RHW CR6", ST("R_RHW_6_STAT")),
]

MARGINS = [
    ("SD CR1", "Vegetated share of site (case relied on)", "IF(R_SD_1_PTS>=3,SD1_PctB,SD1_PctA)",
     "IF(R_SD_1_PTS=4,GV_SD1_B2,IF(R_SD_1_PTS=3,GV_SD1_B1,IF(R_SD_1_PTS=2,GV_SD1_A2,GV_SD1_A1)))", "N(R_SD_1_PTS)>0"),
    ("SD CR2", "Non-roof area treated", "SD2_PctNR", "IF(SD2_PctNR>=GV_SD2_NR2,GV_SD2_NR2,GV_SD2_NR1)", "SD2_PctNR>=GV_SD2_NR1"),
    ("SD CR2", "Roof area treated", "SD2_PctR", "IF(SD2_PctR>=GV_SD2_R2,GV_SD2_R2,GV_SD2_R1)", "SD2_PctR>=GV_SD2_R1"),
    ("SD CR5", "EV charging share", "SD5_EVPct", lad("SD5_EVPct", "LAD_SD5_EV_T"), "SD5_EVPct>=INDEX(LAD_SD5_EV_T,2)"),
    ("WC MR1", "Fixture saving against baseline", "WC1_Savings", "GV_WC1_MR", "ISNUMBER(WC1_Savings)"),
    ("WC CR1", "Fixture saving (points)", "WC1_Savings", lad("WC1_Savings", "LAD_WC1_T"), "N(R_WC_1_PTS)>0"),
    ("WC MR2", "Harvesting capacity / required volume", "RWH_Prov/RWH_Req", "1", "N(RWH_Req)>0"),
    ("WC CR4", "Wastewater treated on site", "WC4_Treat", lad("WC4_Treat", "LAD_WC4_TREAT_T"), "WC4_Treat>=INDEX(LAD_WC4_TREAT_T,2)"),
    ("WC CR4", "Treated water reused", "WC4_Reuse", lad("WC4_Reuse", "LAD_WC4_REUSE_T"), "WC4_Reuse>=INDEX(LAD_WC4_REUSE_T,2)"),
    ("EE CR1", "Simulation saving (points)", "EE_SimSaving", lad("EE_SimSaving", "LAD_EE_SIM_T"), "AND(EE_Approach=\"Simulation\",N(R_EE_1_PTS)>0)"),
    ("EE MR2", "RETV limit / RETV achieved (prescriptive)", "GV_EE_RETV_MAX/EE_RETV", "1", "AND(EE_Approach=\"Prescriptive\",N(EE_RETV)>0)"),
    ("MR CR2", "Steel and cement saving", "MR2_Save", "GV_MR2_SAVE", "ISNUMBER(MR2_Save)"),
    ("MR CR3", "Certified green products, share of cost", "MR3_Pct", lad("MR3_Pct", "LAD_MR3_T"), "N(R_MR_3_PTS)>0"),
    ("MR CR4", "Local materials, share of cost", "MR4_Pct", lad("MR4_Pct", "LAD_MR4_T"), "N(R_MR_4_PTS)>0"),
    ("MR CR5", "Eco-friendly wood, share of cost", "MR5_Pct", lad("MR5_Pct", "LAD_MR5_T"), "N(R_MR_5_PTS)>0"),
    ("MR CR6", "Alternative materials, share of cost", "MR6_Pct", lad("MR6_Pct", "LAD_MR6_T"), "N(R_MR_6_PTS)>0"),
    ("MR CR7", "Construction waste diverted", "MR7_Div", lad("MR7_Div", "LAD_MR7_T"), "N(R_MR_7_PTS)>0"),
    ("MR CR8", "Organic waste treated", "MR8_Treat", lad("MR8_Treat", "LAD_MR8_T"), "N(R_MR_8_PTS)>0"),
    ("RHW MR1", "Daylight compliance, worst residential typology", "RHW1_MinRes", "GV_RHW1_MR", "ISNUMBER(RHW1_MinRes)"),
    ("RHW CR1", "Daylight compliance (points)", "RHW1_MinRes", lad("RHW1_MinRes", "LAD_RHW1_T"), "N(R_RHW_1_PTS)>0"),
    ("RHW CR3", "Cross ventilation, worst typology", "RHW3_Min", lad("RHW3_Min", "LAD_RHW3_T"), "N(R_RHW_3_PTS)>0"),
    ("RHW CR4", "Exterior views, worst typology", "RHW4_Min", lad("RHW4_Min", "LAD_RHW4_T"), "N(R_RHW_4_PTS)>0"),
]

DQ = [
    ("Project name, city and stage entered", 'IF(AND(Proj_Name<>"",Proj_City<>"",Proj_Stage<>""),"OK","Check – fill project identification")', "Project Inputs section 1."),
    ("Climate zone set", 'IF(Climate_Zone="","Check – choose city or zone","OK")', "Zone decides envelope limits and RETV."),
    ("Mixed-use switch consistent with commercial area", 'IF(OR(Mixed_Check="N/A",LEFT(Mixed_Check,5)="Meets"),"OK",Mixed_Check)', "Commercial share below 20% for the mixed-use addendum."),
    ("Surface schedule adds up to site area", 'IF(LEFT(Surf_Check,5)="Meets","OK",Surf_Check)', "Vegetation, heat island and run-off all use it."),
    ("Dwelling units and occupancy entered", 'IF(AND(N(Num_DU)>0,N(Occ_Total)>0),"OK","Check – fill typologies on Project Inputs")', "Water, waste and daylight credits use them."),
    ("Built-up area per dwelling unit is plausible", 'IF(N(Num_DU)=0,"N/A",IF(AND(BUA_Res/Num_DU>=20,BUA_Res/Num_DU<=600),"OK","Check – "&TEXT(BUA_Res/Num_DU,"0")&" m2 of residential BUA per unit looks unusual"))', "Sanity range 20-600 m2 per dwelling unit."),
    ("Simulation import names match the workbook", 'IF(IMPH_DMiss=0,"OK","Check – "&IMPH_DMiss&" imported room(s) not found on the Room Register")', "Simulation Import sheet."),
    ("Guideline values unchanged from the published guide", 'IF(GV_Changed=0,"OK","Check – "&GV_Changed&" guideline value(s) edited; see orange cells on Guideline Values")', "Edits are allowed but must be justified (addendum or CIR)."),
    ("All mandatory requirements met", 'IF(Mand_Met=%d,"OK","Check – "&(%d-Mand_Met)&" mandatory requirement(s) not met")', "Certification needs every mandatory requirement."),
]

TITLE = "IGBC Green Homes V3.0"
INFO = [("Project type", '=IF(Mixed_Use="Yes","Mixed-use residential","Residential")&" – "&TEXT(N(Num_DU),"#,##0")&" dwelling units"')]


def doc_tracker():
    return layers.doc_tracker(GENERAL_DOCS)


def data_request():
    return layers.data_request(REQ)


def scorecard():
    return layers.scorecard(SC, CREDIT_TAB, TITLE, INFO)


def review_checks():
    return layers.review_checks(DQ, MARGINS, SC)


def gv_original():
    return layers.gv_original()


def name_index():
    return layers.name_index()


def narrative_drafts():
    return layers.narrative_drafts("narr_content.js", HERE)


OPPS = [
    ("SD CR5", "EV charging share", "SD5_EVPct", "LAD_SD5_EV_T", "LAD_SD5_EV_P", False, "vehicles served", "N(Park_4W)+N(Park_2W)"),
    ("WC CR1", "Fixture saving", "WC1_Savings", "LAD_WC1_T", "LAD_WC1_P", False, "kL/day", "WC_Base_KLD"),
    ("WC CR4", "Wastewater treated on site", "WC4_Treat", "LAD_WC4_TREAT_T", "LAD_WC4_TREAT_P", False, "", None),
    ("WC CR4", "Treated water reused", "WC4_Reuse", "LAD_WC4_REUSE_T", "LAD_WC4_REUSE_P", False, "", None),
    ("EE CR1", "Simulation cost saving", "EE_SimSaving", "LAD_EE_SIM_T", "LAD_EE_SIM_P", False, "", None),
    ("MR CR3", "Certified green products, share of cost", "MR3_Pct", "LAD_MR3_T", "LAD_MR3_P", False, "", None),
    ("MR CR4", "Local materials, share of cost", "MR4_Pct", "LAD_MR4_T", "LAD_MR4_P", False, "", None),
    ("MR CR5", "Eco-friendly wood, share of cost", "MR5_Pct", "LAD_MR5_T", "LAD_MR5_P", False, "", None),
    ("MR CR6", "Alternative materials, share of cost", "MR6_Pct", "LAD_MR6_T", "LAD_MR6_P", False, "", None),
    ("MR CR7", "Construction waste diverted", "MR7_Div", "LAD_MR7_T", "LAD_MR7_P", False, "", None),
    ("MR CR8", "Organic waste treated", "MR8_Treat", "LAD_MR8_T", "LAD_MR8_P", False, "", None),
    ("RHW CR1", "Daylight compliance, worst typology", "RHW1_MinRes", "LAD_RHW1_T", "LAD_RHW1_P", False, "", None),
    ("RHW CR3", "Cross ventilation, worst typology", "RHW3_Min", "LAD_RHW3_T", "LAD_RHW3_P", False, "", None),
    ("RHW CR4", "Exterior views, worst typology", "RHW4_Min", "LAD_RHW4_T", "LAD_RHW4_P", False, "", None),
]
METRICS = [
    ("Site area (m2)", "Site_Area", "#,##0"), ("Built-up area (m2)", "BUA_Total", "#,##0"), ("Dwelling units", "Num_DU", "#,##0"),
    ("Total occupants", "Occ_Total", "#,##0"), ("Towers / blocks", "Num_Towers", "0"), ("Vegetated area, ground + built (m2)", "Veg_Total", "#,##0"),
    ("Fixture water use (kL/day)", "WC_Prop_KLD", "0.00"), ("Fixture saving", "WC1_Savings", "0.0%"), ("Rainwater harvesting capacity (m3)", "RWH_Prov", "#,##0"),
    ("Energy approach", "EE_Approach", "@"), ("Weighted RETV (W/m2)", "EE_RETV", "0.00"), ("Simulation cost saving", "EE_SimSaving", "0.0%"),
    ("Green products share of cost", "MR3_Pct", "0.0%"), ("Construction waste diverted", "MR7_Div", "0.0%"), ("Daylight compliance, worst residential typology", "RHW1_MinRes", "0%"),
    ("Claimed points", "Total_Points", "0"),
]


def query_tracker():
    return layers.query_tracker(SC)


def snapshots():
    return layers.snapshots(SC, METRICS, TITLE)


def opportunity():
    return layers.opportunity(OPPS)


def dashboard():
    return layers.dashboard(SC, TITLE, "IGBC Green Homes V3.0 (with addenda to Nov 2025)")
