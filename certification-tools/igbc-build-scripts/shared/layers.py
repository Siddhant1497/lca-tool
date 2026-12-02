"""Shared workbook layers for IGBC calculation workbooks: Document Tracker, Data Request, Scorecard / credit tracker,
Review Checks, guideline-change flags, Name Index and Narrative Drafts. Each rating builder passes its own configuration."""
import json, math, re, subprocess, os
from common import *
import lib
from lib import *
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.utils import get_column_letter as CL

DOC_STATUS = ["Not started", "Requested", "Received – under review", "Ready", "Submitted", "Not applicable"]
ACT_STATUS = ["Not started", "Data awaited", "In progress", "Ready for submission", "Submitted", "Query raised", "Awarded", "Dropped"]
TOK = re.compile(r"\{\{([A-Za-z0-9_]+)\|([^}]*)\}\}|\[\[(.+?)\]\]")


def lad(v, t, strict=False):
    vv = "%s-0.000000001" % v if strict else v
    return "INDEX(%s,MATCH(%s,%s,1))" % (t, vv, t)


def doc_tracker(general_docs):
    sh = S("Document Tracker", tab="7030A0", widths={"A": 2, "B": 18, "C": 70, "D": 14, "E": 12, "F": 22, "G": 18, "H": 13, "I": 30, "J": 30}, standard=False)
    sh.span_end = "J"
    sh.cpl = 200
    sh.head("Document Tracker – every document for every credit in one list",
            "Update status, owner, due date and file reference here. The 'Documents to submit' table on each credit tab reads from this sheet. "
            "'Needed now?' follows the submission stage on Project Inputs (precertification or certification).")
    sh.kv("Submission stage", "=Proj_Stage", "calc")
    sh.kv("Documents needed at this stage", '=COUNTIF(DT_NOW,"Yes")', "calc", "0", name="DT_Need")
    sh.kv("Of which ready or submitted", '=COUNTIFS(DT_NOW,"Yes",DT_STAT,"Ready")+COUNTIFS(DT_NOW,"Yes",DT_STAT,"Submitted")', "calc", "0", name="DT_Done")
    sh.kv("Not applicable (excluded from the count)", '=COUNTIFS(DT_NOW,"Yes",DT_STAT,"Not applicable")', "calc", "0", name="DT_NA")
    sh.kv("Documentation progress", '=IF(DT_Need-DT_NA>0,DT_Done/(DT_Need-DT_NA),"")', "res", FMT_PCT, name="DT_Pct")
    sh.blank()
    rows = [("General", d, st, None) for d, st in general_docs] + [(t, d, st, r) for (t, d, st, r) in lib.DOCS]
    f, l = grid(sh, ["Credit tab", "Document", "Stage", "Needed now?", "Status", "Responsible", "Due date", "File name / reference", "Remarks", "Overdue?"], len(rows), [
        dict(kind="label", v=lambda r, i: rows[i][0]),
        dict(kind="label", v=lambda r, i: rows[i][1]),
        dict(kind="label", align="center", v=lambda r, i: rows[i][2]),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(D%d="Both",AND(D%d="Precert",Proj_Stage="Precertification"),AND(D%d="Certification",Proj_Stage="Certification")),"Yes","No")' % (r, r, r)),
        dict(kind="in", align="center", v="Not started"),
        dict(kind="in"), dict(kind="in", fmt="dd-mmm-yyyy"), dict(kind="in"), dict(kind="in"),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(H%d="",E%d="No",F%d="Ready",F%d="Submitted",F%d="Not applicable"),"",IF(H%d<TODAY(),"Overdue",IF(H%d-TODAY()<=7,"Due soon","")))' % ((r,) * 7)),
    ], height=32)
    sh.ws.column_dimensions["K"].width = 11
    add_name("DT_OVER", sh.title, "K%d:K%d" % (f, l))
    sh.ws.conditional_formatting.add("K%d:K%d" % (f, l), FormulaRule(formula=['K%d="Overdue"' % f], **RED_CF))
    sh.ws.conditional_formatting.add("K%d:K%d" % (f, l), FormulaRule(formula=['K%d="Due soon"' % f], **AMBER_CF))
    for r in range(f, l + 1):
        sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(rows[r - f][1]) / 68))
    sh.dv_list("F%d:F%d" % (f, l), DOC_STATUS)
    for nm, col in (("DT_TAB", "B"), ("DT_NOW", "E"), ("DT_STAT", "F")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, f, col, l))
    ws = sh.ws
    ws.conditional_formatting.add("F%d:F%d" % (f, l), FormulaRule(formula=['OR(F%d="Ready",F%d="Submitted")' % (f, f)], **GREEN_CF))
    ws.conditional_formatting.add("F%d:F%d" % (f, l), FormulaRule(formula=['AND(E%d="Yes",F%d="Not started")' % (f, f)], **RED_CF))
    ws.conditional_formatting.add("F%d:F%d" % (f, l), FormulaRule(formula=['OR(F%d="Requested",LEFT(F%d,8)="Received")' % (f, f)], **AMBER_CF))
    sh.ws.auto_filter.ref = "B%d:K%d" % (f - 1, l)
    sh.freeze("D%d" % f)
    # link credit-tab tables to this sheet
    for i, (tab, doc, st, r) in enumerate(rows):
        if r is None:
            continue
        tr = f + i
        cws = lib.WB[tab]
        c = cws["F%d" % r]
        c.value = "='Document Tracker'!F%d" % tr
        c.fill = F_CALC
        c.font = fnt(11)
        g = cws["G%d" % r]
        g.value = "=IF('Document Tracker'!I%d=\"\",\"\",'Document Tracker'!I%d)" % (tr, tr)
        g.fill = F_CALC
        g.font = fnt(11)
    # remove the old drop-downs on credit-tab status cells (now formulas)
    for tab in set(t for t, _, _, _ in lib.DOCS):
        cws = lib.WB[tab]
        keep = [dv for dv in cws.data_validations.dataValidation if not (isinstance(dv.formula1, str) and "Not started" in dv.formula1)]
        cws.data_validations.dataValidation = keep
    return sh


# (stakeholder, data item, used in, check formula)


def data_request(req):
    sh = S("Data Request", tab="FFC000", widths={"A": 2, "B": 24, "C": 62, "D": 26, "E": 14, "F": 14, "G": 14, "H": 34}, standard=False)
    sh.span_end = "H"
    sh.cpl = 200
    sh.head("Data Request – what to ask each consultant, and whether it has arrived",
            "'Data in workbook?' turns Yes automatically when the related cells are filled. Use 'Requested on' and 'Due' to chase. Filter by stakeholder to send one list per consultant.")
    sh.kv("Items received", '=COUNTIF(DR_OK,"Yes")', "calc", "0", name="DR_Done")
    sh.kv("Items in total", len(req), "calc", "0")
    sh.kv("Data completeness", "=DR_Done/%d" % len(req), "res", FMT_PCT, name="DR_Pct")
    sh.blank()
    f, l = grid(sh, ["Stakeholder", "Data item", "Used in", "Data in workbook?", "Requested on", "Due", "Remarks"], len(req), [
        dict(kind="label", v=lambda r, i: req[i][0]), dict(kind="label", v=lambda r, i: req[i][1]), dict(kind="label", v=lambda r, i: req[i][2]),
        dict(kind="calc", align="center", v=lambda r, i: '=IFERROR(IF(%s,"Yes","No"),"No")' % req[i][3]),
        dict(kind="in", fmt="dd-mmm-yyyy"), dict(kind="in", fmt="dd-mmm-yyyy"), dict(kind="in"),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(G%d="",E%d="Yes"),"",IF(G%d<TODAY(),"Overdue",""))' % (r, r, r)),
    ])
    sh.ws.cell(f - 1, 9).value = "Overdue?"
    sh.ws.cell(f - 1, 9).font = fnt(11, True)
    sh.ws.cell(f - 1, 9).fill = F_HDR
    sh.ws.column_dimensions["I"].width = 11
    add_name("DR_OVER", sh.title, "I%d:I%d" % (f, l))
    sh.ws.conditional_formatting.add("I%d:I%d" % (f, l), FormulaRule(formula=['I%d="Overdue"' % f], **RED_CF))
    add_name("DR_OK", sh.title, "E%d:E%d" % (f, l))
    sh.cf_status("E%d:E%d" % (f, l))
    sh.ws.conditional_formatting.add("E%d:E%d" % (f, l), FormulaRule(formula=['E%d="Yes"' % f], **GREEN_CF))
    sh.ws.conditional_formatting.add("E%d:E%d" % (f, l), FormulaRule(formula=['E%d="No"' % f], **RED_CF))
    sh.ws.auto_filter.ref = "B%d:I%d" % (f - 1, l)
    sh.freeze("C%d" % f)
    return sh


