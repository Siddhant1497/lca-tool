"""NB V4 stage 8: Document Tracker, Data Request, Credit Tracker (Scorecard)."""
from common import *
import lib
from lib import *
from nb7 import SC
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared"))
import layers
from layers import lad as _lad


# credit id -> tab that holds its calculation and documents
CREDIT_TAB = {
    "SSP MR1": "SSP MR1-3", "SSP MR2": "SSP MR1-3", "SSP MR3": "SSP MR1-3", "SSP CR1": "SSP CR1", "SSP CR2": "SSP CR2", "SSP CR3": "SSP CR3", "SSP CR4": "SSP CR4",
    "SSP CR5": "SSP CR5-6", "SSP CR6": "SSP CR5-6",
    "WC MR1": "WC MR1 & CR2", "WC MR2": "WC MR2 & CR3", "WC CR1": "WC CR1", "WC CR2": "WC MR1 & CR2", "WC CR3": "WC MR2 & CR3", "WC CR4": "WC CR4",
    "WC CR5": "WC CR5-6", "WC CR6": "WC CR5-6", "WC CR7": "WC CR7",
    "EE MR1": "EE MR1 & MR3", "EE MR2": "EE MR2 & CR2", "EE MR3": "EE MR1 & MR3", "EE CR1": "EE CR1", "EE CR2": "EE MR2 & CR2", "EE CR3": "EE CR3",
    "EE CR4": "EE CR4-5", "EE CR5": "EE CR4-5",
    "BMR MR1": "BMR MR1-2 & CR3", "BMR MR2": "BMR MR1-2 & CR3", "BMR CR1": "BMR CR1", "BMR CR2": "BMR CR2", "BMR CR3": "BMR MR1-2 & CR3", "BMR CR4": "BMR CR4",
    "IEQ MR1": "IEQ MR1-2", "IEQ MR2": "IEQ MR1-2", "IEQ CR1": "IEQ CR1-2", "IEQ CR2": "IEQ CR1-2", "IEQ CR3": "IEQ CR3", "IEQ CR4": "IEQ CR4,6,7",
    "IEQ CR5": "IEQ CR5", "IEQ CR6": "IEQ CR4,6,7", "IEQ CR7": "IEQ CR4,6,7",
    "ID CR1": "ID", "ID CR2": "ID", "ID CR3": "ID", "ID CR4": "ID",
}

GENERAL_DOCS = [
    ("Covering letter with registration number, payment details, owner and consultant contacts", "Precert"),
    ("Project brief: space types, occupancy and FTE calculation, floors, area statement", "Both"),
    ("Drawings in PDF: master / site plan, landscape plan, parking, floor plans, elevations, sections", "Both"),
    ("Photographs or renders of the project", "Both"),
    ("Checklist of credits attempted and not attempted", "Both"),
    ("Owner declarations for each mandatory requirement and credit", "Both"),
    ("Six-monthly progress report (for precertification extension)", "Certification"),
]


