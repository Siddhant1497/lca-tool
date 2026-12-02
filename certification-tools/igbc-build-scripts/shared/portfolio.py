"""Portfolio tracker: one row per project, read from each project workbook's Dashboard summary row (named PF_ROW).

  python3 portfolio.py <output.xlsx> [project workbook ...]      (no projects = blank template)
"""
import sys, os, re, json, shutil, subprocess, tempfile, datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation

RECALC = "/root/.claude/skills/synced/61f5681e-407a-4ab5-bb13-c683fe3b471e_2aa6caa8-d278-4d79-a09e-4f0d814388b7/xlsx/scripts/recalc.py"
FN = "Times New Roman"
HDR = ["Project", "Rating", "Stage", "Claimed points", "Level", "Potential points", "Mandatory", "Docs ready", "Data complete", "Open IGBC queries", "Review items", "Next update due"]
EXTRA = ["Client", "Project lead", "Next action", "Workbook file"]
FMT = [None, None, None, "0", None, "0", None, "0%", "0%", "0", "0", "dd-mmm-yy"]
THIN = Side(style="thin", color="A6A6A6")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def read_row(path):
    tmp = tempfile.mkdtemp()
    w = os.path.join(tmp, "p.xlsx")
    shutil.copy(path, w)
    subprocess.run([sys.executable, RECALC, w, "300"], capture_output=True, text=True)
    wb = load_workbook(w, data_only=True)
    dn = wb.defined_names.get("PF_ROW")
    m = re.match(r"^'?(.*?)'?!\$?([A-Z]+)\$?(\d+):\$?([A-Z]+)\$?(\d+)$", dn.attr_text)
    ws = wb[m.group(1)]
    from openpyxl.utils import column_index_from_string as ci
    r = int(m.group(3))
    return [ws.cell(r, c).value for c in range(ci(m.group(2)), ci(m.group(4)) + 1)]


def build(out, projects):
    wb = Workbook()
    ws = wb.active
    ws.title = "Portfolio"
    ws["B1"] = "IGBC Portfolio Tracker"
    ws["B1"].font = Font(name=FN, size=16, bold=True, color="375623")
    ws["B2"] = ("One row per project. Rows are filled from each project workbook's Dashboard summary row (copy and paste values, or ask for the automatic consolidation). "
                "Updated %s." % datetime.date.today().strftime("%d %b %Y"))
    ws["B2"].font = Font(name=FN, size=11, italic=True, color="595959")
    ws.merge_cells("B2:Q2")
    heads = HDR + EXTRA
    for j, h in enumerate(heads):
        c = ws.cell(4, 2 + j, h)
        c.font = Font(name=FN, size=11, bold=True)
        c.fill = PatternFill("solid", fgColor="D9EAD3")
        c.border = BOX
        c.alignment = Alignment(wrap_text=True, horizontal="center", vertical="center")
        ws.column_dimensions[chr(66 + j)].width = 40 if j == 0 else (26 if h in ("Mandatory", "Next action", "Workbook file") else 14)
    ws.row_dimensions[4].height = 32
    rows = [(read_row(p) + ["", "", "", os.path.basename(p)]) for p in projects]
    n = max(len(rows), 40)
    for i in range(n):
        r = 5 + i
        vals = rows[i] if i < len(rows) else [None] * len(heads)
        for j, v in enumerate(vals):
            c = ws.cell(r, 2 + j, v)
            c.font = Font(name=FN, size=11)
            c.border = BOX
            c.fill = PatternFill("solid", fgColor="FFF2CC")
            if j < len(FMT) and FMT[j]:
                c.number_format = FMT[j]
    last = 4 + n
    red = dict(fill=PatternFill("solid", fgColor="FFC7CE"), font=Font(name=FN, size=11, bold=True, color="9C0006"))
    green = dict(fill=PatternFill("solid", fgColor="C6EFCE"), font=Font(name=FN, size=11, bold=True, color="006100"))
    amber = dict(fill=PatternFill("solid", fgColor="FFEB9C"), font=Font(name=FN, size=11, bold=True, color="7F6000"))
    ws.conditional_formatting.add("H5:H%d" % last, FormulaRule(formula=['LEFT(H5,3)="Not"'], **red))
    ws.conditional_formatting.add("H5:H%d" % last, FormulaRule(formula=['H5="Compliant"'], **green))
    ws.conditional_formatting.add("M5:M%d" % last, FormulaRule(formula=['AND(ISNUMBER(M5),M5<TODAY())'], **red))
    ws.conditional_formatting.add("K5:K%d" % last, FormulaRule(formula=['N(K5)>0'], **amber))
    ws.freeze_panes = "C5"
    ws.auto_filter.ref = "B4:%s%d" % (chr(65 + len(heads)), last)
    s = wb.create_sheet("Summary")
    s["B1"] = "Portfolio summary"
    s["B1"].font = Font(name=FN, size=16, bold=True, color="375623")
    items = [("Projects", '=COUNTA(Portfolio!B5:B%d)' % last), ("Platinum", '=COUNTIF(Portfolio!F5:F%d,"Platinum")' % last), ("Gold", '=COUNTIF(Portfolio!F5:F%d,"Gold")' % last),
             ("Silver", '=COUNTIF(Portfolio!F5:F%d,"Silver")' % last), ("Certified", '=COUNTIF(Portfolio!F5:F%d,"Certified")' % last),
             ("Below Certified", '=COUNTIF(Portfolio!F5:F%d,"Below*")' % last), ("Mandatory not met", '=COUNTIF(Portfolio!H5:H%d,"Not*")' % last),
             ("Open IGBC queries (total)", '=SUM(Portfolio!K5:K%d)' % last), ("Six-monthly updates overdue", '=COUNTIFS(Portfolio!M5:M%d,"<"&TODAY())' % last)]
    for i, (lab, f) in enumerate(items):
        s.cell(3 + i, 2, lab).font = Font(name=FN, size=11)
        c = s.cell(3 + i, 3, f)
        c.font = Font(name=FN, size=11, bold=True)
        c.fill = PatternFill("solid", fgColor="DDEBF7")
        c.border = BOX
    s.column_dimensions["B"].width = 34
    s.column_dimensions["C"].width = 14
    wb.save(out)
    return len(rows)


if __name__ == "__main__":
    print("projects:", build(sys.argv[1], sys.argv[2:]))