def scorecard(sc, credit_tab, title, info, max_rules=None, max_labels=("Max – owner", "Max – tenant"), selector="Is_Tenant", score_note=None):
    sh = S("Scorecard", tab="375623", widths={"A": 2, "B": 10, "C": 40, "D": 9, "E": 9, "F": 10, "G": 10, "H": 11, "I": 10, "J": 10, "K": 24, "L": 16, "M": 18, "N": 11, "O": 30,
                                             "P": 12, "Q": 12, "R": 10, "S": 3, "T": 24}, standard=False)
    sh.span_end = "R"
    sh.cpl = 200
    sh.head("Scorecard and Credit Tracker – " + title,
            "Target each credit Yes / Maybe / No. 'Calculated' is what your data earns now; 'Claimed' counts Yes credits capped at the maximum for this project; 'Potential' adds Maybe credits. "
            "Responsible, action status and notes make this the project's credit tracker; 'Docs ready' comes from the Document Tracker.")
    sh.kv("Project", "=Proj_Name", "calc", span=3)
    sh.kv("Stage", "=Proj_Stage", "calc", span=3)
    for lab_, f_ in info:
        sh.kv(lab_, f_, "calc", span=3)
    sh.blank()
    sh.header(["ID", "Credit", max_labels[0], max_labels[1], "Max – this project", "Target", "Calculated points", "Claimed (Yes)", "Potential (Maybe)",
               "Status from calculation", "Responsible", "Action status", "Docs ready", "Notes / next action", "Estimated cost (Rs lakh)", "Cost per point (Rs lakh)", "Open IGBC queries"], height=47)
    first_data = sh.r
    sub_rows, mand_rows, all_rows = [], [], []
    for cat, items in sc:
        r = sh.r
        sh.ws.merge_cells("B%d:R%d" % (r, r))
        sh.cell("B%d" % r, cat, "hdr", align="left")
        sh.r += 1
        fr = sh.r
        for cid, name, mo, mt, pn, mn in items:
            r = sh.r
            tab = credit_tab[cid]
            sh.cell("B%d" % r, cid, border=True, bold=True)
            c = sh.cell("C%d" % r, name, border=True)
            c.hyperlink = "#'%s'!A1" % tab
            c.font = Font(name=FN, size=11, color="0563C1", underline="single")
            if mo is None:
                sh.cell("D%d" % r, "Required", border=True, align="center")
                for col in "EFGHIJ":
                    sh.cell("%s%d" % (col, r), None, border=True)
                sh.cell("G%d" % r, "Yes", border=True, align="center")
                sh.cell("K%d" % r, '=IFERROR(%s,"Enter data")' % mn, "calc")
                mand_rows.append(r)
            else:
                sh.cell("D%d" % r, mo, border=True, align="center")
                sh.cell("E%d" % r, mt, border=True, align="center")
                if max_rules and cid in max_rules:
                    mx = max_rules[cid].format(r=r)
                elif mo == mt:
                    mx = "=D%d" % r
                else:
                    mx = '=IF(%s=1,E%d,D%d)' % (selector, r, r)
                sh.cell("F%d" % r, mx, "calc", "0", align="center")
                sh.cell("G%d" % r, "Yes", "in", align="center")
                sh.cell("H%d" % r, '=IFERROR(N(%s_PTS),0)' % pn, "calc", "0", align="center")
                sh.cell("I%d" % r, '=IF(G%d="Yes",MIN(H%d,F%d),0)' % (r, r, r), "res", "0", align="center")
                sh.cell("J%d" % r, '=IF(G%d="Maybe",MIN(H%d,F%d),0)' % (r, r, r), "calc", "0;-0;", align="center")
                sh.cell("K%d" % r, '=IFERROR(%s_STAT,"Enter data")' % pn, "calc")
            sh.cell("L%d" % r, None, "in")
            sh.cell("M%d" % r, "Not started", "in", align="center")
            sh.cell("N%d" % r, '=IF(COUNTIFS(DT_TAB,"%s",DT_NOW,"Yes")-COUNTIFS(DT_TAB,"%s",DT_NOW,"Yes",DT_STAT,"Not applicable")=0,"",(COUNTIFS(DT_TAB,"%s",DT_NOW,"Yes",DT_STAT,"Ready")+COUNTIFS(DT_TAB,"%s",DT_NOW,"Yes",DT_STAT,"Submitted"))/(COUNTIFS(DT_TAB,"%s",DT_NOW,"Yes")-COUNTIFS(DT_TAB,"%s",DT_NOW,"Yes",DT_STAT,"Not applicable")))' % ((tab,) * 6), "calc", "0%", align="center")
            sh.cell("O%d" % r, None, "in")
            sh.cell("P%d" % r, None, "in", "#,##0.00", align="center")
            sh.cell("Q%d" % r, '=IF(OR(N(P%d)=0,N(H%d)=0),"",P%d/H%d)' % (r, r, r, r), "calc", "#,##0.00", align="center")
            sh.cell("R%d" % r, '=COUNTIFS(QT_CR,B%d,QT_STAT,"Open")+COUNTIFS(QT_CR,B%d,QT_STAT,"Response drafted")+COUNTIFS(QT_CR,B%d,QT_STAT,"Submitted")' % (r, r, r), "calc", "0;-0;", align="center")
            sh.cell("T%d" % r, cat)
            all_rows.append(r)
            sh.r += 1
        lr = sh.r - 1
        for rr in range(fr, lr + 1):
            if sh.ws["D%d" % rr].value != "Required":
                sh.dv_list("G%d" % rr, ["Yes", "Maybe", "No"])
        sh.dv_list("M%d:M%d" % (fr, lr), ACT_STATUS)
        r = sh.r
        sh.cell("B%d" % r, None, border=True)
        sh.cell("C%d" % r, "Subtotal – " + cat, "hdr")
        for col in "DEF":
            sh.cell("%s%d" % (col, r), "=SUM(%s%d:%s%d)" % (col, fr, col, lr), "hdr", "0", align="center")
        sh.cell("G%d" % r, None, "hdr")
        for col in "HIJ":
            sh.cell("%s%d" % (col, r), "=SUM(%s%d:%s%d)" % (col, fr, col, lr), "hdr", "0", align="center")
        for col in "KLMNOQR":
            sh.cell("%s%d" % (col, r), None, "hdr")
        sh.cell("P%d" % r, "=SUM(P%d:P%d)" % (fr, lr), "hdr", "#,##0.00;-#,##0.00;", align="center")
        sub_rows.append(r)
        sh.r += 2
    sh.cf_status("K%d:K%d" % (first_data, sh.r))
    ws = sh.ws
    ws.conditional_formatting.add("G%d:G%d" % (first_data, sh.r), FormulaRule(formula=['G%d="Maybe"' % first_data], **AMBER_CF))
    ws.conditional_formatting.add("G%d:G%d" % (first_data, sh.r), FormulaRule(formula=['G%d="No"' % first_data], **RED_CF))
    ws.conditional_formatting.add("N%d:N%d" % (first_data, sh.r), FormulaRule(formula=['AND(ISNUMBER(N%d),N%d>=1)' % (first_data, first_data)], **GREEN_CF))
    add_name("SC_ID", sh.title, "B%d:B%d" % (first_data, sh.r))
    add_name("SC_TARGET", sh.title, "G%d:G%d" % (first_data, sh.r))
    add_name("SC_CALC", sh.title, "H%d:H%d" % (first_data, sh.r))
    add_name("SC_MAX", sh.title, "F%d:F%d" % (first_data, sh.r))
    add_name("SC_STAT", sh.title, "K%d:K%d" % (first_data, sh.r))
    add_name("SC_DOCS", sh.title, "N%d:N%d" % (first_data, sh.r))
    add_name("SC_CLAIM", sh.title, "I%d:I%d" % (first_data, sh.r))
    add_name("SC_POT", sh.title, "J%d:J%d" % (first_data, sh.r))
    add_name("SC_CAT", sh.title, "T%d:T%d" % (first_data, sh.r))
    add_name("SC_QRY", sh.title, "R%d:R%d" % (first_data, sh.r))
    sh.ws.column_dimensions["T"].hidden = True
    sh.section("Total and certification level")
    def kvw(sh_, label, value, kind="calc", fmt=None, name=None, **kw):
        a_ = sh_.kv(label, value, kind, fmt, name=name, col="F", span=2)
        r_ = int(a_[1:])
        sh_.ws.merge_cells("B%d:E%d" % (r_, r_))
        sh_.ws.row_dimensions[r_].height = 17
        return a_
    kvw(sh, "Total available points – this project", "=" + "+".join("F%d" % x for x in sub_rows), "calc", "0", name="Total_Avail")
    kvw(sh, "Calculated points (all credits, regardless of target)", "=MIN(100," + "+".join("H%d" % x for x in sub_rows) + ")", "calc", "0")
    tot = kvw(sh, "Claimed points (Yes credits, capped at 100)", "=MIN(100," + "+".join("I%d" % x for x in sub_rows) + ")", "res", "0", name="Total_Points", bold=True)
    kvw(sh, "Potential points if Maybe credits are achieved", "=MIN(100,Total_Points+" + "+".join("J%d" % x for x in sub_rows) + ")", "calc", "0", name="Total_Potential")
    kvw(sh, "Certification level on claimed points", '=IF(%s<INDEX(LAD_LEVEL_T,2),"Below Certified (needs "&INDEX(LAD_LEVEL_T,2)&")",INDEX(LAD_LEVEL_P,MATCH(%s,LAD_LEVEL_T,1)))' % (tot, tot), "res", name="Cert_Level", bold=True)
    kvw(sh, "Certification level with Maybe credits", '=IF(Total_Potential<INDEX(LAD_LEVEL_T,2),"Below Certified (needs "&INDEX(LAD_LEVEL_T,2)&")",INDEX(LAD_LEVEL_P,MATCH(Total_Potential,LAD_LEVEL_T,1)))', "calc")
    kvw(sh, "Points to next level", '=IF(%s>=MAX(LAD_LEVEL_T),"Top level reached",INDEX(LAD_LEVEL_T,MATCH(%s,LAD_LEVEL_T,1)+1)-%s)' % (tot, tot, tot), "calc", "0")
    sh.blank()
    mc = "+".join('OR(K%d="Compliant",LEFT(K%d,3)="N/A")' % (r, r) for r in mand_rows)
    nm = kvw(sh, "Mandatory requirements met", "=" + mc, "calc", "0", name="Mand_Met")
    kvw(sh, "Mandatory requirements in total", len(mand_rows), "calc", "0")
    allm = kvw(sh, "All mandatory requirements met?", "x", "res", name="Mandatory_All")
    sh.ws[allm].value = '=IF(%s=%d,"Compliant","Not compliant – "&%s&" of %d met")' % (nm, len(mand_rows), nm, len(mand_rows))
    sh.cf_status(allm)
    kvw(sh, "Documentation progress (Document Tracker)", "=DT_Pct", "calc", FMT_PCT)
    kvw(sh, "Data completeness (Data Request)", "=DR_Pct", "calc", FMT_PCT)
    kvw(sh, "Review checks needing attention (Review Checks)", '=IFERROR(RV_Open,"")', "calc", "0")
    sh.note_row(((score_note + " ") if score_note else "") + "The level applies only if every mandatory requirement is met. Precertification points are anticipated until the final submission. Level bands are on Guideline Values (certification levels).")
    sh.freeze("D%d" % first_data)
    return sh