# (stakeholder, data item, used in, check formula)
REQ = [
    ("Architect", "Approved site area and built-up area (area statement)", "Project Inputs", "AND(ISNUMBER(Site_Area),ISNUMBER(BUA_Total))"),
    ("Architect", "Building / tower list with BUA and floors", "Project Inputs", "COUNTA(BLD_NAME)>0"),
    ("Architect", "Parking statement (4W, 2W, visitor)", "Project Inputs, SSP CR2, SSP MR3", "N(Park_Total)>0"),
    ("Architect", "Site surface breakup: roof, hardscape, softscape, water bodies", "Project Inputs, SSP CR3-4, WC MR1", "SUM(SF_AREA)>0"),
    ("Architect", "Space list with areas, ventilation mode and openable areas", "Space Register, IEQ MR1", "SUM(SR_AREA)>0"),
    ("Architect", "Approvals: sanctioned plans, commencement certificate, EC / EIA", "SSP MR1", "R_SSP_MR1_MR<>\"Enter data\""),
    ("Architect", "Accessible design details: parking, ramps, lifts, toilets", "SSP MR3", "R_SSP_MR3_MR<>\"Enter data\""),
    ("Architect", "Vicinity map with amenities and transit stops", "SSP CR1", "N(SSP1_N)>0"),
    ("Architect", "Envelope details: glazing U / SHGC, wall and roof sections (prescriptive route)", "EE MR2 & CR2", "EE_EnvMR<>\"Enter data\""),
    ("Architect", "Passive design measures / parametric study", "EE CR1", "OR(ISNUMBER(EE1_Sav),EE1_NMeas>0)"),
    ("Architect", "Hardscape and roof finishes with SRI test reports", "SSP CR4", "OR(ISNUMBER(SSP4_NRPct),ISNUMBER(SSP4_HiPct))"),
    ("Developer / owner", "Occupancy: FTE by use, visitors, kitchen catering", "Project Inputs", "N(FTE_Total)>0"),
    ("Developer / owner", "Owner / tenant split of built-up area", "Project Inputs", "ISNUMBER(Owner_Share)"),
    ("Developer / owner", "Tenant lease clauses (green lease) and signed share", "EE MR2, IEQ MR1, ID CR3.5", "OR(Is_Tenant=0,ISNUMBER(EE_Lease))"),
    ("Developer / owner", "IGBC AP certificates of three team members", "ID CR4", "R_ID_4_STAT<>\"Enter data\""),
    ("Developer / owner", "Organisation GHG inventory / ESG documents", "ID CR2, ID CR3", "R_ID_2_STAT<>\"Enter data\""),
    ("Contractor", "Construction workforce numbers and welfare facilities", "SSP MR2", "R_SSP_MR2_MR<>\"Enter data\""),
    ("Contractor", "Erosion and sedimentation control measures with photographs", "SSP MR2", "R_SSP_MR2_MR<>\"Enter data\""),
    ("Contractor", "Construction water use and reduction measures", "WC CR1", "ISNUMBER(WC1C_Pct)"),
    ("Contractor", "Construction waste log by stream and recycler receipts", "BMR CR4", "ISNUMBER(BMR4_Div)"),
    ("Contractor", "Construction IAQ measures and plan", "IEQ CR1", "R_IEQ_1_STAT<>\"Enter data\""),
    ("Contractor / procurement", "Certified green products with certificates", "Material Master, BMR CR1", "PR_Civil+PR_EM+PR_Other>0"),
    ("Contractor / procurement", "BOQ quantities and emission factors (EPDs)", "Material Master, BMR CR2", "N(EC_Total)>0"),
    ("Contractor / procurement", "Paints, adhesives, sealants with VOC data sheets", "IEQ CR1-2", "COUNTA(VP_TYPE)>0"),
    ("Landscape consultant", "Landscape plan, species list (native / adaptive), tree count", "SSP CR3", "N(SSP3_Trees)+N(SSP3_Veg)>0"),
    ("Landscape consultant", "Irrigation design: planting zones, system types, ET data", "WC CR4", "N(WC4_Area)>0"),
    ("Plumbing / PHE consultant", "Fixture schedule with make, model and flow rates", "WC MR2 & CR3", "SUM(WF_QTY)>0"),
    ("Plumbing / PHE consultant", "Rainfall data (IMD, 5 years) and RWH design", "WC MR1 & CR2", "ISNUMBER(RWH_Avg)"),
    ("Plumbing / PHE consultant", "STP capacity and treated-water reuse scheme", "WC CR5-6", "N(WC5_Cap)>0"),
    ("Plumbing / PHE consultant", "Water balance: cooling tower, DG, pool make-up", "WC CR5-6", "N(WC6_Total)>0"),
    ("Plumbing / PHE consultant", "Water meters and smart water management", "WC CR7", "R_WC_7_STAT<>\"Enter data\""),
    ("MEP / HVAC consultant", "Refrigerant types and GWP", "EE MR1 & MR3", "R_EE_MR1_MR<>\"Enter data\""),
    ("MEP / HVAC consultant", "Fresh-air calculation (ASHRAE 62.1-2022), intake / exhaust layout", "IEQ MR1-2", "R_IEQ_MR1_MR<>\"Enter data\""),
    ("MEP / HVAC consultant", "Energy meters, BMS points", "EE CR4-5", "R_EE_5_STAT<>\"Enter data\""),
    ("MEP / HVAC consultant", "IAQ and thermal sensors with layout", "IEQ CR3", "N(SR_IAQ_Area)+N(SR_TH_Area)>0"),
    ("MEP / HVAC consultant", "Filters, UV lamps, chemical storage details", "IEQ CR4,6,7", "R_IEQ_4_STAT<>\"Enter data\""),
    ("Electrical consultant", "EV chargers, EV-ready points, transformer capacity", "SSP CR2", "N(SSP2_Served)>0"),
    ("Electrical consultant", "Exterior lighting photometrics (ULR, CCT)", "SSP CR5-6", "R_SSP_5_STAT<>\"Enter data\""),
    ("Electrical consultant", "Solar PV capacity and yield; off-site green power", "EE CR3", "N(EE3_On)+N(EE3_Off)>0"),
    ("Electrical consultant", "Lighting LPD and daylight sensors", "EE MR2 & CR2, IEQ CR5", "OR(EE_LightMR<>\"Enter data\",N(SR_Sens_Area)>0)"),
    ("Energy modeller", "Base and proposed simulation results by building", "EE MR2 & CR2", "N(EE_Base)>0"),
    ("Energy / daylight modeller", "Daylight (UDI) simulation by space", "Space Register, IEQ CR5", "N(SR_UDI_Area)>0"),
    ("Commissioning authority", "CxA agreement, commissioning plan, M&V plan", "EE MR1 & MR3, EE CR4-5", "R_EE_MR3_MR<>\"Enter data\""),
    ("Facility manager", "Waste segregation plan; OWC capacity and specification", "BMR MR1-2 & CR3", "ISNUMBER(BMR_OrgPct)"),
    ("Facility manager", "Well-being facilities and capacity", "IEQ CR4,6,7", "R_IEQ_7_STAT<>\"Enter data\""),
]




