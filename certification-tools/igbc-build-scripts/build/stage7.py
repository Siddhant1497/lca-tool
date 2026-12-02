"""Stage 7: Resident Health & Wellbeing tabs and the Room Register."""
from common import *
import lib
from lib import *

N_ROOMS = 400

RR_COLS = [
    # (col, header, width, kind, fmt)
    ("B", "Typology (from Project Inputs)", 24, "in", None),
    ("C", "Room / space name", 20, "in", None),
    ("D", "Space type", 22, "in", None),
    ("E", "Regularly occupied?", 11, "calc", None),
    ("F", "Floor (carpet) area (m2)", 11, "in", FMT_AREA),
    ("G", "Window area on wall (m2)", 11, "in", FMT_AREA),
    ("H", "Glass VLT (as %, e.g. 70%)", 10, "in", "0%"),
    ("I", "Skylight area (m2)", 10, "in", FMT_AREA),
    ("J", "Obstruction angle 70 deg or less?", 12, "in", None),
    ("K", "Direct line of sight to opening?", 12, "in", None),
    ("L", "Glazing factor achieved", 10, "calc", "0.00"),
    ("M", "Glazing factor required", 10, "calc", "0.0"),
    ("N", "Simulated lux (optional)", 10, "in", FMT_INT),
    ("O", "Daylight OK?", 10, "calc", None),
    ("P", "Ventilation mode", 14, "in", None),
    ("Q", "Openable area to exterior (m2)", 11, "in", FMT_AREA),
    ("R", "Openable % of floor area", 10, "calc", FMT_PCT),
    ("S", "Required % (mandatory)", 10, "calc", FMT_PCT),
    ("T", "Required % (credit)", 10, "calc", FMT_PCT),
    ("U", "Bathroom exhaust (cfm)", 10, "in", FMT_INT),
    ("V", "Occupants in room (air-conditioned)", 11, "in", FMT_INT),
    ("W", "Fresh air provided (cfm)", 10, "in", FMT_INT),
    ("X", "Fresh air required override (cfm, e.g. ASHRAE 62.1)", 13, "in", FMT_INT),
    ("Y", "Ventilation mandatory OK?", 11, "calc", None),
    ("Z", "Ventilation credit OK?", 11, "calc", None),
    ("AA", "Openings on two or more orientations?", 12, "in", None),
    ("AB", "Permanent opening to a cross-ventilated room?", 13, "in", None),
    ("AC", "Openings within 5 x ceiling height?", 12, "in", None),
    ("AD", "Cross ventilated?", 10, "calc", None),
    ("AE", "Direct view through vision glazing (0.9-2.1 m)?", 13, "in", None),
    ("AF", "No obstruction 8 m, or sky / flora / fauna access?", 13, "in", None),
    ("AG", "Exterior view OK?", 10, "calc", None),
    ("AH", "Use (from typology)", 14, "calc", None),
    ("AI", "Floor category", 14, "calc", None),
    ("AJ", "Lux used (typed or imported)", 11, "calc", FMT_INT),
]