def review_checks(dq, margins, sc):
    sh = S("Review Checks", tab="C00000", widths={"A": 2, "B": 34, "C": 34, "D": 14, "E": 14, "F": 12, "G": 38, "H": 30}, standard=False)
    sh.span_end = "H"
    sh.cpl = 190
    sh.head("Review Checks – what a reviewer would question before submission",
            "Automatic checks on data consistency, on targeted credits, and on results that sit close to a threshold. Anything other than OK needs a look before the file goes to IGBC.")
    sh.kv("Items needing attention", "=RV_Open", "res", "0")
    rv = sh.r - 1
    sh.section("1. Data consistency")
    sh.header(["Check", "Result", "", "", "", "Guidance"])
    f1 = sh.r
    nm = None
    n_mand = sum(1 for _, items in sc for it in items if it[2] is None)
    dq = list(dq) + [
        ("Documents overdue on the Document Tracker", 'IF(COUNTIF(DT_OVER,"Overdue")=0,"OK","Check – "&COUNTIF(DT_OVER,"Overdue")&" document(s) past due date")', "Document Tracker, 'Overdue?' column."),
        ("Data requests overdue", 'IF(COUNTIF(DR_OVER,"Overdue")=0,"OK","Check – "&COUNTIF(DR_OVER,"Overdue")&" data item(s) past due date")', "Data Request, 'Overdue?' column."),
        ("IGBC queries overdue", 'IF(QT_Overdue=0,"OK","Check – "&QT_Overdue&" query response(s) past due date")', "IGBC Queries sheet."),
        ("Six-monthly project update to IGBC", 'IF(OR(TL_UpdStat="N/A",TL_UpdStat="On track"),"OK","Check – "&TL_UpdStat)', "Needed for the precertification validity extension."),
        ("Precertification validity", 'IF(OR(TL_ValStat="N/A",TL_ValStat="Valid"),"OK","Check – "&TL_ValStat)', "Snapshots & Timeline sheet."),
        ("Changes since precertification snapshot", 'IF(COUNTIF(SN_FLAG,"Changed*")+COUNTIF(SN_FLAG2,"Changed*")=0,"OK","Check – "&(COUNTIF(SN_FLAG,"Changed*")+COUNTIF(SN_FLAG2,"Changed*"))&" item(s) changed; explain in the certification submission")', "Snapshots & Timeline sheet."),
    ]
    for lab, fm, g in dq:
        r = sh.r
        if "%d" in fm:
            fm = fm % (n_mand, n_mand)
        sh.cell("B%d" % r, lab, border=True)
        sh.ws.merge_cells("C%d:F%d" % (r, r))
        sh.cell("C%d" % r, "=IFERROR(%s,\"Check – data missing\")" % fm, "calc")
        sh.ws.merge_cells("G%d:H%d" % (r, r))
        sh.cell("G%d" % r, g, border=True, italic=True)
        sh.r += 1
    l1 = sh.r - 1
    sh.section("2. Results close to a threshold (risk of losing points at review or in as-built changes)")
    sh.header(["Credit", "Metric", "Achieved", "Threshold relied on", "Margin", "Flag"])
    f2 = sh.r
    for cid, metric, ach, thr, cond in margins:
        r = sh.r
        sh.cell("B%d" % r, cid, border=True, bold=True)
        sh.cell("C%d" % r, metric, border=True)
        sh.cell("D%d" % r, '=IFERROR(IF(%s,%s,""),"")' % (cond, ach), "calc", "0.0%", align="center")
        sh.cell("E%d" % r, '=IFERROR(IF(%s,%s,""),"")' % (cond, thr), "calc", "0.0%", align="center")
        sh.cell("F%d" % r, '=IF(OR(D%d="",E%d=""),"",D%d-E%d)' % (r, r, r, r), "calc", "0.0%", align="center")
        sh.ws.merge_cells("G%d:H%d" % (r, r))
        sh.cell("G%d" % r, '=IF(OR(D%d="",E%d=""),"",IF(E%d=0,IF(D%d<GV_RISK_MARGIN,"Check – close to the threshold","OK"),IF(D%d<E%d*(1+GV_RISK_MARGIN),"Check – close to the threshold","OK")))' % (r, r, r, r, r, r), "calc")
        sh.r += 1
    l2 = sh.r - 1
    sh.section("3. Credit-by-credit review")
    ids = [cid for _, items in sc for (cid, *_rest) in items]
    sh.header(["Credit", "Target", "Status from calculation", "Docs ready", "Open guideline points", "Flag"])
    f3 = sh.r
    for cid in ids:
        r = sh.r
        sh.cell("B%d" % r, cid, border=True, bold=True)
        sh.cell("C%d" % r, '=IFERROR(INDEX(SC_TARGET,MATCH(B%d,SC_ID,0)),"")' % r, "calc", align="center")
        sh.cell("D%d" % r, '=IFERROR(INDEX(SC_STAT,MATCH(B%d,SC_ID,0)),"")' % r, "calc")
        sh.cell("E%d" % r, '=IFERROR(INDEX(SC_DOCS,MATCH(B%d,SC_ID,0)),"")' % r, "calc", "0%", align="center")
        sh.cell("F%d" % r, '=COUNTIFS(LOG_CR,"*"&B%d&"*",LOG_ST,"OPEN*")' % r, "calc", "0", align="center")
        sh.ws.merge_cells("G%d:H%d" % (r, r))
        iss = 'IF(AND(D{r}<>"Compliant",LEFT(D{r},9)<>"Compliant"),"; targeted but "&LOWER(D{r}),"")&IF(AND(ISNUMBER(E{r}),E{r}<1),"; documents "&TEXT(E{r},"0%")&" ready for this stage","")&IF(F{r}>0,"; "&F{r}&" open guideline point(s) – see Guideline Log","")&IF(IFERROR(INDEX(SC_QRY,MATCH(B{r},SC_ID,0)),0)>0,"; "&INDEX(SC_QRY,MATCH(B{r},SC_ID,0))&" IGBC query(ies) not closed","")'.format(r=r)
        sh.cell("G%d" % r, '=IF(C%d="No","N/A – not targeted",IF(%s="","OK","Check – "&MID(%s,3,500)))' % (r, iss, iss), "calc")
        sh.r += 1
    l3 = sh.r - 1
    for rng_ in ("C%d:C%d" % (f1, l1), "G%d:G%d" % (f2, l2), "G%d:G%d" % (f3, l3)):
        sh.cf_status(rng_)
        first = rng_.split(":")[0]
        sh.ws.conditional_formatting.add(rng_, FormulaRule(formula=['%s="OK"' % first], **GREEN_CF))
    sh.ws["C%d" % rv].value = '=COUNTIFS(C%d:C%d,"<>OK",C%d:C%d,"<>N/A")+COUNTIF(G%d:G%d,"Check*")+COUNTIF(G%d:G%d,"Check*")' % (f1, l1, f1, l1, f2, l2, f3, l3)
    add_name("RV_Open", sh.title, "C%d" % rv)
    sh.note_row("Section 3 reads the Scorecard, Document Tracker and Guideline Log. A credit relying on an OPEN guideline point should carry a credit interpretation request or a conservative claim.")
    sh.freeze("A4")
    return sh


