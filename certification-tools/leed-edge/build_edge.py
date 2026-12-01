"""EDGE documentation workbook (any typology) and narrative content, in the layout the Evidence Desk reads.

The EDGE App does the savings calculation; this workbook tracks the measures you selected, the value entered in the
App, the design-stage and post-construction evidence for each, and the certification level from the App's savings.
Measure names are the common EDGE measures; enter the measure code from your EDGE version and typology in column C.
Certification thresholds are editable cells (check them against the current EDGE certification protocol).
"""
import json, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Protection
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_leed import F, GREEN, LIGHT, HEAD, STATUSES, font, name, style_row, inp

DESIGN = "Design"
POST = "Post-construction"
# (category code, category, [(measure name, unit of the value entered in the App, [design docs], [post-construction docs])])
MEASURES = [
    ("EN", "Energy", [
        ("Reduced window-to-wall ratio", "%", ["Elevations and window schedule with WWR calculation per facade"], ["As-built elevations / photographs of each facade"]),
        ("Reflective roof (solar reflectivity)", "SRI or reflectivity", ["Roof specification and manufacturer data showing reflectivity"], ["Purchase invoice and photographs of the installed roof finish"]),
        ("Reflective exterior walls", "reflectivity", ["Wall finish specification with reflectivity / colour data"], ["Photographs of the finished facade; paint invoice"]),
        ("External shading devices", "shading factor", ["Facade sections and shading calculation (AASF)"], ["Photographs of installed shading"]),
        ("Insulation of roof", "U-value W/m2K", ["Roof section and U-value calculation; insulation datasheet"], ["Insulation invoice, delivery note and site photographs"]),
        ("Insulation of exterior walls", "U-value W/m2K", ["Wall sections and U-value calculation; insulation datasheet"], ["Insulation invoice and site photographs"]),
        ("High-performance glass", "U-value / SHGC", ["Glass specification with U-value, SHGC and VLT"], ["Glass invoice and supplier certificate; photographs of labels"]),
        ("Natural ventilation / ceiling fans", "", ["Plans showing openable areas or ceiling fan layout"], ["Photographs; fan invoices"]),
        ("Efficient air conditioning (cooling system)", "COP / EER", ["HVAC schedule with efficiency at rated conditions"], ["Equipment nameplates, invoices and commissioning report"]),
        ("Efficient water heating (solar / heat pump)", "", ["Hot water system design and equipment data"], ["Installed equipment photographs and invoices"]),
        ("Efficient lighting (internal and common areas)", "W/m2 or lm/W", ["Lighting layout and fixture schedule with wattage / efficacy"], ["Fixture invoices and photographs"]),
        ("Lighting controls / occupancy sensors", "", ["Controls layout and sensor specifications"], ["Photographs of installed sensors; invoices"]),
        ("Smart meters / energy monitoring", "", ["Metering single-line diagram"], ["Meter photographs and invoices"]),
        ("On-site renewable energy (solar PV)", "kWp", ["PV layout, capacity and yield estimate"], ["PV invoices, commissioning report and photographs"]),
    ]),
    ("WA", "Water", [
        ("Low-flow showerheads", "L/min", ["Plumbing fixture schedule and cut-sheets with flow rate"], ["Invoices and photographs of installed showerheads"]),
        ("Low-flow wash basin faucets", "L/min", ["Fixture schedule and cut-sheets"], ["Invoices and photographs"]),
        ("Low-flow kitchen faucets", "L/min", ["Fixture schedule and cut-sheets"], ["Invoices and photographs"]),
        ("Efficient water closets (dual / single flush)", "L/flush", ["Fixture schedule and cut-sheets"], ["Invoices and photographs"]),
        ("Water-efficient urinals", "L/flush", ["Fixture schedule and cut-sheets"], ["Invoices and photographs"]),
        ("Rainwater harvesting", "m3", ["RWH design: catchment, storage and use"], ["Photographs of tanks; commissioning"]),
        ("Grey / black water treatment and reuse", "m3/day", ["STP design and reuse plumbing"], ["STP commissioning and photographs"]),
        ("Water-efficient landscaping / irrigation", "", ["Landscape plan, species and irrigation design"], ["Photographs of landscape and irrigation"]),
        ("Condensate water recovery", "", ["HVAC condensate recovery design"], ["Photographs"]),
    ]),
    ("MA", "Materials", [
        ("Floor slabs", "specification", ["Structural drawings / BOQ with slab specification and thickness"], ["Concrete delivery records and photographs"]),
        ("Roof construction", "specification", ["Roof sections and specification"], ["Invoices and photographs"]),
        ("External walls", "specification", ["Wall sections and block / brick specification"], ["Block invoices and photographs"]),
        ("Internal walls", "specification", ["Wall specification"], ["Invoices and photographs"]),
        ("Flooring", "specification", ["Finishes schedule"], ["Invoices and photographs"]),
        ("Window frames", "specification", ["Window schedule with frame material"], ["Invoices and photographs"]),
        ("Roof and wall insulation material", "specification", ["Insulation specification"], ["Invoices and photographs"]),
    ]),
]


