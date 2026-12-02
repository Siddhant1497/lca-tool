"""LPW V1.0 stage 9: configuration for the shared layers (trackers, scorecard, review, dashboard)."""
from common import *
import lib
from lib import *
from nb8 import SC
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import layers
from layers import lad as _lad

T = {"PPD MR1": "PPD MR1-2", "PPD MR2": "PPD MR1-2", "PPD CR1": "PPD CR1-2", "PPD CR2": "PPD CR1-2", "PPD CR3": "PPD CR3-5", "PPD CR4": "PPD CR3-5", "PPD CR5": "PPD CR3-5",
     "PFO CR1": "PFO CR1-2", "PFO CR2": "PFO CR1-2", "PFO CR3": "PFO CR3-5", "PFO CR4": "PFO CR3-5", "PFO CR5": "PFO CR3-5", "PFO CR6": "PFO CR6-7", "PFO CR7": "PFO CR6-7",
     "TE CR1": "TE CR1-3", "TE CR2": "TE CR1-3", "TE CR3": "TE CR1-3", "TE CR4": "TE CR4-5", "TE CR5": "TE CR4-5",
     "EE MR1": "EE MR1 & CR1", "EE CR1": "EE MR1 & CR1", "EE MR2": "EE MR2", "EE CR2": "EE CR2-3", "EE CR3": "EE CR2-3",
     "WC MR1": "WC MR1 & CR1", "WC CR1": "WC MR1 & CR1", "WC MR2": "WC MR2 & CR2", "WC CR2": "WC MR2 & CR2", "WC CR3": "WC CR3-5", "WC CR4": "WC CR3-5", "WC CR5": "WC CR3-5",
     "RM MR1": "RM MR1 & CR4", "RM CR4": "RM MR1 & CR4", "RM CR1": "RM CR1-3 & CR5", "RM CR2": "RM CR1-3 & CR5", "RM CR3": "RM CR1-3 & CR5", "RM CR5": "RM CR1-3 & CR5",
     "HWB MR1": "HWB MR1-2 & CR1", "HWB MR2": "HWB MR1-2 & CR1", "HWB CR1": "HWB MR1-2 & CR1", "HWB CR2": "HWB CR2-4", "HWB CR3": "HWB CR2-4", "HWB CR4": "HWB CR2-4",
     "IDO CR1": "IDO", "IDO CR2": "IDO", "IDO CR3": "IDO", "IDO CR4": "IDO", "IDO CR5": "IDO"}
CREDIT_TAB = T

GENERAL_DOCS = [
    ("Covering letter with registration number, payment details, owner and consultant contacts", "Precert"),
    ("Project brief: category, occupancy, warehouse layouts, service vehicles and parking, area statement, occupancy (permanent and transient)", "Both"),
    ("Drawings in PDF: master / site plan, parking plans, floor plans, elevations, sections", "Both"),
    ("Photographs or renders of the project", "Both"),
    ("Checklist of credits attempted", "Both"),
]

REQ = [
    ("Architect", "Site area, BUA, AC area, storage area (area statement)", "Project Inputs", "AND(ISNUMBER(Site_Area),ISNUMBER(BUA_Total))"),
    ("Architect", "Warehouse / building list", "Project Inputs", "COUNTA(BLD_NAME)>0"),
    ("Architect", "Parking, docking bays and service parking", "Project Inputs, PPD CR5, TE CR5", "N(WH_Docks)>0"),
    ("Architect", "Site surface breakup: roof, hardscape, softscape, water bodies", "Project Inputs, PPD CR1-2, WC MR1", "SUM(SF_AREA)>0"),
    ("Architect", "Space list with areas and daylight results", "Space Register, HWB CR2", "SUM(SR_AREA)>0"),
    ("Architect", "Statutory approvals and fire NOC", "PPD MR1", "R_PPD_MR1_MR<>\"Enter data\""),
    ("Architect", "Roof finishes and SRI; treated parking and roads", "PPD CR1-2", "ISNUMBER(PPD2_Roof)"),
    ("Owner / operator", "Occupants (FTE) and visitors", "Project Inputs", "N(FTE_Total)>0"),
    ("Owner / operator", "Security, EV, WMS details", "PFO CR3-5", "R_PFO_3_STAT<>\"Enter data\""),
    ("Owner / operator", "GHG inventory and mitigation policy", "PFO CR6-7", "PFO6_Acct<>\"\""),
    ("Logistics team", "Transport distances, tonne-km, lead time, fleet data", "TE CR1-3, TE CR4-5", "COUNT(TE1_Hwy,TE1_Rail,TE1_Port)>0"),
    ("Logistics team", "Packaging policy and intensity data", "RM CR1-3 & CR5", "RM1_Policy<>\"\""),
    ("Electrical consultant", "Interior and exterior LPD, controls, DG, transformers", "EE MR1 & CR1", "ISNUMBER(EE1_IntLPD)"),
    ("MEP / HVAC consultant", "AC efficiencies, HVLS coverage, ventilation rates / ACH", "EE MR1 & CR1, HWB MR1-2 & CR1", "COUNT(HWB_NVOpen,HWB_NVACH,HWB_MVFresh,HWB_MVACH)>0"),
    ("Energy modeller", "Base and proposed energy cost (simulation route)", "EE MR1 & CR1", "OR(LEFT(EE_Route,8)<>\"Option 2\",N(EE_Base)>0)"),
    ("Electrical consultant", "RE generation, off-site RE and energy base; meters", "EE CR2-3", "N(EE2_Base)>0"),
    ("Plumbing / PHE consultant", "Rainfall data and RWH capacities", "WC MR1 & CR1", "ISNUMBER(RWH_Avg)"),
    ("Plumbing / PHE consultant", "Fixture schedule with flow rates at 3 bar", "WC MR2 & CR2", "SUM(WF_QTY)>0"),
    ("Plumbing / PHE consultant", "STP capacity, reuse and water meters", "WC CR3-5", "N(WC4_Gen)>0"),
    ("Facility manager", "Waste segregation and organic waste treatment", "RM MR1 & CR4", "ISNUMBER(RM4_FoodPct)"),
    ("Facility manager", "Staff and driver amenities", "HWB CR2-4", "R_HWB_3_STAT<>\"Enter data\""),
    ("Contractor", "Erosion control; construction waste; workforce facilities", "PPD MR1-2, RM CR1-3 & CR5, HWB CR2-4", "OR(Is_Existing=1,ISNUMBER(RM5_Div))"),
]

