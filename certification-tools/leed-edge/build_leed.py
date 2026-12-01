"""Build the LEED v4.1 documentation workbooks (BD+C New Construction, O+M Existing Buildings) and their narrative content.

Same layout as the IGBC calculation workbooks, so the IGBC Evidence Desk reads them unchanged: Scorecard with
DT_TAB links, Document Tracker (header 'Credit tab' in column B), Project Inputs, one sheet per category with
labelled input cells (column C, unlocked), Name Index, and defined names SC_ID / SC_TARGET / Proj_Name / Site_Area.
Points are entered from LEED Online, the energy model or Arc; no threshold table is assumed.
"""
import json, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, Protection
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import leed_data as L

F = "Times New Roman"
GREEN, LIGHT, INPUT, HEAD = "1F7A4D", "DCEFE3", "FFF7D6", "EAF4EE"
THIN = Side(style="thin", color="B7C9BD")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
STATUSES = "Not started,Requested,Received – under review,Ready,Submitted,Not applicable"
CR_STATUS = "Not started,In progress,Ready,Submitted,Achieved,Under review by GBCI,Denied"


def font(ws, cell, size=11, bold=False, color="000000", italic=False):
    ws[cell].font = Font(name=F, size=size, bold=bold, color=color, italic=italic)


def name(wb, nm, sheet, ref):
    wb.defined_names[nm] = DefinedName(nm, attr_text="'%s'!%s" % (sheet, ref))


def style_row(ws, r, c1, c2, fill=None, bold=False):
    for c in range(c1, c2 + 1):
        cell = ws.cell(r, c)
        cell.font = Font(name=F, size=11, bold=bold)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.border = BOX
        if fill:
            cell.fill = PatternFill("solid", fgColor=fill)


def inp(cell):
    cell.protection = Protection(locked=False)
    cell.fill = PatternFill("solid", fgColor=INPUT)
    cell.border = BOX
    cell.font = Font(name=F, size=11, color="1D4ED8")