def gv_original():
    """Hidden copy of every Guideline Values cell; orange highlight + count when a value is edited."""
    src = lib.WB["Guideline Values"]
    dst = lib.WB.create_sheet("GV Original")
    maxr, maxc = src.max_row, src.max_column
    for row in src.iter_rows(min_row=1, max_row=maxr, max_col=maxc):
        for c in row:
            if c.value is not None and not isinstance(c.value, str) or (isinstance(c.value, str) and not c.value.startswith("=")):
                if c.value is not None:
                    dst.cell(c.row, c.column).value = c.value
    dst.sheet_state = "hidden"
    rngtxt = "B1:%s%d" % (CL(maxc), maxr)
    src.conditional_formatting.add(rngtxt, FormulaRule(formula=["AND(B1<>\"\",B1<>'GV Original'!B1)"], fill=fill("F8CBAD"), font=Font(name=FN, size=11, bold=True, color="833C0B")))
    # count of edited inputs
    lib.WB.defined_names["GV_Changed"] = DefinedName("GV_Changed", attr_text="SUMPRODUCT(--('Guideline Values'!$B$1:$%s$%d<>'GV Original'!$B$1:$%s$%d))" % (CL(maxc), maxr, CL(maxc), maxr))
    lib.NAMES["GV_Changed"] = "formula"
    return dst


def name_index():
    """Hidden sheet: every named input/result with its label, used by the narrative merge and for auditing."""
    sh = S("Name Index", widths={"A": 2, "B": 24, "C": 80, "D": 22}, standard=False)
    sh.span_end = "D"
    sh.head("Name Index – named cells used by formulas and narratives", "Generated list; do not edit.")
    sh.header(["Name", "Label", "Sheet"])
    for nm in sorted(lib.LABELS):
        lab, tab = lib.LABELS[nm]
        r = sh.r
        sh.cell("B%d" % r, nm, border=True)
        sh.cell("C%d" % r, lab, border=True)
        sh.cell("D%d" % r, tab, border=True)
        sh.r += 1
    sh.ws.sheet_state = "hidden"
    return sh