RR_F = {
    "E": '=IF(D{r}="","",IF(OR(D{r}="Bathroom / toilet",D{r}="Non-regularly occupied"),"No","Yes"))',
    "L": '=IF(E{r}<>"Yes","",IF(AND(ISNUMBER(F{r}),N(F{r})>0),IF(AND(J{r}="Yes",K{r}="Yes"),(N(G{r})*N(H{r})*GV_RHW1_K_WALL+N(I{r})*N(H{r})*GV_RHW1_K_SKY)*100/F{r},0),""))',
    "M": '=IF(E{r}<>"Yes","",IF(D{r}="Kitchen",GV_RHW1_GF_KIT,IF(D{r}="Study",GV_RHW1_GF_STUDY,IF(OR(D{r}="Living",D{r}="Bedroom"),GV_RHW1_GF_LIV,GV_RHW1_GF_OTHER))))',
    "O": '=IF(E{r}<>"Yes","",IF(ISNUMBER(AJ{r}),IF(AND(AJ{r}>=GV_RHW1_LUX_MIN,AJ{r}<=GV_RHW1_LUX_MAX),"Yes","No"),IF(ISNUMBER(L{r}),IF(L{r}>=M{r},"Yes","No"),"")))',
    "AJ": '=IF(ISNUMBER(N{r}),N{r},IF(C{r}="","",IFERROR(INDEX(IMPH_LUX,MATCH(B{r}&"|"&C{r},IMPH_KEY,0)),"")))',
    "R": '=IF(AND(ISNUMBER(Q{r}),ISNUMBER(F{r})),IF(F{r}>0,Q{r}/F{r},""),"")',
    "S": '=IF(OR(D{r}="",D{r}="Non-regularly occupied",P{r}="Air-conditioned"),"",IF(AH{r}="Commercial",IF(D{r}="Bathroom / toilet","",IF(N(F{r})>GV_RHW2_COM_LIM,GV_RHW2_COM_L,GV_RHW2_COM_S)),IF(D{r}="Kitchen",IF(AI{r}="5 floors or more",GV_RHW2_KIT_H,GV_RHW2_KIT_L),IF(D{r}="Bathroom / toilet",IF(AI{r}="5 floors or more",GV_RHW2_BATH_H,GV_RHW2_BATH_L),IF(AI{r}="5 floors or more",GV_RHW2_LIV_H,GV_RHW2_LIV_L)))))',
    "T": '=IF(OR(D{r}="",D{r}="Non-regularly occupied",P{r}="Air-conditioned",AH{r}="Commercial"),"",IF(D{r}="Kitchen",IF(AI{r}="5 floors or more",GV_RHW2C_KIT_H,GV_RHW2C_KIT_L),IF(D{r}="Bathroom / toilet",IF(AI{r}="5 floors or more",GV_RHW2C_BATH_H,GV_RHW2C_BATH_L),IF(AI{r}="5 floors or more",GV_RHW2C_LIV_H,GV_RHW2C_LIV_L))))',
    "Y": '=IF(OR(D{r}="",D{r}="Non-regularly occupied"),"",IF(P{r}="Air-conditioned",IF(ISNUMBER(W{r}),IF(W{r}>=IF(ISNUMBER(X{r}),X{r},N(V{r})*GV_RHW2_CFM_MR),"Yes","No"),""),IF(AND(D{r}="Bathroom / toilet",ISNUMBER(U{r}),N(F{r})>0,AH{r}<>"Commercial"),IF(U{r}>=GV_RHW2_EXH_CFM*F{r}/GV_RHW2_EXH_AREA,"Yes",IF(AND(ISNUMBER(R{r}),ISNUMBER(S{r})),IF(R{r}>=S{r},"Yes","No"),"No")),IF(AND(ISNUMBER(R{r}),ISNUMBER(S{r})),IF(R{r}>=S{r},"Yes","No"),""))))',
    "Z": '=IF(OR(D{r}="",D{r}="Non-regularly occupied",AH{r}="Commercial"),"",IF(P{r}="Air-conditioned",IF(ISNUMBER(W{r}),IF(W{r}>=N(V{r})*GV_RHW2_CFM_CR,"Yes","No"),""),IF(AND(D{r}="Bathroom / toilet",ISNUMBER(U{r}),N(F{r})>0),IF(U{r}>=GV_RHW2_EXH_CFM*F{r}/GV_RHW2_EXH_AREA,"Yes",IF(AND(ISNUMBER(R{r}),ISNUMBER(T{r})),IF(R{r}>=T{r},"Yes","No"),"No")),IF(AND(ISNUMBER(R{r}),ISNUMBER(T{r})),IF(R{r}>=T{r},"Yes","No"),""))))',
    "AD": '=IF(E{r}<>"Yes","",IF(AND(OR(AA{r}="Yes",AB{r}="Yes"),AC{r}="Yes",Y{r}<>"No"),"Yes","No"))',
    "AG": '=IF(E{r}<>"Yes","",IF(AND(AE{r}="Yes",AF{r}="Yes"),"Yes","No"))',
    "AH": '=IF(B{r}="","",IFERROR(INDEX(TYPO_USE,MATCH(B{r},TYPO_NAME,0)),""))',
    "AI": '=IF(B{r}="","",IFERROR(INDEX(TYPO_FLOORCAT,MATCH(B{r},TYPO_NAME,0)),""))',
}