def build(key, title, cats, levels, stage_opts, stage_map, out_dir):
    wb = Workbook()
    labels = []  # (name, label, sheet)
    ws = wb.active
    ws.title = "README"
    ws["B2"] = "%s – Documentation Workbook" % title
    font(ws, "B2", 16, True, GREEN)
    rows = ["What this workbook is: the credit scorecard, the inputs and figures each narrative quotes, and the document tracker for every prerequisite and credit.",
            "Points come from LEED Online, the energy model or Arc. Enter them on the Scorecard; no threshold table is built in, so nothing is assumed.",
            "Yellow cells are inputs. Everything else is calculated or fixed. Sheets are protected without a password (Review → Unprotect) so you can adapt them.",
            "Credit list and maximum points follow the USGBC scorecard: %s." % ("LEED v4.1 BD+C checklist (updated 4.26), New Construction" if key == "leed_bdc" else "LEED v4.1 O+M scorecard (190213), Existing Buildings"),
            "Document lists are the usual LEED Online submittals written as a checklist; check them against the current form and addenda before submission.",
            "Works with the IGBC Evidence Desk: it fills the Document Tracker, the inputs and the grids from your project folder, pending your review."]
    for i, t in enumerate(rows):
        ws.cell(4 + i, 2, "• " + t).font = Font(name=F, size=12)
        ws.cell(4 + i, 2).alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["B"].width = 130

    # ---------- Project Inputs ----------
    pi = wb.create_sheet("Project Inputs")
    pi["B2"] = "Project Inputs"
    font(pi, "B2", 16, True, GREEN)
    fields = [("Project name", "Proj_Name", None), ("LEED project ID", "Proj_ID", None), ("City / country", "Proj_City", None),
              ("Review stage", "Proj_Stage", stage_opts), ("Building type / space use", "Proj_Type", None), ("Total site area (m2)", "Site_Area", None),
              ("Gross floor area (m2)", "GFA", None), ("Regular building occupants (FTE)", "FTE", None), ("Peak visitors per day", "Visitors", None),
              ("Owner / developer", "Proj_Owner", None), ("LEED consultant / AP", "Proj_AP", None)]
    for i, (lab, nm, opts) in enumerate(fields):
        r = 5 + i
        pi.cell(r, 2, lab)
        style_row(pi, r, 2, 2)
        inp(pi.cell(r, 3))
        name(wb, nm, "Project Inputs", "$C$%d" % r)
        labels.append((nm, lab, "Project Inputs"))
        if opts:
            dv = DataValidation(type="list", formula1='"%s"' % ",".join(opts), allow_blank=True)
            pi.add_data_validation(dv)
            dv.add(pi.cell(r, 3))
            pi.cell(r, 3).value = opts[0]
    pi.column_dimensions["B"].width = 42
    pi.column_dimensions["C"].width = 40
    pi.protection.sheet = True

    # ---------- category sheets ----------
    calc_rows = {}
    for cat, code, credits in cats:
        cs = wb.create_sheet(code)
        cs["B2"] = "%s – %s" % (code, cat)
        font(cs, "B2", 16, True, GREEN)
        cs["B3"] = "Yellow cells are inputs. Figures here are quoted in the narratives; points are entered on the Scorecard."
        font(cs, "B3", 11, italic=True, color="5F6F67")
        r = 5
        for cid, cname, pts, stage, docs, inputs in credits:
            cs.cell(r, 2, "%s  %s" % (cid, cname))
            cs.cell(r, 3, "Prerequisite" if pts == "Required" else "Up to %s point(s)" % pts)
            style_row(cs, r, 2, 4, LIGHT, True)
            r += 1
            for lab, unit, nm in inputs:
                cs.cell(r, 2, lab)
                style_row(cs, r, 2, 2)
                inp(cs.cell(r, 3))
                cs.cell(r, 4, unit)
                cs.cell(r, 4).font = Font(name=F, size=10, color="5F6F67")
                if nm:
                    name(wb, nm, code, "$C$%d" % r)
                    labels.append((nm, lab, code))
                r += 1
            # calculations that need no threshold table
            pre = CALCS.get((key, cid), []) if cid not in ("SS c3", "WE p2") else []
            post = CALCS.get((key, cid), []) if cid in ("SS c3", "WE p2") else []
            calc = pre + {"WE p2": [("Indoor water use reduction against the baseline", "=IF(N(WE_InBase)>0,1-N(WE_InDesign)/WE_InBase,\"\")", "WE_InPct", "0.0%")],
                    "EA p2": [("Energy cost reduction against the baseline", "=IF(N(EA_BaseCost)>0,1-N(EA_PropCost)/EA_BaseCost,\"\")", "EA_CostPct", "0.0%"),
                              ("GHG reduction against the baseline", "=IF(N(EA_BaseGHG)>0,1-N(EA_PropGHG)/EA_BaseGHG,\"\")", "EA_GHGPct", "0.0%")],
                    "MR c5": [("Diversion rate", "=IF(N(MR5_Total)>0,N(MR5_Diverted)/MR5_Total,\"\")", "MR5_Pct", "0.0%")],
                    "SS c3": [("Outdoor space as share of site area", "=IF(N(Site_Area)>0,N(SS3_Open)/Site_Area,\"\")", "SS3_Pct", "0.0%"),
                              ("Vegetated share of outdoor space", "=IF(N(SS3_Open)>0,N(SS3_Veg)/SS3_Open,\"\")", "SS3_VegPct", "0.0%")]}.get(cid if key == "leed_bdc" else "-", []) + post
            for lab, fml, nm, fmt in calc:
                if nm.startswith("CALC_"):
                    lab = lab + "  (points from the official table)"
                cs.cell(r, 2, lab)
                style_row(cs, r, 2, 3)
                cs.cell(r, 3, fml).number_format = fmt
                name(wb, nm, code, "$C$%d" % r)
                labels.append((nm, lab, code))
                r += 1
            cs.cell(r, 2, "Strategy notes for the narrative")
            style_row(cs, r, 2, 2)
            inp(cs.cell(r, 3))
            nm = "NOTE_" + cid.replace(" ", "_")
            name(wb, nm, code, "$C$%d" % r)
            labels.append((nm, "%s strategy notes" % cid, code))
            r += 2
        # grids the Evidence Desk fills from the folder
        grids = []
        if code == "WE" and key == "leed_bdc":
            grids.append(("Plumbing fixtures (for the Indoor Water Use calculator)", ["Make and model", "Fixture category", "Quantity", "Cutsheet flow (gpf / gpm or L)", "Cutsheet test pressure", "Baseline flow (same unit)", "Below baseline?"],
                          ["Water closet,Urinal,Lavatory faucet (public),Lavatory faucet (private),Kitchen faucet,Showerhead,Other"], 40))
        if code == "EQ" and key == "leed_bdc":
            grids.append(("Low-emitting products", ["Product (make and model)", "Product type", "VOC (g/L, less water)", "Emissions test / certificate", "Compliant?"], ["Paint / coating,Adhesive / sealant,Flooring,Composite wood,Ceiling / wall panel,Insulation,Furniture"], 60))
        if code == "MR" and key == "leed_bdc":
            grids.append(("Products with EPDs, sourcing or ingredient reporting", ["Product (make and model)", "Category", "Certification", "Certificate no. / validity", "Cost (local currency)", "Counts toward"], ["Structure,Envelope,Interior,MEP,Site"], 60))
        if code == "EA":
            grids.append(("HVAC&R equipment and refrigerants", ["Equipment / system", "Refrigerant", "GWP", "ODP", "Charge (kg)", "Notes"], None, 30))
        for gtitle, hdrs, opts, n in grids:
            cs.cell(r, 2, gtitle)
            font(cs, "B%d" % r, 13, True)
            r += 1
            for j, h in enumerate(hdrs):
                cs.cell(r, 2 + j, h)
            style_row(cs, r, 2, 1 + len(hdrs), HEAD, True)
            hr = r
            for k in range(1, n + 1):
                for j in range(len(hdrs)):
                    c = cs.cell(hr + k, 2 + j)
                    if hdrs[j] == "Below baseline?":
                        c.value = '=IF(OR(E{0}="",G{0}=""),"",IF(E{0}<=G{0},"Yes","No"))'.format(hr + k)
                        c.border = BOX
                    else:
                        inp(c)
            if opts:
                dv = DataValidation(type="list", formula1='"%s"' % opts[0], allow_blank=True)
                cs.add_data_validation(dv)
                dv.add("C%d:C%d" % (hr + 1, hr + n))
            r = hr + n + 2
        for col, w in zip("BCDEFGH", (52, 30, 16, 22, 22, 22, 14)):
            cs.column_dimensions[col].width = w
        cs.protection.sheet = True

    # ---------- Document Tracker ----------
    dt = wb.create_sheet("Document Tracker", 1)
    dt["B1"] = "Document Tracker – every document for every prerequisite and credit"
    font(dt, "B1", 16, True, GREEN)
    dt["B2"] = "Update status, owner, due date and file reference. The Evidence Desk fills Status and File reference from your project folder."
    font(dt, "B2", 11, italic=True)
    hdr = 10
    for j, h in enumerate(["Credit tab", "Document", "Stage", "Needed now?", "Status", "Responsible", "Due date", "File name / reference", "Remarks", "Overdue?"]):
        dt.cell(hdr, 2 + j, h)
    style_row(dt, hdr, 2, 11, HEAD, True)
    r = hdr + 1
    for cat, code, credits in cats:
        for cid, cname, pts, stage, docs, inputs in credits:
            for d in docs:
                dt.cell(r, 2, code)
                dt.cell(r, 3, "%s %s: %s" % (cid, cname, d))
                dt.cell(r, 4, stage_map[stage])
                dt.cell(r, 5, stage_map["_now"].format(r=r))
                dt.cell(r, 6, "Not started")
                dt.cell(r, 11, '=IF(OR(H{0}="",F{0}="Ready",F{0}="Submitted",F{0}="Not applicable"),"",IF(H{0}<TODAY(),"Overdue",""))'.format(r))
                style_row(dt, r, 2, 11)
                for c in (6, 7, 8, 9, 10):
                    inp(dt.cell(r, c))
                dt.cell(r, 8).number_format = "dd-mmm-yyyy"
                r += 1
    last = r - 1
    dv = DataValidation(type="list", formula1='"%s"' % STATUSES, allow_blank=True)
    dt.add_data_validation(dv)
    dv.add("F%d:F%d" % (hdr + 1, last))
    for nm, col in (("DT_TAB", "B"), ("DT_DOC", "C"), ("DT_NOW", "E"), ("DT_STAT", "F")):
        name(wb, nm, "Document Tracker", "$%s$%d:$%s$%d" % (col, hdr + 1, col, last))
    summ = [("Review stage", "=Proj_Stage"), ("Documents needed now", '=COUNTIF(DT_NOW,"Yes")'),
            ("Of which ready or submitted", '=COUNTIFS(DT_NOW,"Yes",DT_STAT,"Ready")+COUNTIFS(DT_NOW,"Yes",DT_STAT,"Submitted")'),
            ("Not applicable", '=COUNTIFS(DT_NOW,"Yes",DT_STAT,"Not applicable")'),
            ("Documentation progress", '=IF(C5-C7>0,C6/(C5-C7),"")')]
    for i, (a, b) in enumerate(summ):
        dt.cell(4 + i, 2, a)
        dt.cell(4 + i, 3, b)
        style_row(dt, 4 + i, 2, 3)
    dt["C8"].number_format = "0%"
    dt.conditional_formatting.add("K%d:K%d" % (hdr + 1, last), FormulaRule(formula=['K%d="Overdue"' % (hdr + 1)], fill=PatternFill("solid", fgColor="FDECEA")))
    for col, w in zip("BCDEFGHIJK", (10, 80, 14, 11, 22, 16, 13, 34, 26, 10)):
        dt.column_dimensions[col].width = w
    dt.freeze_panes = "B%d" % (hdr + 1)
    dt.protection.sheet = True

    # ---------- Scorecard ----------
    sc = wb.create_sheet("Scorecard", 1)
    sc["B1"] = "Scorecard and Credit Tracker – %s" % title
    font(sc, "B1", 16, True, GREEN)
    sc["B2"] = "Target each credit Yes / Maybe / No and enter the points from LEED Online, the energy model or Arc. Credits targeted No are left out of the narratives."
    font(sc, "B2", 11, italic=True)
    sc["B4"], sc["C4"] = "Project", "=Proj_Name"
    sc["B5"], sc["C5"] = "Review stage", "=Proj_Stage"
    hdr = 8
    heads = ["ID", "Credit", "Max points", "Stage", "Target", "Points targeted", "Status", "Responsible", "Documents ready", "Notes / next action", "Calculated by workbook", "Check"]
    for j, h in enumerate(heads):
        sc.cell(hdr, 2 + j, h)
    style_row(sc, hdr, 2, 13, HEAD, True)
    r = hdr + 1
    cat_rows = []
    first = r
    dvt = DataValidation(type="list", formula1='"Yes,Maybe,No"', allow_blank=True)
    dvs = DataValidation(type="list", formula1='"%s"' % CR_STATUS, allow_blank=True)
    sc.add_data_validation(dvt)
    sc.add_data_validation(dvs)
    caps = {"leed_bdc": {"IP": 1, "LT": 16, "SS": 10, "WE": 11, "EA": 33, "MR": 13, "EQ": 16, "IN": 10},
            "leed_om": {"LT": 14, "SS": 4, "WE": 15, "EA": 35, "MR": 9, "EQ": 22, "IN": 1}}[key]
    for cat, code, credits in cats:
        sc.cell(r, 2, "%s (maximum %d)" % (cat, caps[code]))
        style_row(sc, r, 2, 11, LIGHT, True)
        sc.merge_cells(start_row=r, start_column=2, end_row=r, end_column=6)
        cr = r
        r += 1
        start = r
        for cid, cname, pts, stage, docs, inputs in credits:
            sc.cell(r, 2, cid)
            sc.cell(r, 3, cname)
            sc.cell(r, 4, pts)
            sc.cell(r, 5, stage_map[stage])
            sc.cell(r, 6, "Yes")
            sc.cell(r, 8, "Not started")
            sc.cell(r, 10, '=IFERROR(IF(COUNTIFS(DT_TAB,"{0}",DT_DOC,"{1}*")=0,"",(COUNTIFS(DT_TAB,"{0}",DT_DOC,"{1}*",DT_STAT,"Ready")+COUNTIFS(DT_TAB,"{0}",DT_DOC,"{1}*",DT_STAT,"Submitted"))/COUNTIFS(DT_TAB,"{0}",DT_DOC,"{1}*")),"")'.format(code, cid))
            sc.cell(r, 10).number_format = "0%"
            style_row(sc, r, 2, 11)
            for c in (6, 7, 8, 9, 11):
                inp(sc.cell(r, c))
            if pts == "Required":
                sc.cell(r, 7).value = None
                sc.cell(r, 7).protection = Protection(locked=True)
                sc.cell(r, 7).fill = PatternFill(fill_type=None)
            else:
                dv = DataValidation(type="whole", operator="between", formula1="0", formula2=str(pts), allow_blank=True,
                                    error="Enter whole points between 0 and %d" % pts, showErrorMessage=True)
                sc.add_data_validation(dv)
                dv.add(sc.cell(r, 7))
            dvt.add(sc.cell(r, 6))
            dvs.add(sc.cell(r, 8))
            sid = cid.replace(" ", "_")
            if ("CALC_" + sid) in CALC_NAMES[key]:
                sc.cell(r, 12, "=CALC_%s" % sid)
                sc.cell(r, 13, '=IF(OR(L{0}="",G{0}=""),"",IF(G{0}>L{0},"Targeted above calculated",IF(G{0}<L{0},"Calculated above targeted","OK")))'.format(r))
            elif pts == "Required" and ("CHK_" + sid) in CALC_NAMES[key]:
                sc.cell(r, 12, "=CHK_%s" % sid)
            style_row(sc, r, 12, 13)
            name(wb, "PT_" + sid, "Scorecard", "$G$%d" % r)
            name(wb, "ST_" + sid, "Scorecard", "$H$%d" % r)
            labels.append(("PT_" + sid, "Points targeted for %s %s" % (cid, cname), "Scorecard"))
            labels.append(("ST_" + sid, "Status of %s %s" % (cid, cname), "Scorecard"))
            r += 1
        sc.cell(cr, 7, '=MIN(%d,SUMIFS(G%d:G%d,F%d:F%d,"Yes"))' % (caps[code], start, r - 1, start, r - 1))
        sc.cell(cr, 7).font = Font(name=F, bold=True)
        cat_rows.append(cr)
    last = r - 1
    name(wb, "SC_ID", "Scorecard", "$B$%d:$B$%d" % (first, last))
    name(wb, "SC_TARGET", "Scorecard", "$F$%d:$F$%d" % (first, last))
    r += 1
    sc.cell(r, 2, "Total points targeted (Yes)")
    sc.cell(r, 7, "=" + "+".join("G%d" % c for c in cat_rows))
    name(wb, "Total_Points", "Scorecard", "$G$%d" % r)
    tp = r
    r += 1
    sc.cell(r, 2, "Certification level")
    lv = sorted(levels, reverse=True)
    expr = '"Not certified"'
    for pts_, lab in reversed(lv):
        expr = 'IF(G%d>=%d,"%s",%s)' % (tp, pts_, lab, expr)
    sc.cell(r, 7, "=" + expr)
    name(wb, "Cert_Level", "Scorecard", "$G$%d" % r)
    for rr in (tp, r):
        style_row(sc, rr, 2, 11, LIGHT, True)
    r += 1
    sc.cell(r, 2, "Prerequisites not yet Ready / Achieved")
    sc.cell(r, 7, '=SUMPRODUCT((D%d:D%d="Required")*(H%d:H%d<>"Ready")*(H%d:H%d<>"Achieved")*(H%d:H%d<>"Submitted"))' % ((first, last) * 4))
    name(wb, "Prereq_Open", "Scorecard", "$G$%d" % r)
    style_row(sc, r, 2, 11, LIGHT, True)
    labels += [("Total_Points", "Total points targeted", "Scorecard"), ("Cert_Level", "Certification level", "Scorecard"), ("Prereq_Open", "Prerequisites still open", "Scorecard")]
    for col, w in zip("BCDEFGHIJKLM", (10, 46, 11, 13, 10, 12, 22, 16, 12, 36, 14, 24)):
        sc.column_dimensions[col].width = w
    # official points tables, for reference
    pt = wb.create_sheet("Points Tables")
    pt["B1"] = "Points tables built into the workbook"
    font(pt, "B1", 14, True, GREEN)
    pt["B2"] = "Copied from %s. The formulas on the category sheets use exactly these values." % SOURCE[key]
    font(pt, "B2", 11, italic=True)
    rr = 4
    for ttl, ths, pts_, unit in TABLES[key]:
        pt.cell(rr, 2, ttl)
        font(pt, "B%d" % rr, 12, True)
        rr += 1
        pt.cell(rr, 2, "Minimum (%s)" % unit)
        pt.cell(rr, 3, "Points")
        style_row(pt, rr, 2, 3, HEAD, True)
        for t, p_ in zip(ths, pts_):
            rr += 1
            pt.cell(rr, 2, ("{:.0%}".format(t) if unit == "%" else t))
            pt.cell(rr, 3, p_)
            style_row(pt, rr, 2, 3)
        rr += 2
    pt.column_dimensions["B"].width = 60
    pt.column_dimensions["C"].width = 12
    pt.protection.sheet = True
    sc.freeze_panes = "B%d" % (hdr + 1)
    sc.protection.sheet = True

    # ---------- Name Index ----------
    ni = wb.create_sheet("Name Index")
    ni["B1"] = "Name Index – named cells used by formulas and narratives"
    font(ni, "B1", 14, True, GREEN)
    ni["B2"] = "Generated list; do not edit."
    for j, h in enumerate(["Name", "Label", "Sheet"]):
        ni.cell(4, 2 + j, h)
    style_row(ni, 4, 2, 4, HEAD, True)
    for i, (nm, lab, sh) in enumerate(sorted(labels)):
        ni.cell(5 + i, 2, nm)
        ni.cell(5 + i, 3, lab)
        ni.cell(5 + i, 4, sh)
        style_row(ni, 5 + i, 2, 4)
    ni.column_dimensions["B"].width = 18
    ni.column_dimensions["C"].width = 70
    ni.column_dimensions["D"].width = 18
    ni.protection.sheet = True
    for s in wb.worksheets:
        s.sheet_view.showGridLines = False
    fn = os.path.join(out_dir, "%s_Documentation_Workbook.xlsx" % title.replace(" ", "_").replace(":", "").replace("+", "").replace("/", "_"))
    wb.save(fn)
    return fn


