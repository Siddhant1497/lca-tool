"""NB V3 stage 8: configuration for the shared layers (trackers, scorecard, review, dashboard)."""
from common import *
import lib
from lib import *
from nb7 import SC
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import layers
from layers import lad as _lad

CREDIT_TAB = {
    "SA CR1": "SA CR1-3", "SA CR2": "SA CR1-3", "SA CR3": "SA CR1-3",
    "SSP MR1": "SSP MR1-2", "SSP MR2": "SSP MR1-2", "SSP CR1": "SSP CR1-3", "SSP CR2": "SSP CR1-3", "SSP CR3": "SSP CR1-3", "SSP CR4": "SSP CR4-5", "SSP CR5": "SSP CR4-5",
    "SSP CR6": "SSP CR6-7", "SSP CR7": "SSP CR6-7", "SSP CR8": "SSP CR8-11", "SSP CR9": "SSP CR8-11", "SSP CR10": "SSP CR8-11", "SSP CR11": "SSP CR8-11",
    "WC MR1": "WC MR1 & CR3", "WC MR2": "WC MR2 & CR4", "WC CR1": "WC CR1-2", "WC CR2": "WC CR1-2", "WC CR3": "WC MR1 & CR3", "WC CR4": "WC MR2 & CR4", "WC CR5": "WC CR5", "WC CR6": "WC CR6",
    "EE MR1": "EE MR1 & CR1", "EE MR2": "EE MR2 & CR2", "EE MR3": "EE MR3 & CR5", "EE CR1": "EE MR1 & CR1", "EE CR2": "EE MR2 & CR2", "EE CR3": "EE CR3-4", "EE CR4": "EE CR3-4",
    "EE CR5": "EE MR3 & CR5", "EE CR6": "EE CR6",
    "BMR MR1": "BMR MR1 & CR2", "BMR CR1": "BMR CR1", "BMR CR2": "BMR MR1 & CR2", "BMR CR3": "BMR CR3-4", "BMR CR4": "BMR CR3-4",
    "IEQ MR1": "IEQ MR1-2", "IEQ MR2": "IEQ MR1-2", "IEQ CR1": "IEQ CR1-4", "IEQ CR2": "IEQ CR1-4", "IEQ CR3": "IEQ CR1-4", "IEQ CR4": "IEQ CR1-4", "IEQ CR5": "IEQ CR5",
    "IEQ CR6": "IEQ CR6-8", "IEQ CR7": "IEQ CR6-8", "IEQ CR8": "IEQ CR6-8",
    "ID CR1": "ID", "ID CR2": "ID", "ID CR3": "ID", "ID CR4": "ID",
}

GENERAL_DOCS = [
    ("Covering letter with registration number, payment details, owner and consultant contacts", "Precert"),
    ("Project brief: space types, occupancy and FTE calculation, floors, area statement", "Both"),
    ("Drawings in PDF: site plan, landscape plan, parking, floor plans, elevations, sections", "Both"),
    ("Photographs or renders of the project", "Both"),
    ("Checklist of credits attempted", "Both"),
    ("Six-monthly progress report (for precertification extension)", "Certification"),
]