def room_register():
    widths = {"A": 2}
    for col, h, w, k, fm in RR_COLS:
        widths[col] = w
    sh = S("Room Register", tab="C55A11", widths=widths, standard=False)
    sh.span_end = "AJ"
    sh.cpl = 330
    sh.head("Room Register – one row per room; feeds RHW MR1/CR1, MR2/CR2, CR3 and CR4",
            "List every regularly occupied room of each typology (and bathrooms for ventilation). Use the typology names from 'Project Inputs'. Yellow cells are inputs; blue cells calculate. "
            "Daylight: enter the VLT as a percentage and confirm the 70-degree obstruction angle and direct sight-line (blank counts as not confirmed). Ventilation: natural rooms use openable area; air-conditioned rooms use fresh air in cfm. "
            "Daylight and ventilation checks run per room. Blank inputs never count as compliant.")
    # group header
    r = sh.r
    groups = [("B", "E", "Space"), ("F", "O", "Daylighting (RHW MR1 / CR1)"), ("P", "Z", "Ventilation (RHW MR2 / CR2)"), ("AA", "AD", "Cross ventilation (RHW CR3)"), ("AE", "AG", "Exterior views (RHW CR4)"), ("AH", "AI", "Helpers")]
    from openpyxl.utils import column_index_from_string as ci
    for a, b, lab in groups:
        sh.ws.merge_cells("%s%d:%s%d" % (a, r, b, r))
        c = sh.ws["%s%d" % (a, r)]
        c.value = lab
        c.font = fnt(11, True)
        c.fill = F_SEC
        c.alignment = Alignment(horizontal="center")
    sh.r += 1
    hdr = sh.r
    for col, h, w, k, fm in RR_COLS:
        c = sh.ws["%s%d" % (col, hdr)]
        c.value = h
        c.font = fnt(10, True)
        c.fill = F_HDR
        c.border = BORDER
        c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
    sh.ws.row_dimensions[hdr].height = 80
    sh.r += 1
    f = sh.r
    for i in range(N_ROOMS):
        r = sh.r
        for col, h, w, k, fm in RR_COLS:
            if k == "calc":
                sh.cell("%s%d" % (col, r), RR_F[col].format(r=r), "calc", fm, align="center", size=10)
            else:
                sh.cell("%s%d" % (col, r), None, "in", fm, align="center" if col not in ("B", "C") else None, size=10)
        sh.r += 1
    l = sh.r - 1
    sh.dv_list("B%d:B%d" % (f, l), "TYPO_NAME")
    sh.dv_list("D%d:D%d" % (f, l), "L_SpaceType")
    for col in ("J", "K", "AA", "AB", "AC", "AE", "AF"):
        sh.dv_list("%s%d:%s%d" % (col, f, col, l), "L_YesNo")
    sh.dv_list("P%d:P%d" % (f, l), "L_VentMode")
    sh.ws.conditional_formatting.add("E%d:AI%d" % (f, l), FormulaRule(formula=['E%d="No"' % f], font=Font(name=FN, size=10, color="9C0006", bold=True)))
    for nm, col in (("RR_TYPO", "B"), ("RR_NAME", "C"), ("RR_TYPE", "D"), ("RR_REG", "E"), ("RR_AREA", "F"), ("RR_LUX", "N"), ("RR_DL", "O"), ("RR_VMR", "Y"), ("RR_VCR", "Z"),
                    ("RR_CV", "AD"), ("RR_VIEW", "AG"), ("RR_USE", "AH")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, f, col, l))
    REG["rr_rows"] = (f, l)
    sh.freeze("D%d" % f)
    return sh


def typo_table(sh, metric, with_pct=True):
    """Per-typology summary of a Yes/No room metric. Returns (first, last) rows and names for min_all / min_res."""
    sh.header(["Typology", "Use", "Regularly occupied rooms", "Their floor area (m2)", "Compliant rooms", "Compliant area (m2)", "Share compliant", "Share – residential only"])
    f = sh.r
    for k in range(1, 13):
        r = sh.r
        sh.cell("B%d" % r, '=IF(INDEX(TYPO_NAME,%d)="","",INDEX(TYPO_NAME,%d))' % (k, k), "calc")
        sh.cell("C%d" % r, '=IF(B%d="","",INDEX(TYPO_USE,%d))' % (r, k), "calc", align="center")
        sh.cell("D%d" % r, '=IF(B%d="","",COUNTIFS(RR_TYPO,B%d,RR_REG,"Yes"))' % (r, r), "calc", FMT_INT, align="center")
        sh.cell("E%d" % r, '=IF(B%d="","",SUMIFS(RR_AREA,RR_TYPO,B%d,RR_REG,"Yes"))' % (r, r), "calc", FMT_AREA, align="center")
        sh.cell("F%d" % r, '=IF(B%d="","",COUNTIFS(RR_TYPO,B%d,RR_REG,"Yes",%s,"Yes"))' % (r, r, metric), "calc", FMT_INT, align="center")
        sh.cell("G%d" % r, '=IF(B%d="","",SUMIFS(RR_AREA,RR_TYPO,B%d,RR_REG,"Yes",%s,"Yes"))' % (r, r, metric), "calc", FMT_AREA, align="center")
        sh.cell("H%d" % r, '=IF(B%d="","",IF(N(D%d)=0,"",IF(GV_RHW_BASIS="Count",F%d/D%d,IF(N(E%d)>0,G%d/E%d,""))))' % (r, r, r, r, r, r, r), "calc", FMT_PCT, align="center")
        sh.cell("I%d" % r, '=IF(C%d="Residential",H%d,"")' % (r, r), "calc", FMT_PCT, align="center")
        sh.r += 1
    l = sh.r - 1
    return f, l


