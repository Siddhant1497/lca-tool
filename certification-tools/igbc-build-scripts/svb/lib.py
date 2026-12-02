"""Helper library for the IGBC Green New Buildings workbook builder."""
import math
from copy import copy
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.utils import get_column_letter as CL

FN = "Times New Roman"


def fnt(sz=11, b=False, i=False, color="000000"):
    return Font(name=FN, size=sz, bold=b, italic=i, color=color)


def fill(hex_):
    return PatternFill("solid", fgColor=hex_)


F_IN = fill("FFF2CC")     # input (yellow)
F_CALC = fill("DDEBF7")   # calculated (light blue)
F_RES = fill("C6E0B4")    # result (light green)
F_HDR = fill("D9EAD3")    # table header
F_SEC = fill("EAF4E4")    # section band
F_NOTE = fill("F2F2F2")
F_WARN = fill("FCE4D6")

THIN = Side(style="thin", color="A6A6A6")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
BOTTOM = Border(bottom=Side(style="medium", color="548235"))

FMT_AREA = "#,##0.00"
FMT_INT = "#,##0"
FMT_PCT = "0.0%"
FMT_NUM = "#,##0.00"
FMT_RS = "#,##0"

GREEN_CF = dict(fill=fill("C6EFCE"), font=Font(name=FN, size=11, bold=True, color="006100"))
RED_CF = dict(fill=fill("FFC7CE"), font=Font(name=FN, size=11, bold=True, color="9C0006"))
AMBER_CF = dict(fill=fill("FFEB9C"), font=Font(name=FN, size=11, bold=True, color="7F6000"))

WB = None          # set by init()
NAMES = {}         # defined name -> reference
REG = {}           # registered input cells for testing: key -> (sheet, addr)
RESULTS = {}       # credit id -> dict(points=ref, status=ref, ...)
DOCS = []          # (sheet, document, stage, row) registered by common.docs()
LABELS = {}        # defined name -> (label, sheet) for named kv cells


def init():
    global WB
    WB = Workbook()
    WB.remove(WB.active)
    return WB


def add_name(name, sheet, addr):
    """Create a workbook-level defined name for a single cell or range (addr without $)."""
    ref = "'%s'!%s" % (sheet, absref(addr))
    WB.defined_names[name] = DefinedName(name, attr_text=ref)
    NAMES[name] = ref
    return name


def absref(addr):
    if ":" in addr:
        a, b = addr.split(":")
        return absref(a) + ":" + absref(b)
    col = "".join(ch for ch in addr if ch.isalpha())
    row = "".join(ch for ch in addr if ch.isdigit())
    return "$%s$%s" % (col, row)


def q(sheet):
    return "'%s'" % sheet


