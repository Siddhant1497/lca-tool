"""Helpers for writing worked-example data into a built workbook (by label, by table header or by defined name)."""
import re
from openpyxl import load_workbook


class Filler:
    def __init__(self, path):
        self.wb = load_workbook(path)

    def find(self, sheet, label, nth=1, col='B', exact=False):
        ws = self.wb[sheet]
        k = 0
        for r in range(1, ws.max_row + 1):
            v = ws['%s%d' % (col, r)].value
            if isinstance(v, str) and ((v == label) if exact else v.lower().startswith(label.lower())):
                k += 1
                if k == nth:
                    return r
        raise KeyError((sheet, label))

    def put(self, sheet, label, value, col='C', nth=1, exact=False):
        self.wb[sheet]['%s%d' % (col, self.find(sheet, label, nth, exact=exact))].value = value

    def grid(self, sheet, header_first, rows, nth=1, col0='B'):
        ws = self.wb[sheet]
        r0 = self.find(sheet, header_first, nth, exact=True) + 1
        c0 = ord(col0) - 64
        for i, row in enumerate(rows):
            for j, v in enumerate(row):
                if v is not None:
                    ws.cell(r0 + i, c0 + j).value = v

    def setn(self, name, value):
        dn = self.wb.defined_names[name]
        m = re.match(r"^'?(.*?)'?!\$?([A-Z]+)\$?(\d+)$", dn.attr_text)
        self.wb[m.group(1)]['%s%s' % (m.group(2), m.group(3))].value = value

    def yes_all(self, sheet, value='Yes'):
        ws = self.wb[sheet]
        for dv in ws.data_validations.dataValidation:
            if dv.formula1 and 'L_YesNo' in dv.formula1:
                for rg in str(dv.sqref).split():
                    cells = ws[rg]
                    if not isinstance(cells, tuple):
                        cells = ((cells,),)
                    for row in cells:
                        if not isinstance(row, tuple):
                            row = (row,)
                        for c in row:
                            if c.column_letter == 'C' and c.value is None and ws['B%d' % c.row].value not in (None, ''):
                                c.value = value

    def save(self, out):
        self.wb.save(out)