EE2_T = 'IF(EE_Std="ECSBC 2024",IF(Is_Reno=1,{a},IF(Is_Tenant=1,{b},{c})),IF(Is_Reno=1,{d},IF(Is_Tenant=1,{e},{f})))'.format(
    a=_lad("EE_Sav", "LAD_EE2_EC_R_T"), b=_lad("EE_Sav", "LAD_EE2_EC_T_T"), c=_lad("EE_Sav", "LAD_EE2_EC_O_T"),
    d=_lad("EE_Sav", "LAD_EE2_AS_R_T"), e=_lad("EE_Sav", "LAD_EE2_AS_T_T"), f=_lad("EE_Sav", "LAD_EE2_AS_O_T"))
RWH_CUR = 'IF(RWH_Pts=4,INDEX(RWH_P4,MATCH(RWH_Avg,RWH_T,1)),IF(RWH_Pts=3,INDEX(RWH_P3,MATCH(RWH_Avg,RWH_T,1)),INDEX(RWH_P2,MATCH(RWH_Avg,RWH_T,1))))'

# (credit, metric, achieved, threshold of the level relied on, condition that the level is being relied on)
MARGINS = [
    ("SSP CR2", "EV charging share of parking", "SSP2_Share", "GV_SSP2_PCT", "SSP2_P1>0"),
    ("SSP CR3", "Vegetation share of site", "SSP3_VegPct", _lad("SSP3_VegPct", "LAD_SSP3_T", False), "SSP3_P1>0"),
    ("SSP CR4", "Non-roof area treated", "SSP4_NRPct", _lad("SSP4_NRPct", "LAD_SSP4_T", False), "SSP4_P1>0"),
    ("WC MR1", "Rainwater capture (% of peak month)", "RWH_Ach", "RWH_ReqPct", "ISNUMBER(RWH_ReqPct)"),
    ("WC CR2", "Rainwater capture (% of peak month)", "RWH_Ach", RWH_CUR, "RWH_Pts>0"),
    ("WC MR2", "Fixture saving against baseline", "WC2_SavBase", "0", "ISNUMBER(WC2_SavBase)"),
    ("WC CR3", "Fixture saving (points basis)", "WC3_Sav", _lad("WC3_Sav", "LAD_WC3_T"), "N(R_WC_3_PTS)>0"),
    ("WC CR4", "Irrigation saving", "WC4_Sav", _lad("WC4_Sav", "LAD_WC4_T"), "N(R_WC_4_PTS)>0"),
    ("WC CR6", "Water performance ratio", "WC6_Ratio", _lad("WC6_Ratio", "LAD_WC6_T", False), "WC6_P1>0"),
    ("EE MR2", "Energy saving over base case", "EE_Sav", "0", "AND(EE_Route=\"Option 1 – Simulation\",ISNUMBER(EE_Sav))"),
    ("EE CR1", "Passive-design saving", "EE1_Sav", _lad("EE1_Sav", "LAD_EE1_T", False), "EE1_PA>0"),
    ("EE CR2", "Energy saving (points table for this project)", "EE_Sav", EE2_T, "EE2_P1>0"),
    ("EE CR3", "On-site renewable share", "EE3_OnPct", "IF(Is_Tenant=1,%s,%s)" % (_lad("EE3_OnPct", "LAD_EE3_ON_T_T"), _lad("EE3_OnPct", "LAD_EE3_ON_O_T")), "EE3_P1>0"),
    ("BMR MR2", "Organic waste treated on site", "BMR_OrgPct", "GV_BMR2_PCT", "ISNUMBER(BMR_OrgPct)"),
    ("BMR CR4", "Construction waste diverted", "BMR4_Div", "GV_BMR4_DIV", "BMR4_P1>0"),
    ("IEQ CR3", "IAQ monitoring coverage", "IEQ3_IAQCov", "GV_IEQ3_SPACES", "IEQ3_P1>0"),
    ("IEQ CR5", "Daylit share (basis on Project Inputs)", "IEQ5_Pct", "IF(Is_Tenant=1,%s,%s)" % (_lad("IEQ5_Pct", "LAD_IEQ5_T_T"), _lad("IEQ5_Pct", "LAD_IEQ5_O_T")), "IEQ5_P1>0"),
    ("IEQ CR6", "View share (basis on Project Inputs)", "IEQ6_Pct", "GV_IEQ6_SHARE", "N(R_IEQ_6_PTS)>0"),
]