def rhw1():
    sh = new_credit("RHW MR1 & CR1", "RHW Mandatory Requirement 1 and Credit 1 – Minimum and Enhanced Daylighting (2 points)",
                    "Each dwelling-unit typology must pass. Room data comes from the 'Room Register'. Mixed-use: mandatory covers the whole project; points come from the residential area only.", "RHW")
    requirement(sh, [
        "Prescriptive: glazing factor 1 for living / bedroom and study, 2 for kitchen, 1 for other regularly occupied spaces, in at least 50% of the regularly occupied spaces in each dwelling unit (mandatory); 75% = 1 point, 95% = 2 points (credit). Glazing factor = window area x VLT x constant x 100 / floor area; constant 0.2 for wall windows, 1.0 for skylights. [Base]",
        "Obstruction: windows with an angle of obstruction above 70 degrees are not counted. The glazing factor applies only to rooms directly exposed to openings (a room with no direct line of sight to the opening does not comply). Openings with opaque shutters do not count. [Base; Clarification Nov 2025]",
        "Simulation: 110 lux or more at the working plane in a clear sky on 21 September at 12 noon. Show best-case, average-case and worst-case floor levels for every dwelling-unit type (lowest, mid and top floor). Compliance range 110 to 2000 lux (SOP) or 2200 lux (Clarification); this template uses the lower value until IGBC confirms. Rhino / Honeybee or similar tools: submit the full model files. [Base; Clarification Nov 2025; SOP]",
        "Prescriptive and simulation can be combined room by room. Mixed-use: commercial spaces use the simulation approach only. Clubhouse and common amenities are calculated separately. [Base; Mixed-use Addendum Jun 2025]",
    ])
    sh.section("2. Per-typology result")
    f, l = typo_table(sh, "RR_DL")
    mn = sh.kv("Lowest share across all typologies (mandatory test)", '=IF(COUNT(H%d:H%d)=0,"",MIN(H%d:H%d))' % (f, l, f, l), "calc", FMT_PCT)
    add_name("RHW1_MinAll", sh.title, mn)
    mr_ = sh.kv("Lowest share across residential typologies (credit test)", '=IF(COUNT(I%d:I%d)=0,"",MIN(I%d:I%d))' % (f, l, f, l), "calc", FMT_PCT)
    add_name("RHW1_MinRes", sh.title, mr_)
    cm = sh.kv("Commercial regularly occupied rooms without a simulated lux value", '=COUNTIFS(RR_USE,"Commercial",RR_REG,"Yes",RR_LUX,"")', "calc", FMT_INT,
               note="Commercial spaces must use simulation (Mixed-use Addendum).")
    mr = '=IF(NOT(ISNUMBER(%s)),"Enter data – fill the Room Register",IF(%s<GV_RHW1_MR,"Not compliant",IF(%s>0,"Check – commercial rooms need simulated lux","Compliant")))' % (mn, mn, cm)
    result(sh, "RHW_1", pts='=IF(R_RHW_1_MR="Compliant",%s,0)' % ladder_pts(mr_, "LAD_RHW1_T", "LAD_RHW1_P"), mr=mr, maxpts=2,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(R_RHW_1_MR<>"Compliant","Not compliant",IF(R_RHW_1_PTS>0,"Compliant","Compliant – mandatory only")))' % mn, heading="3. Result")
    docs(sh, [
        ("Prescriptive: glazing factor calculation for each typical dwelling unit with room dimensions (Room Register)", "Both"),
        ("Conceptual site / master plan; drawings showing angle of obstruction between buildings and neighbouring buildings", "Both"),
        ("Floor plans with door and window schedules; clubhouse and common-area calculations and plans separately", "Both"),
        ("Cut-sheets of the glass showing visual light transmittance (VLT)", "Both"),
        ("Simulation: report with sky conditions, reflectances, results for each dwelling-unit type at lowest, mid and top floors, with shading and neighbouring-building shadow effect", "Both"),
        ("Photographs of building elevations (all sides); purchase invoice of glass / windows showing make and model", "Certification"),
    ], "4. Documents to submit")
    return sh


