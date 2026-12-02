"""Factory V2.0 stage 8: configuration for the shared layers (trackers, scorecard, review, dashboard)."""
from common import *
import lib
from lib import *
from nb7 import SC
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import layers
from layers import lad as _lad

CREDIT_TAB = {
    "SSP MR1": "SSP MR1-2", "SSP MR2": "SSP MR1-2", "SSP CR1": "SSP CR1-2", "SSP CR2": "SSP CR1-2", "SSP CR3": "SSP CR3-4", "SSP CR4": "SSP CR3-4",
    "SSP CR5": "SSP CR5-8", "SSP CR6": "SSP CR5-8", "SSP CR7": "SSP CR5-8", "SSP CR8": "SSP CR5-8",
    "WC MR1": "WC MR1 & CR3", "WC MR2": "WC MR2 & CR6", "WC CR1": "WC CR1-2", "WC CR2": "WC CR1-2", "WC CR3": "WC MR1 & CR3", "WC CR4": "WC CR4-5", "WC CR5": "WC CR4-5",
    "WC CR6": "WC MR2 & CR6", "WC CR7": "WC CR7",
    "EE MR1": "EE MR1 & CR1", "EE MR2": "EE MR2 & CR2", "EE MR3": "EE MR3", "EE CR1": "EE MR1 & CR1", "EE CR2": "EE MR2 & CR2", "EE CR3": "EE CR3-5", "EE CR4": "EE CR3-5", "EE CR5": "EE CR3-5",
    "MR MR1": "MR MR1 & CR2", "MR CR1": "MR CR1 & CR3", "MR CR2": "MR MR1 & CR2", "MR CR3": "MR CR1 & CR3", "MR CR4": "MR CR4-7", "MR CR5": "MR CR4-7", "MR CR6": "MR CR4-7", "MR CR7": "MR CR4-7",
    "IEQ MR1": "IEQ MR1-3", "IEQ MR2": "IEQ MR1-3", "IEQ MR3": "IEQ MR1-3", "IEQ CR1": "IEQ CR1-2", "IEQ CR2": "IEQ CR1-2", "IEQ CR3": "IEQ CR3-5", "IEQ CR4": "IEQ CR3-5",
    "IEQ CR5": "IEQ CR3-5", "IEQ CR6": "IEQ CR6-7", "IEQ CR7": "IEQ CR6-7",
    "ID CR1": "ID", "ID CR2": "ID",
}

GENERAL_DOCS = [
    ("Covering letter with registration number, payment details, owner and consultant contacts", "Precert"),
    ("Project brief: factory type, process description, shifts and employees, area statement", "Both"),
    ("Drawings in PDF: site plan, landscape plan, parking, floor plans, elevations, sections", "Both"),
    ("Photographs or renders of the project", "Both"),
    ("Checklist of credits attempted", "Both"),
]