# (check, formula returning OK / message, guidance)
DQ = [
    ("Project name, city and stage entered", 'IF(AND(Proj_Name<>"",Proj_City<>"",Proj_Stage<>""),"OK","Check – fill project identification")', "Project Inputs section 1."),
    ("Occupancy type matches owner share", 'IF(Occ_Check="Meets","OK",Occ_Check)', "At least 50% of BUA decides owner- or tenant-occupied."),
    ("Climate zone and latitude set", 'IF(Climate_Zone="","Check – choose city or zone",IF(AND(Is_AC=0,NOT(ISNUMBER(Proj_Lat))),"Check – latitude needed for prescriptive SHGC","OK"))', "Zone decides the prescriptive limits."),
    ("Building list adds up to total BUA", 'IF(BLD_Check="Meets (BUA matches)","OK",BLD_Check)', "Project Inputs section 3.2."),
    ("Surface schedule adds up to site area", 'IF(LEFT(Surf_Check,5)="Meets","OK",Surf_Check)', "Run-off, heat island and landscape all use it."),
    ("Space Register matches regularly occupied area", 'IF(OR(SR_Check="N/A",LEFT(SR_Check,5)="Meets"),"OK",SR_Check)', "Register total against Project Inputs."),
    ("Every space has a building name (multi-building)", 'IF(SR_NoBld=0,"OK","Check – "&SR_NoBld&" spaces without a building")', "Needed for building-wise IEQ results."),
    ("FTE density is plausible", 'IF(N(FTE_Total)=0,"Check – FTE not entered",IF(AND(BUA_Total/FTE_Total>=3,BUA_Total/FTE_Total<=60),"OK","Check – "&TEXT(BUA_Total/FTE_Total,"0")&" m2 of BUA per FTE looks unusual"))', "Sanity range 3-60 m2 per FTE; confirm the occupancy basis with the owner."),
    ("Embodied-carbon BOQ factors are sourced and confirmed", 'IF(COUNT(BQ_A13)=0,"N/A",IF(N(BQ_Issues)=0,"OK","Check – "&BQ_Issues&" BOQ line(s) with a factor issue (Material Master, Factor check column)"))', "Every factor needs a named source and a reviewer before use."),
    ("Fixture schedule complete", 'IF(WC2_Check="OK","OK",WC2_Check)', "WC MR2 & CR3."),
    ("Landscape area in WC CR4 matches Project Inputs", 'IF(N(WC4_Area)=0,"N/A",IF(ABS(WC4_Area-Landscape_Area)<=0.02*MAX(Landscape_Area,1),"OK","Check – irrigation table and surface schedule differ"))', "Same landscape area in every credit."),
    ("Treated wastewater use within plant output", 'IF(OR(WC6_TWChk="N/A",WC6_TWChk="Meets"),"OK",WC6_TWChk)', "WC CR5-6."),
    ("Renewable energy figure is the same in EE MR2 and EE CR3", 'IF(N(EE3_On)=0,"N/A",IF(ABS(N(EE_RESub)-N(EE3_On))<=0.05*EE3_On,"OK","Check – EE MR2 subtracts "&TEXT(EE_RESub,"#,##0")&" kWh; EE CR3 counts "&TEXT(EE3_On,"#,##0")&" kWh"))', "One figure for both credits unless the model differs for a stated reason."),
    ("Energy route allowed for this building type", 'IF(EE_RouteOK="Yes","OK",EE_RouteOK)', "Prescriptive only for non-air-conditioned owner-occupied buildings."),
    ("Simulation import names match the workbook", 'IF(IMP_DMiss+IMP_EMiss=0,"OK","Check – "&(IMP_DMiss+IMP_EMiss)&" imported row(s) do not match a space or building name")', "Simulation Import sheet."),
    ("Every building meets its own energy base case", 'IF(COUNTIF(EEB_OK,"No")=0,"OK","Check – "&COUNTIF(EEB_OK,"No")&" building(s) above base case")', "EE MR2 is assessed building by building."),
    ("Guideline values unchanged from the published guide", 'IF(GV_Changed=0,"OK","Check – "&GV_Changed&" guideline value(s) edited; see orange cells on Guideline Values")', "Edits are allowed but must be justified (addendum or CIR)."),
    ("All mandatory requirements met", 'IF(Mand_Met=%d,"OK","Check – "&(%d-Mand_Met)&" mandatory requirement(s) not met")', "Certification needs every mandatory requirement."),
]