def rhw2():
    sh = new_credit("RHW MR2 & CR2", "RHW Mandatory Requirement 2 and Credit 2 – Ventilation Design and Enhanced Ventilation (2 points)",
                    "Every regularly occupied room (and bathroom) must pass. Room data comes from the 'Room Register'. Points come from residential rooms only.", "RHW")
    requirement(sh, [
        "Naturally ventilated dwelling units – openable area as % of carpet area. Below 5 floors: living spaces 10%, kitchen 8%, bathroom 4% (mandatory); 12% / 10% / 5% (credit). 5 floors or more: 8% / 6% / 4% (mandatory); 10% / 8% / 5% (credit). The guide prints '< 5' and '> 5' floors, so exactly 5 floors is undefined; 5 is treated as 'more than'. [Base]",
        "Only the openable area to the exterior counts for sliding windows and doors. Doors with intermittent use (such as the main door) do not count; for a door-window assembly only the openable window part counts unless the whole French window opens. Bathrooms may comply through an exhaust fan of 50 cfm per 4.6 m2 or louvres. [Base; Clarification Nov 2025]",
        "Air-conditioned dwelling units: 5 cfm per person (mandatory), 6.5 cfm per person (credit). Unitary AC used for part of the year can show compliance through openable windows; centralised AC meets 5 cfm per person. [Base; Mixed-use Addendum]",
        "CFD alternative: 6 ACH for mandatory, 8 to 10 ACH for credit; model all buildings and contours within 200 m, regional weather file with wind data, submit output files. [Base]",
        "Commercial spaces (mixed-use): mechanically ventilated spaces meet ASHRAE 62.1-2010; naturally ventilated owner-occupied spaces need openable area of 8% (below 100 m2) or 12% (above 100 m2) of carpet area, with no obstruction within 2 m of the opening. [Mixed-use Addendum Jun 2025]",
    ])
    sh.section("2. Per-typology result (mandatory test)")
    sh.header(["Typology", "Use", "Rooms assessed", "Rooms failing mandatory", "Rooms failing credit level"])
    f = sh.r
    for k in range(1, 13):
        r = sh.r
        sh.cell("B%d" % r, '=IF(INDEX(TYPO_NAME,%d)="","",INDEX(TYPO_NAME,%d))' % (k, k), "calc")
        sh.cell("C%d" % r, '=IF(B%d="","",INDEX(TYPO_USE,%d))' % (r, k), "calc", align="center")
        sh.cell("D%d" % r, '=IF(B%d="","",COUNTIFS(RR_TYPO,B%d,RR_VMR,"Yes")+COUNTIFS(RR_TYPO,B%d,RR_VMR,"No"))' % (r, r, r), "calc", FMT_INT, align="center")
        sh.cell("E%d" % r, '=IF(B%d="","",COUNTIFS(RR_TYPO,B%d,RR_VMR,"No"))' % (r, r), "calc", FMT_INT, align="center")
        sh.cell("F%d" % r, '=IF(OR(B%d="",C%d<>"Residential"),"",COUNTIFS(RR_TYPO,B%d,RR_VCR,"No"))' % (r, r, r), "calc", FMT_INT, align="center")
        sh.r += 1
    l = sh.r - 1
    n_mr = sh.kv("Rooms assessed for mandatory (all typologies)", '=COUNTIF(RR_VMR,"Yes")+COUNTIF(RR_VMR,"No")', "calc", FMT_INT)
    f_mr = sh.kv("Rooms failing mandatory", '=COUNTIF(RR_VMR,"No")', "calc", FMT_INT)
    n_cr = sh.kv("Residential rooms assessed for credit", '=COUNTIF(RR_VCR,"Yes")+COUNTIF(RR_VCR,"No")', "calc", FMT_INT)
    f_cr = sh.kv("Residential rooms failing credit level", '=COUNTIF(RR_VCR,"No")', "calc", FMT_INT)
    sh.blank()
    sh.sub("2.1 CFD alternative (leave blank if not used)")
    cfd = sh.kv("Compliance shown through CFD analysis?", None, "in", dv="L_YesNo", key="rhw2_cfd")
    ach = sh.kv("Air changes per hour achieved in living spaces", None, "in", FMT_NUM, key="rhw2_ach")
    cm = sh.kv("CFD route – mandatory (6 ACH or more)", '=IF(AND(%s="Yes",ISNUMBER(%s)),IF(%s>=GV_RHW2_ACH_MR,"Compliant","Not compliant"),"")' % (cfd, ach, ach), "calc")
    cc = sh.kv("CFD route – credit (8 ACH or more)", '=IF(AND(%s="Yes",ISNUMBER(%s)),IF(%s>=8,"Compliant","Not compliant"),"")' % (cfd, ach, ach), "calc",
               note="Guide gives 8 to 10 ACH for enhanced fresh air.")
    mr = '=IF(%s="Compliant","Compliant",IF(%s=0,"Enter data – fill the Room Register",IF(%s=0,"Compliant","Not compliant")))' % (cm, n_mr, f_mr)
    pts = '=IF(R_RHW_2_MR<>"Compliant",0,IF(OR(%s="Compliant",AND(%s>0,%s=0)),2,0))' % (cc, n_cr, f_cr)
    result(sh, "RHW_2", pts=pts, mr=mr, maxpts=2,
           stat='=IF(R_RHW_2_MR<>"Compliant",IF(LEFT(R_RHW_2_MR,5)="Enter","Enter data","Not compliant"),IF(R_RHW_2_PTS>0,"Compliant","Compliant – mandatory only"))', heading="3. Result")
    docs(sh, [
        ("Natural ventilation: fresh-air calculation per room showing openable area as % of carpet area (Room Register); floor plans with door and window schedules highlighting openable area", "Both"),
        ("Clubhouse and common amenities: calculations and plans separately", "Both"),
        ("Air-conditioned: narrative on ventilation design and fresh-air volumes; calculations per room; HVAC plans; manufacturer cut-sheet of ventilation system", "Both"),
        ("Commercial (mixed-use): ASHRAE 62.1-2010 calculations; tenant-agreement clause where AC is in tenant scope", "Both"),
        ("CFD route: modelling data, weather file and output files", "Both"),
        ("Photographs of the building; tax invoices of procured ventilation systems", "Certification"),
    ], "4. Documents to submit")
    return sh