def lk(x, ths, pts):
    """Points from an official table: below the first threshold = 0, otherwise the highest step reached."""
    return "IF(N(%s)<%s,0,LOOKUP(N(%s),{%s},{%s}))" % (x, ths[0], x, ",".join(str(t) for t in ths), ",".join(str(p) for p in pts))


SOURCE = {"leed_bdc": "LEED v4.1 BD+C Rating System (USGBC, February 2025), New Construction columns",
          "leed_om": "LEED v4.1 O+M Guide (USGBC, February 2024), Existing Buildings"}
T_WE_IN = ([0.25, 0.30, 0.35, 0.40, 0.45, 0.50], [1, 2, 3, 4, 5, 6])
T_WE_OUT = ([0.5, 1.0], [1, 2])
T_OEP_COST = ([0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45], list(range(1, 10)))
T_OEP_GHG = ([0.05, 0.10, 0.16, 0.24, 0.32, 0.40, 0.50, 0.65, 0.80], list(range(1, 10)))
T_RE1 = ([0.02, 0.05, 0.10, 0.15, 0.20], [1, 2, 3, 4, 5])
T_RE2 = ([0.10, 0.20, 0.30, 0.40, 0.50], [1, 2, 3, 4, 5])
T_RE3 = ([0.35, 0.70, 1.0], [1, 2, 3])
T_SDA = ([0.40, 0.55, 0.75], [1, 2, 3])
T_RAIN = ([80, 85, 90], [1, 2, 3])
T_OM_LT = ([40, 47, 54, 61, 68, 75, 83, 90, 97], list(range(6, 15)))
T_OM_WE = ([40, 44, 50, 57, 64, 70, 77, 84, 90, 97], list(range(6, 16)))
T_OM_EA = ([40, 41, 44, 47, 50, 54, 57, 60, 63, 66, 69, 72, 75, 78, 81, 84, 87, 90, 93, 96, 99], list(range(13, 34)))
T_OM_MR = ([40, 44, 57, 69, 82, 94], [3, 4, 5, 6, 7, 8])
T_OM_EQ = ([40, 43, 48, 53, 58, 63, 68, 73, 78, 83, 88, 93, 98], list(range(8, 21)))
TABLES = {"leed_bdc": [("WE Credit Indoor Water Use Reduction – percentage reduction", T_WE_IN[0], T_WE_IN[1], "%"),
                       ("WE Credit Outdoor Water Use Reduction – reduction in irrigation water", T_WE_OUT[0], T_WE_OUT[1], "%"),
                       ("EA Credit Optimize Energy Performance, Option 1 – cost metric, percent PCI below PCIt", T_OEP_COST[0], T_OEP_COST[1], "%"),
                       ("EA Credit Optimize Energy Performance, Option 1 – GHG metric, percent PCI below PCIt", T_OEP_GHG[0], T_OEP_GHG[1], "%"),
                       ("EA Credit Renewable Energy – Tier 1 (points from each tier are added, up to 5)", T_RE1[0], T_RE1[1], "%"),
                       ("EA Credit Renewable Energy – Tier 2", T_RE2[0], T_RE2[1], "%"),
                       ("EA Credit Renewable Energy – Tier 3", T_RE3[0], T_RE3[1], "%"),
                       ("EQ Credit Daylight, Option 1 – average sDA300/50%", T_SDA[0], T_SDA[1], "%"),
                       ("SS Credit Rainwater Management, Option 1 – percentile of rainfall events (all projects)", T_RAIN[0], T_RAIN[1], "percentile")],
          "leed_om": [("LT Prerequisite Transportation Performance – score", T_OM_LT[0], T_OM_LT[1], "score"),
                      ("WE Prerequisite Water Performance – score", T_OM_WE[0], T_OM_WE[1], "score"),
                      ("EA Prerequisite Energy Performance – energy performance score", T_OM_EA[0], T_OM_EA[1], "score"),
                      ("MR Prerequisite Waste Performance – score", T_OM_MR[0], T_OM_MR[1], "score"),
                      ("EQ Prerequisite Indoor Environmental Quality Performance – human experience score", T_OM_EQ[0], T_OM_EQ[1], "score")]}