class S:
    """Sheet wrapper with a running row pointer and styled writers."""

    def __init__(self, title, widths=None, tab=None, standard=True):
        self.ws = WB.create_sheet(title)
        self.title = title
        self.r = 1
        if tab:
            self.ws.sheet_properties.tabColor = tab
        self.ws.sheet_view.showGridLines = False
        if standard:
            widths = widths or {"A": 2, "B": 46, "C": 15, "D": 15, "E": 15, "F": 15, "G": 15, "H": 15, "I": 44}
        for k, v in (widths or {}).items():
            self.ws.column_dimensions[k].width = v
        self.span_end = "I"
        self.cpl = 190

    # ---------- primitives ----------
    def cell(self, addr, value=None, kind=None, fmt=None, bold=False, italic=False, wrap=True,
             align=None, size=11, border=True, color="000000"):
        c = self.ws[addr]
        if value is not None:
            c.value = value
        c.font = fnt(size, bold, italic, color)
        if kind == "in":
            c.fill = F_IN
            c.font = fnt(size, bold, italic, "0000FF")
        elif kind == "calc":
            c.fill = F_CALC
        elif kind == "res":
            c.fill = F_RES
            c.font = fnt(size, True, italic, color)
        elif kind == "hdr":
            c.fill = F_HDR
            c.font = fnt(size, True)
        elif kind == "warn":
            c.fill = F_WARN
        elif kind == "note":
            c.fill = F_NOTE
        if fmt:
            c.number_format = fmt
        c.alignment = Alignment(wrap_text=wrap, vertical="center", horizontal=align)
        if border and kind in ("in", "calc", "res", "hdr", "warn", "note"):
            c.border = BORDER
        return c

    def dv_list(self, addr_range, formula_or_list):
        if isinstance(formula_or_list, (list, tuple)):
            f = '"%s"' % ",".join(formula_or_list)
        else:
            f = formula_or_list.lstrip("=")
        dv = DataValidation(type="list", formula1=f, allow_blank=True, showErrorMessage=False)
        self.ws.add_data_validation(dv)
        dv.add(addr_range)

    def dv_num(self, addr_range, lo=0, hi=None):
        dv = DataValidation(type="decimal", operator="greaterThanOrEqual" if hi is None else "between",
                            formula1=str(lo), formula2=None if hi is None else str(hi), allow_blank=True,
                            showErrorMessage=True, errorTitle="Invalid entry",
                            error="Enter a number" + ("" if hi is None else " between %s and %s" % (lo, hi)))
        self.ws.add_data_validation(dv)
        dv.add(addr_range)

    def cf_status(self, addr_range):
        r = self.ws
        first = addr_range.split(":")[0].replace("$", "")
        r.conditional_formatting.add(addr_range, FormulaRule(formula=['LEFT(%s,3)="Not"' % first], **RED_CF))
        r.conditional_formatting.add(addr_range, FormulaRule(formula=['OR(%s="Compliant",%s="Yes",LEFT(%s,5)="Meets")' % (first, first, first)], **GREEN_CF))
        r.conditional_formatting.add(addr_range, FormulaRule(formula=['OR(LEFT(%s,5)="Enter",LEFT(%s,5)="Check",LEFT(%s,3)="N/A")' % (first, first, first)], **AMBER_CF))

    # ---------- layout ----------
    def head(self, text, sub=None):
        self.ws["B%d" % self.r] = text
        self.ws["B%d" % self.r].font = fnt(16, True, color="375623")
        self.ws.row_dimensions[self.r].height = 24
        self.r += 1
        if sub:
            self.ws.merge_cells("B%d:%s%d" % (self.r, self.span_end, self.r))
            self.ws["B%d" % self.r] = sub
            self.ws["B%d" % self.r].font = fnt(11, False, True, "595959")
            self.ws["B%d" % self.r].alignment = Alignment(wrap_text=True, vertical="top")
            self.ws.row_dimensions[self.r].height = 15 * max(1, math.ceil(len(sub) / self.cpl))
            self.r += 1
        self.r += 1

    def section(self, text):
        self.r += 1 if self.r > 1 else 0
        for col in range(2, openpyxl_col(self.span_end) + 1):
            c = self.ws.cell(self.r, col)
            c.fill = F_SEC
            c.border = BOTTOM
        c = self.ws["B%d" % self.r]
        c.value = text
        c.font = fnt(14, True, color="375623")
        self.ws.row_dimensions[self.r].height = 21
        self.r += 1

    def sub(self, text):
        c = self.ws["B%d" % self.r]
        c.value = text
        c.font = fnt(13, True)
        self.r += 1

    def text(self, lines, bullet=True, italic=False, color="000000", kind=None):
        if isinstance(lines, str):
            lines = [lines]
        for ln in lines:
            t = ("• " + ln) if bullet else ln
            self.ws.merge_cells("B%d:%s%d" % (self.r, self.span_end, self.r))
            c = self.ws["B%d" % self.r]
            c.value = t
            c.font = fnt(11, False, italic, color)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if kind == "warn":
                c.fill = F_WARN
            self.ws.row_dimensions[self.r].height = 15.5 * max(1, math.ceil(len(t) / self.cpl))
            self.r += 1

    def kv(self, label, value=None, kind="in", fmt=None, note=None, key=None, name=None, col="C",
           bold=False, dv=None, label_bold=False, span=None):
        r = self.r
        lc = self.ws["B%d" % r]
        lc.value = label
        lc.font = fnt(11, label_bold)
        lc.alignment = Alignment(wrap_text=True, vertical="center")
        addr = "%s%d" % (col, r)
        self.cell(addr, value, kind, fmt, bold=bold)
        if span:
            last = chr(ord(col) + span - 1)
            for cc in range(ord(col) + 1, ord(last) + 1):
                self.ws["%s%d" % (chr(cc), r)].fill = copy(self.ws[addr].fill)
                self.ws["%s%d" % (chr(cc), r)].border = BORDER
            self.ws.merge_cells("%s%d:%s%d" % (col, r, last, r))
        if note:
            ncell = self.ws["I%d" % r]
            ncell.value = note
            ncell.font = fnt(10, False, True, "595959")
            ncell.alignment = Alignment(wrap_text=True, vertical="center")
        if key:
            REG[key] = (self.title, addr)
        if name:
            add_name(name, self.title, addr)
            LABELS[name] = (label, self.title)
        if dv:
            self.dv_list(addr, dv)
        # row height for long labels / notes
        need = max(math.ceil(len(label) / 46), math.ceil(len(note or "") / 50) if note else 1, 1)
        if need > 1:
            self.ws.row_dimensions[r].height = 15.5 * need
        self.r += 1
        return addr

    def header(self, labels, start_col=2, height=None):
        r = self.r
        maxlen = 1
        for i, lab in enumerate(labels):
            col = start_col + i
            c = self.ws.cell(r, col)
            c.value = lab
            c.font = fnt(11, True)
            c.fill = F_HDR
            c.border = BORDER
            c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
            w = self.ws.column_dimensions[CL(col)].width or 12
            maxlen = max(maxlen, math.ceil(len(str(lab)) / max(w * 0.95, 4)))
        self.ws.row_dimensions[r].height = height or 15.5 * maxlen + 2
        self.r += 1
        return r

    def blank(self, n=1):
        self.r += n

    def freeze(self, addr):
        self.ws.freeze_panes = addr

    def note_row(self, text, kind="note"):
        self.ws.merge_cells("B%d:%s%d" % (self.r, self.span_end, self.r))
        c = self.ws["B%d" % self.r]
        c.value = text
        c.font = fnt(10, False, True, "595959")
        c.alignment = Alignment(wrap_text=True, vertical="top")
        self.ws.row_dimensions[self.r].height = 14 * max(1, math.ceil(len(text) / (self.cpl + 15)))
        self.r += 1


def openpyxl_col(letter):
    from openpyxl.utils import column_index_from_string
    return column_index_from_string(letter)


def ref(sheet, addr):
    return "%s!%s" % (q(sheet), absref(addr))


def ladder_pts(val, tname, pname):
    """Points from an ascending ladder (thresholds incl. a leading 0 row). Blank/non-numeric -> 0."""
    return "IF(ISNUMBER(%s),IFERROR(INDEX(%s,MATCH(%s,%s,1)),0),0)" % (val, pname, val, tname)


def ladder_gt(val, tname, pname):
    """Like ladder_pts but the threshold must be exceeded (strictly greater than)."""
    return "IF(ISNUMBER(%s),IFERROR(INDEX(%s,MATCH(%s-0.000000001,%s,1)),0),0)" % (val, pname, val, tname)