def rhw34():
    sh = new_credit("RHW CR3-4", "RHW Credit 3 – Cross Ventilation (4 points) and Credit 4 – Connectivity to Exteriors (2 points)",
                    "Both read the 'Room Register'. The lowest typology result counts because the guide asks for the share 'in each dwelling unit'.", "RHW")
    requirement(sh, [
        "CR3: at least 25% of regularly occupied spaces (by area) in each dwelling unit with openings to the outdoors on at least two orientations. More than 25% = 1 point, 50% = 2, 75% = 3, 95% = 4. [Base]",
        "Openings must meet the fresh-air criterion and have no obstruction within 2 m of the outside surface. A space with openings on one orientation only counts if a permanent opening connects it to a cross-ventilated room. The ventilated area is limited to openings no more than 5 x clear ceiling height apart. The main door or a door to the approach corridor / common lobby does not count; window openings or ventilators to the common lobby with a permanent opening to the exterior can. [Base; 1st Addendum 2021; Clarification Nov 2025]",
        "CR4: direct line of sight to vision glazing between 0.9 m and 2.1 m above floor level in at least 50% of regularly occupied spaces per dwelling unit, with no obstruction for 8 m, or with access to sky or flora and fauna. More than 50% = 1 point, 75% = 2 points. Internal courtyards with vegetation count; each building is assessed on its own. [Base]",
    ])
    sh.section("2. Credit 3 – per-typology result")
    f, l = typo_table(sh, "RR_CV")
    c3 = sh.kv("Lowest residential share – cross ventilation", '=IF(COUNT(I%d:I%d)=0,"",MIN(I%d:I%d))' % (f, l, f, l), "calc", FMT_PCT)
    add_name("RHW3_Min", sh.title, c3)
    sh.section("3. Credit 4 – per-typology result")
    f2, l2 = typo_table(sh, "RR_VIEW")
    c4 = sh.kv("Lowest residential share – exterior views", '=IF(COUNT(I%d:I%d)=0,"",MIN(I%d:I%d))' % (f2, l2, f2, l2), "calc", FMT_PCT)
    add_name("RHW4_Min", sh.title, c4)
    result(sh, "RHW_3", pts="=" + ladder_pts(c3, "LAD_RHW3_T", "LAD_RHW3_P"), maxpts=4,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=INDEX(LAD_RHW3_T,2),"Compliant","Not compliant"))' % (c3, c3), heading="4. Result – RHW CR3")
    result(sh, "RHW_4", pts="=" + ladder_pts(c4, "LAD_RHW4_T", "LAD_RHW4_P"), maxpts=2,
           stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=INDEX(LAD_RHW4_T,2),"Compliant","Not compliant"))' % (c4, c4), heading="5. Result – RHW CR4")
    docs(sh, [
        ("CR3: conceptual site / master plan; floor plans with door and window schedule showing the cross-ventilation path for each typical dwelling unit", "Both"),
        ("CR3: calculation of cross-ventilated regularly occupied spaces for each typical dwelling unit (Room Register)", "Both"),
        ("CR3: long-shot photographs showing door and window sizes", "Certification"),
        ("CR4: drawing showing connectivity between interior and outdoor spaces; calculation per typical dwelling unit", "Both"),
        ("CR4: photographs of exterior views; sections of interiors with furniture, ceiling sections and glazing level", "Certification"),
    ], "6. Documents to submit")
    return sh


