"""Build the green material database: CSVs per subfolder, folder READMEs, the submission workbook
and declaration letter templates.

    python3 material-database/build_database.py

Data lives in seed_data.py. Re-running overwrites the generated files, so keep project work in a
copy of the workbook (13_Submission_Templates/...), not in the generated original.
"""
import csv
import os
import sys
from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seed_data as D  # noqa: E402
import manufacturer_data as M  # noqa: E402

BUILD_DATE = date.today().isoformat()

FOLDERS = {
    "00": ("00_Credit_Criteria", None, "Every material-related credit across IGBC NB v3, IGBC Green Homes v3, IGBC Green Interiors v2, GRIHA v2019, GRIHA v6, EDGE v3 and LEED v4.1."),
    "01": ("01_Recycled_Content", {"Recycled content", "Salvaged / reused", "Reuse"}, "Recycled content by material type, ISO 14021 definitions and how each rating system values it."),
    "02": ("02_GreenPro_and_Ecolabels", {"Eco-labelled products"}, "Accepted eco-labels and GreenPro product leads found online. Every lead must be checked on ciigreenpro.com before use."),
    "03": ("03_Paints_and_Coatings_Low_VOC", {"Low VOC"}, "VOC limits for paints and coatings, and the paint register."),
    "04": ("04_Adhesives_and_Sealants_Low_VOC", {"Low VOC"}, "VOC limits for adhesives and sealants, and the adhesive/sealant register."),
    "05": ("05_Wood_Composite_Wood_Furniture_Flooring", {"Wood", "Composite wood", "Furniture", "Flooring"}, "Certified and rapidly renewable wood, no-added-urea-formaldehyde composite wood, furniture emissions and flooring labels."),
    "06": ("06_Local_Materials", {"Local / regional"}, "Local material rules: 400 km (IGBC NB, Homes), 500 km road distance (IGBC Interiors), 160 km (LEED)."),
    "07": ("07_Alternative_Materials_Fly_Ash_GGBS", {"Alternative materials", "C&D waste"}, "Fly ash, GGBS, slag cement, RCA, M-sand, C&D waste products and the relevant BIS standards."),
    "08": ("08_Heat_Island_SRI_Roofing_Paving", {"Heat island / SRI"}, "SRI thresholds, generic SRI values and cool-roof product data."),
    "09": ("09_Insulation_and_Refrigerants_ODP_GWP", {"Refrigerants / ODP-GWP", "Refrigerants / insulation"}, "CFC/HCFC/HFC-free insulation and refrigerants, ODP and GWP values."),
    "10": ("10_Water_Fixtures", {"Plumbing fixtures"}, "IGBC baseline flow rates and fixture register."),
    "11": ("11_Glazing", None, "Glazing performance data (VLT, SHGC, U-value) for energy-model and envelope submissions."),
    "12": ("12_EDGE_and_Embodied_Carbon", {"Embodied carbon", "EPD", "Ingredients", "Recycled content / responsible sourcing"}, "EDGE material measures (MEM01-MEM11) and LEED product disclosure credits."),
    "13": ("13_Submission_Templates", None, "The submission workbook and declaration letter templates."),
    "14": ("14_EPD_and_Product_Disclosures", {"EPD", "Ingredients"}, "EPD-certified products registered for India (International EPD System, 457 EPDs), the LEED v4.1 product disclosure programmes (EPD, HPD, Declare, C2C, CSR, FSC, GREENGUARD/CDPH) with how each is valued, and where to verify them. Also every EPD on the International EPD System owned by brands sold in India (India / Asia / ME / global plants first; other regions in a separate file)."),
    "15": ("15_Manufacturer_Product_Data", None, "Product-level green data from manufacturers' own documents (TDS, PIS, EPD, product pages) for the brands most used in India: VOC, recycled content, fly ash / slag share, SRI, glazing values, flow rates, formaldehyde class, NRC / LR. Every value carries its source link and a status (SOURCE-REPORTED, CLAIM-ONLY, VERIFY). Also how many GreenPro listings each brand has."),
}

# ── helpers ──────────────────────────────────────────────────────────────────

def folder(key):
    p = os.path.join(HERE, FOLDERS[key][0])
    os.makedirs(p, exist_ok=True)
    return p


def write_csv(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)


def criteria_for(topics):
    return [r for r in D.CRITERIA if r[3] in topics]


def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


# ── CSV library + READMEs ───────────────────────────────────────────────────

REGISTER_HINT = {
    "01": ("recycled_content_register_TEMPLATE.csv", ["Material", "Manufacturer", "Brand / model", "Material cost (INR)", "Pre-consumer %", "Post-consumer %", "Evidence (letter / EPD / TDS ref)", "Invoice no."]),
    "02": ("ecolabel_certificate_tracker_TEMPLATE.csv", ["Product", "Manufacturer", "Label", "Certificate no.", "Valid till", "Invoice date", "Material cost (INR)", "Credit(s) claimed"]),
    "03": ("paint_register_TEMPLATE.csv", ["Product", "Manufacturer", "Application (interior wall / ceiling / exterior)", "VOC category (lookup key)", "VOC g/L less water", "Litres applied", "Area m2", "TDS ref", "Lead content (ppm)"]),
    "04": ("adhesive_sealant_register_TEMPLATE.csv", ["Product", "Manufacturer", "Use", "VOC category (lookup key)", "VOC g/L less water", "Litres / kg used", "TDS ref"]),
    "05": ("wood_register_TEMPLATE.csv", ["Product", "Manufacturer", "Wood type (FSC/PEFC / rapidly renewable / composite-agri / recycled waste wood / conventional)", "CoC certificate no.", "NAUF (Y/N)", "Material cost (INR)", "Invoice no."]),
    "06": ("local_material_register_TEMPLATE.csv", ["Material", "Manufacturer", "Manufacturing plant address", "Road distance to site (km)", "Material cost (INR)", "Vendor letter ref"]),
    "07": ("alternative_material_register_TEMPLATE.csv", ["Element (structure / wall / mortar / plaster / road / pavement)", "Material", "OPC (kg)", "Fly ash / GGBS / pozzolana (kg)", "Recycled aggregate (kg)", "Mix report ref"]),
    "08": ("sri_register_TEMPLATE.csv", ["Surface", "Roof / non-roof", "Slope (low / steep)", "Area m2", "Treatment", "SRI", "Test standard / report ref"]),
    "09": ("refrigerant_insulation_register_TEMPLATE.csv", ["Equipment / insulation", "Refrigerant or blowing agent", "Capacity kW", "Charge kg", "CFC/HCFC free (Y/N)", "HFC free (Y/N)", "Spec sheet ref"]),
    "10": ("fixture_register_TEMPLATE.csv", ["Fixture type", "Make / model", "Flow at 3 bar (LPM or LPF)", "Quantity", "Cut-sheet ref"]),
    "14": ("epd_and_disclosure_register_TEMPLATE.csv", ["Product", "Manufacturer", "Material group", "LEED credit (MR c2 / MR c3 / MR c4)", "Disclosure type", "EPD / HPD / certificate no.", "Programme operator / registry", "Valid until", "Invoice date", "Permanently installed (Y/N)", "Registry link"]),
    "11": ("glazing_register_TEMPLATE.csv", ["Location / facade", "Product", "Configuration", "VLT %", "SHGC", "U-value W/m2K", "Data sheet ref"]),
}