REQ = [
    ("Architect", "Approved site area and built-up area (area statement)", "Project Inputs", "AND(ISNUMBER(Site_Area),ISNUMBER(BUA_Total))"),
    ("Architect", "Building / block list with BUA and floors", "Project Inputs", "COUNTA(BLD_NAME)>0"),
    ("Architect", "Parking statement (4W, 2W, visitor)", "Project Inputs, SSP CR5", "N(Park_Total)>0"),
    ("Architect", "Site surface breakup: roof, hardscape, softscape, water bodies", "Project Inputs, SSP CR3-4, WC MR1", "SUM(SF_AREA)>0"),
    ("Architect", "Space list with areas, ventilation mode and openable areas", "Space Register, IEQ MR2", "SUM(SR_AREA)>0"),
    ("Architect", "Statutory approvals and consent to operate", "SSP MR1", "R_SSP_MR1_MR<>\"Enter data\""),
    ("Architect", "Envelope details for AC and other spaces (SHGC, U-values, WWR)", "EE MR2 & CR2", "OR(LEFT(EE_Route,8)=\"Option 2\",EE_EnvMR<>\"Enter data\")"),
    ("Architect", "Roof finishes with SRI reports; non-roof treatment areas", "SSP CR3-4", "OR(ISNUMBER(SSP4_RoofPct),ISNUMBER(SSP4_NRPct))"),
    ("Factory owner", "Employees by shift and occupant groups (FTE)", "Project Inputs", "N(FTE_Total)>0"),
    ("Factory owner", "Amenities within 2 km and in-situ", "SSP CR1-2", "SSP2_N1+SSP2_N2>0"),
    ("Factory owner", "Sustainable procurement policy", "MR CR1 & CR3", "MR1_Policy<>\"\""),
    ("Factory owner", "IGBC AP details", "ID CR2", "R_ID_2_STAT<>\"Enter data\""),
    ("Contractor", "Erosion control measures and topsoil management", "SSP MR2", "R_SSP_MR2_MR<>\"Enter data\""),
    ("Contractor", "Construction waste log", "MR CR1 & CR3", "OR(Is_Existing=1,ISNUMBER(MR3_Div))"),
    ("Contractor / procurement", "Material costs, eco-labels, recycled content, sources, salvage, wood", "Material Register, MR CR1, CR4-7", "OR(Is_Existing=1,N(MT_Total)>0)"),
    ("Contractor / procurement", "Paints and adhesives with VOC data", "IEQ CR3-5", "R_IEQ_3_STAT<>\"Enter data\""),
    ("Landscape consultant", "Landscape plan, turf and native species areas, irrigation", "WC CR1-2", "R_WC_1_STAT<>\"Enter data\""),
    ("Plumbing / PHE consultant", "Fixture schedule with flow rates at 4 bar", "WC MR2 & CR6", "SUM(WF_QTY)>0"),
    ("Plumbing / PHE consultant", "Rainfall data (5 years) and RWH design", "WC MR1 & CR3", "ISNUMBER(RWH_Avg)"),
    ("Plumbing / PHE consultant", "STP / ETP capacity or CETP agreement; water meters", "WC CR4-5", "OR(N(WC4_Gen)>0,ISNUMBER(WC5_Pct))"),
    ("Plumbing / PHE consultant", "Annual water balance with alternate sources", "WC CR7", "ISNUMBER(WC7_WPR)"),
    ("MEP / HVAC consultant", "Refrigerant schedule (charge, capacity, ODP, GWP)", "EE MR1 & CR1", "ISNUMBER(EE1_Val)"),
    ("MEP / HVAC consultant", "Fresh-air and ventilation calculations", "IEQ MR1-3, IEQ CR1-2", "COUNT(IEQ1_AC,IEQ1_NV,IEQ1_MV)>0"),
    ("MEP / HVAC consultant", "HVAC equipment ratings (BEE star / EER)", "EE MR2 & CR2", "OR(ISNUMBER(EE2_ChStar),ISNUMBER(EE2_ACStar))"),
    ("Electrical consultant", "Exterior lighting LPD and fixture data", "SSP CR5-8", "ISNUMBER(SSP7_LPD)"),
    ("Electrical consultant", "Interior LPD and lighting controls", "EE MR2 & CR2", "ISNUMBER(EE2_LPDRed)"),
    ("Electrical consultant", "RE generation, PPA / RECs, non-process energy; DG load share; sub-meters", "EE CR3-5", "ISNUMBER(EE3_Pct)"),
    ("Energy modeller", "Base and proposed energy cost by building (Option 2)", "EE MR2 & CR2", "OR(LEFT(EE_Route,8)=\"Option 1\",N(EE_Base)>0)"),
    ("Daylight modeller", "UDI 100-2,000 lux study by space", "Space Register, IEQ CR6", "N(SR_UDI_Area)>0"),
    ("Commissioning authority", "Commissioning plan (new factory)", "EE MR3", "OR(Is_Existing=1,R_EE_MR3_MR<>\"Enter data\")"),
    ("Facility manager", "Waste policy, bins, organic waste treatment", "MR MR1 & CR2", "OR(ISNUMBER(MR2_Food),ISNUMBER(MR2_Garden))"),
    ("Facility manager", "Housekeeping chemicals and guidelines", "IEQ CR3-5", "R_IEQ_4_STAT<>\"Enter data\""),
    ("Testing laboratory", "IAQ measurements (Class C)", "IEQ CR3-5", "ISNUMBER(IEQ5_Pct)"),
]