CALCS = {
    ("leed_bdc", "WE p2"): [("Prerequisite: at least 20% below the baseline?", '=IF(WE_InPct="","",IF(WE_InPct>=0.2,"Met","Not met"))', "CHK_WE_p2", "@"),
                            ("WE Credit Indoor Water Use Reduction", "=IF(WE_InPct=\"\",\"\"," + lk("WE_InPct", *T_WE_IN) + ")", "CALC_WE_c2", "0")],
    ("leed_bdc", "WE p1"): [("WE Credit Outdoor Water Use Reduction", "=IF(WE_OutPct=\"\",\"\"," + lk("WE_OutPct", *T_WE_OUT) + ")", "CALC_WE_c1", "0")],
    ("leed_bdc", "WE c4"): [("WE Credit Water Metering (two or more subsystems)", '=IF(WE4_Meters="","",IF(N(WE4_Meters)>=2,1,0))', "CALC_WE_c4", "0")],
    ("leed_bdc", "EA p2"): [("Prerequisite: PCI at or below PCIt?", '=IF(EA_CostImp="","",IF(N(EA_CostImp)>=0,"Met","Not met"))', "CHK_EA_p2", "@"),
                            ("EA Credit Optimize Energy Performance (cost points + GHG points)", "=IF(AND(EA_CostImp=\"\",EA_GHGImp=\"\"),\"\"," + lk("EA_CostImp", *T_OEP_COST) + "+" + lk("EA_GHGImp", *T_OEP_GHG) + ")", "CALC_EA_c2", "0")],
    ("leed_bdc", "EA c5"): [("EA Credit Renewable Energy (tiers added, up to 5)", "=IF(AND(EA5_T1=\"\",EA5_T2=\"\",EA5_T3=\"\"),\"\",MIN(5," + lk("EA5_T1", *T_RE1) + "+" + lk("EA5_T2", *T_RE2) + "+" + lk("EA5_T3", *T_RE3) + "))", "CALC_EA_c5", "0")],
    ("leed_bdc", "MR c5"): [("Option 2: new-construction waste per floor area (kg/m2)", '=IF(OR(MR5_NewWaste="",N(GFA)=0),"",MR5_NewWaste*1000/GFA)', "MR5_KgM2", "0.0"),
                            ("MR Credit C&D Waste Management (Option 1: 50% diverted = 1; Option 2: under 50 kg/m2 with 50% demolition diverted = 2; up to 2)",
                             '=IF(AND(MR5_Total="",MR5_NewWaste=""),"",MIN(2,IF(N(MR5_Total)>0,IF(N(MR5_Diverted)/MR5_Total>=0.5,1,0),0)+IF(AND(MR5_KgM2<>"",N(MR5_KgM2)<50,N(MR5_DemoPct)>=0.5),2,0)))', "CALC_MR_c5", "0")],
    ("leed_bdc", "EQ c7"): [("EQ Credit Daylight, Option 1 (sDA)", "=IF(EQ7_sDA=\"\",\"\"," + lk("EQ7_sDA", *T_SDA) + ")", "CALC_EQ_c7", "0")],
    ("leed_bdc", "EQ c8"): [("EQ Credit Quality Views (75% of regularly occupied area)", '=IF(EQ8_Pct="","",IF(N(EQ8_Pct)>=0.75,1,0))', "CALC_EQ_c8", "0")],
    ("leed_bdc", "SS c4"): [("SS Credit Rainwater Management, Option 1", "=IF(SS4_Pct=\"\",\"\"," + lk("SS4_Pct", *T_RAIN) + ")", "CALC_SS_c4", "0")],
    ("leed_om", "LT p1"): [("Points from the transportation performance score (minimum 40)", "=IF(LT_Score=\"\",\"\"," + lk("LT_Score", *T_OM_LT) + ")", "CALC_LT_p1", "0")],
    ("leed_om", "WE p1"): [("Points from the water performance score (minimum 40)", "=IF(WE_Score=\"\",\"\"," + lk("WE_Score", *T_OM_WE) + ")", "CALC_WE_p1", "0")],
    ("leed_om", "EA p3"): [("Points from the energy performance score (minimum 40)", "=IF(EA_Score=\"\",\"\"," + lk("EA_Score", *T_OM_EA) + ")", "CALC_EA_p3", "0")],
    ("leed_om", "MR p3"): [("Points from the waste performance score (minimum 40)", "=IF(MR_Score=\"\",\"\"," + lk("MR_Score", *T_OM_MR) + ")", "CALC_MR_p3", "0")],
    ("leed_om", "EQ p4"): [("Points from the human experience score (minimum 40)", "=IF(EQ_Score=\"\",\"\"," + lk("EQ_Score", *T_OM_EQ) + ")", "CALC_EQ_p4", "0")],
}
CALC_NAMES = {k: {nm for (kk, _), v in CALCS.items() if kk == k for _, _, nm, _ in v} for k in ("leed_bdc", "leed_om")}
# SS c3 open space point (needs the two shares computed on the sheet)
CALCS[("leed_bdc", "SS c3")] = [("SS Credit Open Space (30% of site, 25% of it vegetated)", '=IF(OR(SS3_Pct="",SS3_VegPct=""),"",IF(AND(SS3_Pct>=0.3,SS3_VegPct>=0.25),1,0))', "CALC_SS_c3", "0")]
CALC_NAMES["leed_bdc"].add("CALC_SS_c3")


