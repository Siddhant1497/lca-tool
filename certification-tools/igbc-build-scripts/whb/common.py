"""Shared credit-sheet helpers."""
import math
import lib
from lib import *

TAB = {"PPD": "548235", "PFO": "375623", "TE": "7F6000", "EE": "BF8F00", "WC": "2E75B6", "RM": "7F7F7F", "HWB": "C55A11", "IDO": "7030A0"}


def new_credit(name, title, sub, cat):
    sh = S(name, tab=TAB[cat])
    sh.head(title, sub)
    return sh


def requirement(sh, lines, heading="1. Guideline requirement (with addenda)"):
    sh.section(heading)
    sh.text(lines)


def _eq(x):
    return x if (x is None or str(x).startswith("=")) else "=" + str(x)


def result(sh, cid, pts=None, stat=None, mr=None, maxpts=None, heading="Result", fmt_pts="0"):
    pts, stat, mr = _eq(pts), _eq(stat), _eq(mr)
    sh.section(heading)
    if mr is not None:
        a = sh.kv("Mandatory requirement", mr, "res", name="R_%s_MR" % cid, bold=True)
        sh.cf_status(a)
    if pts is not None:
        sh.kv("Points achieved by calculation" + (" (maximum %s)" % maxpts if maxpts else ""), pts, "res", fmt_pts, name="R_%s_PTS" % cid, bold=True)
        lib.LABELS["R_%s_PTS" % cid] = ("Points calculated for " + cid.replace("_", " "), sh.title)
    if stat is not None:
        a = sh.kv("Status", stat, "res", name="R_%s_STAT" % cid, bold=True)
        sh.cf_status(a)


def docs(sh, items, heading="Documents to submit"):
    """items: list of (document, stage) where stage in Precert / Certification / Both."""
    sh.section(heading)
    r = sh.r
    for i, h in enumerate(["Document", "", "", "Stage", "Status", "File name / reference"]):
        pass
    cells = [("B", "Document"), ("E", "Stage"), ("F", "Status"), ("G", "File name / reference")]
    for col, lab in cells:
        sh.cell("%s%d" % (col, r), lab, "hdr", align="center")
    for col in ("C", "D", "H", "I"):
        sh.cell("%s%d" % (col, r), None, "hdr")
    sh.ws.merge_cells("B%d:D%d" % (r, r))
    sh.ws.merge_cells("G%d:I%d" % (r, r))
    sh.r += 1
    first = sh.r
    for doc, stage in items:
        r = sh.r
        sh.ws.merge_cells("B%d:D%d" % (r, r))
        sh.cell("B%d" % r, doc, border=True)
        for col in ("C", "D"):
            sh.ws["%s%d" % (col, r)].border = BORDER
        sh.cell("E%d" % r, stage, border=True, align="center")
        sh.cell("F%d" % r, "Not started", "in", align="center")
        lib.DOCS.append((sh.title, doc, stage, r))
        sh.ws.merge_cells("G%d:I%d" % (r, r))
        sh.cell("G%d" % r, None, "in")
        for col in ("H", "I"):
            sh.ws["%s%d" % (col, r)].border = BORDER
        sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(doc) / 62))
        sh.r += 1
    sh.dv_list("F%d:F%d" % (first, sh.r - 1), ["Not started", "In progress", "Ready", "Not applicable"])


def yn(sh, items, label="Measure", opts="L_YesNoNA", remark=True):
    """Yes/No checklist. Returns the range of the answer column (absolute, with sheet)."""
    r = sh.r
    sh.cell("B%d" % r, label, "hdr", align="center")
    sh.cell("C%d" % r, "Provided?", "hdr", align="center")
    sh.cell("D%d" % r, "Remarks / drawing reference", "hdr", align="center")
    for col in "EFGH":
        sh.cell("%s%d" % (col, r), None, "hdr")
    sh.ws.merge_cells("D%d:H%d" % (r, r))
    sh.r += 1
    first = sh.r
    for it in items:
        r = sh.r
        sh.cell("B%d" % r, it, border=True)
        sh.cell("C%d" % r, None, "in", align="center")
        sh.ws.merge_cells("D%d:H%d" % (r, r))
        sh.cell("D%d" % r, None, "in")
        for col in "EFGH":
            sh.ws["%s%d" % (col, r)].border = BORDER
        sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(it) / 46))
        sh.r += 1
    last = sh.r - 1
    sh.dv_list("C%d:C%d" % (first, last), opts)
    return first, last


def rng(sh, first, last, col="C", absolute=True):
    return "%s!$%s$%d:$%s$%d" % (q(sh.title), col, first, col, last)


def all_yes(rngtxt):
    """Formula text: Compliant when every row is Yes or N/A."""
    return ('IF(COUNTBLANK({r})=ROWS({r}),"Enter data",IF(COUNTIF({r},"Yes")+COUNTIF({r},"N/A")=ROWS({r}),"Compliant","Not compliant"))').format(r=rngtxt)


def num(x):
    return "N(%s)" % x


def grid(sh, headers, nrows, cols, height=None, start_col=2):
    """Write a table. cols: list of dicts {kind:'in'|'calc'|'label', fmt, v:value-or-callable(r,i), align, dv}.
    Returns (first,last) rows."""
    sh.header(headers, start_col=start_col, height=height)
    first = sh.r
    for i in range(nrows):
        r = sh.r
        for j, c in enumerate(cols):
            col = CL(start_col + j)
            v = c.get("v")
            if callable(v):
                v = v(r, i)
            kind = c.get("kind", "in")
            if kind == "label":
                sh.cell("%s%d" % (col, r), v, border=True, align=c.get("align"))
            else:
                sh.cell("%s%d" % (col, r), v, kind, c.get("fmt"), align=c.get("align", "center" if c.get("fmt") else None))
            if c.get("dv"):
                sh.dv_list("%s%d" % (col, r), c["dv"])
        sh.r += 1
    return first, sh.r - 1


def colrng(sh, first, last, col):
    return "%s%d:%s%d" % (col, first, col, last)


def nm_range(sh, name, first, last, col):
    add_name(name, sh.title, colrng(sh, first, last, col))
    return name


def pick(owner, tenant):
    """Formula text choosing the owner or tenant expression."""
    return "IF(Is_Tenant=1,%s,%s)" % (tenant, owner)