def rhw_mr3():
    sh = new_credit("RHW MR3", "RHW Mandatory Requirement 3 – No Smoking Policy",
                    "Required. Mark each measure Yes / No / N/A.", "RHW")
    requirement(sh, [
        "Smoking is prohibited in the common areas of the building(s) and campus. [Base]",
    ])
    sh.section("2. Checklist")
    f, l = yn(sh, ["Declaration letter from owner / developer that smoking will be prohibited in common areas", "Narrative on how the policy will be communicated (signage, brochures, home user guidelines)",
                   "Copy of the 'no smoking policy'", "Certification stage: photographs of no-smoking signage installed in the project"], "Measure")
    result(sh, "RHW_MR3", stat=all_yes(rng(sh, f, l)), mr=all_yes(rng(sh, f, l)), heading="3. Result")
    docs(sh, [
        ("Declaration letter from owner / developer", "Precert"),
        ("Narrative on communication strategy; copy of the no-smoking policy", "Both"),
        ("Photographs of no-smoking signage", "Certification"),
    ], "4. Documents to submit")
    return sh


def rhw5():
    sh = new_credit("RHW CR5", "RHW Credit 5 – Low-VOC Materials, Paints and Adhesives (2 points)",
                    "Paints and coatings 1 point; adhesives and sealants 1 point. Limits are in g/L less water.", "RHW")
    requirement(sh, [
        "Paints and coatings with low or no VOC for 100% of interior wall and ceiling surface area = 1 point. [1st Addendum 2021]",
        "Adhesives and sealants used inside within the VOC limits = 1 point. Limits (g/L less water): non-flat paint 150; flat paint 50; anti-corrosive 250; varnish 350; glazing adhesive 100; tile adhesive 65; wood adhesive 30; wood flooring adhesive 100. [1st Addendum 2021]",
        "GreenPro or other eco-label certified paints, coatings, adhesives and sealants are accepted as an alternative. A VOC budget (litre-weighted average by type) can be used where small quantities do not comply. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    sh.sub("2.1 Products used")
    sh.header(["Product (make and model)", "Type", "Quantity applied (L)", "VOC content (g/L less water)", "Limit (g/L)", "Group", "Within limit?"])
    f = sh.r
    for i in range(30):
        r = sh.r
        sh.cell("B%d" % r, None, "in")
        sh.cell("C%d" % r, None, "in")
        sh.cell("D%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("E%d" % r, None, "in", FMT_NUM, align="center")
        sh.cell("F%d" % r, '=IF(C%d="","",IFERROR(INDEX(VOC_LIMIT,MATCH(C%d,VOC_TYPE,0)),""))' % (r, r), "calc", FMT_INT, align="center")
        sh.cell("G%d" % r, '=IF(C%d="","",IFERROR(INDEX(VOC_GROUP,MATCH(C%d,VOC_TYPE,0)),""))' % (r, r), "calc", align="center")
        sh.cell("H%d" % r, '=IF(AND(ISNUMBER(E%d),ISNUMBER(F%d)),IF(E%d<=F%d,"Yes","No"),"")' % (r, r, r, r), "calc", align="center")
        sh.r += 1
    l = sh.r - 1
    sh.dv_list("C%d:C%d" % (f, l), "L_VOCType")
    sh.blank()
    sh.sub("2.2 Litre-weighted VOC by type")
    sh.header(["Type", "Group", "Limit (g/L)", "Litres applied", "Weighted VOC (g/L)", "Within limit?"])
    f2 = sh.r
    for k in range(1, 9):
        r = sh.r
        sh.cell("B%d" % r, "=INDEX(VOC_TYPE,%d)" % k, "calc")
        sh.cell("C%d" % r, "=INDEX(VOC_GROUP,%d)" % k, "calc", align="center")
        sh.cell("D%d" % r, "=INDEX(VOC_LIMIT,%d)" % k, "calc", FMT_INT, align="center")
        sh.cell("E%d" % r, '=SUMIFS($D$%d:$D$%d,$C$%d:$C$%d,B%d)' % (f, l, f, l, r), "calc", FMT_NUM, align="center")
        sh.cell("F%d" % r, '=IF(E%d>0,SUMPRODUCT(($C$%d:$C$%d=B%d)*$D$%d:$D$%d*$E$%d:$E$%d)/E%d,"")' % (r, f, l, r, f, l, f, l, r), "calc", FMT_NUM, align="center")
        sh.cell("G%d" % r, '=IF(ISNUMBER(F%d),IF(F%d<=D%d,"Yes","No"),"")' % (r, r, r), "calc", align="center")
        sh.r += 1
    l2 = sh.r - 1
    sh.blank()
    sh.sub("2.3 Paints and coatings")
    ta = sh.kv("Total interior wall and ceiling paintable area (m2)", None, "in", FMT_AREA, key="rhw5_total")
    ca = sh.kv("Area covered with low / no-VOC paints and coatings (m2)", None, "in", FMT_AREA, key="rhw5_comp")
    pc = sh.kv("Share of area compliant", '=IF(N(%s)>0,%s/%s,"")' % (ta, ca, ta), "calc", FMT_PCT)
    el = sh.kv("All paints and coatings are GreenPro / eco-label certified?", None, "in", dv="L_YesNoNA", key="rhw5_eco_paint")
    pf = sh.kv("Paint types over their limit (litre-weighted)", '=COUNTIF(G%d:G%d,"No")' % (f2, f2 + 3), "calc", FMT_INT)
    pu = sh.kv("Paint types used", '=COUNT(F%d:F%d)' % (f2, f2 + 3), "calc", FMT_INT)
    p1 = sh.kv("Paint point", '=IF(%s="Yes",1,IF(AND(ISNUMBER(%s),%s>=GV_RHW5_PAINT,%s>0,%s=0),1,0))' % (el, pc, pc, pu, pf), "calc", "0")
    sh.blank()
    sh.sub("2.4 Adhesives and sealants")
    ea = sh.kv("All adhesives and sealants are GreenPro / eco-label certified?", None, "in", dv="L_YesNoNA", key="rhw5_eco_adh")
    af = sh.kv("Adhesive types over their limit (litre-weighted)", '=COUNTIF(G%d:G%d,"No")' % (f2 + 4, l2), "calc", FMT_INT)
    au = sh.kv("Adhesive types used", '=COUNT(F%d:F%d)' % (f2 + 4, l2), "calc", FMT_INT)
    p2 = sh.kv("Adhesive point", '=IF(%s="Yes",1,IF(AND(%s>0,%s=0),1,0))' % (ea, au, af), "calc", "0")
    result(sh, "RHW_5", pts="=%s+%s" % (p1, p2), maxpts=2,
           stat='=IF(AND(%s=0,%s=0,%s<>"Yes",%s<>"Yes"),"Enter data",IF(%s+%s>0,"Compliant","Not compliant"))' % (pu, au, el, ea, p1, p2), heading="3. Result")
    docs(sh, [
        ("List of proposed low / no-VOC materials (make and model) for interiors", "Both"),
        ("Manufacturer cut-sheets / brochures / MSDS showing VOC content in g/L less water; eco-label certificates", "Both"),
        ("Purchase invoices", "Certification"),
    ], "4. Documents to submit")
    return sh


def rhw6():
    sh = new_credit("RHW CR6", "RHW Credit 6 – Facility for Physical Wellbeing (2 points)",
                    "Capacity of wellbeing facilities as a share of building occupants at any point in the day.", "RHW")
    requirement(sh, [
        "Facilities such as gymnasium, aerobics, yoga, meditation, swimming pool or indoor / outdoor games catering to at least 2.5% of building occupants at any time. At least 2.5% = 1 point, at least 5% = 2 points. [Base]",
    ])
    sh.section("2. Inputs and calculation")
    sh.header(["Facility", "Persons accommodated at one time"])
    f = sh.r
    for lab in ["Gymnasium", "Aerobics / yoga", "Meditation", "Swimming pool", "Indoor games", "Outdoor games / courts", "Jogging / walking track", "Other"]:
        r = sh.r
        sh.cell("B%d" % r, lab, "in")
        sh.cell("C%d" % r, None, "in", FMT_INT, align="center")
        sh.r += 1
    l = sh.r - 1
    cap = sh.kv("Total persons accommodated", "=SUM(C%d:C%d)" % (f, l), "calc", FMT_INT)
    oc = sh.kv("Building occupants", "=Occ_Total", "calc", FMT_INT)
    pc = sh.kv("Share of occupants catered", '=IF(N(%s)>0,%s/%s,"")' % (oc, cap, oc), "calc", FMT_PCT, name="RHW6_Pct")
    pts = '=IF(ISNUMBER(%s),IF(%s>=GV_RHW6_2,2,IF(%s>=GV_RHW6_1,1,0)),0)' % (pc, pc, pc)
    result(sh, "RHW_6", pts=pts, maxpts=2, stat='=IF(NOT(ISNUMBER(%s)),"Enter data",IF(%s>=GV_RHW6_1,"Compliant","Not compliant"))' % (pc, pc), heading="3. Result")
    docs(sh, [
        ("Narrative on the indoor and outdoor activities proposed", "Both"),
        ("Calculation of facilities against the number of occupants", "Both"),
        ("Conceptual site / master plan showing all outdoor activities and the club house", "Both"),
        ("Photographs of the facilities", "Certification"),
    ], "4. Documents to submit")
    return sh