def narratives(key, cats):
    """Narrative content in the same JSON shape the Evidence Desk uses for IGBC: {{Name|format}} = workbook value,
    [[...]] = project fact to type and confirm."""
    intents = INTENTS
    secs = []
    for cat, code, credits in cats:
        cr = []
        for cid, cname, pts, stage, docs, inputs in credits:
            sid = cid.replace(" ", "_")
            appr = ["%s: {{%s|%s}} %s." % (lab, nm, "0.0%" if unit == "%" else "#,##0.##", "" if unit == "%" else unit) for lab, unit, nm in inputs if nm]
            extra = {"WE p2": ["Indoor water use is {{WE_InPct|0.0%}} below the baseline ({{WE_InDesign|#,##0}} against {{WE_InBase|#,##0}} kL a year, from the LEED Indoor Water Use calculator)."],
                     "EA p2": ["Energy cost is {{EA_CostPct|0.0%}} and GHG emissions {{EA_GHGPct|0.0%}} below the ASHRAE 90.1-2016 Appendix G baseline."],
                     "MR c5": ["{{MR5_Diverted|#,##0.0}} t of {{MR5_Total|#,##0.0}} t of construction and demolition waste was diverted ({{MR5_Pct|0.0%}}) across {{MR5_Streams|0}} material streams."],
                     "SS c3": ["Outdoor space is {{SS3_Pct|0.0%}} of the site area, of which {{SS3_VegPct|0.0%}} is vegetated."]}.get(cid if key == "leed_bdc" else "-", [])
            appr = extra + [a for a in appr if not any(n in a for n in ("WE_In", "EA_Base", "EA_Prop", "MR5_", "SS3_"))] if extra else appr
            appr.append("Strategy: {{NOTE_%s|@}} [[confirm the strategy and add specifics: systems, products, quantities, drawing numbers]]." % sid)
            ev = ["%s [[document title, number and date]]." % d for d in docs]
            res = ("Status: {{ST_%s|@}}." % sid) if pts == "Required" else ("Points targeted: {{PT_%s|0}} of %s; status {{ST_%s|@}}." % (sid, pts, sid))
            cr.append({"id": cid, "name": cname, "pts": "Prerequisite" if pts == "Required" else "%s point%s" % (pts, "" if pts == 1 else "s"), "tab": code,
                       "intent": intents.get((key, cid), intents.get(("*", cname), "Meet the %s requirements of %s." % (cname, "LEED v4.1"))),
                       "approach": appr, "evidence": ev, "result": res, "preempt": []})
        secs.append({"title": cat, "credits": cr})
    secs.insert(0, {"title": "Project summary", "credits": [{"id": "Project", "name": "Project description", "pts": "", "tab": "Project Inputs",
                    "intent": "{{Proj_Name|@}} ({{Proj_Type|@}}, {{Proj_City|@}}; LEED project ID {{Proj_ID|@}}) is pursuing %s." % (L.BDC_TITLE if key == "leed_bdc" else L.OM_TITLE),
                    "approach": ["Site area {{Site_Area|#,##0}} m2; gross floor area {{GFA|#,##0}} m2; {{FTE|#,##0}} regular occupants and {{Visitors|#,##0}} peak visitors a day.",
                                 "The project targets {{Total_Points|0}} points ({{Cert_Level|@}}); prerequisites still open: {{Prereq_Open|0}}."],
                    "evidence": ["Project information form, area calculations and occupancy [[document reference]]."], "result": "Review stage: {{Proj_Stage|@}}.", "preempt": []}]})
    return secs