def build(out):
    wb = Workbook()
    labels = []
    ws = wb.active
    ws.title = "README"
    ws["B2"] = "EDGE – Documentation Workbook"
    font(ws, "B2", 16, True, GREEN)
    for i, t in enumerate([
            "The EDGE App calculates the savings. This workbook tracks the measures selected, the value entered in the App, and the evidence for each measure at design and post-construction stage.",
            "Enter the measure codes from your EDGE version and typology in the Scorecard (column C). Measure names are the common EDGE measures; add or rename rows to match your App report.",
            "Enter the App's final savings for energy, water and embodied energy in materials on Project Inputs. The certification level uses the thresholds on Project Inputs: check them against the current EDGE certification protocol.",
            "Works with the IGBC Evidence Desk: it fills the Document Tracker, inputs and grids from your project folder, pending your review."]):
        ws.cell(4 + i, 2, "• " + t).font = Font(name=F, size=12)
        ws.cell(4 + i, 2).alignment = Alignment(wrap_text=True)
    ws.column_dimensions["B"].width = 130

    pi = wb.create_sheet("Project Inputs")
    pi["B2"] = "Project Inputs and EDGE results"
    font(pi, "B2", 16, True, GREEN)
    fields = [("Project name", "Proj_Name"), ("EDGE project ID", "Proj_ID"), ("City / country", "Proj_City"), ("Review stage", "Proj_Stage"),
              ("EDGE typology (Homes, Offices, Retail, Hospitality, Hospitals, Education...)", "Proj_Type"), ("Total site area (m2)", "Site_Area"),
              ("Gross internal area (m2)", "GFA"), ("Certification body / auditor", "Proj_Auditor"),
              ("Energy savings from the EDGE App", "EDGE_Energy"), ("Water savings from the EDGE App", "EDGE_Water"), ("Embodied energy savings in materials from the EDGE App", "EDGE_Materials"),
              ("Operational energy covered by on-site / off-site renewables or offsets", "EDGE_Renew"),
              ("Threshold: minimum savings in each of energy, water and materials (EDGE Certified)", "TH_Base"), ("Threshold: energy savings for EDGE Advanced", "TH_Adv"),
              ("Threshold: renewables / offsets share for EDGE Zero Carbon", "TH_Zero")]
    for i, (lab, nm) in enumerate(fields):
        r = 5 + i
        pi.cell(r, 2, lab)
        style_row(pi, r, 2, 2)
        inp(pi.cell(r, 3))
        name(wb, nm, "Project Inputs", "$C$%d" % r)
        labels.append((nm, lab, "Project Inputs"))
        if nm.startswith(("EDGE_", "TH_")):
            pi.cell(r, 3).number_format = "0%"
    pi["C8"] = "Design stage"
    dv = DataValidation(type="list", formula1='"Design stage,Post-construction"', allow_blank=True)
    pi.add_data_validation(dv)
    dv.add("C8")
    pi["C17"], pi["C18"], pi["C19"] = 0.2, 0.4, 1.0
    for rr in (17, 18, 19):
        pi.cell(rr, 4, "check against the current EDGE protocol").font = Font(name=F, size=10, italic=True, color="A35B00")
    r = 21
    pi.cell(r, 2, "Certification level (from the savings above)")
    pi.cell(r, 3, '=IF(OR(EDGE_Energy="",EDGE_Water="",EDGE_Materials=""),"Enter the App savings",IF(AND(EDGE_Energy>=TH_Base,EDGE_Water>=TH_Base,EDGE_Materials>=TH_Base),'
                  'IF(EDGE_Energy>=TH_Adv,IF(N(EDGE_Renew)>=TH_Zero,"EDGE Zero Carbon","EDGE Advanced"),"EDGE Certified"),"Not yet certifiable"))')
    style_row(pi, r, 2, 3, LIGHT, True)
    name(wb, "Cert_Level", "Project Inputs", "$C$%d" % r)
    labels.append(("Cert_Level", "EDGE certification level", "Project Inputs"))
    pi.column_dimensions["B"].width = 70
    pi.column_dimensions["C"].width = 26
    pi.column_dimensions["D"].width = 36
    pi.protection.sheet = True

    sc = wb.create_sheet("Scorecard", 1)
    sc["B1"] = "Scorecard and Measure Tracker – EDGE"
    font(sc, "B1", 16, True, GREEN)
    sc["B2"] = "Mark each measure Yes / Maybe / No as selected in the EDGE App, and enter the App's code and value. Measures marked No are left out of the narratives."
    font(sc, "B2", 11, italic=True)
    sc["B4"], sc["C4"], sc["B5"], sc["C5"] = "Project", "=Proj_Name", "Certification level", "=Cert_Level"
    hdr = 8
    for j, h in enumerate(["ID", "Measure", "EDGE code (your version)", "Unit", "Target", "Value entered in the App", "Status", "Responsible", "Documents ready", "Notes"]):
        sc.cell(hdr, 2 + j, h)
    style_row(sc, hdr, 2, 11, HEAD, True)
    dvt = DataValidation(type="list", formula1='"Yes,Maybe,No"', allow_blank=True)
    dvs = DataValidation(type="list", formula1='"Not started,In progress,Ready,Submitted,Accepted by auditor,Query raised"', allow_blank=True)
    sc.add_data_validation(dvt)
    sc.add_data_validation(dvs)
    r = hdr + 1
    first = r
    dt_rows = []
    cats = []
    for code, cat, ms in MEASURES:
        sc.cell(r, 2, cat)
        style_row(sc, r, 2, 11, LIGHT, True)
        sc.merge_cells(start_row=r, start_column=2, end_row=r, end_column=6)
        r += 1
        items = []
        for k, (mname, unit, d1, d2) in enumerate(ms, 1):
            mid = "%s m%02d" % (code, k)
            sid = mid.replace(" ", "_")
            sc.cell(r, 2, mid)
            sc.cell(r, 3, mname)
            sc.cell(r, 5, unit)
            sc.cell(r, 6, "Maybe")
            sc.cell(r, 8, "Not started")
            sc.cell(r, 10, '=IFERROR(IF(COUNTIFS(DT_TAB,"{0}",DT_DOC,"{1}*")=0,"",(COUNTIFS(DT_TAB,"{0}",DT_DOC,"{1}*",DT_STAT,"Ready")+COUNTIFS(DT_TAB,"{0}",DT_DOC,"{1}*",DT_STAT,"Submitted"))/COUNTIFS(DT_TAB,"{0}",DT_DOC,"{1}*")),"")'.format(code, mid))
            sc.cell(r, 10).number_format = "0%"
            style_row(sc, r, 2, 11)
            for c in (4, 6, 7, 8, 9, 11):
                inp(sc.cell(r, c))
            dvt.add(sc.cell(r, 6))
            dvs.add(sc.cell(r, 8))
            name(wb, "VAL_" + sid, "Scorecard", "$G$%d" % r)
            name(wb, "ST_" + sid, "Scorecard", "$H$%d" % r)
            name(wb, "CODE_" + sid, "Scorecard", "$D$%d" % r)
            labels += [("VAL_" + sid, "%s – value entered in the EDGE App" % mname, "Scorecard"), ("ST_" + sid, "%s – status" % mname, "Scorecard"),
                       ("CODE_" + sid, "%s – EDGE code" % mname, "Scorecard")]
            for d in d1:
                dt_rows.append((code, "%s %s: %s" % (mid, mname, d), DESIGN))
            for d in d2:
                dt_rows.append((code, "%s %s: %s" % (mid, mname, d), POST))
            items.append((mid, mname, unit))
            r += 1
        cats.append((code, cat, items))
    last = r - 1
    name(wb, "SC_ID", "Scorecard", "$B$%d:$B$%d" % (first, last))
    name(wb, "SC_TARGET", "Scorecard", "$F$%d:$F$%d" % (first, last))
    for col, w in zip("BCDEFGHIJK", (10, 46, 16, 16, 10, 18, 20, 16, 12, 30)):
        sc.column_dimensions[col].width = w
    sc.freeze_panes = "B%d" % (hdr + 1)
    sc.protection.sheet = True

    for code, cat, items in cats:
        cs = wb.create_sheet(code)
        cs["B2"] = "%s – %s measures" % (code, cat)
        font(cs, "B2", 16, True, GREEN)
        rr = 4
        for mid, mname, unit in items:
            cs.cell(rr, 2, "%s  %s" % (mid, mname))
            style_row(cs, rr, 2, 3, LIGHT, True)
            rr += 1
            cs.cell(rr, 2, "Specification / product and how it meets the value entered in the App")
            style_row(cs, rr, 2, 2)
            inp(cs.cell(rr, 3))
            nm = "NOTE_" + mid.replace(" ", "_")
            name(wb, nm, code, "$C$%d" % rr)
            labels.append((nm, "%s – specification notes" % mname, code))
            rr += 2
        grid = {"EN": ("Equipment and envelope products", ["Product (make and model)", "Product type", "Certification", "Certificate no. / validity", "Rated value", "Unit"]),
                "WA": ("Plumbing fixtures", ["Make and model", "Fixture category", "Quantity", "Cutsheet flow (L/min or L/flush)", "Cutsheet test pressure", "Value entered in the App"]),
                "MA": ("Materials by building element", ["Material (BOQ line)", "Building element", "Specification", "Quantity", "BOQ unit", "Notes"])}[code]
        cs.cell(rr, 2, grid[0])
        font(cs, "B%d" % rr, 13, True)
        rr += 1
        for j, h in enumerate(grid[1]):
            cs.cell(rr, 2 + j, h)
        style_row(cs, rr, 2, 1 + len(grid[1]), HEAD, True)
        for k in range(1, 51):
            for j in range(len(grid[1])):
                inp(cs.cell(rr + k, 2 + j))
        if code == "WA":
            dv = DataValidation(type="list", formula1='"Showerhead,Wash basin faucet,Kitchen faucet,WC - full flush,WC - half flush,Urinal,Other"', allow_blank=True)
            cs.add_data_validation(dv)
            dv.add("C%d:C%d" % (rr + 1, rr + 50))
        for col, w in zip("BCDEFGH", (60, 40, 20, 22, 18, 18, 18)):
            cs.column_dimensions[col].width = w
        cs.protection.sheet = True

    dt = wb.create_sheet("Document Tracker", 1)
    dt["B1"] = "Document Tracker – evidence for every measure, design and post-construction"
    font(dt, "B1", 16, True, GREEN)
    h = 10
    for j, t in enumerate(["Credit tab", "Document", "Stage", "Needed now?", "Status", "Responsible", "Due date", "File name / reference", "Remarks", "Overdue?"]):
        dt.cell(h, 2 + j, t)
    style_row(dt, h, 2, 11, HEAD, True)
    rr = h + 1
    for code, doc, stage in dt_rows:
        dt.cell(rr, 2, code)
        dt.cell(rr, 3, doc)
        dt.cell(rr, 4, stage)
        mid = doc.split(" ", 2)[0] + " " + doc.split(" ", 2)[1]
        dt.cell(rr, 5, '=IF(IFERROR(INDEX(SC_TARGET,MATCH("{0}",SC_ID,0)),"Maybe")="No","No",IF(OR(D{1}="Design",Proj_Stage="Post-construction"),"Yes","No"))'.format(mid.rstrip(":"), rr))
        dt.cell(rr, 6, "Not started")
        dt.cell(rr, 11, '=IF(OR(H{0}="",F{0}="Ready",F{0}="Submitted",F{0}="Not applicable"),"",IF(H{0}<TODAY(),"Overdue",""))'.format(rr))
        style_row(dt, rr, 2, 11)
        for c in (6, 7, 8, 9, 10):
            inp(dt.cell(rr, c))
        dt.cell(rr, 8).number_format = "dd-mmm-yyyy"
        rr += 1
    last = rr - 1
    dv = DataValidation(type="list", formula1='"%s"' % STATUSES, allow_blank=True)
    dt.add_data_validation(dv)
    dv.add("F%d:F%d" % (h + 1, last))
    for nm, col in (("DT_TAB", "B"), ("DT_DOC", "C"), ("DT_NOW", "E"), ("DT_STAT", "F")):
        name(wb, nm, "Document Tracker", "$%s$%d:$%s$%d" % (col, h + 1, col, last))
    for i, (a, b) in enumerate([("Review stage", "=Proj_Stage"), ("Documents needed now", '=COUNTIF(DT_NOW,"Yes")'),
                                ("Of which ready or submitted", '=COUNTIFS(DT_NOW,"Yes",DT_STAT,"Ready")+COUNTIFS(DT_NOW,"Yes",DT_STAT,"Submitted")'),
                                ("Not applicable", '=COUNTIFS(DT_NOW,"Yes",DT_STAT,"Not applicable")'), ("Documentation progress", '=IF(C5-C7>0,C6/(C5-C7),"")')]):
        dt.cell(4 + i, 2, a)
        dt.cell(4 + i, 3, b)
        style_row(dt, 4 + i, 2, 3)
    dt["C8"].number_format = "0%"
    for col, w in zip("BCDEFGHIJK", (10, 80, 16, 11, 22, 16, 13, 34, 26, 10)):
        dt.column_dimensions[col].width = w
    dt.freeze_panes = "B%d" % (h + 1)
    dt.protection.sheet = True

    ni = wb.create_sheet("Name Index")
    ni["B1"] = "Name Index – named cells used by formulas and narratives"
    font(ni, "B1", 14, True, GREEN)
    for j, t in enumerate(["Name", "Label", "Sheet"]):
        ni.cell(4, 2 + j, t)
    style_row(ni, 4, 2, 4, HEAD, True)
    for i, (nm, lab, sh) in enumerate(sorted(labels)):
        for j, v in enumerate((nm, lab, sh)):
            ni.cell(5 + i, 2 + j, v)
        style_row(ni, 5 + i, 2, 4)
    ni.column_dimensions["B"].width = 18
    ni.column_dimensions["C"].width = 70
    ni.protection.sheet = True
    for s in wb.worksheets:
        s.sheet_view.showGridLines = False
    fn = os.path.join(out, "EDGE_Documentation_Workbook.xlsx")
    wb.save(fn)

    secs = [{"title": "Project summary", "credits": [{"id": "Project", "name": "Project description", "pts": "", "tab": "Project Inputs",
             "intent": "{{Proj_Name|@}} ({{Proj_Type|@}}, {{Proj_City|@}}; EDGE project {{Proj_ID|@}}) is pursuing EDGE certification.",
             "approach": ["Gross internal area {{GFA|#,##0}} m2. The EDGE App shows savings of {{EDGE_Energy|0%}} in energy, {{EDGE_Water|0%}} in water and {{EDGE_Materials|0%}} in embodied energy in materials."],
             "evidence": ["EDGE App project report for the {{Proj_Stage|@}} [[report date and version]]."], "result": "Certification level on these savings: {{Cert_Level|@}}.", "preempt": []}]}]
    for code, cat, items in cats:
        cr = []
        for mid, mname, unit in items:
            sid = mid.replace(" ", "_")
            m = next(x for c_, _, xs in MEASURES if c_ == code for x in xs if x[0] == mname)
            cr.append({"id": mid, "name": mname, "pts": "EDGE measure {{CODE_%s|@}}" % sid, "tab": code,
                       "intent": "Claim %s in the EDGE App with the value supported by project documents." % mname.lower(),
                       "approach": ["Value entered in the EDGE App: {{VAL_%s|@}} %s." % (sid, unit), "Specification: {{NOTE_%s|@}} [[product, make and model, quantity, drawing numbers]]."],
                       "evidence": ["Design stage: %s [[document reference]]." % d for d in m[2]] + ["Post-construction: %s [[document reference]]." % d for d in m[3]],
                       "result": "Status: {{ST_%s|@}}." % sid, "preempt": []})
        secs.append({"title": cat, "credits": cr})
    with open(os.path.join(out, "narratives", "edge.json"), "w", encoding="utf-8") as fh:
        json.dump(secs, fh, ensure_ascii=False, indent=1)
    return fn


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(os.path.join(out, "narratives"), exist_ok=True)
    print(build(out))
