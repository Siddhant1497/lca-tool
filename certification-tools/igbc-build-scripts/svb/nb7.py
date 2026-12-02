"""Service Buildings (Pilot) stage 7: configuration for the shared layers (trackers, scorecard, review, dashboard)."""
from common import *
import lib
from lib import *
from nb6 import SC
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import layers
from layers import lad as _lad

CREDIT_TAB = {"SPD MR1": "SPD MR1 & CR1-2", "SPD CR1": "SPD MR1 & CR1-2", "SPD CR2": "SPD MR1 & CR1-2", "SPD CR3": "SPD CR3-4", "SPD CR4": "SPD CR3-4",
              "WC MR1": "WC MR1 & CR1", "WC CR1": "WC MR1 & CR1", "WC MR2": "WC MR2 & CR2", "WC CR2": "WC MR2 & CR2", "WC CR3": "WC CR3",
              "EE MR1": "EE MR1 & CR2", "EE CR2": "EE MR1 & CR2", "EE CR1": "EE CR1", "EE CR3": "EE CR3-5", "EE CR4": "EE CR3-5", "EE CR5": "EE CR3-5",
              "BMR MR1": "BMR MR1 & CR1-5", "BMR CR1": "BMR MR1 & CR1-5", "BMR CR2": "BMR MR1 & CR1-5", "BMR CR3": "BMR MR1 & CR1-5", "BMR CR4": "BMR MR1 & CR1-5", "BMR CR5": "BMR MR1 & CR1-5",
              "HWB MR1": "HWB MR1-2 & CR1", "HWB MR2": "HWB MR1-2 & CR1", "HWB CR1": "HWB MR1-2 & CR1", "HWB CR2": "HWB CR2-6", "HWB CR3": "HWB CR2-6", "HWB CR4": "HWB CR2-6",
              "HWB CR5": "HWB CR2-6", "HWB CR6": "HWB CR2-6", "GM CR1": "GM & IP", "IP CR1": "GM & IP", "IP CR2": "GM & IP", "IP CR3": "GM & IP", "IP CR4": "GM & IP"}

GENERAL_DOCS = [
    ("Project brief: building type, spaces, floors, area statement (site, building, AC / non-AC, regularly / non-regularly occupied areas)", "Both"),
    ("Occupancy (permanent and transient) with FTE calculation", "Both"),
    ("Drawings in PDF: master / site plan, parking plans, floor plans, elevations, sections", "Both"),
    ("Photographs at various stages", "Both"),
    ("Project checklist with attempted and not attempted points", "Both"),
]

REQ = [
    ("Architect", "Site area, BUA, floors, AC share of regularly occupied area", "Project Inputs", "AND(ISNUMBER(Site_Area),ISNUMBER(BUA_Total))"),
    ("Architect", "Site surface breakup: roof, hardscape, softscape", "Project Inputs, SPD CR2-3, WC MR1", "SUM(SF_AREA)>0"),
    ("Architect", "Space list with areas, ventilation and daylight", "Space Register, HWB MR1, CR1", "SUM(SR_AREA)>0"),
    ("Architect", "Approvals and occupancy certificate", "SPD MR1 & CR1-2", "R_SPD_MR1_MR<>\"Enter data\""),
    ("Architect", "Envelope details, passive measures, WWR", "EE MR1 & CR2, EE CR1", "OR(LEFT(EE_Route,8)=\"Option 1\",ISNUMBER(EE_WWR))"),
    ("Owner", "Occupancy: FTE and visitors", "Project Inputs", "N(FTE_Total)>0"),
    ("Owner", "Procurement and housekeeping policies; green education", "BMR, HWB CR3, SPD CR4", "SPD4_Comm<>\"\""),
    ("Plumbing consultant", "Rainfall data and roof RWH capacity", "WC MR1 & CR1", "ISNUMBER(RWH_Avg)"),
    ("Plumbing consultant", "Fixture schedule with flow rates at 3 bar", "WC MR2 & CR2", "SUM(WF_QTY)>0"),
    ("Electrical / MEP consultant", "LPD, AC, fans, pumps, motors, hot water", "EE MR1 & CR2", "ISNUMBER(EE2_LPD)"),
    ("Electrical / MEP consultant", "On-site RE, appliances, energy meters", "EE CR3-5", "ISNUMBER(EE3_Pct)"),
    ("Energy modeller", "Base and proposed energy cost (simulation route)", "EE MR1 & CR2", "OR(LEFT(EE_Route,8)<>\"Option 1\",N(EE_Base)>0)"),
    ("Contractor", "Erosion control, products, wood, construction waste", "SPD MR1 & CR1-2, BMR MR1 & CR1-5", "OR(Is_Existing=1,ISNUMBER(BMR5_Div))"),
    ("Contractor", "Paints and adhesives with VOC data; refrigerants", "HWB CR2-6", "R_HWB_2_STAT<>\"Enter data\""),
]