def load_sections(js, folder):
    out = subprocess.run(["node", "-e", "console.log(JSON.stringify(require('./%s').SECTIONS))" % js], cwd=folder, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def _lit(s):
    """Excel string literal(s), split under the 255-character limit."""
    s = s.replace('"', '""')
    parts = [s[i:i + 240] for i in range(0, len(s), 240)] or [""]
    return "&".join('"%s"' % p for p in parts)


def to_formula(text):
    pieces, last = [], 0
    for m in TOK.finditer(text):
        if m.start() > last:
            pieces.append(_lit(text[last:m.start()]))
        name, fmt, manual = m.group(1), m.group(2), m.group(3)
        if name:
            ph = _lit("[" + name + "]")
            if fmt == "@":
                pieces.append('IFERROR(IF(%s&""="",%s,%s&""),%s)' % (name, ph, name, ph))
            else:
                pieces.append('IFERROR(IF(%s&""="",%s,TEXT(%s,"%s")),%s)' % (name, ph, name, fmt, ph))
        else:
            pieces.append(_lit("[" + manual + "]"))
        last = m.end()
    if last < len(text):
        pieces.append(_lit(text[last:]))
    return "=" + "&".join(pieces)


def narrative_drafts(js, folder):
    sh = S("Narrative Drafts", tab="7030A0", widths={"A": 2, "B": 14, "C": 150}, standard=False)
    sh.span_end = "C"
    sh.cpl = 165
    sh.head("Narrative Drafts – first-submission narratives built live from this workbook",
            "Each line rebuilds itself from the calculation tabs. Values in [Name] brackets are still empty in the workbook; text in [brackets] is for the project team to type "
            "(drawing numbers, dates, products). Copy into the IGBC submission only after the project lead confirms every figure. The Word version is produced by the merge script.")
    sections = load_sections(js, folder)
    for S_ in sections:
        sh.section(S_["title"])
        for c in S_["credits"]:
            r = sh.r
            sh.cell("B%d" % r, c["id"], "hdr")
            ids_ = c.get("sc") or [c["id"]]
            tgt = '' if c["id"] == "Project" else '&"   |   Target: "&' + '&" / "&'.join('IFERROR(INDEX(SC_TARGET,MATCH("%s",SC_ID,0)),"")' % i for i in ids_)
            sh.cell("C%d" % r, '="%s%s"%s' % (c["name"].replace('"', '""'), (" (" + c["pts"] + ")") if c["pts"] else "", tgt), "hdr")
            sh.r += 1
            lines = [("Intent", c["intent"])] + [("Approach", a) for a in c["approach"]] + [("Evidence", e) for e in c["evidence"]] + [("Result", c["result"])]
            for lab, t in lines:
                r = sh.r
                sh.cell("B%d" % r, lab, border=True, italic=True)
                sh.cell("C%d" % r, to_formula(t), "calc")
                plain = TOK.sub("xxxxxxxxxx", t)
                sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(plain) / 150))
                sh.r += 1
            sh.r += 1
    sh.freeze("A4")
    return sh




# ======================================================================================
# Query tracker, snapshots + timeline, opportunity analysis, dashboard, protection
# ======================================================================================
Q_STATUS = ["Open", "Response drafted", "Submitted", "Closed – accepted", "Closed – credit dropped"]
Q_CAT = ["Document missing", "Calculation query", "Clarification", "Design change needed", "Not compliant"]
N_Q = 150


def credit_ids(sc):
    return [it[0] for _, items in sc for it in items]


def query_tracker(sc):
    sh = S("IGBC Queries", tab="C00000", widths={"A": 2, "B": 9, "C": 15, "D": 8, "E": 11, "F": 46, "G": 20, "H": 46, "I": 28, "J": 20, "K": 16, "L": 13, "M": 13,
                                                 "N": 11, "O": 10, "P": 70, "Q": 3, "R": 14}, standard=False)
    sh.span_end = "P"
    sh.cpl = 230
    sh.head("IGBC Queries – reviewer comments, responses and closure",
            "One row per reviewer comment. Pick the credit from the list; points at stake, overdue flags and a draft response build themselves. "
            "The draft follows the reviewer-response format: answer the question, say what was already submitted or what is new, name each document, state the result. Edit it before sending.")
    ids = credit_ids(sc)
    # credit list for the drop-down (column R, far right)
    sh.cell("R4", "Credit list", "hdr")
    for i, cid in enumerate(ids):
        sh.cell("R%d" % (5 + i), cid, border=True)
    add_name("CR_LIST", sh.title, "R5:R%d" % (4 + len(ids)))
    sh.kv("Open queries (not submitted or closed)", '=COUNTIF(QT_STAT,"Open")+COUNTIF(QT_STAT,"Response drafted")', "res", "0", name="QT_Open")
    sh.kv("Submitted, awaiting IGBC", '=COUNTIF(QT_STAT,"Submitted")', "calc", "0")
    sh.kv("Overdue", '=COUNTIF(QT_OVER,"Overdue")', "res", "0", name="QT_Overdue")
    sh.kv("Points at stake on open queries", '=SUMIFS(QT_PTS,QT_STAT,"Open")+SUMIFS(QT_PTS,QT_STAT,"Response drafted")', "calc", "0", name="QT_PtsOpen")
    sh.blank()
    f, l = grid(sh, ["Query no.", "Stage", "Round", "Credit", "Reviewer comment (paste)", "Category", "Our response (key facts)", "New / revised documents", "Status", "Responsible",
                     "Received", "Due", "Overdue?", "Points at stake", "Draft response (edit before sending)"], N_Q, [
        dict(kind="in"), dict(kind="in", dv=["Precertification", "Certification"]), dict(kind="in", fmt="0"), dict(kind="in", dv="CR_LIST"),
        dict(kind="in"), dict(kind="in", dv=Q_CAT), dict(kind="in"), dict(kind="in"), dict(kind="in", dv=Q_STATUS), dict(kind="in"),
        dict(kind="in", fmt="dd-mmm-yy"), dict(kind="in", fmt="dd-mmm-yy"),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(M%d="",J%d="Submitted",LEFT(J%d,6)="Closed"),"",IF(M%d<TODAY(),"Overdue",IF(M%d-TODAY()<=3,"Due soon","")))' % (r, r, r, r, r)),
        dict(kind="calc", align="center", fmt="0;-0;", v=lambda r, i: '=IF(E%d="",0,IFERROR(N(INDEX(SC_MAX,MATCH(E%d,SC_ID,0))),0))' % (r, r)),
        dict(kind="calc", v=lambda r, i: ('=IF(F%d="","","Comment "&IF(B%d="","[no.]",B%d)&" on "&E%d&" asked: "&F%d&" Response: "&IF(H%d="","[state whether the information was already submitted (document, page) or what is new]",H%d)'
                                           '&IF(I%d<>""," Documents submitted with this response: "&I%d&".","")&" Current status from the calculation workbook: "&IFERROR(INDEX(SC_STAT,MATCH(E%d,SC_ID,0)),"")&".")') % ((r,) * 10)),
    ], height=32)
    for nm, col in (("QT_CR", "E"), ("QT_STAT", "J"), ("QT_OVER", "N"), ("QT_PTS", "O")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, f, col, l))
    ws = sh.ws
    ws.conditional_formatting.add("N%d:N%d" % (f, l), FormulaRule(formula=['N%d="Overdue"' % f], **RED_CF))
    ws.conditional_formatting.add("N%d:N%d" % (f, l), FormulaRule(formula=['N%d="Due soon"' % f], **AMBER_CF))
    ws.conditional_formatting.add("J%d:J%d" % (f, l), FormulaRule(formula=['LEFT(J%d,6)="Closed"' % f], **GREEN_CF))
    ws.auto_filter.ref = "B%d:P%d" % (f - 1, l)
    sh.freeze("F%d" % f)
    return sh


FL_TYPES = ["A1-A3 per BOQ unit", "A4 transport per tonne-km", "Mass per BOQ unit (kg)"]
FL_SOURCES = ["EPD (ISO 14025 / EN 15804, third-party verified)", "Product carbon footprint (ISO 14067, verified)", "GreenPro / ecolabel data", "National database (state name and version)",
              "International database (state name and version)", "Peer-reviewed publication", "Manufacturer declaration (not verified)", "Other"]