DQ = [
    ("Project name, city and stage entered", 'IF(AND(Proj_Name<>"",Proj_City<>"",Proj_Stage<>""),"OK","Check – fill project identification")', "Project Inputs section 1."),
    ("Climate zone set", 'IF(Climate_Zone="","Check – choose city or zone","OK")', "Zone decides the envelope limits."),
    ("Building list adds up to total BUA", 'IF(BLD_Check="Meets (BUA matches)","OK",BLD_Check)', "Project Inputs section 3.2."),
    ("Surface schedule adds up to site area", 'IF(LEFT(Surf_Check,5)="Meets","OK",Surf_Check)', "Run-off, heat island and green cover all use it."),
    ("Space Register matches regularly occupied area", 'IF(OR(SR_Check="N/A",LEFT(SR_Check,5)="Meets"),"OK",SR_Check)', "Register total against Project Inputs."),
    ("Energy route allowed for this project", 'IF(EE_RouteChk="OK","OK",EE_RouteChk)', "EE MR1 & CR1."),
    ("Fixture schedule complete", 'IF(WC2_Check="OK","OK",WC2_Check)', "WC MR2 & CR2."),
    ("Simulation import names match the workbook", 'IF(IMP_DMiss+IMP_EMiss=0,"OK","Check – "&(IMP_DMiss+IMP_EMiss)&" imported row(s) do not match a space or building name")', "Simulation Import sheet."),
    ("Guideline values unchanged from the published guide", 'IF(GV_Changed=0,"OK","Check – "&GV_Changed&" guideline value(s) edited; see orange cells on Guideline Values")', "Edits must be justified (addendum or CIR)."),
    ("All mandatory requirements met", 'IF(Mand_Met=%d,"OK","Check – "&(%d-Mand_Met)&" mandatory requirement(s) not met")', "Certification needs every mandatory requirement."),
]

ON = "CHOOSE(WH_Cat,%s,%s,%s)" % (_lad("EE2_OnPct", "LAD_EE2_ON_O_T"), _lad("EE2_OnPct", "LAD_EE2_ON_T_T"), _lad("EE2_OnPct", "LAD_EE2_ON_F_T"))
MARGINS = [
    ("PPD CR1", "Green cover share of site", "PPD1_Pct", _lad("PPD1_Pct", "LAD_PPD1_T"), "PPD1_PA>0"),
    ("PPD CR2", "Roof share treated", "PPD2_Roof", "IF(Is_FitOut=1,%s,%s)" % (_lad("PPD2_Roof", "LAD_PPD2_RF_T"), _lad("PPD2_Roof", "LAD_PPD2_R_T")), "PPD2_PA>0"),
    ("EE CR1", "Energy cost saving (simulation)", "EE_Sav", "IF(Is_Existing=1,%s,%s)" % (_lad("EE_Sav", "LAD_EE1_EXIST_T"), _lad("EE_Sav", "LAD_EE1_NEW_T")), "EE1_PA>0"),
    ("EE CR2", "On-site RE share", "EE2_OnPct", ON, "EE2_POn>0"),
    ("WC MR2", "Fixture saving against baseline", "WC2_SavBase", "0", "ISNUMBER(WC2_SavBase)"),
    ("WC CR2", "Fixture saving", "WC2_Sav", _lad("WC2_Sav", "LAD_WC2_T"), "N(R_WC_2_PTS)>0"),
    ("WC CR4", "Reuse share", "WC4_Reuse", _lad("WC4_Reuse", "LAD_WC4_T"), "N(WC4_Reuse)>=INDEX(LAD_WC4_T,2)"),
    ("RM CR4", "Food waste treated", "RM4_FoodPct", "IF(Is_FitOut=1,%s,%s)" % (_lad("RM4_FoodPct", "LAD_RM4_FOODF_T"), _lad("RM4_FoodPct", "LAD_RM4_FOOD_T")), "N(RM4_FoodPct)>=INDEX(LAD_RM4_FOOD_T,2)"),
    ("HWB CR2", "Daylit share", "HWB2_Pct", _lad("HWB2_Pct", "LAD_HWB2_T"), "AND(Is_FitOut=0,N(R_HWB_2_PTS)>0)"),
]