DQ = [
    ("Project name, city and stage entered", 'IF(AND(Proj_Name<>"",Proj_City<>""),"OK","Check – fill project identification")', "Project Inputs section 1."),
    ("Within the rating scope", 'IF(Scope_Check="Within scope","OK",Scope_Check)', "BUA, floors and tenant share."),
    ("Climate zone set", 'IF(Climate_Zone="","Check – choose city or zone","OK")', "Zone decides the envelope limits."),
    ("Surface schedule adds up to site area", 'IF(LEFT(Surf_Check,5)="Meets","OK",Surf_Check)', "Run-off, heat island and landscape all use it."),
    ("Energy route allowed", 'IF(EE_RouteChk="OK","OK",EE_RouteChk)', "EE MR1 & CR2."),
    ("Fixture schedule complete", 'IF(WC2_Check="OK","OK",WC2_Check)', "WC MR2 & CR2."),
    ("Guideline values unchanged from the published guide", 'IF(GV_Changed=0,"OK","Check – "&GV_Changed&" guideline value(s) edited; see orange cells on Guideline Values")', "Edits must be justified (addendum or CIR)."),
    ("All mandatory requirements met", 'IF(Mand_Met=%d,"OK","Check – "&(%d-Mand_Met)&" mandatory requirement(s) not met")', "Certification needs every mandatory requirement."),
]

MARGINS = [
    ("SPD CR2", "Vegetated share of site", "SPD2_Pct", _lad("SPD2_Pct", "LAD_SPD2_T"), "SPD2_PA>0"),
    ("SPD CR3", "Non-roof share treated", "SPD3_NR", "GV_SPD3_NONROOF", "N(SPD3_NR)>=GV_SPD3_NONROOF"),
    ("SPD CR3", "Roof share treated", "SPD3_Roof", "GV_SPD3_ROOF", "N(SPD3_Roof)>=GV_SPD3_ROOF"),
    ("WC MR1", "Roof rainwater capture (% of peak month)", "RWH_Ach", "RWH_ReqPct", "AND(ISNUMBER(RWH_ReqPct),LEFT(RWH_Case,6)=\"Case A\")"),
    ("WC CR2", "Fixture saving", "WC2_Sav", _lad("WC2_Sav", "LAD_WC2_T"), "N(R_WC_2_PTS)>0"),
    ("EE CR2", "LPD reduction (prescriptive)", "EE2_LPD", _lad("EE2_LPD", "LAD_EE2_LPD_T"), "AND(LEFT(EE_Route,8)=\"Option 2\",N(EE2_LPD)>=INDEX(LAD_EE2_LPD_T,2))"),
    ("EE CR3", "On-site RE share", "EE3_Pct", _lad("EE3_Pct", "LAD_EE3_T"), "N(R_EE_3_PTS)>0"),
    ("HWB CR1", "Daylit share", "HWB1_Pct", _lad("HWB1_Pct", "LAD_HWB1_T"), "N(R_HWB_1_PTS)>0"),
]

TITLE = "IGBC Green Service Buildings (Pilot)"
INFO = [("Building type / new or existing", '=SV_Type&" / "&SV_Age')]
MAX_RULES = {}
OPPS = [
    ("SPD CR2", "Vegetated share of site", "SPD2_Pct", "LAD_SPD2_T", "LAD_SPD2_P", False, "m2 vegetation", "Site_Area"),
    ("WC CR2", "Fixture saving", "WC2_Sav", "LAD_WC2_T", "LAD_WC2_P", False, "kL/day", "WC2_Base_KLD"),
    ("EE CR1", "Passive-design saving", "EE1_Sav", "LAD_EE1_T", "LAD_EE1_P", False, "", None),
    ("EE CR2", "Energy cost saving (simulation)", "EE_Sav", "IF(Is_Existing=1,LAD_EE2_EXIST_T,LAD_EE2_NEW_T)", "IF(Is_Existing=1,LAD_EE2_EXIST_P,LAD_EE2_NEW_P)", False, "Rs/yr", "EE_Base"),
    ("EE CR2", "LPD reduction (prescriptive)", "EE2_LPD", "LAD_EE2_LPD_T", "LAD_EE2_LPD_P", False, "", None),
    ("EE CR3", "On-site RE share", "EE3_Pct", "LAD_EE3_T", "LAD_EE3_P", False, "kWh/yr on-site RE", "EE3_Total"),
    ("HWB CR1", "Daylit share", "HWB1_Pct", "LAD_HWB1_T", "LAD_HWB1_P", False, "m2 daylit", "RO_Area"),
]
METRICS = [
    ("Site area (m2)", "Site_Area", "#,##0"), ("Built-up area (m2)", "BUA_Total", "#,##0"), ("FTE occupants incl. visitors", "FTE_Total", "#,##0"),
    ("Vegetated share of site", "SPD2_Pct", "0.0%"), ("Fixture saving", "WC2_Sav", "0.0%"), ("LPD reduction", "EE2_LPD", "0.0%"),
    ("On-site RE share", "EE3_Pct", "0.0%"), ("Daylit share", "HWB1_Pct", "0.0%"), ("Claimed points", "Total_Points", "0"),
]


def doc_tracker():
    return layers.doc_tracker(GENERAL_DOCS)


def data_request():
    return layers.data_request(REQ)


def scorecard():
    return layers.scorecard(SC, CREDIT_TAB, TITLE, INFO, MAX_RULES, max_labels=("Max – new", "Max – existing"), selector="Is_Existing",
                            score_note="New buildings are rated out of 60 and existing buildings out of 50; credits that do not apply show 0 in that column.")


def review_checks():
    return layers.review_checks(DQ, MARGINS, SC)


def gv_original():
    return layers.gv_original()


def name_index():
    return layers.name_index()


def narrative_drafts():
    return layers.narrative_drafts("svc_narr_content.js", os.path.dirname(os.path.abspath(__file__)))


def query_tracker():
    return layers.query_tracker(SC)


def snapshots():
    return layers.snapshots(SC, METRICS, TITLE)


def opportunity():
    return layers.opportunity(OPPS)


def dashboard():
    return layers.dashboard(SC, TITLE, "IGBC Green Service Buildings (Pilot Version, May 2020)")