def factor_library(n=200):
    """Reusable emission-factor and mass library. Holds no pre-filled numbers: each row is entered from a named source and confirmed by a reviewer."""
    sh = S("Factor Library", tab="7F6000", widths={"A": 2, "B": 14, "C": 34, "D": 24, "E": 16, "F": 13, "G": 34, "H": 34, "I": 14, "J": 10, "K": 14, "L": 13, "M": 16, "N": 24}, standard=False)
    sh.span_end = "N"
    sh.cpl = 220
    sh.head("Factor Library – emission factors and mass conversions, each with its source and reviewer",
            "Enter each factor once, with the exact source (EPD number, database name, version and table, or publication) and the BOQ unit it applies to. "
            "A factor is used in calculations only after a reviewer enters initials and a date. The library starts empty on purpose: no factor is supplied without a citable source. "
            "Copy confirmed rows between projects to build a firm-wide library.")
    sh.kv("Factors entered", '=COUNTIF(FL_ID,"?*")', "calc", "0")
    sh.kv("Confirmed (source, reviewer and date present)", '=COUNTIF(FL_STAT,"Confirmed")', "res", "0", name="FL_Conf")
    sh.kv("Entered but not confirmed", '=COUNTIF(FL_STAT,"Not confirmed*")', "calc", "0", name="FL_Unconf")
    sh.kv("Older than 5 years (check for an update)", '=COUNTIF(FL_AGE,"Check for update")', "calc", "0")
    sh.blank()
    f, l = grid(sh, ["Factor ID", "Material / transport mode", "Factor type", "BOQ unit it applies to", "Value", "Source type", "Source reference (EPD no. / database, version, table / paper)",
                     "Geography", "Reference year", "Reviewer initials", "Date confirmed", "Status", "Age check"], n, [
        dict(kind="in"), dict(kind="in"), dict(kind="in", dv=FL_TYPES), dict(kind="in"), dict(kind="in", fmt="#,##0.0000"), dict(kind="in", dv=FL_SOURCES),
        dict(kind="in"), dict(kind="in"), dict(kind="in", fmt="0"), dict(kind="in"), dict(kind="in", fmt="dd-mmm-yy"),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(B%d="","",IF(NOT(ISNUMBER(F%d)),"Not confirmed – no value",IF(OR(G%d="",H%d=""),"Not confirmed – no source",IF(OR(K%d="",NOT(ISNUMBER(L%d))),"Not confirmed – not reviewed",IF(G%d="Manufacturer declaration (not verified)","Not confirmed – unverified source","Confirmed")))))' % ((r,) * 7)),
        dict(kind="calc", align="center", v=lambda r, i: '=IF(OR(B%d="",NOT(ISNUMBER(J%d))),"",IF(YEAR(TODAY())-J%d>5,"Check for update","OK"))' % (r, r, r)),
    ], height=48)
    for nm, col in (("FL_ID", "B"), ("FL_TYPE", "D"), ("FL_UNIT", "E"), ("FL_VAL", "F"), ("FL_SRC", "H"), ("FL_STAT", "M"), ("FL_AGE", "N")):
        add_name(nm, sh.title, "%s%d:%s%d" % (col, f, col, l))
    ws = sh.ws
    ws.conditional_formatting.add("M%d:M%d" % (f, l), FormulaRule(formula=['M%d="Confirmed"' % f], **GREEN_CF))
    ws.conditional_formatting.add("M%d:M%d" % (f, l), FormulaRule(formula=['LEFT(M%d,3)="Not"' % f], **RED_CF))
    ws.conditional_formatting.add("N%d:N%d" % (f, l), FormulaRule(formula=['N%d="Check for update"' % f], **AMBER_CF))
    ws.auto_filter.ref = "B%d:N%d" % (f - 1, l)
    sh.freeze("D%d" % f)
    return sh


def verification(results_path):
    """Static record of the last verification run (shared/verify.py). Expected values were typed from the guide, not read from the workbook."""
    sh = S("Verification", tab="375623", widths={"A": 2, "B": 14, "C": 52, "D": 22, "E": 26, "F": 18, "G": 18, "H": 10, "I": 40}, standard=False)
    sh.span_end = "I"
    sh.cpl = 200
    data = json.load(open(results_path)) if results_path and os.path.exists(results_path) else None
    sh.head("Verification – points logic tested against the guide",
            "Each test forces a value into the workbook (at a threshold and just below it), recalculates, and compares the result with the value typed from the guide page. "
            "This is a record of the last run on the worked example. After editing Guideline Values or formulas, run shared/verify.py again and rebuild.")
    if not data:
        sh.text(["Not run yet for this build."], bullet=False, italic=True)
        return sh
    res = data["results"]
    npass = sum(1 for r in res if r["passed"])
    sh.kv("Run date", data["date"], "calc")
    sh.kv("Tests", len(res), "calc", "0")
    sh.kv("Passed", npass, "res", "0")
    sh.kv("Failed", len(res) - npass, "res", "0")
    sh.blank()

    def show(d):
        return "; ".join("%s = %s" % (k, (round(v, 6) if isinstance(v, float) else v)) for k, v in d.items()) if d else ""

    rows = res
    f, l = grid(sh, ["Credit", "Test", "Scenario", "Value forced", "Expected (guide)", "Workbook result", "Result", "Guide reference"], len(rows), [
        dict(kind="label", v=lambda r, i: rows[i]["credit"]),
        dict(kind="label", v=lambda r, i: rows[i]["test"]),
        dict(kind="label", v=lambda r, i: show(rows[i]["scenario"]) or "Base (worked example)"),
        dict(kind="label", v=lambda r, i: show(rows[i]["inputs"]) or "–"),
        dict(kind="label", v=lambda r, i: show(rows[i]["expected"])),
        dict(kind="label", v=lambda r, i: show(rows[i]["actual"])),
        dict(kind="label", align="center", v=lambda r, i: "Pass" if rows[i]["passed"] else "FAIL"),
        dict(kind="label", v=lambda r, i: rows[i]["source"]),
    ], height=32)
    ws = sh.ws
    ws.conditional_formatting.add("H%d:H%d" % (f, l), FormulaRule(formula=['H%d="Pass"' % f], **GREEN_CF))
    ws.conditional_formatting.add("H%d:H%d" % (f, l), FormulaRule(formula=['H%d="FAIL"' % f], **RED_CF))
    ws.auto_filter.ref = "B%d:I%d" % (f - 1, l)
    sh.freeze("D%d" % f)
    return sh