RWH_CUR = 'IF(RWH_Pts=4,INDEX(CHOOSE(IF(LEFT(RWH_Case,6)="Case A",1,2),RWH_P4,RWH_B4),MATCH(RWH_Avg,RWH_T,1)),IF(RWH_Pts=3,INDEX(CHOOSE(IF(LEFT(RWH_Case,6)="Case A",1,2),RWH_P3,RWH_B3),MATCH(RWH_Avg,RWH_T,1)),INDEX(CHOOSE(IF(LEFT(RWH_Case,6)="Case A",1,2),RWH_P2,RWH_B2),MATCH(RWH_Avg,RWH_T,1))))'
EE2_T = 'IF(Is_Existing=1,%s,%s)' % (_lad("EE_Sav", "LAD_EE2_EXIST_T"), _lad("EE_Sav", "LAD_EE2_NEW_T"))
IEQ6_K = 'IF(Day_Type="Multi floor",1,IF(Day_Type="Combination",2,3))'

MARGINS = [
    ("SSP CR3", "Vegetation share of site (Option 2)", "SSP3_VegPct", _lad("SSP3_VegPct", "LAD_SSP3B_T"), "SSP3_P2>0"),
    ("SSP CR4", "Roof share treated", "SSP4_RoofPct", _lad("SSP4_RoofPct", "LAD_SSP4_T", True), "SSP4_P1>0"),
    ("SSP CR4", "Non-roof share treated", "SSP4_NRPct", _lad("SSP4_NRPct", "LAD_SSP4_T", True), "SSP4_P2>0"),
    ("SSP CR5", "EV charging share of parking", "SSP5_EVPct", _lad("SSP5_EVPct", "LAD_SSP5_T"), "SSP5_P1>0"),
    ("WC MR1", "Rainwater capture (% of peak month)", "RWH_Ach", "RWH_ReqPct", "AND(ISNUMBER(RWH_ReqPct),LEFT(RWH_Case,6)=\"Case A\")"),
    ("WC CR3", "Rainwater capture (% of peak month)", "RWH_Ach", RWH_CUR, "RWH_Pts>0"),
    ("WC MR2", "Fixture saving against baseline", "WC2_SavBase", "0", "ISNUMBER(WC2_SavBase)"),
    ("WC CR5", "Share of water metered", "WC5_Pct", _lad("WC5_Pct", "LAD_WC5_T"), "N(R_WC_5_PTS)>0"),
    ("WC CR6", "Fixture saving", "WC6_Sav", _lad("WC6_Sav", "LAD_WC6_T"), "N(R_WC_6_PTS)>0"),
    ("WC CR7", "Water performance ratio", "WC7_WPR", _lad("WC7_WPR", "LAD_WC7_T"), "N(R_WC_7_PTS)>0"),
    ("EE MR2", "Energy cost saving over base case", "EE_Sav", "0", "AND(LEFT(EE_Route,8)=\"Option 2\",ISNUMBER(EE_Sav))"),
    ("EE CR2", "Energy cost saving (table for this factory)", "EE_Sav", EE2_T, "EE2_PA>0"),
    ("EE CR3", "Renewable share of non-process energy", "EE3_Pct", _lad("EE3_Pct", "LAD_EE3_T"), "N(R_EE_3_PTS)>0"),
    ("MR CR4", "Recycled content share", "MR4_Pct", _lad("MR4_Pct", "LAD_MR4_T"), "N(R_MR_4_PTS)>0"),
    ("MR CR5", "Local materials share", "MR5_Pct", _lad("MR5_Pct", "LAD_MR5_T"), "N(R_MR_5_PTS)>0"),
    ("IEQ CR6", "Daylit share (UDI)", "IEQ6_Pct", "CHOOSE(%s,%s,%s,%s)" % (IEQ6_K, _lad("IEQ6_Pct", "LAD_IEQ6_MULTI_T"), _lad("IEQ6_Pct", "LAD_IEQ6_COMBI_T"), _lad("IEQ6_Pct", "LAD_IEQ6_SINGLE_T")), "N(R_IEQ_6_PTS)>0"),
]