REQ = [
    ("Architect", "Approved site area and built-up area (area statement)", "Project Inputs", "AND(ISNUMBER(Site_Area),ISNUMBER(BUA_Total))"),
    ("Architect", "Building / tower list with BUA and floors", "Project Inputs", "COUNTA(BLD_NAME)>0"),
    ("Architect", "Parking statement (4W, 2W, visitor)", "Project Inputs, SSP CR3, CR9", "N(Park_Total)>0"),
    ("Architect", "Site surface breakup: roof, hardscape, softscape, water bodies", "Project Inputs, SSP CR4-7, WC MR1", "SUM(SF_AREA)>0"),
    ("Architect", "Space list with areas, ventilation mode, openable areas and views", "Space Register, IEQ MR1, CR3", "SUM(SR_AREA)>0"),
    ("Architect", "Approvals and EC / EIA", "SSP MR1", "R_SSP_MR1_MR<>\"Enter data\""),
    ("Architect", "Passive design measures / study", "SA CR3", "OR(ISNUMBER(SA3_Sav),SA3_N>0)"),
    ("Architect", "Envelope details for non-AC buildings (SHGC, U-values, WWR)", "EE MR2 & CR2", "OR(Is_AC=1,EE_EnvMR<>\"Enter data\")"),
    ("Architect", "Roof finishes with SRI test reports; non-roof treatment areas", "SSP CR6-7", "OR(ISNUMBER(SSP6_NRPct),ISNUMBER(SSP7_HiPct))"),
    ("Developer / owner", "Occupancy: FTE by use and visitors", "Project Inputs", "N(FTE_Total)>0"),
    ("Developer / owner", "Owner / tenant split of built-up area", "Project Inputs", "ISNUMBER(Owner_Share)"),
    ("Developer / owner", "IGBC AP details", "ID CR4", "R_ID_4_STAT<>\"Enter data\""),
    ("Contractor", "Erosion control measures and topsoil management", "SSP MR2", "R_SSP_MR2_MR<>\"Enter data\""),
    ("Contractor", "Construction workforce numbers and facilities", "SSP CR10", "ISNUMBER(SSP10_Workers)"),
    ("Contractor", "Construction waste log", "BMR CR3-4", "ISNUMBER(BMR3_Div)"),
    ("Contractor / procurement", "Material costs, recycled content, sources, wood certification", "Material Register, BMR CR1", "N(MT_Total)>0"),
    ("Contractor / procurement", "Certified green products with certificates", "Material Register, BMR CR4", "N(PR_Count)>0"),
    ("Contractor / procurement", "Paints, adhesives and sealants with VOC data", "IEQ CR5", "R_IEQ_5_STAT<>\"Enter data\""),
    ("Landscape consultant", "Landscape plan, native species area, trees and saplings", "SSP CR4-5, WC CR1-2", "ISNUMBER(SSP5_Trees)"),
    ("Plumbing / PHE consultant", "Fixture schedule with flow rates at 3 bar", "WC MR2 & CR4", "SUM(WF_QTY)>0"),
    ("Plumbing / PHE consultant", "Rainfall data (5 years) and RWH design", "WC MR1 & CR3", "ISNUMBER(RWH_Avg)"),
    ("Plumbing / PHE consultant", "STP capacity and treated-water reuse", "WC CR5", "N(WC5_Cap)>0"),
    ("MEP / HVAC consultant", "Refrigerant schedule (charge, capacity, ODP, GWP)", "EE MR1 & CR1", "ISNUMBER(EE1_Val)"),
    ("MEP / HVAC consultant", "Fresh-air calculation (ASHRAE 62.1-2010)", "IEQ MR1-2", "R_IEQ_MR1_MR<>\"Enter data\""),
    ("MEP / HVAC consultant", "Energy meters and BMS points", "EE CR6", "R_EE_6_STAT<>\"Enter data\""),
    ("Electrical consultant", "Exterior lighting LPD and photometrics", "SSP CR8", "ISNUMBER(SSP8_LPD)"),
    ("Electrical consultant", "Solar PV capacity and yield; off-site RE / RECs", "EE CR3-4", "N(EE3_On)+N(EE4_Inv)+N(EE4_REC)>0"),
    ("Energy modeller", "Base and proposed energy cost by building (ASHRAE 90.1-2010 App G)", "EE MR2 & CR2", "N(EE_Base)>0"),
    ("Daylight modeller", "Daylight study (110-2,200 lux) by space", "Space Register, IEQ CR2", "N(SR_UDI_Area)>0"),
    ("Commissioning authority", "Commissioning plan and post-installation report", "EE MR3 & CR5", "R_EE_MR3_MR<>\"Enter data\""),
    ("Facility manager", "Waste segregation and OWC capacity", "BMR MR1 & CR2", "ISNUMBER(BMR_OrgPct)"),
    ("Testing laboratory", "IAQ test results before occupancy", "IEQ CR6-8", "OR(Is_Tenant=1,R_IEQ_7_STAT<>\"Enter data\")"),
]