def snapshots(sc, metrics, title):
    """metrics: list of (label, formula, number format)."""
    sh = S("Snapshots & Timeline", tab="375623", widths={"A": 2, "B": 44, "C": 14, "D": 22, "E": 14, "F": 22, "G": 14, "H": 22, "I": 16, "J": 30}, standard=False)
    sh.span_end = "J"
    sh.cpl = 200
    sh.head("Snapshots and Timeline – what was submitted, what changed, and what is due",
            "At each submission: copy the 'Current' columns and use Paste Special > Values into the precertification or certification columns, and enter the date. "
            "Changes are flagged automatically so the certification narrative can explain them. The timeline follows the IGBC renewal process for precertified projects (w.e.f. 1 Sep 2020).")
    sh.section("1. Certification timeline")
    sh.kv("Registration date", None, "in", "dd-mmm-yyyy", name="TL_Reg")
    sh.kv("Precertification awarded on", None, "in", "dd-mmm-yyyy", name="TL_Pre")
    sh.kv("Precertification validity (years)", 3, "in", "0", name="TL_Years")
    sh.kv("Precertification valid until", '=IF(ISNUMBER(TL_Pre),EDATE(TL_Pre,12*TL_Years),"")', "calc", "dd-mmm-yyyy", name="TL_Expiry")
    sh.kv("Last six-monthly project update submitted on", None, "in", "dd-mmm-yyyy", name="TL_LastUpd")
    sh.kv("Next six-monthly update due", '=IF(ISNUMBER(TL_LastUpd),EDATE(TL_LastUpd,6),IF(ISNUMBER(TL_Pre),EDATE(TL_Pre,6),""))', "calc", "dd-mmm-yyyy", name="TL_Next")
    sh.kv("Six-monthly update status", '=IF(NOT(ISNUMBER(TL_Next)),"N/A",IF(TL_Next<TODAY(),"Overdue – update IGBC (needed for the one-year validity extension)",IF(TL_Next-TODAY()<=30,"Due within 30 days","On track")))', "res", name="TL_UpdStat")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Precertification validity status", '=IF(NOT(ISNUMBER(TL_Expiry)),"N/A",IF(TL_Expiry<TODAY(),"Expired – renewal needed (virtual audit; re-application if updates were not submitted)",IF(TL_Expiry-TODAY()<=90,"Expires within 90 days – request renewal","Valid")))', "res", name="TL_ValStat")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Target date for final certification submission", None, "in", "dd-mmm-yyyy", name="TL_Cert")
    sh.note_row("Renewal (IGBC, w.e.f. 1 Sep 2020): with regular six-monthly updates, validity is extended by one year at a time at no fee on request. Without updates, a virtual audit and a fresh precertification application are needed (as a new project if the design has changed).")
    sh.section("2. Credit snapshot")
    for col, t in (("C", "Current points"), ("D", "Current status"), ("E", "Precert points"), ("F", "Precert status"), ("G", "Cert points"), ("H", "Cert status"), ("I", "Change since precert"), ("J", "Flag")):
        pass
    sh.kv("Precertification snapshot date", None, "in", "dd-mmm-yyyy", col="E")
    sh.kv("Certification snapshot date", None, "in", "dd-mmm-yyyy", col="G")
    sh.header(["Credit", "Current points", "Current status", "Precert points", "Precert status", "Cert points", "Cert status", "Change since precert", "Flag"], height=32)
    f = sh.r
    for cid in credit_ids(sc):
        r = sh.r
        sh.cell("B%d" % r, cid, border=True, bold=True)
        sh.cell("C%d" % r, '=IFERROR(INDEX(SC_CALC,MATCH(B%d,SC_ID,0))&"","")' % r, "calc", align="center")
        sh.cell("D%d" % r, '=IFERROR(INDEX(SC_STAT,MATCH(B%d,SC_ID,0)),"")' % r, "calc")
        sh.cell("E%d" % r, None, "in", align="center")
        sh.cell("F%d" % r, None, "in")
        sh.cell("G%d" % r, None, "in", align="center")
        sh.cell("H%d" % r, None, "in")
        sh.cell("I%d" % r, '=IF(E%d="","",IFERROR(VALUE(C%d)-VALUE(E%d),IF(C%d=E%d&"",0,"changed")))' % (r, r, r, r, r), "calc", "+0;-0;0", align="center")
        sh.cell("J%d" % r, '=IF(E%d="","",IF(OR(AND(ISNUMBER(I%d),I%d<>0),I%d="changed",D%d<>F%d),"Changed – explain at certification","Same"))' % (r, r, r, r, r, r), "calc")
        sh.r += 1
    l = sh.r - 1
    sh.cf_status("J%d:J%d" % (f, l))
    sh.ws.conditional_formatting.add("J%d:J%d" % (f, l), FormulaRule(formula=['LEFT(J%d,7)="Changed"' % f], **AMBER_CF))
    add_name("SN_FLAG", sh.title, "J%d:J%d" % (f, l))
    sh.section("3. Key project figures")
    sh.header(["Figure", "Current", "", "Precert value", "", "Cert value", "", "Change since precert", "Flag"])
    f2 = sh.r
    for lab, fm, nf in metrics:
        r = sh.r
        sh.cell("B%d" % r, lab, border=True)
        sh.cell("C%d" % r, "=IFERROR(%s,\"\")" % fm, "calc", nf, align="center")
        sh.cell("E%d" % r, None, "in", nf, align="center")
        sh.cell("G%d" % r, None, "in", nf, align="center")
        sh.cell("I%d" % r, '=IF(OR(E%d="",C%d=""),"",IF(AND(ISNUMBER(C%d),ISNUMBER(E%d)),C%d-E%d,IF(C%d&""=E%d&"",0,"changed")))' % ((r,) * 8), "calc", nf, align="center")
        sh.cell("J%d" % r, '=IF(I%d="","",IF(OR(I%d="changed",AND(ISNUMBER(I%d),ABS(I%d)>0.000001)),"Changed – explain at certification","Same"))' % ((r,) * 4), "calc")
        sh.r += 1
    l2 = sh.r - 1
    sh.ws.conditional_formatting.add("J%d:J%d" % (f2, l2), FormulaRule(formula=['LEFT(J%d,7)="Changed"' % f2], **AMBER_CF))
    sh.ws.conditional_formatting.add("J%d:J%d" % (f2, l2), FormulaRule(formula=['J%d="Same"' % f2], **GREEN_CF))
    add_name("SN_FLAG2", sh.title, "J%d:J%d" % (f2, l2))
    sh.freeze("A4")
    return sh


def opportunity(opps):
    """opps: (credit, metric, achieved, T-range expr, P-range expr, strict, unit label, unit base expr or None)."""
    sh = S("Next Points", tab="548235", widths={"A": 2, "B": 11, "C": 36, "D": 12, "E": 11, "F": 12, "G": 11, "H": 12, "I": 14, "J": 16, "K": 10, "L": 10}, standard=False)
    sh.span_end = "L"
    sh.cpl = 190
    sh.head("Next Points – how far each credit is from its next point",
            "For every credit with a points ladder: the next threshold, the gap in % and in physical units, and a ranking by relative gap (smallest first). "
            "Use it to find the cheapest route to the next certification level. Credits targeted 'No' are left out of the ranking.")
    sh.kv("Claimed points now", "=Total_Points", "calc", "0")
    sh.kv("Points needed for the next level", '=IF(Total_Points>=MAX(LAD_LEVEL_T),0,INDEX(LAD_LEVEL_T,MATCH(Total_Points,LAD_LEVEL_T,1)+1)-Total_Points)', "res", "0", name="NP_Need")
    sh.blank()
    f, l = grid(sh, ["Credit", "Metric", "Achieved", "Current points", "Next threshold", "Points there", "Gain", "Gap (%-points)", "Gap in units", "Unit", "Rank"], len(opps), [
        dict(kind="label", v=lambda r, i: opps[i][0]), dict(kind="label", v=lambda r, i: opps[i][1]),
        dict(kind="calc", fmt="0.0%", v=lambda r, i: '=IFERROR(%s,"")' % opps[i][2]),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IF(D{r}="",0,IFERROR(INDEX({P},MATCH(D{r}{s},{T},1)),0))'.format(r=r, T=opps[i][3], P=opps[i][4], s="-0.000000001" if opps[i][5] else "")),
        dict(kind="calc", fmt="0.0%", v=lambda r, i: '=IFERROR(IF(D{r}="",INDEX({T},2),INDEX({T},MATCH(D{r}{s},{T},1)+1)),"")'.format(r=r, T=opps[i][3], s="-0.000000001" if opps[i][5] else "")),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IFERROR(IF(D{r}="",INDEX({P},2),INDEX({P},MATCH(D{r}{s},{T},1)+1)),"")'.format(r=r, T=opps[i][3], P=opps[i][4], s="-0.000000001" if opps[i][5] else "")),
        dict(kind="calc", fmt="0", v=lambda r, i: '=IF(OR(F%d="",G%d=""),"",G%d-E%d)' % (r, r, r, r)),
        dict(kind="calc", fmt="0.0%", v=lambda r, i: '=IF(OR(F%d="",H%d=""),"",MAX(0,F%d-N(D%d))%s)' % (r, r, r, r, "+0.0001" if opps[i][5] else "")),
        dict(kind="calc", fmt="#,##0", v=lambda r, i: ('=IF(I%d="","",I%d*(%s))' % (r, r, opps[i][7])) if opps[i][7] else ""),
        dict(kind="label", v=lambda r, i: opps[i][6]),
        dict(kind="calc", fmt="0", v=lambda r, i: ""),
    ], height=32)
    # ranking helper in column N (hidden): relative gap per point gained, excluding credits targeted No
    for i, r in enumerate(range(f, l + 1)):
        cid = opps[i][0]
        sh.ws["N%d" % r].value = '=IF(OR(D%d="",H%d="",N(H%d)<=0,IFERROR(INDEX(SC_TARGET,MATCH(B%d,SC_ID,0)),"")="No"),"",I%d/MAX(F%d,0.0001)/H%d+ROW()/10000000)' % (r, r, r, r, r, r, r)
        sh.ws["L%d" % r].value = '=IF(N%d="","",COUNTIF($N$%d:$N$%d,"<"&N%d)+1)' % (r, f, l, r)
    sh.ws.column_dimensions["N"].hidden = True
    add_name("NP_RANK", sh.title, "L%d:L%d" % (f, l))
    sh.section("Easiest five (smallest relative gap per point)")
    sh.header(["Rank", "Credit", "Metric", "Gain", "Gap (%-points)", "Gap in units", "Unit"])
    for k in range(1, 6):
        r = sh.r
        m = 'MATCH(%d,$L$%d:$L$%d,0)' % (k, f, l)
        sh.cell("B%d" % r, k, border=True, align="center")
        for col, src, fm in (("C", "B", None), ("D", "C", None), ("E", "H", "0"), ("F", "I", "0.0%"), ("G", "J", "#,##0"), ("H", "K", None)):
            sh.cell("%s%d" % (col, r), '=IFERROR(IF(INDEX($%s$%d:$%s$%d,%s)&""="","",INDEX($%s$%d:$%s$%d,%s)),"")' % (src, f, src, l, m, src, f, src, l, m), "calc", fm)
        sh.r += 1
    sh.note_row("Gap is the increase in the metric needed to reach the next threshold. 'Gap in units' converts it into the quantity to add (m2, kL, kWh and so on) using the project's own totals. Ranking ignores cost; add cost estimates on the Scorecard.")
    sh.freeze("A4")
    return sh