DQ = [
    ("Project name, city and stage entered", 'IF(AND(Proj_Name<>"",Proj_City<>"",Proj_Stage<>""),"OK","Check – fill project identification")', "Project Inputs section 1."),
    ("Climate zone set", 'IF(Climate_Zone="","Check – choose city or zone","OK")', "Cold climate changes the SHGC limit."),
    ("Building list adds up to total BUA", 'IF(BLD_Check="Meets (BUA matches)","OK",BLD_Check)', "Project Inputs section 3.2."),
    ("Surface schedule adds up to site area", 'IF(LEFT(Surf_Check,5)="Meets","OK",Surf_Check)', "Run-off, heat island and landscape all use it."),
    ("Space Register matches regularly occupied area", 'IF(OR(SR_Check="N/A",LEFT(SR_Check,5)="Meets"),"OK",SR_Check)', "Register total against Project Inputs."),
    ("Every space has a building name (multi-building)", 'IF(SR_NoBld=0,"OK","Check – "&SR_NoBld&" spaces without a building")', "Needed for building-wise IEQ results."),
    ("Largest shift entered", 'IF(N(Shift_Max)>0,"OK","Check – enter regular employees in the largest shift")', "IEQ CR7 break-out spaces."),
    ("AC area consistent with air-conditioning switch", 'IF(AND(Cond_Type="Non-air-conditioned",N(BUA_AC)>0),"Check – AC area entered but factory set as non-air-conditioned",IF(AND(Cond_Type="Air-conditioned",N(BUA_AC)<N(BUA_Total)),"Check – factory set as fully air-conditioned but AC area is below BUA","OK"))', "Project Inputs section 2."),
    ("Fixture schedule complete", 'IF(WC2_Check="OK","OK",WC2_Check)', "WC MR2 & CR6."),
    ("Simulation import names match the workbook", 'IF(IMP_DMiss+IMP_EMiss=0,"OK","Check – "&(IMP_DMiss+IMP_EMiss)&" imported row(s) do not match a space or building name")', "Simulation Import sheet."),
    ("Every building meets its own energy base case (Option 2)", 'IF(COUNTIF(EEB_OK,"No")=0,"OK","Check – "&COUNTIF(EEB_OK,"No")&" building(s) above base case")', "EE MR2 Option 2."),
    ("Guideline values unchanged from the published guide", 'IF(GV_Changed=0,"OK","Check – "&GV_Changed&" guideline value(s) edited; see orange cells on Guideline Values")', "Edits must be justified (addendum or CIR)."),
    ("All mandatory requirements met", 'IF(Mand_Met=%d,"OK","Check – "&(%d-Mand_Met)&" mandatory requirement(s) not met")', "Certification needs every mandatory requirement."),
]

TITLE = "IGBC Green Factory Building V2.0"
INFO = [("Factory type / air-conditioning", '=Fac_Type&" / "&Cond_Type')]
MAX_RULES = {}