EE2_T = 'IF(Is_Reno=1,%s,IF(Is_Tenant=1,%s,%s))' % (_lad("EE_Sav", "LAD_EE2_R_T"), _lad("EE_Sav", "LAD_EE2_T_T"), _lad("EE_Sav", "LAD_EE2_O_T"))
RWH_CUR = 'IF(RWH_Pts=4,INDEX(CHOOSE(IF(LEFT(RWH_Case,6)="Case A",1,2),RWH_P4,RWH_B4),MATCH(RWH_Avg,RWH_T,1)),IF(RWH_Pts=3,INDEX(CHOOSE(IF(LEFT(RWH_Case,6)="Case A",1,2),RWH_P3,RWH_B3),MATCH(RWH_Avg,RWH_T,1)),INDEX(CHOOSE(IF(LEFT(RWH_Case,6)="Case A",1,2),RWH_P2,RWH_B2),MATCH(RWH_Avg,RWH_T,1))))'

MARGINS = [
    ("SA CR3", "Passive-design saving", "SA3_Sav", _lad("SA3_Sav", "LAD_SA3_T"), "SA3_P1>0"),
    ("SSP CR4", "Vegetation share of site (Option 2)", "SSP4_VegPct", _lad("SSP4_VegPct", "LAD_SSP4B_T"), "SSP4_P2>0"),
    ("SSP CR6", "Non-roof area treated", "SSP6_NRPct", _lad("SSP6_NRPct", "LAD_SSP6_T"), "SSP6_P1>0"),
    ("SSP CR7", "High-SRI share of roof", "SSP7_HiPct", _lad("SSP7_HiPct", "LAD_SSP7A_T"), "SSP7_P1>0"),
    ("WC MR1", "Rainwater capture (% of peak month)", "RWH_Ach", "RWH_ReqPct", "AND(ISNUMBER(RWH_ReqPct),LEFT(RWH_Case,6)=\"Case A\")"),
    ("WC CR3", "Rainwater capture (% of peak month)", "RWH_Ach", RWH_CUR, "RWH_Pts>0"),
    ("WC MR2", "Fixture saving against baseline", "WC2_SavBase", "0", "ISNUMBER(WC2_SavBase)"),
    ("WC CR4", "Fixture saving", "WC4_Sav", _lad("WC4_Sav", "LAD_WC4_T"), "N(R_WC_4_PTS)>0"),
    ("WC CR5", "Treated water reuse share", "WC5_Reuse", _lad("WC5_Reuse", "LAD_WC5_T"), "WC5_P2>0"),
    ("EE MR2", "Energy cost saving over base case", "EE_Sav", "0", "AND(LEFT(EE_Case,6)=\"Case A\",ISNUMBER(EE_Sav))"),
    ("EE CR2", "Energy cost saving (table for this project)", "EE_Sav", EE2_T, "EE2_PA>0"),
    ("EE CR3", "On-site renewable share", "EE3_OnPct", "IF(Is_Tenant=1,%s,%s)" % (_lad("EE3_OnPct", "LAD_EE3_T_T"), _lad("EE3_OnPct", "LAD_EE3_O_T")), "N(R_EE_3_PTS)>0"),
    ("BMR CR2", "Organic waste treated", "BMR_OrgPct", _lad("BMR_OrgPct", "LAD_BMR2_T"), "N(R_BMR_2_PTS)>0"),
    ("BMR CR3", "Construction waste diverted", "BMR3_Div", "GV_BMR3_DIV", "N(R_BMR_3_PTS)>0"),
    ("IEQ CR2", "Daylit share (basis on Project Inputs)", "IEQ2_Pct", _lad("IEQ2_Pct", "LAD_IEQ2_T"), "N(R_IEQ_2_PTS)>0"),
    ("IEQ CR3", "View share", "IEQ3_Pct", "GV_IEQ3_VIEW", "N(R_IEQ_3_PTS)>0"),
]