TITLE = "IGBC Green Logistics Parks and Warehouses V1.0"
INFO = [("Scheme", "=WH_Column")]
MAX_RULES = {}

OPPS = [
    ("PPD CR1", "Green cover share of site", "PPD1_Pct", "LAD_PPD1_T", "LAD_PPD1_P", False, "m2 green cover", "Site_Area"),
    ("PPD CR2", "Roof share treated", "PPD2_Roof", "IF(Is_FitOut=1,LAD_PPD2_RF_T,LAD_PPD2_R_T)", "IF(Is_FitOut=1,LAD_PPD2_RF_P,LAD_PPD2_R_P)", False, "m2 roof", "Roof_Exposed"),
    ("EE CR1", "Energy cost saving (simulation)", "EE_Sav", "IF(Is_Existing=1,LAD_EE1_EXIST_T,LAD_EE1_NEW_T)", "IF(Is_Existing=1,LAD_EE1_EXIST_P,LAD_EE1_NEW_P)", False, "Rs/yr", "EE_Base"),
    ("EE CR2", "On-site RE share", "EE2_OnPct", "CHOOSE(WH_Cat,LAD_EE2_ON_O_T,LAD_EE2_ON_T_T,LAD_EE2_ON_F_T)", "CHOOSE(WH_Cat,LAD_EE2_ON_O_P,LAD_EE2_ON_T_P,LAD_EE2_ON_F_P)", False, "kWh/yr on-site RE", "EE2_Base"),
    ("WC CR2", "Fixture saving", "WC2_Sav", "LAD_WC2_T", "LAD_WC2_P", False, "kL/day", "WC2_Base_KLD"),
    ("WC CR4", "Reuse share", "WC4_Reuse", "LAD_WC4_T", "LAD_WC4_P", False, "kL/day treated water", "WC4_Total"),
    ("RM CR4", "Food waste treated", "RM4_FoodPct", "IF(Is_FitOut=1,LAD_RM4_FOODF_T,LAD_RM4_FOOD_T)", "IF(Is_FitOut=1,LAD_RM4_FOODF_P,LAD_RM4_FOOD_P)", False, "kg/day capacity", "RM4_Food"),
    ("HWB CR2", "Daylit share", "HWB2_Pct", "LAD_HWB2_T", "LAD_HWB2_P", False, "m2 daylit", "RO_Area"),
]
METRICS = [
    ("Site area (m2)", "Site_Area", "#,##0"), ("Built-up area (m2)", "BUA_Total", "#,##0"), ("Storage area (m2)", "WH_Storage", "#,##0"), ("Docking bays", "WH_Docks", "0"),
    ("FTE occupants incl. visitors", "FTE_Total", "#,##0"), ("Green cover share", "PPD1_Pct", "0.0%"), ("Roof share treated", "PPD2_Roof", "0.0%"),
    ("Fixture saving", "WC2_Sav", "0.0%"), ("On-site RE share", "EE2_OnPct", "0.0%"), ("Energy cost saving", "EE_Sav", "0.0%"),
    ("Daylit share", "HWB2_Pct", "0.0%"), ("Claimed points", "Total_Points", "0"),
]


def doc_tracker():
    return layers.doc_tracker(GENERAL_DOCS)


def data_request():
    return layers.data_request(REQ)


def scorecard():
    return layers.scorecard(SC, CREDIT_TAB, TITLE, INFO, MAX_RULES, max_labels=("Max – new (this scheme)", "Max – existing (this scheme)"), selector="Is_Existing",
                            score_note="Maxima follow the scheme on Project Inputs: owner-occupied (100), tenant-occupied (90) or interior fit-out (75). Credits shown with 0 do not apply to the scheme.")


def review_checks():
    return layers.review_checks(DQ, MARGINS, SC)


def gv_original():
    return layers.gv_original()


def name_index():
    return layers.name_index()


def narrative_drafts():
    return layers.narrative_drafts("wh_narr_content.js", os.path.dirname(os.path.abspath(__file__)))


def query_tracker():
    return layers.query_tracker(SC)


def snapshots():
    return layers.snapshots(SC, METRICS, TITLE)


def opportunity():
    return layers.opportunity(OPPS)


def dashboard():
    return layers.dashboard(SC, TITLE, "IGBC Green Logistics Parks and Warehouses V1.0")