def build_library():
    # 00 all criteria
    write_csv(os.path.join(folder("00"), "credit_requirements_all_systems.csv"), D.CRITERIA_COLS, D.CRITERIA)
    for key, (_, topics, _) in FOLDERS.items():
        if topics:
            write_csv(os.path.join(folder(key), "credit_requirements.csv"), D.CRITERIA_COLS, criteria_for(topics))
        if key in REGISTER_HINT:
            name, cols = REGISTER_HINT[key]
            write_csv(os.path.join(folder(key), name), cols, [])
    write_csv(os.path.join(folder("01"), "recycled_content_by_material.csv"), D.RC_COLS, D.RECYCLED_REF)
    write_csv(os.path.join(folder("01"), "definitions_iso14021.csv"), ["Term", "Meaning"], D.RC_DEFINITIONS)
    write_csv(os.path.join(folder("02"), "accepted_ecolabels.csv"), D.ECOLABEL_COLS, D.ECOLABELS)
    write_csv(os.path.join(folder("02"), "greenpro_product_leads.csv"), D.GP_COLS, D.GREENPRO_LEADS)
    paints = [r for r in D.VOC_LIMITS if r[2] == "Paints & coatings"]
    adh = [r for r in D.VOC_LIMITS if r[2] in ("Adhesives", "Sealants")]
    write_csv(os.path.join(folder("03"), "voc_limits_paints_coatings.csv"), D.VOC_COLS, paints)
    write_csv(os.path.join(folder("04"), "voc_limits_adhesives_sealants.csv"), D.VOC_COLS, adh)
    write_csv(os.path.join(folder("03"), "voc_igbc_griha_vs_scaqmd.csv"), D.VOC_COMPARE_COLS, D.VOC_COMPARE)
    write_csv(os.path.join(folder("05"), "furniture_emission_limits_igbc_nb.csv"), ["Contaminant", "System furniture", "Seating"], D.FURNITURE_EMISSIONS)
    write_csv(os.path.join(folder("05"), "wood_and_flooring_labels.csv"), D.ECOLABEL_COLS, [r for r in D.ECOLABELS if r[0].split()[0] in ("FSC", "PEFC", "CRI", "FloorScore", "BIFMA", "GREENGUARD", "GreenPro")])
    write_csv(os.path.join(folder("07"), "bis_standards.csv"), D.BIS_COLS, D.BIS)
    write_csv(os.path.join(folder("07"), "alternative_material_types.csv"), D.RC_COLS,
              [r for r in D.RECYCLED_REF if any(k in r[0] for k in ("Cement", "cement", "concrete", "GGBS", "AAC", "Fly ash", "blocks", "aggregate", "Bitumen"))])
    write_csv(os.path.join(folder("08"), "sri_reference_values.csv"), D.SRI_COLS, D.SRI_REF)
    write_csv(os.path.join(folder("09"), "refrigerants_odp_gwp.csv"), D.REFRIG_COLS, D.REFRIGERANTS)
    write_csv(os.path.join(folder("10"), "igbc_nb_v3_fixture_baseline.csv"), D.FIXTURE_COLS, D.FIXTURES)
    write_csv(os.path.join(folder("11"), "glazing_products.csv"), D.GLAZING_COLS, D.GLAZING)
    write_csv(os.path.join(folder("12"), "edge_material_measures.csv"), ["Code", "Measure", "What is entered"], D.EDGE_MEMS)
    write_csv(os.path.join(folder("14"), "leed_product_disclosure_programmes.csv"), D.DISC_COLS, D.DISC)
    write_csv(os.path.join(folder("14"), "epd_and_disclosure_registries.csv"), D.EPD_REGISTRY_COLS, D.EPD_REGISTRY)
    mcats = {
        "paints_coatings_voc.csv": ("Paint", "Primer", "Wood finish", "Roof coating", "Floor coating"),
        "adhesives_sealants_chemicals.csv": ("Adhesive", "Sealant", "Waterproofing", "Tile adhesive", "Grout", "Construction chemical", "ETICS"),
        "cement_concrete_blocks.csv": ("Cement", "Concrete", "RMC", "Block", "AAC", "GGBS"),
        "steel_metals.csv": ("Steel", "Rebar", "Aluminium", "Metal"),
        "glass.csv": ("Glass",),
        "gypsum_ceilings_insulation.csv": ("Gypsum", "Ceiling", "Insulation", "Board"),
        "tiles_flooring_roofing.csv": ("Tile", "Flooring", "Carpet", "Roof", "Paver"),
        "water_fixtures.csv": ("Fixture", "Faucet", "WC", "Urinal", "Shower", "Tap", "Sanitary", "Health faucet"),
        "wood_panels_furniture.csv": ("Wood", "Ply", "Panel", "Laminate", "Furniture", "MDF", "Particle"),
    }
    used = set()
    for name, keys in mcats.items():
        rows = [r for r in M.MFR if any(r[0].lower().startswith(k.lower()) for k in keys) and id(r) not in used]
        used.update(id(r) for r in rows)
        write_csv(os.path.join(folder("15"), name), M.MFR_COLS, rows)
    rest = [r for r in M.MFR if id(r) not in used]
    write_csv(os.path.join(folder("15"), "other_products.csv"), M.MFR_COLS, rest)
    write_csv(os.path.join(folder("15"), "all_manufacturer_product_data.csv"), M.MFR_COLS, M.MFR)
    write_csv(os.path.join(HERE, "sources.csv"), ["Document", "URL", "Use in this build"], D.SOURCES)

    for key, (name, topics, blurb) in FOLDERS.items():
        files = sorted(f for f in os.listdir(folder(key)) if not f.startswith("."))
        lines = [f"# {name.replace('_', ' ')}", "", blurb, "", "## Files", ""]
        lines += [f"- `{f}`" for f in files] or ["- (see the workbook)"]
        if topics:
            rows = criteria_for(topics)
            lines += ["", "## Requirements covered", "",
                      md_table(["System", "Credit", "Name", "Points / thresholds", "Source", "Status"], [[r[0], r[1], r[2], r[5], r[9], r[10]] for r in rows])]
        lines += ["", "Status meanings are in the top-level README. Rows marked SOURCE-REPORTED, TYPICAL-RANGE or VERIFY need the manufacturer's own document before they go into a submission.", ""]
        with open(os.path.join(folder(key), "README.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines))


# ── workbook styling ────────────────────────────────────────────────────────
FONT = "Times New Roman"
F_BODY = Font(name=FONT, size=12)
F_DATA = Font(name=FONT, size=11)
F_HEAD = Font(name=FONT, size=11, bold=True)
F_H1 = Font(name=FONT, size=16, bold=True, color="1F4E3D")
F_H2 = Font(name=FONT, size=14, bold=True, color="1F4E3D")
F_H3 = Font(name=FONT, size=13, bold=True)
FILL_HEAD = PatternFill("solid", fgColor="DDEFE3")
FILL_INPUT = PatternFill("solid", fgColor="FFF9E6")
FILL_CALC = PatternFill("solid", fgColor="EEF4FB")
FILL_GROUP = PatternFill("solid", fgColor="C9E4D3")
THIN = Side(style="thin", color="B7C9BE")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(wrap_text=True, vertical="top", horizontal="center")


def est_height(values, widths, size=11):
    lines = 1
    for v, w in zip(values, widths):
        if v is None:
            continue
        s = str(v)
        if s.startswith("="):
            continue
        chars_per_line = max(4, int(w * 1.15))
        n = sum(max(1, -(-len(part) // chars_per_line)) for part in s.split("\n"))
        lines = max(lines, n)
    return max(15, lines * (size + 4))


def table(ws, top, cols, rows, widths, freeze=True, data_font=F_DATA):
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=top, column=j, value=c)
        cell.font, cell.fill, cell.alignment, cell.border = F_HEAD, FILL_HEAD, CENTER, BORDER
    ws.row_dimensions[top].height = est_height(cols, widths)
    for i, r in enumerate(rows, top + 1):
        for j, v in enumerate(r, 1):
            cell = ws.cell(row=i, column=j, value=v)
            cell.font, cell.alignment, cell.border = data_font, WRAP, BORDER
        ws.row_dimensions[i].height = est_height(r, widths)
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    if freeze:
        ws.freeze_panes = ws.cell(row=top + 1, column=1)
    ws.auto_filter.ref = f"A{top}:{get_column_letter(len(cols))}{top + max(1, len(rows))}"


def title(ws, text, sub=None):
    ws["A1"] = text
    ws["A1"].font = F_H1
    if sub:
        ws["A2"] = sub
        ws["A2"].font = Font(name=FONT, size=11, italic=True, color="555555")
        ws["A2"].alignment = Alignment(wrap_text=False)
    ws.sheet_view.showGridLines = False


def add_name(wb, name, ref):
    wb.defined_names[name] = DefinedName(name, attr_text=ref)


# ── workbook sheets ─────────────────────────────────────────────────────────
N_ROWS = 400  # register rows

CATEGORIES = ["Concrete & cement", "Reinforcement steel", "Structural steel & metals", "Masonry & blocks", "Mortar & plaster",
              "Aluminium", "Glass & glazing", "Gypsum & boards", "False ceiling", "Flooring & tiles", "Paints & coatings",
              "Adhesives & sealants", "Waterproofing & chemicals", "Wood & composite wood", "Doors & windows", "Insulation",
              "Roofing & SRI finishes", "Hardscape & paving", "Furniture", "Plumbing fixtures", "Electrical & lighting",
              "HVAC equipment", "Other"]
LABELS = ["GreenPro", "GRIHA Product Catalogue", "FSC", "PEFC", "CRI Green Label Plus", "FloorScore", "BIFMA LEVEL",
          "GREENGUARD", "Other Type 1 ecolabel", "EPD"]
WOOD_TYPES = ["FSC/PEFC certified", "Rapidly renewable", "Composite / agri-based", "Recycled waste wood", "Conventional"]
YN = ["Y", "N"]

# register column map: (header, width, kind) kind: in = input, calc = formula
REG = [
    ("Sr", 5, "in"), ("Category", 18, "in"), ("Material / product", 26, "in"), ("Manufacturer", 18, "in"), ("Brand / model", 16, "in"),
    ("Application / location", 18, "in"), ("Qty", 9, "in"), ("Unit", 7, "in"),
    ("Total cost INR (supply + install)", 14, "in"), ("Labour + installation INR (blank if unknown)", 14, "in"),
    ("Count in material cost? (Y/N)", 10, "in"), ("Material cost INR", 14, "calc"),
    ("Pre-consumer %", 10, "in"), ("Post-consumer %", 10, "in"), ("Total recycled %", 10, "calc"),
    ("RC value INR (IGBC: pre + post)", 14, "calc"), ("RC value INR (LEED: post + 1/2 pre)", 14, "calc"),
    ("Manufacturing plant (city, state)", 18, "in"), ("Distance to site km", 10, "in"),
    ("Local - IGBC NB/Homes limit?", 10, "calc"), ("Local value INR (NB/Homes)", 14, "calc"),
    ("Local - IGBC Interiors limit?", 10, "calc"), ("Local value INR (Interiors)", 14, "calc"),
    ("Eco-label", 16, "in"), ("Certificate no.", 14, "in"), ("Certificate valid till", 12, "in"), ("Invoice date", 12, "in"),
    ("Certificate status", 12, "calc"), ("Eco-label value INR", 14, "calc"),
    ("Wood-based? (Y/N)", 9, "in"), ("Wood type", 16, "in"), ("Wood cost INR", 13, "calc"),
    ("Compliant wood INR (IGBC NB)", 13, "calc"), ("Compliant wood INR (IGBC Homes)", 13, "calc"), ("Compliant wood INR (IGBC Interiors)", 13, "calc"),
    ("VOC category (pick from list)", 34, "in"), ("VOC g/L less water", 10, "in"), ("VOC limit g/L", 10, "calc"), ("VOC result", 9, "calc"),
    ("No added urea-formaldehyde? (Y/N)", 11, "in"), ("Salvaged / reused? (Y/N)", 10, "in"), ("Salvaged value INR", 13, "calc"),
    ("Alternative construction material (IGBC Homes MR 6)? (Y/N)", 13, "in"), ("Alternative material value INR", 13, "calc"),
    ("Evidence refs (letter / TDS / certificate / invoice)", 28, "in"), ("Remarks / reviewer notes", 24, "in"),
]
COL = {h: get_column_letter(i) for i, (h, _, _) in enumerate(REG, 1)}
C = lambda h: COL[h]  # noqa: E731
R0 = 5  # header row; data from R0+1


def reg_formulas(r):
    c = {h: f"{COL[h]}{r}" for h in COL}
    mc = c["Material cost INR"]
    return {
        "Material cost INR": f'=IF(OR({c["Total cost INR (supply + install)"]}="",{c["Count in material cost? (Y/N)"]}="N"),"",IF({c["Labour + installation INR (blank if unknown)"]}="",{c["Total cost INR (supply + install)"]}*MatCostFactor,{c["Total cost INR (supply + install)"]}-{c["Labour + installation INR (blank if unknown)"]}))',
        "Total recycled %": f'=IF(AND({c["Pre-consumer %"]}="",{c["Post-consumer %"]}=""),"",N({c["Pre-consumer %"]})+N({c["Post-consumer %"]}))',
        "RC value INR (IGBC: pre + post)": f'=IF({mc}="","",{mc}*(N({c["Pre-consumer %"]})+N({c["Post-consumer %"]})))',
        "RC value INR (LEED: post + 1/2 pre)": f'=IF({mc}="","",{mc}*(N({c["Post-consumer %"]})+0.5*N({c["Pre-consumer %"]})))',
        "Local - IGBC NB/Homes limit?": f'=IF({c["Distance to site km"]}="","",IF({c["Distance to site km"]}<=LocalKmIGBC,"Yes","No"))',
        "Local value INR (NB/Homes)": f'=IF(AND({mc}<>"",{c["Local - IGBC NB/Homes limit?"]}="Yes"),{mc},"")',
        "Local - IGBC Interiors limit?": f'=IF({c["Distance to site km"]}="","",IF({c["Distance to site km"]}<=LocalKmGI,"Yes","No"))',
        "Local value INR (Interiors)": f'=IF(AND({mc}<>"",{c["Local - IGBC Interiors limit?"]}="Yes"),{mc},"")',
        "Certificate status": f'=IF({c["Eco-label"]}="","",IF({c["Certificate valid till"]}="","Validity missing",IF({c["Certificate valid till"]}>=IF({c["Invoice date"]}="",TODAY(),{c["Invoice date"]}),"Valid","Expired")))',
        "Eco-label value INR": f'=IF(AND({mc}<>"",{c["Certificate status"]}="Valid"),{mc},"")',
        "Wood cost INR": f'=IF(AND({mc}<>"",{c["Wood-based? (Y/N)"]}="Y"),{mc},"")',
        "Compliant wood INR (IGBC NB)": f'=IF(AND({mc}<>"",{c["Wood-based? (Y/N)"]}="Y",OR({c["Wood type"]}="FSC/PEFC certified",{c["Wood type"]}="Rapidly renewable")),{mc},"")',
        "Compliant wood INR (IGBC Homes)": f'=IF(AND({mc}<>"",{c["Wood-based? (Y/N)"]}="Y",{c["Wood type"]}<>"",{c["Wood type"]}<>"Conventional"),{mc},"")',
        "Compliant wood INR (IGBC Interiors)": f'=IF(AND({mc}<>"",{c["Wood-based? (Y/N)"]}="Y",OR({c["Wood type"]}="Rapidly renewable",{c["Wood type"]}="Composite / agri-based",{c["Wood type"]}="Recycled waste wood")),{mc},"")',
        "VOC limit g/L": f'=IF({c["VOC category (pick from list)"]}="","",IFERROR(INDEX(VocLimit,MATCH({c["VOC category (pick from list)"]},VocKey,0)),"Not found"))',
        "VOC result": f'=IF(OR({c["VOC category (pick from list)"]}="",{c["VOC g/L less water"]}=""),"",IF({c["VOC g/L less water"]}<={c["VOC limit g/L"]},"Pass","Fail"))',
        "Salvaged value INR": f'=IF(AND({mc}<>"",{c["Salvaged / reused? (Y/N)"]}="Y"),{mc},"")',
        "Alternative material value INR": f'=IF(AND({mc}<>"",{c["Alternative construction material (IGBC Homes MR 6)? (Y/N)"]}="Y"),{mc},"")',
    }


def sheet_readme(wb):
    ws = wb.active
    ws.title = "0 Read Me"
    title(ws, "Green Material Database and Submission Workbook", f"Built {BUILD_DATE} from material-database/seed_data.py")
    blocks = [
        ("1. What this workbook does", None, [
            "Holds one project's material register and turns it into credit calculations for IGBC NB v3, IGBC Green Homes v3, IGBC Green Interiors v2 and GRIHA v2019/v6.",
            "Carries the reference library (credit criteria, VOC limits, recycled content, eco-labels, SRI, refrigerants, fixtures) on the R-sheets so every check traces back to a published source.",
        ]),
        ("2. How to use it", None, [
            "Save a copy for the project first, then fill sheet 1 (project settings).",
            "Enter every civil and interior material on sheet 2, one product per row. Yellow cells are inputs; blue cells calculate.",
            "Leave the labour column blank when you don't know it, and the 60% default material cost from IGBC applies.",
            "Set 'Count in material cost?' to N for MEP equipment, movable furniture and temporary works, which IGBC leaves out of the material cost.",
            "Pick the VOC category from the drop-down so the limit comes from the right table (IGBC or GRIHA).",
            "Read the results on sheet 3, then use sheets 4 to 8 for the VOC budget, SRI, plumbing fixtures, refrigerants and GRIHA cement replacement.",
            "Track the evidence on sheet 9 and attach the declaration letters from 13_Submission_Templates.",
        ]),
        ("3. How far each reference row can be trusted", None, [
            "VERIFIED-OFFICIAL: read from the official manual named in the Source column, with page or clause.",
            "SOURCE-REPORTED: seen on a manufacturer, press or directory page. The certificate or test report was not seen, so get it before you claim it.",
            "TYPICAL-RANGE: a standard or industry range for the material type. Never submit it as a product value.",
            "VERIFY: taken from a secondary source; check the standard or reference guide.",
        ]),
        ("4. Rules worth remembering", None, [
            "A GreenPro certificate only counts if it is valid on the invoice date. Sheet 2 compares the two dates and flags expired certificates.",
            "IGBC adds pre- and post-consumer recycled content at full value. LEED counts post-consumer plus half of pre-consumer. Sheet 2 works out both.",
            "Internal cullet, regrind or scrap reclaimed within the same process is not recycled content under ISO 14021.",
            "GRIHA VOC limits are 'less than' values, while IGBC limits are maximums. Sheet 2 tests 'less than or equal' for both, so recheck any GRIHA product that sits exactly on the limit.",
            "IGBC NB v3 local materials are counted at 400 km, IGBC Green Interiors v2 at 500 km by road. Both limits are on sheet 1.",
        ]),
        ("5. Known gaps in this build", None, [
            "Manufacturers' data sheets and the USGBC credit library could not be reached from the build environment. GreenPro rows are leads, not confirmed certificates: check each on ciigreenpro.com.",
            "LEED v4.1 rows give credit names and points only; check the requirement text against the USGBC reference guide.",
            "ECSBC 2024 / ECBC 2017 envelope limits are not included yet.",
        ]),
    ]
    r = 4
    ws.column_dimensions["A"].width = 120
    for h, _, bullets in blocks:
        ws.cell(row=r, column=1, value=h).font = F_H2
        ws.row_dimensions[r].height = 24
        r += 1
        for b in bullets:
            cell = ws.cell(row=r, column=1, value="•  " + b)
            cell.font, cell.alignment = F_BODY, Alignment(wrap_text=True, vertical="top")
            ws.row_dimensions[r].height = est_height([b], [118], 12) * 1.1
            r += 1
        r += 1
    ws.cell(row=r, column=1, value="6. Sheets").font = F_H2
    r += 1
    for s in wb.sheetnames[1:]:
        pass
    return ws, r


def sheet_settings(wb):
    ws = wb.create_sheet("1 Project Settings")
    title(ws, "1. Project settings", "Inputs used by every calculation sheet")
    rows = [
        ("Project name", "", None), ("Client", "", None), ("Location (city, state)", "", None),
        ("Rating system(s) targeted", "IGBC NB v3", "List"), ("Owner-occupied or tenant-occupied", "Owner-occupied", None),
        ("Default material cost factor when labour is unknown", 0.6, "MatCostFactor"),
        ("Local material distance - IGBC NB v3 / Green Homes (km)", 400, "LocalKmIGBC"),
        ("Local material distance - IGBC Green Interiors v2 (km, road)", 500, "LocalKmGI"),
        ("Expiry warning window - flag certificates expiring within (days)", 90, "ExpiryWarnDays"),
        ("Prepared by", "", None), ("Date", BUILD_DATE, None),
    ]
    for i, (k, v, name) in enumerate(rows, 4):
        a = ws.cell(row=i, column=1, value=k)
        a.font, a.alignment, a.border = F_BODY, WRAP, BORDER
        b = ws.cell(row=i, column=2, value=v)
        b.font, b.fill, b.border = F_BODY, FILL_INPUT, BORDER
        if name and name != "List":
            add_name(wb, name, f"'1 Project Settings'!$B${i}")
        ws.row_dimensions[i].height = 20
    dv = DataValidation(type="list", formula1='"IGBC NB v3,IGBC Green Homes v3,IGBC Green Interiors v2,GRIHA v2019,GRIHA v6,EDGE v3,LEED v4.1,Multiple"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("B7")
    dv2 = DataValidation(type="list", formula1='"Owner-occupied,Tenant-occupied"', allow_blank=True)
    ws.add_data_validation(dv2)
    dv2.add("B8")
    ws["B9"].number_format = "0%"
    ws.column_dimensions["A"].width = 58
    ws.column_dimensions["B"].width = 36


def sheet_lists(wb):
    ws = wb.create_sheet("Lists")
    for j, (name, items) in enumerate([("Categories", CATEGORIES), ("Labels", LABELS), ("WoodTypes", WOOD_TYPES), ("YN", YN)], 1):
        ws.cell(row=1, column=j, value=name).font = F_HEAD
        for i, it in enumerate(items, 2):
            ws.cell(row=i, column=j, value=it)
        col = get_column_letter(j)
        add_name(wb, "L_" + name, f"Lists!${col}$2:${col}${len(items) + 1}")
    ws.sheet_state = "hidden"


def sheet_register(wb):
    ws = wb.create_sheet("2 Material Register")
    title(ws, "2. Master material register", "Yellow = input, blue = calculated. One product per row. Rows 6 to %d." % (R0 + N_ROWS))
    # group header row 4
    groups = [("Product", "Sr", "Unit"), ("Cost", "Total cost INR (supply + install)", "Material cost INR"),
              ("Recycled content", "Pre-consumer %", "RC value INR (LEED: post + 1/2 pre)"),
              ("Local materials", "Manufacturing plant (city, state)", "Local value INR (Interiors)"),
              ("Eco-label / GreenPro", "Eco-label", "Eco-label value INR"), ("Wood", "Wood-based? (Y/N)", "Compliant wood INR (IGBC Interiors)"),
              ("Low-emitting", "VOC category (pick from list)", "No added urea-formaldehyde? (Y/N)"),
              ("Salvaged / alternative", "Salvaged / reused? (Y/N)", "Alternative material value INR"), ("Evidence", "Evidence refs (letter / TDS / certificate / invoice)", "Remarks / reviewer notes")]
    for g, a, b in groups:
        ws.merge_cells(f"{C(a)}4:{C(b)}4")
        cell = ws[f"{C(a)}4"]
        cell.value, cell.font, cell.fill, cell.alignment = g, F_HEAD, FILL_GROUP, CENTER
    widths = [w for _, w, _ in REG]
    for j, (h, w, kind) in enumerate(REG, 1):
        cell = ws.cell(row=R0, column=j, value=h)
        cell.font, cell.fill, cell.alignment, cell.border = F_HEAD, FILL_HEAD, CENTER, BORDER
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.row_dimensions[R0].height = est_height([h for h, _, _ in REG], widths)
    kinds = {h: k for h, _, k in REG}
    for r in range(R0 + 1, R0 + N_ROWS + 1):
        f = reg_formulas(r)
        for j, (h, _, kind) in enumerate(REG, 1):
            cell = ws.cell(row=r, column=j)
            cell.font, cell.border = F_DATA, BORDER
            cell.alignment = WRAP
            if kind == "calc":
                cell.value = f[h]
                cell.fill = FILL_CALC
            else:
                cell.fill = FILL_INPUT
        ws.cell(row=r, column=1, value=r - R0)
        ws.cell(row=r, column=list(COL).index("Count in material cost? (Y/N)") + 1, value="Y")
    last = R0 + N_ROWS
    rng = lambda h: f"{C(h)}{R0 + 1}:{C(h)}{last}"  # noqa: E731
    for h in ("Total cost INR (supply + install)", "Labour + installation INR (blank if unknown)", "Material cost INR", "RC value INR (IGBC: pre + post)",
              "RC value INR (LEED: post + 1/2 pre)", "Local value INR (NB/Homes)", "Local value INR (Interiors)", "Eco-label value INR", "Wood cost INR",
              "Compliant wood INR (IGBC NB)", "Compliant wood INR (IGBC Homes)", "Compliant wood INR (IGBC Interiors)", "Salvaged value INR", "Alternative material value INR"):
        for cell in ws[rng(h)]:
            cell[0].number_format = "#,##0"
    for h in ("Pre-consumer %", "Post-consumer %", "Total recycled %"):
        for cell in ws[rng(h)]:
            cell[0].number_format = "0.0%"
    for h in ("Certificate valid till", "Invoice date"):
        for cell in ws[rng(h)]:
            cell[0].number_format = "dd-mmm-yyyy"
    # validations
    def dv(formula, cols, prompt=None):
        v = DataValidation(type="list", formula1=formula, allow_blank=True)
        if prompt:
            v.prompt, v.showInputMessage = prompt, True
        ws.add_data_validation(v)
        for h in cols:
            v.add(rng(h))
    dv("=L_Categories", ["Category"])
    dv("=L_Labels", ["Eco-label"])
    dv("=L_WoodTypes", ["Wood type"])
    dv("=L_YN", ["Count in material cost? (Y/N)", "Wood-based? (Y/N)", "No added urea-formaldehyde? (Y/N)", "Salvaged / reused? (Y/N)",
                 "Alternative construction material (IGBC Homes MR 6)? (Y/N)"])
    dv("=VocKey", ["VOC category (pick from list)"], "Choose the rating system's table, e.g. 'IGBC NB v3 / GI v2 | Paints & coatings | Flat (mat)'")
    pct = DataValidation(type="decimal", operator="between", formula1="0", formula2="1", allow_blank=True)
    pct.error, pct.prompt, pct.showInputMessage = "Enter a fraction between 0 and 1, e.g. 25% or 0.25", "Enter as % (e.g. 25%)", True
    ws.add_data_validation(pct)
    pct.add(rng("Pre-consumer %"))
    pct.add(rng("Post-consumer %"))
    # conditional formats
    red = PatternFill("solid", fgColor="F8D7DA")
    green = PatternFill("solid", fgColor="D4EDDA")
    for h, bad, good in (("Certificate status", ["Expired", "Validity missing"], ["Valid"]), ("VOC result", ["Fail"], ["Pass"])):
        for b in bad:
            ws.conditional_formatting.add(rng(h), CellIsRule(operator="equal", formula=[f'"{b}"'], fill=red))
        for g in good:
            ws.conditional_formatting.add(rng(h), CellIsRule(operator="equal", formula=[f'"{g}"'], fill=green))
    ws.conditional_formatting.add(rng("Total recycled %"), CellIsRule(operator="greaterThan", formula=["1"], fill=red))
    ws.freeze_panes = f"D{R0 + 1}"
    ws.auto_filter.ref = f"A{R0}:{get_column_letter(len(REG))}{last}"
    for r in range(R0 + 1, last + 1):
        ws.row_dimensions[r].height = 18
    return last


def sheet_summary(wb, last):
    ws = wb.create_sheet("3 Credit Summary")
    title(ws, "3. Credit summary", "Calculated from sheet 2. Points use the published thresholds; read the 'Basis' column before claiming.")
    reg = "'2 Material Register'!"
    s = lambda h: f"SUM({reg}{C(h)}{R0 + 1}:{C(h)}{last})"  # noqa: E731
    cnt = f"COUNTIFS({reg}{C('Certificate status')}{R0 + 1}:{C('Certificate status')}{last},\"Valid\")"
    voc_pass = f"COUNTIF({reg}{C('VOC result')}{R0 + 1}:{C('VOC result')}{last},\"Pass\")"
    voc_fail = f"COUNTIF({reg}{C('VOC result')}{R0 + 1}:{C('VOC result')}{last},\"Fail\")"
    expired = f"COUNTIF({reg}{C('Certificate status')}{R0 + 1}:{C('Certificate status')}{last},\"Expired\")+COUNTIF({reg}{C('Certificate status')}{R0 + 1}:{C('Certificate status')}{last},\"Validity missing\")"
    rows = [
        ("1. Totals", None, None, None),
        ("Total material cost (INR)", f"={s('Material cost INR')}", "Civil + interior materials marked Y", "#,##0"),
        ("Total wood-based material cost (INR)", f"={s('Wood cost INR')}", "Rows with Wood-based = Y", "#,##0"),
        ("2. Ratios", None, None, None),
        ("Recycled content - IGBC (pre + post)", f"=IFERROR({s('RC value INR (IGBC: pre + post)')}/B5,0)", "Sum of RC values / total material cost", "0.0%"),
        ("Recycled content - LEED (post + 1/2 pre)", f"=IFERROR({s('RC value INR (LEED: post + 1/2 pre)')}/B5,0)", "LEED valuation", "0.0%"),
        ("Local materials - IGBC NB / Homes distance", f"=IFERROR({s('Local value INR (NB/Homes)')}/B5,0)", "Distance limit on sheet 1", "0.0%"),
        ("Local materials - IGBC Interiors distance", f"=IFERROR({s('Local value INR (Interiors)')}/B5,0)", "Distance limit on sheet 1", "0.0%"),
        ("Eco-labelled materials (valid certificates) by cost", f"=IFERROR({s('Eco-label value INR')}/B5,0)", "IGBC Homes MR 3; IGBC GI IM 4 Option 2", "0.0%"),
        ("Number of products with a valid eco-label certificate", f"={cnt}", "IGBC NB BMR 4 counts products; check they are distinct products", "0"),
        ("Compliant wood - IGBC NB (FSC/PEFC or rapidly renewable)", f"=IFERROR({s('Compliant wood INR (IGBC NB)')}/B6,0)", "Share of wood-based cost", "0.0%"),
        ("Compliant wood - IGBC Homes (adds composite / agri / recycled)", f"=IFERROR({s('Compliant wood INR (IGBC Homes)')}/B6,0)", "Share of wood-based cost", "0.0%"),
        ("Compliant wood - IGBC Interiors (rapidly renewable / composite / recycled)", f"=IFERROR({s('Compliant wood INR (IGBC Interiors)')}/B6,0)", "Share of wood-based cost", "0.0%"),
        ("Salvaged / reused materials by cost", f"=IFERROR({s('Salvaged value INR')}/B5,0)", "IGBC NB BMR 1.2; IGBC GI IM 5", "0.0%"),
        ("Alternative construction materials by cost", f"=IFERROR({s('Alternative material value INR')}/B5,0)", "IGBC Homes MR 6 (uses total construction cost - adjust if needed)", "0.0%"),
        ("VOC checks passed / failed", f'={voc_pass}&" pass / "&{voc_fail}&" fail"', "Failures can still pass on a VOC budget (sheet 4)", "@"),
        ("Certificates expired or missing validity", f"={expired}", "Fix before submission", "0"),
    ]
    ws.column_dimensions["A"].width = 62
    ws.column_dimensions["B"].width = 20
    ws.column_dimensions["C"].width = 60
    r = 4
    for label, f, basis, fmt in rows:
        if f is None:
            ws.cell(row=r, column=1, value=label).font = F_H3
            ws.row_dimensions[r].height = 22
        else:
            for j, v in enumerate((label, f, basis), 1):
                cell = ws.cell(row=r, column=j, value=v)
                cell.font, cell.border, cell.alignment = F_BODY, BORDER, WRAP
            ws.cell(row=r, column=2).fill = FILL_CALC
            ws.cell(row=r, column=2).number_format = fmt
            ws.row_dimensions[r].height = 20
        r += 1
    # map label -> row
    lab = {label: i for i, (label, *_rest) in enumerate(rows, 4)}
    B = lambda label: f"B{lab[label]}"  # noqa: E731
    r += 1
    ws.cell(row=r, column=1, value="4. Points by credit").font = F_H3
    r += 1
    hdr = ["Credit", "Result", "Points", "Max", "Threshold used (from R1 Criteria)"]
    for j, h in enumerate(hdr, 1):
        cell = ws.cell(row=r, column=j, value=h)
        cell.font, cell.fill, cell.border, cell.alignment = F_HEAD, FILL_HEAD, BORDER, CENTER
    ws.column_dimensions["D"].width = 8
    ws.column_dimensions["E"].width = 60
    rc, loc, loc_gi = B("Recycled content - IGBC (pre + post)"), B("Local materials - IGBC NB / Homes distance"), B("Local materials - IGBC Interiors distance")
    eco, n_eco = B("Eco-labelled materials (valid certificates) by cost"), B("Number of products with a valid eco-label certificate")
    w_nb, w_gh, w_gi = B("Compliant wood - IGBC NB (FSC/PEFC or rapidly renewable)"), B("Compliant wood - IGBC Homes (adds composite / agri / recycled)"), B("Compliant wood - IGBC Interiors (rapidly renewable / composite / recycled)")
    salv, alt = B("Salvaged / reused materials by cost"), B("Alternative construction materials by cost")
    pts = [
        ("IGBC NB v3 - BMR 1.2 Salvaged materials", salv, f"=IF({salv}>0.05,2,IF({salv}>0.025,1,0))", 2, ">2.5% = 1, >5% = 2"),
        ("IGBC NB v3 - BMR 1.3 Recycled content", rc, f"=IF({rc}>0.2,2,IF({rc}>0.1,1,0))", 2, ">10% = 1, >20% = 2 (exemplary 30%)"),
        ("IGBC NB v3 - BMR 1.4 Local materials (400 km)", loc, f"=IF({loc}>0.3,2,IF({loc}>0.2,1,0))", 2, ">20% = 1, >30% = 2 (exemplary 40%)"),
        ("IGBC NB v3 - BMR 1.5 Wood based materials", w_nb, f"=IF({w_nb}>0.75,2,IF({w_nb}>0.5,1,0))", 2, ">50% = 1, >75% = 2"),
        ("IGBC NB v3 - BMR 4 Certified green products", n_eco, f"=MIN(5,{n_eco})", 5, "1 pt per certified product, max 5"),
        ("IGBC Green Homes v3 - MR 3 Certified green products", eco, f"=IF({eco}>=0.25,5,IF({eco}>=0.2,4,IF({eco}>=0.15,3,IF({eco}>=0.1,2,IF({eco}>=0.05,1,0)))))", 5, "5/10/15/20/25% = 1-5"),
        ("IGBC Green Homes v3 - MR 4 Local materials (400 km)", loc, f"=IF({loc}>0.75,2,IF({loc}>0.5,1,0))", 2, ">50% = 1, >75% = 2"),
        ("IGBC Green Homes v3 - MR 5 Eco-friendly wood", w_gh, f"=IF({w_gh}>0.75,2,IF({w_gh}>0.5,1,0))", 2, ">50% = 1, >75% = 2"),
        ("IGBC Green Homes v3 - MR 6 Alternative materials", alt, f"=IF({alt}>0.1,2,IF({alt}>0.05,1,0))", 2, ">5% = 1, >10% = 2 of construction cost"),
        ("IGBC Green Interiors v2 - IM 2 Local materials (500 km road)", loc_gi, f"=IF({loc_gi}>=0.5,2,IF({loc_gi}>=0.4,1,0))", 2, "40% = 1, 50% = 2"),
        ("IGBC Green Interiors v2 - IM 3 Recycled content", rc, f"=IF({rc}>0.15,2,IF({rc}>0.1,1,0))", 2, ">10% = 1, >15% = 2"),
        ("IGBC Green Interiors v2 - IM 4 Eco-labelled (Option 1 count)", n_eco, f"=MIN(2,INT({n_eco}/2))", 2, "1 pt per two certified products"),
        ("IGBC Green Interiors v2 - IM 5 Salvaged materials", salv, f"=IF({salv}>0.05,2,IF({salv}>0.025,1,0))", 2, ">2.5% = 1, >5% = 2"),
        ("IGBC Green Interiors v2 - IM 7 Eco-friendly wood", w_gi, f"=IF({w_gi}>=0.45,4,IF({w_gi}>=0.4,3,IF({w_gi}>=0.35,2,IF({w_gi}>=0.3,1,0))))", 4, "30/35/40/45% = 1-4"),
    ]
    r += 1
    for name, res, f, mx, thr in pts:
        vals = (name, f"={res}", f, mx, thr)
        for j, v in enumerate(vals, 1):
            cell = ws.cell(row=r, column=j, value=v)
            cell.font, cell.border, cell.alignment = F_BODY, BORDER, WRAP
        ws.cell(row=r, column=2).number_format = "0" if "count" in name.lower() or "BMR 4" in name else "0.0%"
        ws.cell(row=r, column=3).fill = FILL_CALC
        ws.row_dimensions[r].height = 20
        r += 1
    ws.freeze_panes = "A4"


def sheet_voc(wb):
    ws = wb.create_sheet("4 VOC Budget")
    title(ws, "4. VOC budget (litre-weighted)", "IGBC allows a VOC budget when small quantities of non-compliant products are used: the litre-weighted average VOC per type must be within the limit.")
    cols = ["VOC category (pick from list)", "Product", "Litres applied", "VOC g/L less water", "VOC x litres"]
    widths = [60, 30, 12, 12, 14]
    for j, h in enumerate(cols, 1):
        cell = ws.cell(row=4, column=j, value=h)
        cell.font, cell.fill, cell.border, cell.alignment = F_HEAD, FILL_HEAD, BORDER, CENTER
        ws.column_dimensions[get_column_letter(j)].width = widths[j - 1]
    n = 60
    for r in range(5, 5 + n):
        for j in range(1, 6):
            cell = ws.cell(row=r, column=j)
            cell.border, cell.font = BORDER, F_DATA
            cell.fill = FILL_INPUT if j < 5 else FILL_CALC
        ws.cell(row=r, column=5, value=f'=IF(OR(C{r}="",D{r}=""),"",C{r}*D{r})')
    v = DataValidation(type="list", formula1="=VocKey", allow_blank=True)
    ws.add_data_validation(v)
    v.add(f"A5:A{4 + n}")
    top = 6 + n
    ws.cell(row=top, column=1, value="Budget by category (type the category, or pick it)").font = F_H3
    h2 = ["VOC category", "Total litres", "Weighted average VOC g/L", "Limit g/L", "Result"]
    for j, h in enumerate(h2, 1):
        cell = ws.cell(row=top + 1, column=j, value=h)
        cell.font, cell.fill, cell.border, cell.alignment = F_HEAD, FILL_HEAD, BORDER, CENTER
    v2 = DataValidation(type="list", formula1="=VocKey", allow_blank=True)
    ws.add_data_validation(v2)
    for r in range(top + 2, top + 12):
        a = f"$A$5:$A${4 + n}"
        ws.cell(row=r, column=1).fill = FILL_INPUT
        v2.add(f"A{r}")
        ws.cell(row=r, column=2, value=f'=IF(A{r}="","",SUMIF({a},A{r},$C$5:$C${4 + n}))')
        ws.cell(row=r, column=3, value=f'=IF(OR(A{r}="",N(B{r})=0),"",SUMIF({a},A{r},$E$5:$E${4 + n})/B{r})')
        ws.cell(row=r, column=4, value=f'=IF(A{r}="","",IFERROR(INDEX(VocLimit,MATCH(A{r},VocKey,0)),"Not found"))')
        ws.cell(row=r, column=5, value=f'=IF(C{r}="","",IF(C{r}<=D{r},"Within budget","Over budget"))')
        for j in range(1, 6):
            c = ws.cell(row=r, column=j)
            c.border, c.font = BORDER, F_DATA
            if j > 1:
                c.fill = FILL_CALC
        ws.cell(row=r, column=3).number_format = "0.0"
    ws.freeze_panes = "A5"


def sheet_sri(wb):
    ws = wb.create_sheet("5 SRI Calc")
    title(ws, "5. Heat island - roof and non-roof (IGBC NB v3 SSP 6 / 7, Green Homes SD 2)", "Roof: low-sloped needs SRI >= 78, steep-sloped 29 to 64 (NB). Non-roof hardscape 29 to 64. Vegetation, tree shade and open-grid pavers count as compliant.")
    cols = ["Surface / zone", "Roof or non-roof", "Slope (Low / Steep)", "Area m2", "Treatment", "SRI (tested)", "Compliant?", "Compliant area m2", "Product / test report ref"]
    widths = [28, 12, 12, 10, 22, 10, 11, 12, 30]
    for j, h in enumerate(cols, 1):
        cell = ws.cell(row=4, column=j, value=h)
        cell.font, cell.fill, cell.border, cell.alignment = F_HEAD, FILL_HEAD, BORDER, CENTER
        ws.column_dimensions[get_column_letter(j)].width = widths[j - 1]
    n = 40
    treat = DataValidation(type="list", formula1='"High-SRI material,Vegetation,Tree shade (5-8 yr),Open-grid / grass paver,Solar panel / equipment (exclude),None"', allow_blank=True)
    kind = DataValidation(type="list", formula1='"Roof,Non-roof"', allow_blank=True)
    slope = DataValidation(type="list", formula1='"Low,Steep"', allow_blank=True)
    for d in (treat, kind, slope):
        ws.add_data_validation(d)
    for r in range(5, 5 + n):
        f = (f'=IF(OR(B{r}="",E{r}=""),"",IF(E{r}="None","No",IF(E{r}="High-SRI material",IF(F{r}="","SRI missing",'
             f'IF(AND(B{r}="Roof",C{r}="Low"),IF(F{r}>=78,"Yes","No"),IF(AND(F{r}>=29,F{r}<=64),"Yes","No"))),IF(E{r}="Solar panel / equipment (exclude)","Excluded","Yes"))))')
        ws.cell(row=r, column=7, value=f)
        ws.cell(row=r, column=8, value=f'=IF(G{r}="Yes",D{r},0)')
        for j in range(1, 10):
            c = ws.cell(row=r, column=j)
            c.border, c.font = BORDER, F_DATA
            c.fill = FILL_CALC if j in (7, 8) else FILL_INPUT
        treat.add(f"E{r}")
        kind.add(f"B{r}")
        slope.add(f"C{r}")
    e = 4 + n
    top = e + 2
    summary = [
        ("Exposed roof area m2 (excl. equipment/solar)", f'=SUMIFS(D5:D{e},B5:B{e},"Roof",G5:G{e},"<>Excluded")'),
        ("Compliant roof area m2", f'=SUMIFS(H5:H{e},B5:B{e},"Roof")'),
        ("Roof compliance %", f"=IFERROR(B{top + 1}/B{top},0)"),
        ("IGBC NB SSP 7 points (reflective/combination: >75% = 1, >95% = 2)", f"=IF(B{top + 2}>0.95,2,IF(B{top + 2}>0.75,1,0))"),
        ("Exposed non-roof impervious area m2", f'=SUMIFS(D5:D{e},B5:B{e},"Non-roof",G5:G{e},"<>Excluded")'),
        ("Compliant non-roof area m2", f'=SUMIFS(H5:H{e},B5:B{e},"Non-roof")'),
        ("Non-roof compliance %", f"=IFERROR(B{top + 5}/B{top + 4},0)"),
        ("IGBC NB SSP 6 points (>50% = 1, >75% = 2)", f"=IF(B{top + 6}>0.75,2,IF(B{top + 6}>0.5,1,0))"),
    ]
    for i, (k, f) in enumerate(summary):
        a = ws.cell(row=top + i, column=1, value=k)
        b = ws.cell(row=top + i, column=2, value=f)
        a.font, b.font, a.border, b.border, b.fill, a.alignment = F_BODY, F_BODY, BORDER, BORDER, FILL_CALC, WRAP
        b.number_format = "0.0%" if "%" in k else "0"
        ws.row_dimensions[top + i].height = 32
    ws.freeze_panes = "A5"


def sheet_fixtures(wb):
    ws = wb.create_sheet("6 Fixtures Calc")
    title(ws, "6. Water efficient plumbing fixtures (IGBC NB v3 WC MR 2 / WC Credit 4)", "Baseline from IGBC NB v3 Table 5 (UPC-India). Enter design flow at 3 bar. Default occupancy 50% male / 50% female.")
    ws["A4"], ws["B4"] = "Male FTE share", 0.5
    ws["A5"], ws["B5"] = "Female FTE share", "=1-B4"
    for a in ("A4", "A5"):
        ws[a].font = F_BODY
    ws["B4"].fill, ws["B5"].fill = FILL_INPUT, FILL_CALC
    ws["B4"].number_format = ws["B5"].number_format = "0%"
    cols = ["Fixture", "Baseline flow", "Unit", "Duration (min, or 1 per flush)", "Uses / FTE male", "Uses / FTE female", "Baseline L / FTE / day", "Design flow (at 3 bar)", "Design L / FTE / day", "Make / model"]
    widths = [34, 10, 7, 12, 10, 10, 12, 12, 12, 28]
    for j, h in enumerate(cols, 1):
        cell = ws.cell(row=7, column=j, value=h)
        cell.font, cell.fill, cell.border, cell.alignment = F_HEAD, FILL_HEAD, BORDER, CENTER
        ws.column_dimensions[get_column_letter(j)].width = widths[j - 1]
    dur = {"1 flush": 1, "15 seconds": 0.25, "8 minutes": 8}
    for i, (name, flow, unit, d, m, fm) in enumerate(D.FIXTURES, 8):
        vals = [name, flow, unit, dur[d], m, fm, f"=B{i}*D{i}*(E{i}*$B$4+F{i}*$B$5)", None, f'=IF(H{i}="","",H{i}*D{i}*(E{i}*$B$4+F{i}*$B$5))', None]
        for j, v in enumerate(vals, 1):
            c = ws.cell(row=i, column=j, value=v)
            c.font, c.border = F_DATA, BORDER
            c.fill = FILL_INPUT if j in (8, 10) else (FILL_CALC if j in (7, 9) else PatternFill())
        ws.cell(row=i, column=7).number_format = ws.cell(row=i, column=9).number_format = "0.00"
    e = 7 + len(D.FIXTURES)
    rows = [("Baseline L/FTE/day", f"=SUM(G8:G{e})"), ("Design L/FTE/day (blank design flow = baseline)", f"=SUMPRODUCT((H8:H{e}=\"\")*G8:G{e})+SUM(I8:I{e})"),
            ("Reduction from baseline", f"=IFERROR(1-B{e + 3}/B{e + 2},0)"), ("WC Credit 4 points (8/12/16/20/24% = 1-5)", f"=IF(B{e + 4}>=0.24,5,IF(B{e + 4}>=0.2,4,IF(B{e + 4}>=0.16,3,IF(B{e + 4}>=0.12,2,IF(B{e + 4}>=0.08,1,0)))))")]
    for k, (a, f) in enumerate(rows, e + 2):
        ws.cell(row=k, column=1, value=a).font = F_BODY
        c = ws.cell(row=k, column=2, value=f)
        c.font, c.fill, c.border = F_BODY, FILL_CALC, BORDER
        c.number_format = "0.0%" if "Reduction" in a else "0.00"
    ws.cell(row=e + 7, column=1, value="Note: if the project has no urinals, model male flushes on WCs by editing the uses columns; record the change in the narrative.").font = Font(name=FONT, size=11, italic=True)


def sheet_refrigerant(wb):
    ws = wb.create_sheet("7 Refrigerant Calc")
    title(ws, "7. Eco-friendly refrigerants (IGBC NB v3 EE Credit 1)", "Requirement: capacity-weighted (LCGWP + LCODP x 10^5) < 13. GWP from R8 (AR5 by default); confirm the GWP table IGBC accepts for your submission.")
    cols = ["Equipment", "Refrigerant", "Qty", "Capacity per unit kW (AHRI/Eurovent)", "Charge per unit kg", "Rc kg/kW", "GWP", "ODP", "Life yr", "Leak rate Lr", "End-of-life loss Mr", "LCGWP", "LCODP", "LCGWP + LCODP x 10^5", "Total capacity kW", "Weighted value"]
    widths = [22, 26, 6, 12, 10, 9, 8, 8, 7, 8, 9, 10, 12, 12, 11, 12]
    for j, h in enumerate(cols, 1):
        cell = ws.cell(row=4, column=j, value=h)
        cell.font, cell.fill, cell.border, cell.alignment = F_HEAD, FILL_HEAD, BORDER, CENTER
        ws.column_dimensions[get_column_letter(j)].width = widths[j - 1]
    v = DataValidation(type="list", formula1="=RefName", allow_blank=True)
    ws.add_data_validation(v)
    n = 25
    for r in range(5, 5 + n):
        f = {6: f'=IF(OR(D{r}="",E{r}=""),"",E{r}/D{r})', 7: f'=IF(B{r}="","",IFERROR(INDEX(RefGwp,MATCH(B{r},RefName,0)),""))',
             8: f'=IF(B{r}="","",IFERROR(INDEX(RefOdp,MATCH(B{r},RefName,0)),""))', 9: 10, 10: 0.02, 11: 0.1,
             12: f'=IF(OR(F{r}="",G{r}=""),"",G{r}*(J{r}*I{r}+K{r})*F{r}/I{r})', 13: f'=IF(OR(F{r}="",H{r}=""),"",H{r}*(J{r}*I{r}+K{r})*F{r}/I{r})',
             14: f'=IF(L{r}="","",L{r}+M{r}*100000)', 15: f'=IF(D{r}="","",N(C{r})*D{r})', 16: f'=IF(OR(N{r}="",O{r}=""),"",N{r}*O{r})'}
        for j in range(1, 17):
            c = ws.cell(row=r, column=j, value=f.get(j))
            c.font, c.border = F_DATA, BORDER
            c.fill = FILL_INPUT if j in (1, 2, 3, 4, 5, 9, 10, 11) else FILL_CALC
        v.add(f"B{r}")
        ws.cell(row=r, column=10).number_format = ws.cell(row=r, column=11).number_format = "0.0%"
        for j in (6, 12, 13, 14):
            ws.cell(row=r, column=j).number_format = "0.000"
    e = 4 + n
    ws.cell(row=e + 2, column=1, value="Capacity-weighted value").font = F_BODY
    c = ws.cell(row=e + 2, column=2, value=f"=IFERROR(SUM(P5:P{e})/SUM(O5:O{e}),\"\")")
    c.fill, c.number_format = FILL_CALC, "0.00"
    ws.cell(row=e + 3, column=1, value="Result (< 13 earns 1 point)").font = F_BODY
    ws.cell(row=e + 3, column=2, value=f'=IF(B{e + 2}="","",IF(B{e + 2}<13,"Complies - 1 pt","Does not comply"))').fill = FILL_CALC
    ws.cell(row=e + 4, column=1, value="Check Rc against IGBC's stated range of 0.065-0.65 kg/kW; use defaults Lr 2%, Mr 10%, life 10 yr unless you can demonstrate otherwise.").font = Font(name=FONT, size=11, italic=True)
    ws.freeze_panes = "A5"


def sheet_griha19(wb):
    ws = wb.create_sheet("8 GRIHA C19 Calc")
    title(ws, "8. GRIHA Criterion 19 - OPC replacement with BIS-recommended waste", "Structural concrete: 20% to <30% = 1 pt, >= 30% = 2 pts. Masonry mortar and plaster: >= 30% = 1 pt. Replacement by weight of total cementitious content.")
    cols = ["Element (Structural / Mortar / Plaster)", "Grade / mix", "Quantity m3", "OPC kg/m3", "PPC kg/m3", "Pozzolana in PPC % (test report)", "Fly ash kg/m3 (added)", "GGBS kg/m3 (added)", "Total cementitious kg", "Waste material kg", "Replacement %", "Mix report ref"]
    widths = [20, 12, 10, 10, 10, 12, 11, 11, 13, 13, 11, 24]
    for j, h in enumerate(cols, 1):
        cell = ws.cell(row=4, column=j, value=h)
        cell.font, cell.fill, cell.border, cell.alignment = F_HEAD, FILL_HEAD, BORDER, CENTER
        ws.column_dimensions[get_column_letter(j)].width = widths[j - 1]
    v = DataValidation(type="list", formula1='"Structural,Mortar,Plaster"', allow_blank=True)
    ws.add_data_validation(v)
    n = 30
    for r in range(5, 5 + n):
        f = {9: f'=IF(C{r}="","",C{r}*(N(D{r})+N(E{r})+N(G{r})+N(H{r})))', 10: f'=IF(C{r}="","",C{r}*(N(E{r})*N(F{r})+N(G{r})+N(H{r})))', 11: f'=IF(OR(I{r}="",N(I{r})=0),"",J{r}/I{r})'}
        for j in range(1, 13):
            c = ws.cell(row=r, column=j, value=f.get(j))
            c.font, c.border = F_DATA, BORDER
            c.fill = FILL_CALC if j in (9, 10, 11) else FILL_INPUT
        v.add(f"A{r}")
        ws.cell(row=r, column=6).number_format = ws.cell(row=r, column=11).number_format = "0.0%"
        ws.cell(row=r, column=9).number_format = ws.cell(row=r, column=10).number_format = "#,##0"
    e = 4 + n
    out = [("Structural concrete replacement %", f'=IFERROR(SUMIF(A5:A{e},"Structural",J5:J{e})/SUMIF(A5:A{e},"Structural",I5:I{e}),0)', "0.0%"),
           ("19.1.1 points", f"=IF(B{e + 2}>=0.3,2,IF(B{e + 2}>=0.2,1,0))", "0"),
           ("Mortar + plaster replacement %", f'=IFERROR((SUMIF(A5:A{e},"Mortar",J5:J{e})+SUMIF(A5:A{e},"Plaster",J5:J{e}))/(SUMIF(A5:A{e},"Mortar",I5:I{e})+SUMIF(A5:A{e},"Plaster",I5:I{e})),0)', "0.0%"),
           ("19.1.4 points", f"=IF(B{e + 4}>=0.3,1,0)", "0")]
    for i, (a, f, fmt) in enumerate(out, e + 2):
        ws.cell(row=i, column=1, value=a).font = F_BODY
        c = ws.cell(row=i, column=2, value=f)
        c.font, c.fill, c.border, c.number_format = F_BODY, FILL_CALC, BORDER, fmt
    ws.freeze_panes = "A5"


def sheet_checklist(wb):
    ws = wb.create_sheet("9 Doc Checklist")
    title(ws, "9. Documentation checklist", "One row per credit; filter by system. Evidence wording follows the manuals.")
    cols = ["System", "Credit", "Credit name", "Evidence to submit", "Status", "Owner", "Due date", "File reference", "Remarks"]
    rows = [[r[0], r[1], r[2], r[7], "Not started", "", "", "", ""] for r in D.CRITERIA]
    table(ws, 4, cols, rows, [18, 16, 30, 50, 13, 14, 12, 22, 24])
    v = DataValidation(type="list", formula1='"Not started,Requested,Received,Checked,Not applicable"', allow_blank=True)
    ws.add_data_validation(v)
    v.add(f"E5:E{4 + len(rows)}")
    for r in range(5, 5 + len(rows)):
        for j in (5, 6, 7, 8, 9):
            ws.cell(row=r, column=j).fill = FILL_INPUT


EXPIRY = ('=IF({v}="","",IF({v}<TODAY(),"Expired - recheck registry",'
          'IF({v}-TODAY()<=ExpiryWarnDays,"Expiring in "&({v}-TODAY())&" days","Valid")))')


def expiry_colours(ws, rng):
    red = PatternFill("solid", fgColor="F4CCCC")
    amber = PatternFill("solid", fgColor="FCE5CD")
    first = rng.split(":")[0]
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT({first},7)="Expired"'], fill=red))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f'LEFT({first},8)="Expiring"'], fill=amber))


EPD_CSV = os.path.join(HERE, "14_EPD_and_Product_Disclosures", "epd_india_international_epd_system.csv")


def load_epd_india():
    if not os.path.exists(EPD_CSV):
        return [], []
    with open(EPD_CSV, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


DISC_TYPES = [  # credit, disclosure type, LEED v4.1 value (SOURCE-REPORTED, confirm against USGBC text)
    ("MR c2", "Product-specific Type III EPD - externally verified", 1.5),
    ("MR c2", "Product-specific Type III EPD - internal critical review", 1),
    ("MR c2", "Industry-wide (sector) EPD", 1),
    ("MR c2", "Critically reviewed LCA (ISO 14044)", 1),
    ("MR c3", "Corporate sustainability report - self-declared", 1),
    ("MR c3", "Corporate sustainability report - third-party verified", 1.5),
    ("MR c4", "HPD v2 - third-party verified", 1.5),
    ("MR c4", "HPD v2 - self-published", 1),
    ("MR c4", "Declare label", 1),
    ("MR c4", "Cradle to Cradle Certified / Material Health certificate", 1),
    ("-", "None / not compliant", 0),
]


def sheet_epd_mir(wb):
    ws = wb.create_sheet("10 LEED EPD-MIR Calc")
    title(ws, "10. LEED v4.1 BPDO Option 1 counts - MR c2 EPD, MR c3 Sourcing, MR c4 Material Ingredients",
          "Enter permanently installed products. Each credit's Option 1 needs the target product count from enough manufacturers. Valuations are SOURCE-REPORTED: confirm with the USGBC credit text for your registration.")
    cols = ["Product", "Manufacturer", "Material group", "Credit", "Disclosure type", "EPD / HPD / cert. no.", "Valid until", "Invoice date",
            "Permanently installed?", "LEED value", "Valid at purchase?", "Counted value", "Manufacturer key", "Expiry watch (today)"]
    widths = [30, 26, 22, 9, 44, 22, 12, 12, 11, 9, 11, 10, 2, 26]
    for j, h in enumerate(cols, 1):
        c = ws.cell(row=4, column=j, value=h)
        c.font, c.fill, c.border, c.alignment = F_HEAD, FILL_HEAD, BORDER, CENTER
        ws.column_dimensions[get_column_letter(j)].width = widths[j - 1]
    ws.column_dimensions["M"].hidden = True
    n = 80
    e = 4 + n
    dt = DataValidation(type="list", formula1="=DiscType", allow_blank=True)
    yn = DataValidation(type="list", formula1='"Y,N"', allow_blank=True)
    for d in (dt, yn):
        ws.add_data_validation(d)
    for r in range(5, e + 1):
        ws.cell(row=r, column=4, value=f'=IF(E{r}="","",IFERROR(INDEX(DiscCredit,MATCH(E{r},DiscType,0)),""))')
        ws.cell(row=r, column=10, value=f'=IF(E{r}="","",IFERROR(INDEX(DiscValue,MATCH(E{r},DiscType,0)),0))')
        ws.cell(row=r, column=11, value=f'=IF(E{r}="","",IF(OR(G{r}="",H{r}=""),"Dates missing",IF(G{r}>=H{r},"Yes","No")))')
        ws.cell(row=r, column=12, value=f'=IF(AND(J{r}<>"",K{r}="Yes",I{r}="Y"),J{r},0)')
        ws.cell(row=r, column=13, value=f'=IF(L{r}>0,D{r}&"|"&LOWER(TRIM(B{r})),"")')
        ws.cell(row=r, column=14, value=EXPIRY.format(v=f"G{r}"))
        for j in range(1, 15):
            c = ws.cell(row=r, column=j)
            c.border, c.font = BORDER, F_DATA
            c.fill = FILL_CALC if j in (4, 10, 11, 12, 13, 14) else FILL_INPUT
        for j in (7, 8):
            ws.cell(row=r, column=j).number_format = "yyyy-mm-dd"
        dt.add(f"E{r}")
        yn.add(f"I{r}")
    top = e + 2
    hdr = ["Credit (Option 1)", "Target valued products", "Target manufacturers", "Valued products", "Distinct manufacturers", "Option 1 met?"]
    for j, h in enumerate(hdr, 1):
        c = ws.cell(row=top, column=j, value=h)
        c.font, c.fill, c.border, c.alignment = F_HEAD, FILL_HEAD, BORDER, CENTER
    for i, cr in enumerate(["MR c2", "MR c3", "MR c4"]):
        r = top + 1 + i
        vals = [cr, 20, 5,
                f'=SUMIFS(L5:L{e},D5:D{e},A{r})',
                f'=SUMPRODUCT((M5:M{e}<>"")*(LEFT(M5:M{e},5)=A{r})/COUNTIF(M5:M{e},M5:M{e}&""))',
                f'=IF(AND(D{r}>=B{r},E{r}>=C{r}),"Yes","No")']
        for j, v in enumerate(vals, 1):
            c = ws.cell(row=r, column=j, value=v)
            c.border, c.font = BORDER, F_BODY
            c.fill = FILL_INPUT if j in (2, 3) else FILL_CALC
            if j == 4:
                c.number_format = "0.0"
            if j == 5:
                c.number_format = "0"
    note = ws.cell(row=top + 5, column=1, value="Targets: 20 products from 5 manufacturers is the BD+C figure reported by guides; CI and Core & Shell use 10 products. "
                   "MR c3 and MR c4 manufacturer counts are VERIFY. Option 2 (optimisation, by cost) is not calculated here.")
    note.font = Font(name=FONT, size=11, italic=True)
    expiry_colours(ws, f"N5:N{e}")
    ws.freeze_panes = "A5"


def add_expiry_col(ws, hdr, n):
    """Adds an 'Expiry watch (today)' formula column after the last column, keyed on the 'Valid until' column."""
    vcol = get_column_letter(hdr.index("Valid until") + 1)
    ncol = len(hdr) + 1
    h = ws.cell(row=4, column=ncol, value="Expiry watch (today)")
    h.font, h.fill, h.border, h.alignment = F_HEAD, FILL_HEAD, BORDER, CENTER
    ws.column_dimensions[get_column_letter(ncol)].width = 26
    for r in range(5, 5 + n):
        c = ws.cell(row=r, column=ncol, value=EXPIRY.format(v=f"IF(ISNUMBER({vcol}{r}),{vcol}{r},IFERROR(DATEVALUE({vcol}{r}),\"\"))"))
        c.font, c.border, c.fill = F_DATA, BORDER, FILL_CALC
    expiry_colours(ws, f"{get_column_letter(ncol)}5:{get_column_letter(ncol)}{4 + n}")
    ws.auto_filter.ref = f"A4:{get_column_letter(ncol)}{4 + n}"


def load_csv(path):
    if not os.path.exists(path):
        return [], []
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    return (rows[0], rows[1:]) if rows else ([], [])


BRAND_EPD_CSV = os.path.join(HERE, "14_EPD_and_Product_Disclosures", "epd_brands_sold_in_india.csv")
GP_COUNTS_CSV = os.path.join(HERE, "15_Manufacturer_Product_Data", "greenpro_listing_counts_by_brand.csv")


def ref_sheet(wb, name, heading, cols, rows, widths, sub=None):
    ws = wb.create_sheet(name)
    title(ws, heading, sub)
    table(ws, 4, cols, rows, widths)
    return ws


def build_workbook(path):
    wb = Workbook()
    readme, next_row = sheet_readme(wb)
    sheet_settings(wb)
    last = sheet_register(wb)
    sheet_summary(wb, last)
    sheet_voc(wb)
    sheet_sri(wb)
    sheet_fixtures(wb)
    sheet_refrigerant(wb)
    sheet_griha19(wb)
    sheet_checklist(wb)
    sheet_epd_mir(wb)
    ref_sheet(wb, "R1 Criteria", "R1. Credit requirements (all systems)", D.CRITERIA_COLS, D.CRITERIA, [16, 14, 26, 16, 60, 30, 34, 34, 30, 16, 16])
    ref_sheet(wb, "R2 VOC Limits", "R2. VOC limits (the lookup key is what you pick on sheets 2 and 4)", D.VOC_COLS, D.VOC_LIMITS, [62, 18, 16, 34, 12, 40, 18, 16])
    n = len(D.VOC_LIMITS)
    add_name(wb, "VocKey", f"'R2 VOC Limits'!$A$5:$A${4 + n}")
    add_name(wb, "VocLimit", f"'R2 VOC Limits'!$E$5:$E${4 + n}")
    ref_sheet(wb, "R2a IGBC v SCAQMD", "R2a. IGBC and GRIHA VOC limits against the current SCAQMD limits", D.VOC_COMPARE_COLS, D.VOC_COMPARE, [32, 18, 22, 18, 70],
              "IGBC and GRIHA still use older limits for some paints. A product can pass IGBC and fail LEED.")
    ws = ref_sheet(wb, "R2b Furniture Emissions", "R2b. IGBC NB v3 Table 12 - new wood furniture emission limits", ["Contaminant", "System furniture", "Seating"], D.FURNITURE_EMISSIONS, [34, 18, 18])
    ref_sheet(wb, "R3 Recycled Content", "R3. Recycled content by material type", D.RC_COLS, D.RECYCLED_REF, [28, 22, 20, 40, 22, 26, 34, 24, 16],
              "TYPICAL-RANGE rows are for planning only. Submit the manufacturer's declaration for the product actually supplied.")
    ref_sheet(wb, "R4 Definitions", "R4. Recycled content definitions and valuation", ["Term", "Meaning"], D.RC_DEFINITIONS, [28, 110])
    ref_sheet(wb, "R5 Ecolabels", "R5. Accepted eco-labels and certificates", D.ECOLABEL_COLS, D.ECOLABELS, [26, 24, 30, 44, 34, 40])
    ref_sheet(wb, "R6 GreenPro Leads", "R6. GreenPro product leads (verify each on ciigreenpro.com)", D.GP_COLS, D.GREENPRO_LEADS, [22, 34, 26, 32, 24, 40, 10, 14, 12, 16],
              "None of these certificates was seen. Record the certificate number and validity once confirmed.")
    ref_sheet(wb, "R7 SRI", "R7. SRI thresholds and reference values", D.SRI_COLS, D.SRI_REF, [56, 16, 16, 50, 18])
    ws = ref_sheet(wb, "R8 Refrigerants", "R8. Refrigerants - ODP and GWP", D.REFRIG_COLS + ["GWP for calc"], [r + [r[3] if isinstance(r[3], (int, float)) else r[4] if isinstance(r[4], (int, float)) else ""] for r in D.REFRIGERANTS], [30, 12, 8, 10, 10, 30, 40, 10])
    m = len(D.REFRIGERANTS)
    add_name(wb, "RefName", f"'R8 Refrigerants'!$A$5:$A${4 + m}")
    add_name(wb, "RefOdp", f"'R8 Refrigerants'!$C$5:$C${4 + m}")
    add_name(wb, "RefGwp", f"'R8 Refrigerants'!$H$5:$H${4 + m}")
    ref_sheet(wb, "R9 Fixture Baseline", "R9. IGBC NB v3 Table 5 - baseline flow rates", D.FIXTURE_COLS, D.FIXTURES, [36, 14, 8, 12, 14, 14])
    ref_sheet(wb, "R10 BIS Standards", "R10. BIS standards referenced", D.BIS_COLS, D.BIS, [18, 56, 40, 14])
    ref_sheet(wb, "R11 EDGE MEMs", "R11. EDGE v3 material measures", ["Code", "Measure", "What is entered"], D.EDGE_MEMS, [10, 34, 70])
    ref_sheet(wb, "R12 Glazing", "R12. Glazing product data", D.GLAZING_COLS, D.GLAZING, [34, 24, 24, 8, 8, 12, 18, 40, 16])
    hdr, epd = load_epd_india()
    if epd:
        ref_sheet(wb, "R14 EPD India", f"R14. EPD-certified products registered for India - International EPD System ({len(epd)} EPDs)", hdr, epd,
                  ([24, 40, 30, 20, 14, 10, 20, 12, 12, 22, 36, 40, 26, 10, 12, 40] + [14] * 10)[:len(hdr)],
                  "Metadata from environdec.com/library?c=IN. Last column recalculates against today; run tools/recheck_validity.py to recheck expired ones on the registry.")
        add_expiry_col(wb["R14 EPD India"], hdr, len(epd))
    ref_sheet(wb, "R15 Disclosure Programmes", "R15. LEED v4.1 product disclosure programmes and how they are valued", D.DISC_COLS, D.DISC, [34, 22, 20, 40, 34, 40, 30, 26, 16])
    dts = [[c, t, v] for c, t, v in DISC_TYPES]
    ws15 = wb["R15 Disclosure Programmes"]
    start = 6 + len(D.DISC)
    ws15.cell(row=start - 1, column=1, value="Lookup used by sheet 10 (credit, disclosure type, LEED value)").font = F_H3
    table(ws15, start, ["Credit", "Disclosure type", "LEED value"], dts, [34, 22, 20], freeze=False)
    add_name(wb, "DiscCredit", f"'R15 Disclosure Programmes'!$A${start + 1}:$A${start + len(dts)}")
    add_name(wb, "DiscType", f"'R15 Disclosure Programmes'!$B${start + 1}:$B${start + len(dts)}")
    add_name(wb, "DiscValue", f"'R15 Disclosure Programmes'!$C${start + 1}:$C${start + len(dts)}")
    ws15.auto_filter.ref = f"A4:I{4 + len(D.DISC)}"
    ref_sheet(wb, "R16 EPD Registries", "R16. EPD and disclosure registries - where to verify", D.EPD_REGISTRY_COLS, D.EPD_REGISTRY, [36, 60, 44, 34, 30])
    ws17 = ref_sheet(wb, "R17 Manufacturer Data", f"R17. Manufacturer product data for the main Indian brands ({len(M.MFR)} values)", M.MFR_COLS, M.MFR,
                     [24, 22, 40, 18, 34, 32, 34, 50, 14, 18, 44],
                     "From manufacturers' own TDS / PIS / EPD / product pages. CLAIM-ONLY = no number published: ask for the test report. Attach the current document for the product supplied.")
    ws17.auto_filter.ref = f"A4:K{4 + len(M.MFR)}"
    bh, be = load_csv(BRAND_EPD_CSV)
    if be:
        ws18 = ref_sheet(wb, "R18 Brand EPDs", f"R18. EPDs of brands sold in India - India, Asia / Middle East and global plants ({len(be)} EPDs)", bh, be,
                         ([16, 20, 24, 44, 34, 20, 14, 10, 20, 12, 12, 22, 36, 40, 16, 10, 16] + [14] * 10)[:len(bh)],
                         "International EPD System, matched on the EPD owner. An EPD counts for LEED only for the plant / product actually supplied: check the plant on the EPD. Other regions: 14_EPD_and_Product_Disclosures/epd_brands_sold_in_india_other_regions.csv")
        add_expiry_col(ws18, bh, len(be))
    gh, ge = load_csv(GP_COUNTS_CSV)
    if ge:
        ref_sheet(wb, "R19 GreenPro by Brand", "R19. GreenPro-certified listings per brand (counts)", gh, ge,
                  [{"Brand": 26, "Brand category": 20, "GreenPro manufacturer entries": 60, "Note": 70}.get(h, 13) for h in gh],
                  "Counts from ciigreenpro.com (products-by-manufacturer pages). The product list itself stays in local_only/ (directory terms: individual use). Run tools/greenpro_brands.py to refresh.")
    ref_sheet(wb, "R13 Sources", "R13. Source documents", ["Document", "URL", "Use in this build"], D.SOURCES, [44, 80, 50])
    sheet_lists(wb)
    # sheet index on the read-me
    for s in wb.sheetnames[1:]:
        if s == "Lists":
            continue
        c = readme.cell(row=next_row, column=1, value="•  " + s)
        c.font = F_BODY
        c.hyperlink = f"#'{s}'!A1"
        next_row += 1
    for ws in wb.worksheets:
        ws.sheet_properties.pageSetUpPr = None
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
    wb.save(path)


# ── letter templates ────────────────────────────────────────────────────────

def letters(out_dir):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt

    def doc_base():
        d = Document()
        st = d.styles["Normal"]
        st.font.name, st.font.size = "Times New Roman", Pt(12)
        st.paragraph_format.space_after = Pt(0)
        st.paragraph_format.space_before = Pt(0)
        st.paragraph_format.line_spacing = 1.25
        rpr = st.element.get_or_add_rPr()
        rfonts = rpr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts")
        if rfonts is not None:
            rfonts.set("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}eastAsia", "Times New Roman")
        return d

    def head(d):
        p = d.add_paragraph("[ON MANUFACTURER'S LETTERHEAD]")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.runs[0].bold = True
        d.add_paragraph("")
        d.add_paragraph("Date: [DD Month YYYY]")
        d.add_paragraph("To: [Project owner / developer name, address]")
        d.add_paragraph("Project: [Project name, location]")
        d.add_paragraph("")

    def sign(d):
        d.add_paragraph("")
        d.add_paragraph("We confirm that the information above is true for the material supplied to this project, and we will provide supporting records on request.")
        d.add_paragraph("")
        d.add_paragraph("Authorised signatory: ____________________")
        d.add_paragraph("Name and designation: [Name, designation]")
        d.add_paragraph("Company seal:")

    def tbl(d, cols, n=4):
        t = d.add_table(rows=n + 1, cols=len(cols))
        t.style = "Table Grid"
        for j, c in enumerate(cols):
            cell = t.rows[0].cells[j]
            cell.text = c
            cell.paragraphs[0].runs[0].bold = True
        return t

    d = doc_base()
    head(d)
    p = d.add_paragraph("Subject: Declaration of recycled content")
    p.runs[0].bold = True
    d.add_paragraph("")
    d.add_paragraph("We, [Company name], manufacture the product(s) below at [plant address]. The recycled content, by weight, of the product supplied to the project named above is as follows. Pre-consumer and post-consumer content are defined as in ISO 14021; rework or scrap reclaimed within the same process is not counted.")
    d.add_paragraph("")
    tbl(d, ["Product / grade", "Invoice no(s).", "Recycled input (e.g. fly ash, scrap)", "Pre-consumer %", "Post-consumer %", "Total %", "Basis (mix design / EPD / plant records)"])
    sign(d)
    d.save(os.path.join(out_dir, "Letter_Recycled_Content_Declaration_TEMPLATE.docx"))

    d = doc_base()
    head(d)
    p = d.add_paragraph("Subject: Declaration of manufacturing location and distance to site")
    p.runs[0].bold = True
    d.add_paragraph("")
    d.add_paragraph("We, [Company name], confirm that the product(s) below supplied to the project named above were manufactured (final assembly into the finished product) at the plant listed. Road distance from the plant to the project site is given in kilometres.")
    d.add_paragraph("")
    tbl(d, ["Product", "Invoice no(s).", "Manufacturing plant address", "Road distance to site (km)", "Distance source (map link / logistics record)"])
    sign(d)
    d.save(os.path.join(out_dir, "Letter_Local_Material_Distance_TEMPLATE.docx"))

    d = doc_base()
    head(d)
    p = d.add_paragraph("Subject: Declaration of VOC content and resin type")
    p.runs[0].bold = True
    d.add_paragraph("")
    d.add_paragraph("We, [Company name], confirm the volatile organic compound (VOC) content, in grams per litre less water and exempt compounds, of the product(s) below as supplied to the project named above. For composite wood products we also state whether urea-formaldehyde is added to the binder.")
    d.add_paragraph("")
    tbl(d, ["Product", "Type (paint / primer / adhesive / sealant / composite wood)", "VOC g/L less water", "Test method", "Lead content ppm (paints)", "Urea-formaldehyde added? (Y/N)"])
    sign(d)
    d.save(os.path.join(out_dir, "Letter_Low_VOC_and_NAUF_Declaration_TEMPLATE.docx"))


def main():
    build_library()
    out = folder("13")
    wb_path = os.path.join(out, "Green_Material_Database_and_Submission_Workbook.xlsx")
    build_workbook(wb_path)
    letters(out)
    # folder 13 readme after files exist
    files = sorted(os.listdir(out))
    with open(os.path.join(out, "README.md"), "w", encoding="utf-8") as f:
        f.write("# 13 Submission Templates\n\nThe workbook combines the project material register, credit calculations and the full reference library. "
                "The letters are for manufacturers to sign on their letterhead.\n\n## Files\n\n" + "\n".join(f"- `{x}`" for x in files if x != "README.md") + "\n")
    print("Built:", wb_path)


if __name__ == "__main__":
    main()