DQ = [
    ("Project name, city and stage entered", 'IF(AND(Proj_Name<>"",Proj_City<>"",Proj_Stage<>""),"OK","Check – fill project identification")', "Project Inputs section 1."),
    ("Occupancy type matches owner share", 'IF(Occ_Check="Meets","OK",Occ_Check)', "At least 50% of BUA decides owner- or tenant-occupied."),
    ("Climate zone set", 'IF(Climate_Zone="","Check – choose city or zone","OK")', "Zone decides the Annexure II / III limits."),
    ("Building list adds up to total BUA", 'IF(BLD_Check="Meets (BUA matches)","OK",BLD_Check)', "Project Inputs section 3.2."),
    ("Surface schedule adds up to site area", 'IF(LEFT(Surf_Check,5)="Meets","OK",Surf_Check)', "Run-off, heat island and landscape all use it."),
    ("Space Register matches regularly occupied area", 'IF(OR(SR_Check="N/A",LEFT(SR_Check,5)="Meets"),"OK",SR_Check)', "Register total against Project Inputs."),
    ("Every space has a building name (multi-building)", 'IF(SR_NoBld=0,"OK","Check – "&SR_NoBld&" spaces without a building")', "Needed for building-wise IEQ results."),
    ("FTE density is plausible", 'IF(N(FTE_Total)=0,"Check – FTE not entered",IF(AND(BUA_Total/FTE_Total>=3,BUA_Total/FTE_Total<=60),"OK","Check – "&TEXT(BUA_Total/FTE_Total,"0")&" m2 of BUA per FTE looks unusual"))', "Sanity range 3-60 m2 per FTE."),
    ("Fixture schedule complete", 'IF(WC2_Check="OK","OK",WC2_Check)', "WC MR2 & CR4."),
    ("Treated wastewater use within plant output", 'IF(OR(WC5_TWChk="N/A",WC5_TWChk="Meets"),"OK",WC5_TWChk)', "WC CR5."),
    ("Simulation import names match the workbook", 'IF(IMP_DMiss+IMP_EMiss=0,"OK","Check – "&(IMP_DMiss+IMP_EMiss)&" imported row(s) do not match a space or building name")', "Simulation Import sheet."),
    ("Every building meets its own energy base case", 'IF(COUNTIF(EEB_OK,"No")=0,"OK","Check – "&COUNTIF(EEB_OK,"No")&" building(s) above base case")', "EE MR2 is assessed building by building."),
    ("Non-AC prescriptive route used only by owner-occupied buildings", 'IF(AND(Is_AC=0,Is_Tenant=1),"Check – Case B is for owner-occupied buildings only","OK")', "EE MR2 / CR2 Case B."),
    ("Guideline values unchanged from the published guide", 'IF(GV_Changed=0,"OK","Check – "&GV_Changed&" guideline value(s) edited; see orange cells on Guideline Values")', "Edits must be justified (addendum or CIR)."),
    ("All mandatory requirements met", 'IF(Mand_Met=%d,"OK","Check – "&(%d-Mand_Met)&" mandatory requirement(s) not met")', "Certification needs every mandatory requirement."),
]

TITLE = "IGBC Green New Buildings V3.0"
INFO = [("Occupancy / building type / air-conditioning", '=Occ_Type&" / "&Bld_Type&" / "&Cond_Type')]
MAX_RULES = {}