K_EE2 = 'IF(Is_Existing=1,1,2)'
OPPS = [
    ("SSP CR3", "Vegetation on ground and structures", "SSP3_VegPct", "LAD_SSP3B_T", "LAD_SSP3B_P", False, "m2 vegetation", "Site_Area"),
    ("SSP CR4", "Roof share treated", "SSP4_RoofPct", "LAD_SSP4_T", "LAD_SSP4_P", True, "m2 roof", "Roof_Exposed"),
    ("SSP CR4", "Non-roof share treated", "SSP4_NRPct", "LAD_SSP4_T", "LAD_SSP4_P", True, "m2 treated", "NonRoof_Exposed"),
    ("SSP CR5", "EV charging share of parking", "SSP5_EVPct", "LAD_SSP5_T", "LAD_SSP5_P", False, "spaces", "Park_Total"),
    ("WC CR5", "Share of water metered", "WC5_Pct", "LAD_WC5_T", "LAD_WC5_P", False, "kL/yr metered", "WC5_Tot"),
    ("WC CR6", "Fixture saving", "WC6_Sav", "LAD_WC6_T", "LAD_WC6_P", False, "kL/day", "WC2_Base_KLD"),
    ("WC CR7", "Water performance ratio", "WC7_WPR", "LAD_WC7_T", "LAD_WC7_P", False, "kL/yr alternate water", "WC7_Total"),
    ("EE CR2", "Energy cost saving (Option 2)", "EE_Sav", "CHOOSE(%s,LAD_EE2_EXIST_T,LAD_EE2_NEW_T)" % K_EE2, "CHOOSE(%s,LAD_EE2_EXIST_P,LAD_EE2_NEW_P)" % K_EE2, False, "Rs/yr", "EE_Base"),
    ("EE CR3", "Renewable share of non-process energy", "EE3_Pct", "LAD_EE3_T", "LAD_EE3_P", False, "kWh/yr renewable", "EE3_Total"),
    ("MR CR4", "Recycled content share", "MR4_Pct", "LAD_MR4_T", "LAD_MR4_P", False, "Rs recycled content", "MT_Total"),
    ("MR CR5", "Local materials share", "MR5_Pct", "LAD_MR5_T", "LAD_MR5_P", False, "Rs local material", "MT_Total"),
    ("IEQ CR6", "Daylit share (UDI)", "IEQ6_Pct", "CHOOSE(%s,LAD_IEQ6_MULTI_T,LAD_IEQ6_COMBI_T,LAD_IEQ6_SINGLE_T)" % IEQ6_K,
     "CHOOSE(%s,LAD_IEQ6_MULTI_P,LAD_IEQ6_COMBI_P,LAD_IEQ6_SINGLE_P)" % IEQ6_K, False, "m2 daylit", "RO_Area"),
]
METRICS = [
    ("Site area (m2)", "Site_Area", "#,##0"), ("Built-up area (m2)", "BUA_Total", "#,##0"), ("Air-conditioned area (m2)", "BUA_AC", "#,##0"),
    ("Number of buildings", "Num_Bldg", "0"), ("FTE occupants incl. visitors", "FTE_Total", "#,##0"), ("Parking spaces", "Park_Total", "#,##0"),
    ("Regularly occupied area (m2)", "RO_Area", "#,##0"), ("Vegetation share of site", "SSP3_VegPct", "0.0%"),
    ("Rainwater harvesting capacity (m3)", "RWH_Prov", "#,##0"), ("Fixture water use (kL/day)", "WC2_Prop_KLD", "0.00"),
    ("Water performance ratio", "WC7_WPR", "0.0%"), ("Energy cost saving over base case", "EE_Sav", "0.0%"), ("Renewable share", "EE3_Pct", "0.0%"),
    ("Daylit share used for points", "IEQ6_Pct", "0.0%"), ("Claimed points", "Total_Points", "0"),
]


def doc_tracker():
    return layers.doc_tracker(GENERAL_DOCS)


def data_request():
    return layers.data_request(REQ)


def scorecard():
    return layers.scorecard(SC, CREDIT_TAB, TITLE, INFO, MAX_RULES, max_labels=("Max – new", "Max – existing"), selector="Is_Existing",
                            score_note="New factories are rated out of 100 and existing factories out of 85; credits that do not apply to existing factories show 0 in that column.")


def review_checks():
    return layers.review_checks(DQ, MARGINS, SC)


def gv_original():
    return layers.gv_original()


def name_index():
    return layers.name_index()


def narrative_drafts():
    return layers.narrative_drafts("fac_narr_content.js", os.path.dirname(os.path.abspath(__file__)))


def query_tracker():
    return layers.query_tracker(SC)


def snapshots():
    return layers.snapshots(SC, METRICS, TITLE)


def opportunity():
    return layers.opportunity(OPPS)


def dashboard():
    return layers.dashboard(SC, TITLE, "IGBC Green Factory Building V2.0 (First Addendum, Apr 2025)")