TITLE = "IGBC Green New Buildings V4.0"
INFO = [("Occupancy / building type / air-conditioning", '=Occ_Type&" / "&Bld_Type&" / "&Cond_Type')]
MAX_RULES = {"EE CR2": "=IF(OR(Is_Tenant=1,Is_Reno=1),E{r},D{r})"}


def doc_tracker():
    return layers.doc_tracker(GENERAL_DOCS)


def data_request():
    return layers.data_request(REQ)


def scorecard():
    return layers.scorecard(SC, CREDIT_TAB, TITLE, INFO, MAX_RULES, score_note="Owner and tenant totals are each 100; a major-renovation project can show 103 because EE CR2 gives 13 points.")


def review_checks():
    return layers.review_checks(DQ, MARGINS, SC)


def gv_original():
    return layers.gv_original()


def name_index():
    return layers.name_index()


def narrative_drafts():
    return layers.narrative_drafts("nb_narr_content.js", os.path.dirname(os.path.abspath(__file__)))


K_EE2 = 'IF(EE_Std="ECSBC 2024",IF(Is_Reno=1,1,IF(Is_Tenant=1,2,3)),IF(Is_Reno=1,4,IF(Is_Tenant=1,5,6)))'
EE2T = "CHOOSE(%s,LAD_EE2_EC_R_T,LAD_EE2_EC_T_T,LAD_EE2_EC_O_T,LAD_EE2_AS_R_T,LAD_EE2_AS_T_T,LAD_EE2_AS_O_T)" % K_EE2
EE2P = "CHOOSE(%s,LAD_EE2_EC_R_P,LAD_EE2_EC_T_P,LAD_EE2_EC_O_P,LAD_EE2_AS_R_P,LAD_EE2_AS_T_P,LAD_EE2_AS_O_P)" % K_EE2
TEN = lambda o, t: "CHOOSE(IF(Is_Tenant=1,2,1),%s,%s)" % (o, t)
OPPS = [
    ("SSP CR3", "Native vegetation, share of site", "SSP3_VegPct", "LAD_SSP3_T", "LAD_SSP3_P", False, "m2 vegetation", "Site_Area"),
    ("SSP CR4", "Non-roof area treated", "SSP4_NRPct", "LAD_SSP4_T", "LAD_SSP4_P", False, "m2 treated", "NonRoof_Exposed"),
    ("WC CR3", "Fixture saving (points basis)", "WC3_Sav", "LAD_WC3_T", "LAD_WC3_P", False, "kL/day", 'IF(WC3_Basis="MR2 baseline",WC2_Base_KLD,WC2_Enh_KLD)'),
    ("WC CR4", "Irrigation saving", "WC4_Sav", "LAD_WC4_T", "LAD_WC4_P", False, "kL/year", "WC4_Base"),
    ("WC CR6", "Water performance ratio", "WC6_Ratio", "LAD_WC6_T", "LAD_WC6_P", False, "kL/day alternate water", "WC6_Total"),
    ("EE CR1", "Passive-design saving (Case A)", "EE1_Sav", "LAD_EE1_T", "LAD_EE1_P", False, "", None),
    ("EE CR2", "Energy saving (table for this project)", "EE_Sav", EE2T, EE2P, False, "kWh/year", "EE_Base"),
    ("EE CR3", "On-site renewable share", "EE3_OnPct", TEN("LAD_EE3_ON_O_T", "LAD_EE3_ON_T_T"), TEN("LAD_EE3_ON_O_P", "LAD_EE3_ON_T_P"), False, "kWh/year on-site RE", "EE3_Total"),
    ("EE CR3", "Off-site renewable share", "EE3_OffPct", TEN("LAD_EE3_OFF_O_T", "LAD_EE3_OFF_T_T"), TEN("LAD_EE3_OFF_O_P", "LAD_EE3_OFF_T_P"), False, "kWh/year green power", "EE3_Total"),
    ("BMR CR3", "Landscape waste treated", "BMR_LandPct", "LAD_BMR3_LS_T", "LAD_BMR3_LS_P", False, "kg/day treated", "BMR_Land"),
    ("IEQ CR5", "Daylit share (UDI)", "IEQ5_Pct", TEN("LAD_IEQ5_O_T", "LAD_IEQ5_T_T"), TEN("LAD_IEQ5_O_P", "LAD_IEQ5_T_P"), False, "m2 daylit", "RO_Area"),
    ("IEQ CR5", "Daylight-sensor coverage", "IEQ5_SensPct", "LAD_IEQ5_SENS_T", "LAD_IEQ5_SENS_P", False, "m2 with sensors", "RO_Area"),
]
METRICS = [
    ("Site area (m2)", "Site_Area", "#,##0"), ("Built-up area (m2)", "BUA_Total", "#,##0"), ("Air-conditioned area (m2)", "BUA_AC", "#,##0"),
    ("Number of buildings", "Num_Bldg", "0"), ("FTE occupants incl. visitors", "FTE_Total", "#,##0"), ("Parking spaces", "Park_Total", "#,##0"),
    ("Regularly occupied area (m2)", "RO_Area", "#,##0"), ("Native vegetation share of site", "SSP3_VegPct", "0.0%"),
    ("Rainwater harvesting capacity (m3)", "RWH_Prov", "#,##0"), ("Fixture water use (kL/day)", "WC2_Prop_KLD", "0.00"),
    ("Energy saving over base case", "EE_Sav", "0.0%"), ("Proposed energy after RE (kWh/yr)", "EE_PropNet", "#,##0"), ("On-site RE (kWh/yr)", "EE3_On", "#,##0"),
    ("Embodied carbon (kg CO2e/m2)", "EC_Intensity", "#,##0.0"), ("Daylit share used for points", "IEQ5_Pct", "0.0%"), ("Claimed points", "Total_Points", "0"),
]


def query_tracker():
    return layers.query_tracker(SC)


def snapshots():
    return layers.snapshots(SC, METRICS, TITLE)


def opportunity():
    return layers.opportunity(OPPS)


def dashboard():
    return layers.dashboard(SC, TITLE, "IGBC Green New Buildings V4.0 (Nov 2025)")