TEN = lambda o, t: "CHOOSE(IF(Is_Tenant=1,2,1),%s,%s)" % (o, t)
K_EE2 = 'IF(Is_Reno=1,1,IF(Is_Tenant=1,2,3))'
OPPS = [
    ("SA CR3", "Passive-design saving", "SA3_Sav", "LAD_SA3_T", "LAD_SA3_P", False, "", None),
    ("SSP CR4", "Vegetation on ground and structures", "SSP4_VegPct", "LAD_SSP4B_T", "LAD_SSP4B_P", False, "m2 vegetation", "Site_Area"),
    ("SSP CR6", "Non-roof area treated", "SSP6_NRPct", "LAD_SSP6_T", "LAD_SSP6_P", False, "m2 treated", "NonRoof_Exposed"),
    ("SSP CR7", "High-SRI roof share", "SSP7_HiPct", "LAD_SSP7A_T", "LAD_SSP7A_P", False, "m2 roof", "Roof_Exposed"),
    ("WC CR4", "Fixture saving", "WC4_Sav", "LAD_WC4_T", "LAD_WC4_P", False, "kL/day", "WC2_Base_KLD"),
    ("WC CR5", "Treated water reuse share", "WC5_Reuse", "LAD_WC5_T", "LAD_WC5_P", False, "kL/day treated water", "WC5_Total"),
    ("EE CR2", "Energy cost saving (table for this project)", "EE_Sav", "CHOOSE(%s,LAD_EE2_R_T,LAD_EE2_T_T,LAD_EE2_O_T)" % K_EE2, "CHOOSE(%s,LAD_EE2_R_P,LAD_EE2_T_P,LAD_EE2_O_P)" % K_EE2, False, "Rs/yr", "EE_Base"),
    ("EE CR3", "On-site renewable share", "EE3_OnPct", TEN("LAD_EE3_O_T", "LAD_EE3_T_T"), TEN("LAD_EE3_O_P", "LAD_EE3_T_P"), False, "kWh/yr on-site RE", "EE3_Total"),
    ("BMR CR1", "Local materials share", "BMR1_Loc", "LAD_BMR1_LOC_T", "LAD_BMR1_LOC_P", False, "Rs local material", "MT_Total"),
    ("BMR CR1", "Recycled content share", "BMR1_Rec", "LAD_BMR1_REC_T", "LAD_BMR1_REC_P", False, "Rs recycled content", "MT_Total"),
    ("BMR CR2", "Organic waste treated", "BMR_OrgPct", "LAD_BMR2_T", "LAD_BMR2_P", False, "kg/day capacity", "BMR_Org"),
    ("IEQ CR2", "Daylit share", "IEQ2_Pct", "LAD_IEQ2_T", "LAD_IEQ2_P", False, "m2 daylit", "RO_Area"),
]
METRICS = [
    ("Site area (m2)", "Site_Area", "#,##0"), ("Built-up area (m2)", "BUA_Total", "#,##0"), ("Air-conditioned area (m2)", "BUA_AC", "#,##0"),
    ("Number of buildings", "Num_Bldg", "0"), ("FTE occupants incl. visitors", "FTE_Total", "#,##0"), ("Parking spaces", "Park_Total", "#,##0"),
    ("Regularly occupied area (m2)", "RO_Area", "#,##0"), ("Vegetation share of site", "SSP4_VegPct", "0.0%"),
    ("Rainwater harvesting capacity (m3)", "RWH_Prov", "#,##0"), ("Fixture water use (kL/day)", "WC2_Prop_KLD", "0.00"),
    ("Energy cost saving over base case", "EE_Sav", "0.0%"), ("On-site RE (kWh/yr)", "EE3_On", "#,##0"),
    ("Daylit share used for points", "IEQ2_Pct", "0.0%"), ("Claimed points", "Total_Points", "0"),
]


def doc_tracker():
    return layers.doc_tracker(GENERAL_DOCS)


def data_request():
    return layers.data_request(REQ)


def scorecard():
    return layers.scorecard(SC, CREDIT_TAB, TITLE, INFO, MAX_RULES)


def review_checks():
    return layers.review_checks(DQ, MARGINS, SC)


def gv_original():
    return layers.gv_original()


def name_index():
    return layers.name_index()


def narrative_drafts():
    return layers.narrative_drafts("nb3_narr_content.js", os.path.dirname(os.path.abspath(__file__)))


def query_tracker():
    return layers.query_tracker(SC)


def snapshots():
    return layers.snapshots(SC, METRICS, TITLE)


def opportunity():
    return layers.opportunity(OPPS)


def dashboard():
    return layers.dashboard(SC, TITLE, "IGBC Green New Buildings V3.0 (Addendum 5, Sep 2016)")