# Short intents in our own words (not quotations from the reference guide).
INTENTS = {
    ("*", "Integrative Process"): "Find synergies between disciplines early, using energy and water analyses to shape the design.",
    ("*", "LEED for Neighborhood Development Location"): "Avoid development on inappropriate sites and reward location within a certified sustainable neighbourhood.",
    ("*", "Sensitive Land Protection"): "Avoid building on environmentally sensitive land and reduce the footprint's impact.",
    ("*", "High Priority Site and Equitable Development"): "Encourage building in places that need investment and support equitable development.",
    ("*", "Surrounding Density and Diverse Uses"): "Locate in dense areas with everyday services in walking distance, reducing car travel.",
    ("*", "Access to Quality Transit"): "Locate near frequent public transit to cut private vehicle use.",
    ("*", "Bicycle Facilities"): "Make cycling a practical way to reach the building with storage, showers and network access.",
    ("*", "Reduced Parking Footprint"): "Limit parking to what is needed and favour shared and low-emission travel.",
    ("*", "Electric Vehicles"): "Support electric vehicles with charging and EV-ready infrastructure.",
    ("*", "Construction Activity Pollution Prevention"): "Control soil erosion, sedimentation and airborne dust during construction.",
    ("*", "Site Assessment"): "Understand site conditions before design to inform sustainable decisions.",
    ("*", "Protect or Restore Habitat"): "Conserve existing natural areas and restore damaged ones to support biodiversity.",
    ("*", "Open Space"): "Provide outdoor space that encourages interaction with the environment and physical activity.",
    ("*", "Rainwater Management"): "Reduce runoff volume and improve water quality by replicating natural site hydrology.",
    ("*", "Heat Island Reduction"): "Reduce heat islands from hardscape and roofs to lessen effects on microclimate and people.",
    ("*", "Light Pollution Reduction"): "Improve night-sky access and reduce glare and light trespass from exterior lighting.",
    ("*", "Outdoor Water Use Reduction"): "Reduce outdoor water consumption, mainly for irrigation.",
    ("*", "Indoor Water Use Reduction"): "Reduce indoor water use through efficient fixtures, fittings and appliances.",
    ("*", "Building-Level Water Metering"): "Track building water use to find opportunities for further savings.",
    ("*", "Optimize Process Water Use"): "Conserve water used for cooling towers and other process loads.",
    ("*", "Water Metering"): "Track subsystem water use to manage consumption and find savings.",
    ("*", "Fundamental Commissioning and Verification"): "Make sure the project's energy and water systems are designed, installed and verified to meet the owner's requirements.",
    ("*", "Minimum Energy Performance"): "Reach a minimum level of energy efficiency to reduce cost and GHG emissions.",
    ("*", "Building-Level Energy Metering"): "Track whole-building energy use to support energy management.",
    ("*", "Fundamental Refrigerant Management"): "Reduce stratospheric ozone depletion from refrigerants.",
    ("*", "Enhanced Commissioning"): "Extend commissioning to further verify design, construction and eventual operation.",
    ("*", "Optimize Energy Performance"): "Achieve energy and GHG performance beyond the prerequisite.",
    ("*", "Advanced Energy Metering"): "Meter end uses and support energy management through data.",
    ("*", "Grid Harmonization"): "Make the building responsive to grid needs through demand response.",
    ("*", "Renewable Energy"): "Reduce the environmental and economic harm of fossil-fuel energy through renewable energy.",
    ("*", "Enhanced Refrigerant Management"): "Reduce ozone depletion and climate impact from refrigerants.",
    ("*", "Storage and Collection of Recyclables"): "Reduce waste sent to landfill through recycling collection and storage.",
    ("*", "Building Life-Cycle Impact Reduction"): "Encourage adaptive reuse and optimise the environmental performance of materials across the life cycle.",
    ("*", "Environmental Product Declarations"): "Reward choosing products with life-cycle information and lower embodied impacts.",
    ("*", "Sourcing of Raw Materials"): "Reward products sourced and extracted responsibly.",
    ("*", "Material Ingredients"): "Reward products with disclosed and optimised chemical ingredients.",
    ("*", "Construction and Demolition Waste Management"): "Reduce construction and demolition waste going to landfill and incineration.",
    ("*", "Minimum Indoor Air Quality Performance"): "Provide ventilation and air quality that support occupant comfort and health.",
    ("*", "Environmental Tobacco Smoke Control"): "Prevent or minimise occupant exposure to tobacco smoke.",
    ("*", "Enhanced Indoor Air Quality Strategies"): "Improve indoor air quality beyond the prerequisite.",
    ("*", "Low-Emitting Materials"): "Reduce chemical contaminants from products that affect air quality and health.",
    ("*", "Construction Indoor Air Quality Management Plan"): "Protect workers and future occupants from air quality problems caused by construction.",
    ("*", "Indoor Air Quality Assessment"): "Establish better indoor air quality after construction and during occupancy.",
    ("*", "Thermal Comfort"): "Promote occupant comfort and productivity through thermal comfort and control.",
    ("*", "Interior Lighting"): "Promote comfort and wellbeing with high-quality lighting and controls.",
    ("*", "Daylight"): "Connect occupants with the outdoors and reduce electric lighting through daylight.",
    ("*", "Quality Views"): "Give occupants a connection to the outdoors through quality views.",
    ("*", "Acoustic Performance"): "Provide spaces that support communication and wellbeing through good acoustic design.",
    ("*", "Innovation"): "Reward exceptional or innovative performance.",
    ("*", "LEED Accredited Professional"): "Support the team integration that LEED projects need.",
    ("*", "Regional Priority: Specific Credit"): "Address environmental priorities specific to the project's region.",
    ("*", "Transportation Performance"): "Reduce the environmental harm of occupant commuting, measured through the occupant survey in Arc.",
    ("*", "Site Management"): "Preserve ecological integrity and use environmentally sensitive site management practices.",
    ("*", "Water Performance"): "Reduce potable water consumption, measured over the performance period in Arc.",
    ("*", "Energy Efficiency Best Management Practices"): "Build operating knowledge of the building's energy systems as the basis for efficiency.",
    ("*", "Energy Performance"): "Reduce energy use and GHG emissions, measured over the performance period in Arc.",
    ("*", "Purchasing Policy"): "Reduce the impact of purchased materials with an environmentally preferable purchasing policy.",
    ("*", "Facility Maintenance and Renovations Policy"): "Reduce the impact of maintenance and renovation on the environment and occupants.",
    ("*", "Waste Performance"): "Reduce waste sent to landfill, measured over the performance period in Arc.",
    ("*", "Purchasing"): "Reward purchasing of products with lower environmental impact.",
    ("*", "Minimum Indoor Air Quality"): "Maintain ventilation and air quality that support occupant health.",
    ("*", "Green Cleaning Policy"): "Reduce harmful chemical, biological and particulate exposure from cleaning.",
    ("*", "Indoor Environmental Quality Performance"): "Measure and improve occupant experience and indoor air quality in Arc.",
    ("*", "Green Cleaning"): "Reduce exposure to harmful contaminants through green cleaning products and practices.",
    ("*", "Integrated Pest Management"): "Reduce pesticide use and exposure through integrated pest management.",
}


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(os.path.join(out, "narratives"), exist_ok=True)
    now_bdc = '=IF(OR(Proj_Stage="Combined review",AND(D{r}="Design",Proj_Stage="Design review"),AND(D{r}="Construction",Proj_Stage="Construction review")),"Yes","No")'
    f1 = build("leed_bdc", L.BDC_TITLE, L.BDC, L.BDC_LEVELS, ["Design review", "Construction review", "Combined review"],
               {"D": "Design", "C": "Construction", "_now": now_bdc}, out)
    f2 = build("leed_om", L.OM_TITLE, L.OM, L.OM_LEVELS, ["Performance period"], {"P": "Performance", "_now": '="Yes"'}, out)
    for key, cats in (("leed_bdc", L.BDC), ("leed_om", L.OM)):
        with open(os.path.join(out, "narratives", key + ".json"), "w", encoding="utf-8") as fh:
            json.dump(narratives(key, cats), fh, ensure_ascii=False, indent=1)
    print(f1)
    print(f2)
