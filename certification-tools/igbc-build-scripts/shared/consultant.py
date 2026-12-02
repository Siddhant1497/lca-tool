"""Consultant input templates: generate one Excel file per consultant from the project workbook's input tables,
and import filled templates back into a project workbook.

  python3 consultant.py make   <blank workbook.xlsx> <spec module> <output folder> <rating label>
  python3 consultant.py import <project workbook.xlsx> <output workbook.xlsx> <spec module> <filled template.xlsx> [more templates...]

A spec module defines SPECS = [(stakeholder, template sheet name, workbook sheet, header text, key header), ...].
Only input (yellow) columns are copied; calculated columns are never written. Import fills the first empty rows of each table
and never overwrites existing entries.
"""
import sys, os, re, importlib, datetime
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as CL

FN = "Times New Roman"
IN = "FFF2CC"
THIN = Side(style="thin", color="A6A6A6")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def is_input(c):
    try:
        return c.fill.fill_type == "solid" and str(c.fill.fgColor.rgb).upper().endswith(IN)
    except Exception:
        return False


def locate(ws, header_text):
    """Return (header_row, first_data_row, last_data_row, [(col_index, header label)]) for the table whose header row contains header_text."""
    for r in range(1, ws.max_row + 1):
        for c in range(1, min(ws.max_column, 40) + 1):
            if ws.cell(r, c).value == header_text:
                cols = []
                for k in range(1, min(ws.max_column, 40) + 1):
                    h = ws.cell(r, k).value
                    if h not in (None, "") and is_input(ws.cell(r + 1, k)):
                        cols.append((k, str(h)))
                key = cols[0][0]
                last = r + 1
                while last + 1 <= ws.max_row and is_input(ws.cell(last + 1, key)):
                    last += 1
                return r, r + 1, last, cols
    raise KeyError("Table '%s' not found on %s" % (header_text, ws.title))


def list_values(wb, formula):
    """Resolve a list data-validation formula to its values."""
    f = formula.strip()
    if f.startswith('"'):
        return [x for x in f.strip('"').split(",")]
    dn = wb.defined_names.get(f.lstrip("="))
    if dn is None:
        return None
    m = re.match(r"^'?(.*?)'?!\$?([A-Z]+)\$?(\d+):\$?([A-Z]+)\$?(\d+)$", dn.attr_text)
    if not m:
        return None
    ws = wb[m.group(1)]
    return [ws["%s%d" % (m.group(2), r)].value for r in range(int(m.group(3)), int(m.group(5)) + 1) if ws["%s%d" % (m.group(2), r)].value not in (None, "")]


def dv_for(ws, col, row):
    addr = "%s%d" % (CL(col), row)
    for dv in ws.data_validations.dataValidation:
        if dv.type == "list" and addr in dv.sqref:
            return dv.formula1
    return None


def make(blank, spec_mod, outdir, rating):
    specs = importlib.import_module(spec_mod).SPECS
    wb = load_workbook(blank)
    os.makedirs(outdir, exist_ok=True)
    by = {}
    for st, tname, sheet, header, key in specs:
        by.setdefault(st, []).append((tname, sheet, header, key))
    made = []
    for st, tables in by.items():
        out = Workbook()
        info = out.active
        info.title = "Read me"
        info.column_dimensions["A"].width = 110
        lines = ["%s – input template for %s" % (rating, st),
                 "Fill the yellow cells on each sheet, one row per item, and return this file. Do not rename sheets or columns.",
                 "Drop-down columns accept only the listed values. Leave a row blank if it does not apply.",
                 "The project team imports this file into the IGBC calculation workbook; calculations and checks run there.",
                 "Generated %s." % datetime.date.today().strftime("%d %b %Y")]
        for i, t in enumerate(lines):
            c = info.cell(i + 1, 1, t)
            c.font = Font(name=FN, size=14 if i == 0 else 11, bold=(i == 0))
            c.alignment = Alignment(wrap_text=True)
        lists = out.create_sheet("Lists")
        lists.sheet_state = "hidden"
        lcol = 1
        for tname, sheet, header, key in tables:
            ws = wb[sheet]
            hr, f, l, cols = locate(ws, header)
            t = out.create_sheet(tname[:31])
            for j, (k, h) in enumerate(cols):
                c = t.cell(1, j + 1, h)
                c.font = Font(name=FN, size=11, bold=True)
                c.fill = PatternFill("solid", fgColor="D9EAD3")
                c.border = BOX
                c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
                t.column_dimensions[CL(j + 1)].width = max(14, min(40, len(h) + 4))
                fmt = ws.cell(f, k).number_format
                for r in range(2, (l - f + 1) + 2):
                    cc = t.cell(r, j + 1)
                    cc.fill = PatternFill("solid", fgColor=IN)
                    cc.border = BOX
                    cc.font = Font(name=FN, size=11, color="0000FF")
                    cc.number_format = fmt
                dvf = dv_for(ws, k, f)
                if dvf:
                    vals = list_values(wb, dvf)
                    if vals:
                        for i, v in enumerate(vals):
                            lists.cell(i + 1, lcol, v)
                        ref = "Lists!$%s$1:$%s$%d" % (CL(lcol), CL(lcol), len(vals))
                        dv = DataValidation(type="list", formula1=ref, allow_blank=True)
                        t.add_data_validation(dv)
                        dv.add("%s2:%s%d" % (CL(j + 1), CL(j + 1), (l - f + 1) + 1))
                        lcol += 1
            t.row_dimensions[1].height = 48
            t.freeze_panes = "A2"
            t["A1"].comment = None
        fn = os.path.join(outdir, "%s – %s input template.xlsx" % (rating, st.replace("/", "-")))
        out.save(fn)
        made.append(fn)
    return made


def do_import(project, outpath, spec_mod, templates):
    specs = importlib.import_module(spec_mod).SPECS
    wb = load_workbook(project)
    report = []
    for tf in templates:
        tw = load_workbook(tf, data_only=True)
        for st, tname, sheet, header, key in specs:
            if tname[:31] not in tw.sheetnames:
                continue
            t = tw[tname[:31]]
            ws = wb[sheet]
            hr, f, l, cols = locate(ws, header)
            heads = [t.cell(1, j + 1).value for j in range(len(cols))]
            if heads != [h for _, h in cols]:
                report.append("%s / %s: column headings do not match the workbook – skipped" % (os.path.basename(tf), tname))
                continue
            keyc = cols[0][0]
            free = [r for r in range(f, l + 1) if all(ws.cell(r, k).value in (None, "") for k, _ in cols)]
            rows = []
            for r in range(2, t.max_row + 1):
                vals = [t.cell(r, j + 1).value for j in range(len(cols))]
                if any(v not in (None, "") for v in vals):
                    rows.append(vals)
            if len(rows) > len(free):
                report.append("%s / %s: %d rows supplied but only %d free rows – extra rows not imported" % (os.path.basename(tf), tname, len(rows), len(free)))
            n = 0
            for vals, r in zip(rows, free):
                for (k, _), v in zip(cols, vals):
                    if v not in (None, ""):
                        ws.cell(r, k).value = v
                n += 1
            report.append("%s / %s: %d row(s) imported into '%s'" % (os.path.basename(tf), tname, n, sheet))
    wb.save(outpath)
    return report


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if sys.argv[1] == "make":
        for p in make(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]):
            print("made", p)
    else:
        for line in do_import(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]):
            print(line)