def dashboard(sc, title, rating):
    from openpyxl.chart import BarChart, Reference
    sh = S("Dashboard", tab="375623", widths={"A": 2, "B": 34, "C": 14, "D": 14, "E": 14, "F": 14, "G": 4, "H": 30, "I": 18}, standard=False)
    sh.span_end = "I"
    sh.cpl = 160
    sh.head("Dashboard – " + title, "One-page project status for client meetings and portfolio reviews. Everything on this page is calculated.")
    sh.kv("Project", "=Proj_Name", "calc", span=4)
    sh.kv("Rating system", rating, "calc", span=4)
    sh.kv("Stage", "=Proj_Stage", "calc")
    sh.kv("Claimed points (Yes credits)", "=Total_Points", "res", "0")
    sh.kv("Certification level on claimed points", "=Cert_Level", "res")
    sh.kv("Potential points (with Maybe credits)", "=Total_Potential", "calc", "0")
    sh.kv("Points needed for the next level", "=NP_Need", "calc", "0")
    sh.kv("Mandatory requirements", "=Mandatory_All", "res")
    sh.cf_status("C%d" % (sh.r - 1))
    sh.kv("Documentation progress (this stage)", "=DT_Pct", "calc", FMT_PCT)
    sh.kv("Data completeness", "=DR_Pct", "calc", FMT_PCT)
    sh.kv("Open IGBC queries / overdue", '=QT_Open&" / "&QT_Overdue', "calc")
    sh.kv("Review checks needing attention", "=RV_Open", "calc", "0")
    sh.kv("Six-monthly update", "=TL_UpdStat", "calc")
    sh.section("Points by category")
    sh.header(["Category", "Available", "Claimed", "Potential", "Calculated"])
    f = sh.r
    for cat, items in sc:
        r = sh.r
        sh.cell("B%d" % r, cat, border=True)
        sh.cell("C%d" % r, '=SUMIFS(SC_MAX,SC_CAT,B%d)' % r, "calc", "0", align="center")
        sh.cell("D%d" % r, '=SUMIFS(SC_CLAIM,SC_CAT,B%d)' % r, "res", "0", align="center")
        sh.cell("E%d" % r, '=D%d+SUMIFS(SC_POT,SC_CAT,B%d)' % (r, r), "calc", "0", align="center")
        sh.cell("F%d" % r, '=SUMIFS(SC_CALC,SC_CAT,B%d)' % r, "calc", "0", align="center")
        sh.r += 1
    l = sh.r - 1
    ch = BarChart()
    ch.type = "bar"
    ch.style = 10
    ch.title = "Points by category"
    ch.y_axis.title = "Points"
    data = Reference(sh.ws, min_col=3, max_col=5, min_row=f - 1, max_row=l)
    cats = Reference(sh.ws, min_col=2, min_row=f, max_row=l)
    ch.add_data(data, titles_from_data=True)
    ch.set_categories(cats)
    ch.height = 8.5
    ch.width = 17
    sh.ws.add_chart(ch, "H4")
    sh.section("Portfolio summary row (copy this row into the portfolio tracker)")
    hdr = ["Project", "Rating", "Stage", "Claimed", "Level", "Potential", "Mandatory", "Docs %", "Data %", "Open queries", "Review items", "Next update due"]
    vals = ["=Proj_Name", rating, "=Proj_Stage", "=Total_Points", "=Cert_Level", "=Total_Potential", "=Mandatory_All", "=DT_Pct", "=DR_Pct", "=QT_Open", "=RV_Open", '=IF(ISNUMBER(TL_Next),TL_Next,"")']
    fmts = [None, None, None, "0", None, "0", None, "0%", "0%", "0", "0", "dd-mmm-yy"]
    r = sh.r
    for j, (h, v, fm) in enumerate(zip(hdr, vals, fmts)):
        col = CL(2 + j)
        sh.cell("%s%d" % (col, r), h, "hdr")
        sh.cell("%s%d" % (col, r + 1), v, "calc", fm)
    for j in range(len(hdr)):
        sh.ws.column_dimensions[CL(2 + j)].width = max(sh.ws.column_dimensions[CL(2 + j)].width or 10, 13)
    add_name("PF_ROW", sh.title, "B%d:%s%d" % (r + 1, CL(1 + len(hdr)), r + 1))
    sh.r += 3
    return sh


def protect_all(wb, skip=("README",)):
    """Lock every cell except yellow inputs; protect sheets without a password (Review > Unprotect Sheet to edit structure)."""
    from openpyxl.styles import Protection
    unlocked = Protection(locked=False)
    for ws in wb.worksheets:
        if ws.title in skip:
            continue
        for row in ws.iter_rows():
            for c in row:
                try:
                    rgb = c.fill.fgColor.rgb if c.fill and c.fill.fill_type == "solid" else None
                except Exception:
                    rgb = None
                if isinstance(rgb, str) and rgb.upper().endswith("FFF2CC"):
                    c.protection = unlocked
        p = ws.protection
        p.sheet = True
        p.formatColumns = False
        p.formatRows = False
        p.formatCells = False
        p.autoFilter = False
        p.sort = False
        p.selectLockedCells = False
        p.selectUnlockedCells = False
