"""Source data for the green material database.

Every row carries a Status so a reviewer can tell how far it can be relied on:
  VERIFIED-OFFICIAL  read from the official rating-system manual named in Source (page/clause given)
  SOURCE-REPORTED    found on a manufacturer, press or directory page; the certificate or test
                     report itself was not seen. Get the document before using it in a submission.
  TYPICAL-RANGE      a standard or industry range for the material type. Never submit it as a
                     product value; get the manufacturer's declaration for the actual product.
  VERIFY             taken from a secondary source or memory of the standard; check before use.

Edit this file (or the CSVs it writes) and run build_database.py to refresh everything.
"""

S_IGBC_NB = "IGBC Green New Buildings Rating System v3.0 with Fifth Addendum"
S_IGBC_GH = "IGBC Green Homes Rating System v3.0, Abridged Reference Guide (Sep 2019)"
S_IGBC_GI = "IGBC Green Interiors Rating System v2.0, Detailed Reference Guide (2024)"
S_GRIHA19 = "GRIHA V.2019 Manual, Volume 1"
S_GRIHA6 = "GRIHA Version 6.0 Manual (Sep 2025)"
S_EDGE = "EDGE User Guide Part 5 - Material Measures, Version 3 (IFC, rev. Sep 2026)"
S_LEED = "LEED v4.1 BD+C credit names/points as held in this repository (src/data/narratives)"

V, SR, TR, VF = "VERIFIED-OFFICIAL", "SOURCE-REPORTED", "TYPICAL-RANGE", "VERIFY"

# ─────────────────────────────────────────────────────────────────────────────
# 00 Credit criteria
# ─────────────────────────────────────────────────────────────────────────────
CRITERIA_COLS = ["System", "Credit", "Credit name", "Topic", "Requirement (as published)",
                 "Points / thresholds", "Calculation basis", "Evidence to submit", "Source", "Page / clause", "Status"]

COST_NOTE_IGBC = ("Material cost = total cost - (labour + installation). If labour/installation is not known, "
                  "use 60% of total cost. Exclude electrical, mechanical and plumbing equipment, systems and appliances, "
                  "movable materials and furniture, and temporary materials (formwork, scaffolding).")

CRITERIA = [
    # IGBC Green New Buildings v3
    ["IGBC NB v3", "SSP Credit 6", "Heat Island Reduction, Non-roof", "Heat island / SRI",
     "At least 50% of exposed non-roof impervious area under tree shade (within 5-8 years), open-grid/grass pavers, or hardscape with SRI >= 29 and <= 64. Option 2: >= 50% parking under cover (roof meets SSP Credit 7).",
     ">50% = 1 pt; >75% = 2 pts. Exemplary >95%.", "Area (m2) of compliant non-roof surfaces / total exposed non-roof impervious area",
     "Site plan with areas marked; SRI test values per ASTM (or GreenPro certificate); calculation", S_IGBC_NB, "pp. 37-38", V],
    ["IGBC NB v3", "SSP Credit 7", "Heat Island Reduction, Roof", "Heat island / SRI",
     "High-SRI material on at least 75% of exposed roof incl. covered parking. Low-sloped roof (< 2:12) SRI >= 78; steep-sloped (> 2:12) SRI 29-64. Option 2 vegetation >= 50%; Option 3 combination >= 75%.",
     "Reflective: >75% = 1, >95% = 2. Vegetation: >50% = 1, >75% = 2. Combination: >75% = 1, >95% = 2.",
     "Area of roof with compliant finish / exposed roof area", "Roof plan; SRI data sheets/test reports; purchase invoices", S_IGBC_NB, "pp. 39-40", V],
    ["IGBC NB v3", "WC MR 2 / WC Credit 4", "Water Efficient Plumbing Fixtures", "Plumbing fixtures",
     "Fixture flow rates below the Table 5 baseline (UPC-India) in aggregate; flow rates reported at 3 bar flowing pressure. Mandatory requirement is the baseline; credit rewards further reduction.",
     "8% = 1, 12% = 2, 16% = 3, 20% = 4, 24% = 5 pts below baseline.", "FTE-based daily consumption, 50% male / 50% female default",
     "Fixture cut-sheets with flow at 3 bar; calculation; invoices", S_IGBC_NB, "p. 62 (Table 5)", V],
    ["IGBC NB v3", "EE Credit 1", "Eco-friendly Refrigerants", "Refrigerants / ODP-GWP",
     "Refrigerants in HVAC&R equipment must meet LCGWP + LCODP x 10^5 < 13 (capacity-weighted average for multiple units). LCGWP = GWPr x (Lr x Life + Mr) x Rc / Life; LCODP same with ODPr.",
     "1 pt", "Defaults: Lr 2%, Mr 10%, Life 10 yr, Rc 0.065-0.65 kg/kW", "Equipment schedule with refrigerant type, charge and capacity; calculation", S_IGBC_NB, "p. 76", V],
    ["IGBC NB v3", "BMR Credit 1.1", "Sustainable Building Materials - Building Reuse", "Reuse",
     "Retain >= 50% (by area) of structural and/or >= 25% of non-structural (interior) elements of an existing building.",
     "Structural >50% = 1; non-structural >25% = 1. Exemplary 75% / 50%.", "Area retained / total area", "Drawings marking retained elements; calculation", S_IGBC_NB, "p. 94", V],
    ["IGBC NB v3", "BMR Credit 1.2", "Sustainable Building Materials - Reuse of Salvaged Materials", "Salvaged / reused",
     "At least 2.5% of total building materials (by cost) are salvaged, reused or refurbished. Excavated earth and stone excluded.",
     ">2.5% = 1, >5% = 2. Exemplary 7.5%.", COST_NOTE_IGBC, "List of salvaged items with source; cost basis; photographs", S_IGBC_NB, "pp. 94-95", V],
    ["IGBC NB v3", "BMR Credit 1.3", "Sustainable Building Materials - Materials with Recycled Content", "Recycled content",
     "Total recycled content at least 10% of the total cost of building materials (owner/developer scope). Pre-consumer (post-industrial) and post-consumer content both count. GreenPro-certified (or IGBC-approved third party) materials can show compliance.",
     ">10% = 1, >20% = 2. Exemplary 30%.", "RC value = material cost x recycled content %; sum RC values / total material cost. " + COST_NOTE_IGBC,
     "Manufacturer declaration letters / TDS stating % recycled content; invoices; calculation", S_IGBC_NB, "pp. 95-96", V],
    ["IGBC NB v3", "BMR Credit 1.4", "Sustainable Building Materials - Local Materials", "Local / regional",
     "At least 20% of total building materials (by cost) manufactured within 400 km of site. Assembly not counted; raw material extraction not considered.",
     ">20% = 1, >30% = 2. Exemplary 40%.", "Cost of materials manufactured <= 400 km / total material cost. " + COST_NOTE_IGBC,
     "Supplier letters with plant address and distance; map; invoices", S_IGBC_NB, "p. 96", V],
    ["IGBC NB v3", "BMR Credit 1.5", "Sustainable Building Materials - Wood Based Materials", "Wood",
     "At least 50% of all new wood-based materials (by cost) are rapidly renewable (harvest cycle <= 10 years) and/or FSC/PEFC or equivalent certified. Salvaged wood excluded.",
     ">50% = 1, >75% = 2. Exemplary 95%.", "Cost of compliant wood / cost of all new wood-based materials", "FSC/PEFC CoC certificate numbers; invoices showing certified claim", S_IGBC_NB, "pp. 96-97", V],
    ["IGBC NB v3", "BMR Credit 3", "Handling of Waste Materials, During Construction", "C&D waste",
     "Divert at least 75% of construction waste (civil and interiors) from landfill by weight or volume. Excavated earth/stone and temporary materials excluded.",
     "1 pt. Exemplary 95%.", "Diverted / total (consistent metric)", "Waste log, recycler receipts/challans", S_IGBC_NB, "p. 100", V],
    ["IGBC NB v3", "BMR Credit 4", "Use of Certified Green Building Materials, Products & Equipment", "Eco-labelled products",
     "Use passive or active products certified by CII GreenPro or a third-party agency approved by IGBC. Passive: glazing, insulation, paints & coatings, adhesives & sealants, fly ash blocks, cement, concrete, composite wood, certified wood, housekeeping chemicals, false ceiling, flooring, furniture, gypsum products, high-reflective coatings. Active: lighting & controls, pumps & motors, unitary AC, plumbing fixtures.",
     "1 pt per certified product, max 5.", "Count of distinct certified products", "Valid certificates; invoices; product list", S_IGBC_NB, "p. 101", V],
    ["IGBC NB v3", "IEQ Credit 5", "Low-emitting Materials - Paints & Coatings", "Low VOC",
     "Paints and coatings (incl. primers) within Table 10 VOC limits on 95% of interior wall and ceiling area. VOC budget allowed (litre-weighted average by type).",
     "1 pt (credit max 3 across any three categories).", "Area covered by compliant paint / total interior wall + ceiling area", "TDS/MSDS with VOC g/L less water; invoices", S_IGBC_NB, "p. 113 (Table 10)", V],
    ["IGBC NB v3", "IEQ Credit 5", "Low-emitting Materials - Adhesives", "Low VOC",
     "Interior adhesives within Table 11 VOC limits.", "1 pt", "Each product against its category limit, or VOC budget", "TDS/MSDS with VOC g/L; invoices", S_IGBC_NB, "p. 114 (Table 11)", V],
    ["IGBC NB v3", "IEQ Credit 5", "Low-emitting Materials - Carpets", "Flooring",
     "All interior carpets comply with CRI Green Label Plus. Eligible only if carpet covers at least 10% of total carpet area.", "1 pt", "-", "CRI GLP certificate", S_IGBC_NB, "p. 115", V],
    ["IGBC NB v3", "IEQ Credit 5", "Low-emitting Materials - Composite Wood", "Composite wood",
     "Composite wood and agri-fibre products (plywood, particle board, MDF) contain no added urea-formaldehyde.", "1 pt", "-", "Manufacturer NAUF declaration / TDS stating resin type", S_IGBC_NB, "p. 115", V],
    ["IGBC NB v3", "IEQ Credit 5", "Low-emitting Materials - New Wood Furniture", "Furniture",
     "New wood furniture meets Table 12 indoor air concentration limits (TVOC 0.5 / 0.25 mg/m3; formaldehyde 50 / 25 ppb; total aldehydes 100 / 50 ppb; 4-PCH 0.0065 / 0.325 mg/m3 for system furniture / seating). Not for tenant-occupied buildings.",
     "1 pt", "-", "Accredited lab test report", S_IGBC_NB, "p. 116 (Table 12)", V],
    # IGBC Green Homes v3
    ["IGBC Green Homes v3", "SD Credit 2", "Heat Island Effect, Roof & Non-roof", "Heat island / SRI",
     "Non-roof: >= 50% of exposed impervious area with tree shade (5 yr), open-grid/grass pavers, or hardscape SRI 29-64. Roof: >= 75% with high-SRI/high-albedo material or vegetation; low-sloped (< 1:6) SRI 78, steep (> 1:6) SRI 29.",
     "Non-roof 50% = 1, 75% = 2. Roof 75% = 1, 95% = 2.", "Area basis", "Drawings; calculations; GreenPro or other ecolabel stating SRI", S_IGBC_GH, "SD Credit 2", V],
    ["IGBC Green Homes v3", "MR Credit 3", "Certified Green Products", "Eco-labelled products",
     "GreenPro or other eco-labelled products and materials, by cost, as a share of total cost of products and materials used for construction.",
     "5% = 1, 10% = 2, 15% = 3, 20% = 4, 25% = 5. Exemplary 30%. (Text also says 'at least 10%'; the points table starts at 5% - confirm with IGBC.)",
     "Material cost basis (60% default)", "List, brochures, certificates; invoices at certification", S_IGBC_GH, "MR Credit 3", V],
    ["IGBC Green Homes v3", "MR Credit 4", "Local Materials", "Local / regional",
     "At least 50% of total building materials (by cost) manufactured (final assembly) within 400 km.", ">50% = 1, >75% = 2. Exemplary 95%.",
     "Material cost basis (60% default)", "Supplier/vendor letters with distance to plant; calculation", S_IGBC_GH, "MR Credit 4", V],
    ["IGBC Green Homes v3", "MR Credit 5", "Eco-friendly Wood Based Materials", "Wood",
     "New wood-based products (by cost) that are rapidly renewable, composite/agri-based/recycled waste wood (MDF, particle board, linoleum boards), or FSC/PEFC certified.",
     ">50% = 1, >75% = 2. Exemplary 95%.", "Cost of compliant wood / total cost of wood-based products", "CoC certificate numbers; invoices", S_IGBC_GH, "MR Credit 5", V],
    ["IGBC Green Homes v3", "MR Credit 6", "Alternative Construction Materials", "Alternative materials",
     "Alternative construction materials (GGBS, fly ash, slag/manufactured sand, curing compounds, ready-mix concrete and plaster, artificial aggregates, etc.) as a share of construction cost (civil & interiors).",
     ">5% = 1, >10% = 2. Exemplary 15%.", "Cost of alternative materials / total cost of construction", "Calculation vs industry benchmarks; vendor list; cut-sheets; invoices", S_IGBC_GH, "MR Credit 6", V],
    ["IGBC Green Homes v3", "MR Credit 7", "Handling of Construction & Demolition Waste", "C&D waste",
     "Divert at least 50% of construction waste from landfill. Vendor declarations alone are not accepted; gate passes/challans/receipts required.", ">50% = 1, >95% = 2.", "Weight or volume", "Gate passes, challans, receipts, photographs", S_IGBC_GH, "MR Credit 7", V],
    ["IGBC Green Homes v3", "RHW Credit 5", "Low VOC Materials, Paints & Adhesives", "Low VOC",
     "GreenPro or other eco-label certified paints and coatings (incl. primers) for interior walls and ceilings (1 pt) and/or GreenPro or other eco-label certified adhesives and sealants (1 pt). VOC budget allowed.",
     "Up to 2 pts", "-", "Make/model list; cut-sheets/MSDS with VOC g/L less water", S_IGBC_GH, "RHW Credit 5", V],
    # IGBC Green Interiors v2
    ["IGBC Green Interiors v2", "IM Credit 2", "Local Materials", "Local / regional",
     "Interior materials (partitions, workstations, flooring, ceiling, furniture etc.) sourced within 500 km road distance, by cost. (Text sets an entry level of 20%; points start at 40%.)",
     "40% = 1, 50% = 2, 60% exemplary.", "Material cost basis (60% default)", "Vendor letters with plant distance; calculation", S_IGBC_GI, "IM Credit 2", V],
    ["IGBC Green Interiors v2", "IM Credit 3", "Recycled Content Materials", "Recycled content",
     "Interior materials with recycled content (glazing, partitions, false ceilings, tiles, metal railings, etc.). RC value = material cost x RC%; aggregate = sum of RC values.",
     ">10% = 1, >15% = 2. Exemplary >30%.", "Sum RC values / total material cost", "IGBC template calculation; manufacturer declarations/TDS; invoices; geotagged photos of make & model", S_IGBC_GI, "IM Credit 3", V],
    ["IGBC Green Interiors v2", "IM Credit 4", "Eco-labelled Products", "Eco-labelled products",
     "Option 1: at least four passive/active products certified by GreenPro or equivalent Type 1 ecolabel (1 pt per two products). Option 2: eco-labelled products >= 10% of total product and material cost. GreenPro furniture counts under IM Credit 8 only.",
     "Max 2 pts", "Count (Option 1) or cost share (Option 2)", "Certificates; invoices", S_IGBC_GI, "IM Credit 4", V],
    ["IGBC Green Interiors v2", "IM Credit 5", "Salvaged Materials", "Salvaged / reused",
     "At least 2.5% of interior materials (by cost) salvaged and permanently installed.", ">2.5% = 1, >5% = 2.", "Material cost basis", "List; source; photographs", S_IGBC_GI, "IM Credit 5", V],
    ["IGBC Green Interiors v2", "IM Credit 7", "Eco Friendly Wood Based Materials", "Wood",
     "New wood-based products (by cost) that are rapidly renewable and/or composite/agri-based/recycled waste wood.",
     "30% = 1, 35% = 2, 40% = 3, 45% = 4.", "Cost of alternate wood / total cost of wood-based products", "Invoices; TDS", S_IGBC_GI, "IM Credit 7", V],
    ["IGBC Green Interiors v2", "IM Credit 8", "Eco-certified Interior Furniture", "Furniture",
     "Workstations, cabin furniture, chairs etc. certified by GreenPro or BIFMA Level, as % of total furniture cost (incl. loose furniture).",
     "10% = 1, 20% = 2, 30% = 3, 40% = 4.", "Certified furniture cost / total furniture cost", "Certificates; invoices", S_IGBC_GI, "IM Credit 8", V],
    ["IGBC Green Interiors v2", "IE Credit 10", "Low-Emitting Materials", "Low VOC",
     "1 pt each: paints & coatings within VOC limits on 95% of interior wall/ceiling area; adhesives within VOC limits; flooring systems (wood: GreenPro/FloorScore; carpet: GreenPro/CRI GLP; vinyl: GreenPro/Type 1 ecolabel; >= 10% of carpet area); composite wood with no added urea-formaldehyde (GREENGUARD alone does not prove NAUF).",
     "Max 4 pts", "Same VOC tables as IGBC NB v3", "TDS/MSDS; certificates; invoices", S_IGBC_GI, "IE Credit 10", V],
    # GRIHA v2019
    ["GRIHA v2019", "Criterion 9", "Low ODP and GWP Materials", "Refrigerants / insulation",
     "Mandatory: envelope and HVAC insulation CFC- and HCFC-free; HVAC&R refrigerant CFC- and HCFC-free; fire suppression halon-free. 1 pt: insulation and refrigerants HFC-free.",
     "Max 1 pt", "-", "Narrative with photos; spec sheets or GRIHA Product Catalogue certificate; purchase orders", S_GRIHA19, "Criterion 9", V],
    ["GRIHA v2019", "Criterion 12.1.4", "Indoor Air Quality - Low VOC paints", "Low VOC",
     "All interior wall and ceiling finishes (incl. primers and paints) within Table 12.3c VOC limits and lead-free.", "Mandatory", "-",
     "Spec sheets showing VOC and lead-free, or GRIHA Product Catalogue certificate; purchase orders", S_GRIHA19, "Criterion 12, Table 12.3c", V],
    ["GRIHA v2019", "Criterion 12.1.5", "Indoor Air Quality - Adhesives, sealants, composite wood", "Low VOC",
     "All adhesives and sealants within Tables 12.4c and 12.5c VOC limits; interior composite wood without urea-formaldehyde bonding resin.", "1 pt", "-",
     "Spec sheets or GRIHA Product Catalogue certificate; purchase orders; resin spec for composite wood", S_GRIHA19, "Criterion 12, Tables 12.4c-12.5c", V],
    ["GRIHA v2019", "Criterion 19", "Utilization of Alternative Materials in Building", "Alternative materials",
     "19.1.1 OPC replaced by BIS-recommended waste materials (by weight of cement) in structural concrete. 19.1.2 >= 5% natural aggregate replaced by RCA/RA. 19.1.3 all walls from listed alternative materials (concrete/AAC blocks >= 40% fly ash by weight, hollow clay blocks, CSEB/adobe, rammed earth, Indian stone, bamboo, monolithic concrete >= 20% OPC replacement, C&D waste blocks >= 30% C&D, drywall/boards >= 5% recycled). 19.1.4 >= 30% OPC replacement in mortar and plaster.",
     "19.1.1: 20-<30% = 1, >=30% = 2. 19.1.2 = 1. 19.1.3 = 1. 19.1.4 = 1. Max 5.", "Weight of SCM / total cementitious; weight basis for blocks",
     "Design and batch mix reports; BOQ; third-party PPC test report (pozzolana %) or GRIHA Product Catalogue certificate; Excel calculation; POs", S_GRIHA19, "Criterion 19", V],
    ["GRIHA v2019", "Criterion 21", "Alternative Materials for External Site Development", "Alternative materials",
     "Roads/vehicular paths (>= 70%) and pavements/footpaths incl. kerbs (100%) built from: bitumen with >= 6% plastic waste; in-situ concrete >= 30% fly ash in cementitious; concrete blocks >= 40% fly ash; pavers >= 10% C&D waste; Indian stone; any product >= 10% recycled content by weight.",
     "Roads 1 pt; pavements 1 pt.", "Area/length basis", "Tender/BOQ; POs; site plan; job/design mix reports; C&D procurement proof", S_GRIHA19, "Criterion 21", V],
    # GRIHA v6
    ["GRIHA v6", "Criterion 3", "Design to Mitigate UHIE", "Heat island / SRI",
     "Reduction in predicted hourly average air temperature from GRIHA base case (Alt 1, GRIHA UHIE calculator) or in peak air temperature by dynamic simulation (Alt 2). High-albedo paints/tiles evidenced by POs and specs or GRIHA Product Catalogue certificate.",
     "Alt 1: 1.5 C = 1, 2.5 C = 2. Alt 2: 1 C = 1, 2 C = 2. Max 2.", "Average surface albedo, sky view factor, etc.", "Site plan/section (.dwg); POs and specs of high-albedo finishes; calculator or simulation", S_GRIHA6, "Criterion 3, pp. 9-11", V],
    ["GRIHA v6", "Criterion 9", "Low ODP and GWP Materials", "Refrigerants / insulation",
     "Mandatory: insulation CFC/HCFC-free; refrigerants CFC/HCFC-free; fire systems halon-free. (The v2019 HFC-free point is not in v6.)", "Max 0 pts (mandatory only)", "-",
     "Narrative with photos; spec sheets or GRIHA Product Catalogue certificate; POs", S_GRIHA6, "Criterion 9, pp. 32-33", V],
    ["GRIHA v6", "Criterion 12.1.4", "Indoor Air Quality - Low VOC paints", "Low VOC",
     "Interior wall and ceiling finishes (incl. primers and paints) within Table 12.3c VOC limits; lead <= 90 ppm.", "1 pt", "-", "Spec sheets or GRIHA Product Catalogue certificate; POs", S_GRIHA6, "Criterion 12, Table 12.3c", V],
    ["GRIHA v6", "Criterion 12.1.5", "Indoor Air Quality - Adhesives, sealants, composite wood", "Low VOC",
     "Adhesives and sealants within Tables 12.4c/12.5c; interior composite wood free of urea-formaldehyde bonding resin.", "1 pt", "-", "Spec sheets or GRIHA Product Catalogue certificate; POs", S_GRIHA6, "Criterion 12", V],
    ["GRIHA v6", "Criterion 19", "Utilization of Alternative Materials in Building", "Alternative materials",
     "As GRIHA v2019 Criterion 19, and 19.1.2 may alternatively be met by >= 5% replacement of river sand with manufactured sand (M-sand).",
     "19.1.1: 20-<30% = 1, >=30% = 2; 19.1.2 = 1; 19.1.3 = 1; 19.1.4 = 1. Max 5.", "Weight basis", "As v2019", S_GRIHA6, "Criterion 19, pp. 78-82", V],
    ["GRIHA v6", "Criterion 20", "Alternative Materials for External Site Development", "Alternative materials",
     "Same material list and thresholds as GRIHA v2019 Criterion 21.", "Roads 1 pt; pavements 1 pt.", "Area/length basis", "As v2019", S_GRIHA6, "Criterion 20, pp. 83-86", V],
    ["GRIHA v6", "Criterion 21", "Reduction in GWP through LCA", "Embodied carbon",
     "Whole-building LCA showing GWP reduction against a GRIHA base case.", "See manual", "LCA", "LCA report", S_GRIHA6, "Criterion 21, p. 88", VF],
    # EDGE
    ["EDGE v3", "Materials", "Embodied carbon in materials", "Embodied carbon",
     "EDGE Certified (Level 1) needs >= 20% savings in energy, water and embodied carbon in materials against the local base case. Materials are assessed cradle-to-gate (A1-A3) per building element; choose the predominant specification; elements under 10% of area per building element may be left out.",
     "Materials saving >= 20%", "EDGE App, MEM01-MEM11", "Drawings, BOQ, specs, photos with thickness (see 12_EDGE_Material_Measures)", S_EDGE, "pp. 4-6", V],
    # LEED v4.1 (names/points only)
    ["LEED v4.1 BD+C", "MR c2", "BPDO - Environmental Product Declarations", "EPD", "Products with EPDs (Option 1) and/or embodied carbon optimisation (Option 2).", "2 pts", "Product count / cost", "EPD list with validity", S_LEED, "Check USGBC reference guide", VF],
    ["LEED v4.1 BD+C", "MR c3", "BPDO - Sourcing of Raw Materials", "Recycled content / responsible sourcing",
     "Option 2 leadership extraction: recycled content valued as post-consumer + 1/2 pre-consumer; FSC wood; reuse; extended producer responsibility. Products sourced within 100 miles (160 km) valued at 200%.",
     "2 pts", "By cost", "Manufacturer declarations; certificates", S_LEED, "Check USGBC reference guide", VF],
    ["LEED v4.1 BD+C", "MR c4", "BPDO - Material Ingredients", "Ingredients", "Products with ingredient reporting (HPD, Declare, C2C etc.) and optimisation.", "2 pts", "Product count / cost", "HPD/Declare etc.", S_LEED, "Check USGBC reference guide", VF],
    ["LEED v4.1 BD+C", "EQ c2", "Low-Emitting Materials", "Low VOC",
     "Product categories (paints & coatings, adhesives & sealants, flooring, composite wood, ceilings/walls/insulation, furniture) meet CDPH Standard Method v1.2 emissions and VOC content limits (SCAQMD Rule 1113 / 1168 or CARB 2007 SCM).",
     "Up to 3 pts", "By category, % of products by volume/area/cost", "Product list; test certificates (e.g. GREENGUARD Gold, FloorScore, CRI GLP); TDS", S_LEED, "Check USGBC reference guide", VF],
]

# ─────────────────────────────────────────────────────────────────────────────
# 03/04 VOC limits
# ─────────────────────────────────────────────────────────────────────────────
VOC_COLS = ["Lookup key", "System", "Product group", "Category", "VOC limit (g/L less water)", "Source", "Table", "Status"]
_voc = [
    ("IGBC NB v3 / GI v2", "Paints & coatings", [("Non-flat (glossy)", 150), ("Flat (mat)", 50), ("Anti-corrosive / anti-rust", 250),
                                              ("Clear wood finish: varnish", 350), ("Clear wood finish: lacquer", 550), ("Floor coatings", 100)],
     S_IGBC_NB + "; same values in " + S_IGBC_GI, "Table 10 (NB p. 113)"),
    ("IGBC NB v3 / GI v2", "Adhesives", [("Glazing adhesives", 100), ("Ceramic tile adhesives", 65), ("Drywall and panel adhesives", 50),
                                       ("Wood substrata adhesives", 30), ("Wood flooring adhesives", 100), ("HVAC duct insulation", 850),
                                       ("Indoor carpet adhesives", 50), ("Multipurpose construction adhesives", 70)],
     S_IGBC_NB + "; same values in " + S_IGBC_GI, "Table 11 (NB p. 114)"),
    ("GRIHA v2019 / v6", "Paints & coatings", [("Interior flat", 50), ("Interior non-flat", 150), ("Exterior flat", 200), ("Exterior non-flat", 100),
                                             ("Anti-corrosive (gloss/semi-gloss/flat)", 250)],
     S_GRIHA19 + "; same values in " + S_GRIHA6, "Table 12.3c (values are 'less than')"),
    ("GRIHA v2019 / v6", "Adhesives", [("Wood flooring", 100), ("Industrial/rubber flooring", 60), ("Ceramic tiles", 65), ("Structural glazing", 100),
                                     ("Multi-purpose construction", 70), ("Sub-floor", 50), ("Wall boards/panels", 50), ("PVC welding", 285),
                                     ("Adhesive primer for plastic", 250), ("Structural wood member", 140), ("Substrate: metal to metal", 30),
                                     ("Substrate: wood", 30), ("Substrate: fibre glass", 80), ("Substrate: plastic foam/porous (except wood)", 50)],
     S_GRIHA19 + "; same values in " + S_GRIHA6, "Table 12.4c"),
    ("GRIHA v2019 / v6", "Sealants", [("Architectural/roadways", 250), ("Single-ply roof material installation/repair", 450), ("Other", 420),
                                    ("Sealant primer - architectural non-porous", 250), ("Sealant primer - architectural porous", 775),
                                    ("Other sealant primer - architectural", 750)],
     S_GRIHA19 + "; same values in " + S_GRIHA6, "Table 12.5c"),
]
VOC_LIMITS = []
for system, group, rows, src, table in _voc:
    for cat, lim in rows:
        VOC_LIMITS.append([f"{system} | {group} | {cat}", system, group, cat, lim, src, table, V])


# ─────────────────────────────────────────────────────────────────────────────
# SCAQMD limits (the standard LEED v4.1 EQ c2 points to for VOC content)
# ─────────────────────────────────────────────────────────────────────────────
S_1113 = "SCAQMD Rule 1113, Table of Standards (rule amended 5 Feb 2016; limits in force from 1 Jan 2014)"
S_1168 = "SCAQMD Rule 1168, Table 1 (rule amended 4 Nov 2022)"
_scaqmd = [
    ("SCAQMD 1113 (LEED)", "Paints & coatings", S_1113, "Table of Standards 1 - current limit", [
        ("Flat coatings", 50), ("Nonflat coatings", 50), ("Primers, sealers and undercoaters", 100), ("Specialty primers", 100),
        ("Floor coatings", 50), ("Industrial maintenance (IM) coatings", 100), ("Zinc-rich IM primers", 100), ("Rust preventative coatings", 100),
        ("Roof coatings", 50), ("Waterproofing sealers", 100), ("Waterproofing concrete/masonry sealers", 100), ("Traffic coatings", 100),
        ("Clear wood finish: varnish", 275), ("Clear wood finish: sanding sealers", 275), ("Clear wood finish: lacquer", 275),
        ("Stains", 100), ("Stains, interior", 250), ("Mastic coatings", 100), ("Concrete-curing compounds", 100), ("Form release compound", 100),
        ("Wood preservatives", 350), ("Fire-proofing coatings", 150), ("Metallic pigmented coatings", 150), ("Multi-color coatings", 250),
        ("Pre-treatment wash primers", 420), ("Recycled coatings", 250)]),
    ("SCAQMD 1168 (LEED)", "Adhesives", S_1168, "Table 1 - architectural applications", [
        ("Building envelope membrane adhesive", 250), ("Carpet pad adhesive", 50), ("Ceramic glass, porcelain and stone tile adhesive", 65),
        ("Cove base adhesive", 50), ("Dry wall and panel adhesive", 50), ("Multi-purpose construction adhesive", 70), ("Rubber floor adhesive", 60),
        ("Structural glazing adhesive", 100), ("Structural wood member adhesive", 140), ("Subfloor adhesive", 50), ("VCT and asphalt tile adhesive", 50),
        ("Wood flooring adhesive (future limit 20 from 1/1/2023; was 100)", 20), ("All other indoor floor covering adhesives", 50),
        ("Contact adhesive", 80), ("All other adhesives", 250),
        ("Substrate specific: metal", 30), ("Substrate specific: plastic foams", 50), ("Substrate specific: porous material (except wood)", 50),
        ("Substrate specific: wood", 30), ("Substrate specific: fiberglass", 80), ("Substrate specific: reinforced plastic composite", 200)]),
    ("SCAQMD 1168 (LEED)", "Sealants", S_1168, "Table 1 - sealants and sealant primers", [
        ("Clear, paintable, immediately water-resistant sealant (250 from 1/1/2026; was 380)", 250), ("Grout", 65), ("Roadway sealant", 250),
        ("Non-staining plumbing putty (future limit 50)", 50), ("Potable water sealant", 100), ("All other roof sealants", 300),
        ("All other architectural sealants", 50), ("All other sealants (future limit 250)", 250),
        ("Sealant primer - architectural non-porous", 250), ("Sealant primer - architectural porous", 775), ("Roof sealant primers", 750)]),
]
for system, group, src, table, rows in _scaqmd:
    for cat, lim in rows:
        VOC_LIMITS.append([f"{system} | {group} | {cat}", system, group, cat, lim, src, table, V])

VOC_COMPARE_COLS = ["Product type", "IGBC NB v3 / GI v2 limit (g/L)", "GRIHA limit (g/L)", "SCAQMD current limit (g/L)", "What it means"]
VOC_COMPARE = [
    ["Non-flat (glossy) paint", 150, "150 interior / 100 exterior", 50, "IGBC and GRIHA use the older SCAQMD value. A paint at 80 g/L passes IGBC and GRIHA but fails SCAQMD (LEED)."],
    ["Flat (mat) paint", 50, "50 interior / 200 exterior", 50, "Same as SCAQMD for interior."],
    ["Floor coatings", 100, "-", 50, "IGBC is twice the current SCAQMD limit."],
    ["Anti-corrosive / rust preventative", 250, 250, 100, "SCAQMD is much tighter."],
    ["Clear wood varnish", 350, "-", 275, "SCAQMD tighter."],
    ["Clear wood lacquer", 550, "-", 275, "SCAQMD tighter."],
    ["Ceramic tile adhesive", 65, 65, 65, "Same."],
    ["Drywall and panel adhesive", 50, 50, 50, "Same."],
    ["Wood flooring adhesive", 100, 100, 20, "SCAQMD limit dropped to 20 from 1/1/2023. Pick a product under 20 g/L if the project may target LEED too."],
    ["Multipurpose construction adhesive", 70, 70, 70, "Same."],
    ["Glazing adhesive", 100, 100, 100, "Same (structural glazing)."],
    ["Indoor carpet adhesive", 50, "-", 50, "SCAQMD lists carpet pad and all other indoor floor covering adhesives at 50."],
]

FURNITURE_EMISSIONS = [  # IGBC NB Table 12
    ["TVOC", "0.5 mg/m3", "0.25 mg/m3"], ["Formaldehyde", "50 ppb", "25 ppb"],
    ["Total aldehydes", "100 ppb", "50 ppb"], ["4-Phenylcyclohexene (4-PCH)", "0.0065 mg/m3", "0.325 mg/m3"],
]

# ─────────────────────────────────────────────────────────────────────────────
# 01 Recycled content reference (material types)
# ─────────────────────────────────────────────────────────────────────────────
RC_COLS = ["Material", "Recycled / secondary input", "Classification (ISO 14021)", "Typical content / standard range", "Basis",
           "Credits it helps", "How to evidence", "Reference", "Status"]
RECYCLED_REF = [
    ["Portland Pozzolana Cement (fly ash based)", "Fly ash", "Pre-consumer (industrial by-product)", "Fly ash 15-35% by mass (IS 1489 Part 1:2015 as summarised; a BIS compendium extract shows a different range - check the standard)",
     "Mass of cement", "IGBC BMR 1.3, IGBC Homes MR 6, GRIHA C19", "Manufacturer test certificate stating fly ash %; third-party PPC test report for GRIHA", "IS 1489 (Part 1)", VF],
    ["Portland Slag Cement", "Granulated blast-furnace slag", "Pre-consumer", "Slag 25-70% by mass", "Mass of cement", "IGBC BMR 1.3, GRIHA C19", "Manufacturer test certificate stating slag %", "IS 455 (BIS cement compendium 2025)", VF],
    ["Composite cement", "Fly ash + granulated slag", "Pre-consumer", "Per IS 16415 constituent limits (read from the standard; secondary extract was garbled)", "Mass of cement", "IGBC BMR 1.3, GRIHA C19", "Manufacturer test certificate", "IS 16415", VF],
    ["Ready-mix / site concrete with fly ash or GGBS", "Fly ash, GGBS, RCA", "Pre-consumer (SCMs); post-consumer (RCA)", "Project-specific", "RC% = mass of SCM (+RCA) / total mass of concrete; for GRIHA, SCM / total cementitious",
     "IGBC BMR 1.3, IGBC Homes MR 6, GRIHA C19", "Design mix and batch mix reports; RMC supplier letter", "Mix design", TR],
    ["GGBS (as cement replacement)", "Ground granulated blast-furnace slag", "Pre-consumer", "Product is a by-product; RC follows its share in the mix", "Mass", "IGBC BMR 1.3, IGBC Homes MR 6, GRIHA C19", "Supplier test certificate", "IS 16714", VF],
    ["AAC blocks", "Fly ash", "Pre-consumer", "Fly ash commonly 60-75% by weight (secondary sources; varies by plant - some plants use sand)", "Mass of block",
     "IGBC BMR 1.3, BMR 4 (if GreenPro), GRIHA C19 (>= 40% fly ash)", "Manufacturer mix declaration / GreenPro or GRIHA certificate", "IS 2185 (Part 3); secondary sources", TR],
    ["Fly ash bricks / fly ash-lime bricks", "Fly ash", "Pre-consumer", "Plant-specific; GRIHA walls need >= 40% fly ash by weight", "Mass of brick", "IGBC BMR 1.3, GRIHA C19", "Manufacturer declaration; test report", "IS 12894", TR],
    ["Concrete / paver blocks with fly ash or C&D waste", "Fly ash; C&D waste", "Pre- / post-consumer", "GRIHA: >= 40% fly ash or >= 10% C&D waste for site works; >= 30% C&D for C&D blocks", "Mass of block",
     "GRIHA C19/C21 (v6 C20), IGBC BMR 1.3", "Mix design; C&D procurement receipt", S_GRIHA19, V],
    ["Recycled concrete aggregate (RCA/RA)", "Processed C&D waste", "Post-consumer", "GRIHA: >= 5% of that aggregate category by weight", "Mass of aggregate", "GRIHA C19, IGBC BMR 1.3",
     "POs plus manufacturer declaration of source and process", S_GRIHA19, V],
    ["TMT rebar - EAF / induction route", "Steel scrap", "Mostly post-consumer + pre-consumer", "High scrap share; one Indian EPD declares 100% recycled scrap (JSPL TMT rebar, environdec EPD 8168)", "Mass",
     "IGBC BMR 1.3, BMR 4 (if GreenPro), LEED MR c3", "Mill recycled-content letter or EPD stating pre/post split", "environdec.com/library/epd8168", SR],
    ["TMT rebar / structural steel - BF-BOF route", "Steel scrap charged to converter", "Pre- / post-consumer", "Lower scrap share than EAF; plant-specific", "Mass", "IGBC BMR 1.3, LEED MR c3",
     "Mill letter or EPD (e.g. Tata Steel rebar EPD, International EPD System 2022)", "Tata Steel EPD press release 2022", SR],
    ["Aluminium extrusions / sheets", "Aluminium scrap", "Pre- / post-consumer", "Plant-specific", "Mass", "IGBC BMR 1.3, IGBC GI IM 3", "Extruder letter / EPD", "-", TR],
    ["Float / processed glass", "External cullet", "Pre- / post-consumer", "Plant-specific; internal cullet from the same line is not recycled content", "Mass", "IGBC BMR 1.3, IGBC GI IM 3", "Manufacturer letter separating external cullet", "ISO 14021 definition", TR],
    ["Gypsum board / gypsum plaster", "FGD (synthetic) gypsum, recycled board, recycled paper liner", "Pre- / post-consumer", "Plant-specific; GRIHA drywall needs >= 5% recycled by weight", "Mass",
     "IGBC BMR 1.3, IGBC GI IM 3, GRIHA C19", "Manufacturer letter or EPD (Gyproc India EPDs list inputs)", "environdec.com Gyproc India EPDs", TR],
    ["Mineral fibre ceiling tiles", "Slag wool, recycled paper/newsprint, recycled tiles", "Pre- / post-consumer", "Product-specific; stated on product data sheet", "Mass", "IGBC BMR 1.3, IGBC GI IM 3, BMR 4 (if GreenPro)",
     "Product data sheet / GreenPro certificate", "knauf.com (Armstrong India pages)", TR],
    ["Ceramic / vitrified tiles", "Ceramic waste, fired scrap, feldspar tailings", "Pre-consumer", "Product-specific", "Mass", "IGBC BMR 1.3, IGBC GI IM 3", "Manufacturer letter / GreenPro certificate", "-", TR],
    ["Cement fibre / calcium silicate boards", "Fly ash, cellulose", "Pre-consumer", "Product-specific", "Mass", "IGBC BMR 1.3, IGBC GI IM 3", "Manufacturer letter", "-", TR],
    ["uPVC windows / doors", "PVC regrind (external)", "Pre-consumer", "Product-specific", "Mass", "IGBC GI IM 3", "Manufacturer letter", "IGBC GI v2 list of recycled-content materials", TR],
    ["Bagasse / agri-fibre and composite wood boards", "Bagasse, wood waste", "Pre-consumer", "Product-specific", "Mass", "IGBC BMR 1.5, IGBC Homes MR 5, IGBC GI IM 3 / IM 7", "Manufacturer letter; NAUF declaration", S_IGBC_GI, TR],
    ["Carpet tiles", "Recycled nylon, recycled backing", "Pre- / post-consumer", "Product-specific", "Mass", "IGBC BMR 1.3, IGBC GI IM 3", "EPD / manufacturer letter", "-", TR],
    ["Rock wool / glass wool insulation", "Slag (rock wool), cullet (glass wool)", "Pre- / post-consumer", "Product-specific", "Mass", "IGBC BMR 1.3", "Manufacturer letter / EPD", "-", TR],
    ["Bitumen with plastic waste", "Waste plastic", "Post-consumer", "GRIHA: >= 6% of bitumen weight", "Mass of bitumen", "GRIHA C21 (v6 C20)", "Job mix report; plastic waste POs; photos", S_GRIHA19, V],
]

RC_DEFINITIONS = [
    ["Recycled content", "Proportion, by mass, of recycled material in a product or packaging (ISO 14021). Only pre-consumer and post-consumer material count."],
    ["Pre-consumer (post-industrial)", "Material diverted from the waste stream during a manufacturing process. Excludes rework, regrind or scrap generated in a process and capable of being reclaimed within the same process that generated it (ISO 14021). Fly ash, GGBS and steel mill scrap from another process are typical examples."],
    ["Post-consumer", "Material generated by households or by commercial, industrial and institutional facilities as end-users that can no longer be used for its intended purpose (ISO 14021). Demolition steel, bottle glass and C&D aggregate are typical examples."],
    ["IGBC valuation", "IGBC NB v3, Homes and Interiors add pre- and post-consumer content at full value: RC value = material cost x (pre % + post %)."],
    ["LEED valuation", "LEED values recycled content as post-consumer + 1/2 pre-consumer (check the current USGBC reference guide)."],
    ["Material cost", COST_NOTE_IGBC],
]

# ─────────────────────────────────────────────────────────────────────────────
# 02 Eco-labels and GreenPro product leads
# ─────────────────────────────────────────────────────────────────────────────
ECOLABEL_COLS = ["Label / certificate", "Issued by", "Covers", "Accepted under (as published)", "Where to verify", "Notes"]
ECOLABELS = [
    ["GreenPro", "CII - Green Products & Services Council", "Type 1 ecolabel for building products, materials and equipment (accredited through GEN GENICES)",
     "IGBC NB v3 (BMR 1.3-1.5, BMR 4, IEQ 5, SSP 6, WC 4), IGBC Homes (MR 3, RHW 5, SD 2), IGBC GI (IM 4, IM 8, IE 10)",
     "ciigreenpro.com product directory (filter by category; check 'valid till')", "Certificate must be valid when the product is purchased. Keep the certificate PDF and the invoice together."],
    ["GRIHA Product Catalogue", "GRIHA Council", "Verified product information for GRIHA criteria",
     "GRIHA v2019 / v6: accepted in place of spec sheets for C3, C9, C12, C19, C20/21", "grihaindia.org/product-catalogue", "Certificate must be valid."],
    ["FSC (CoC)", "Forest Stewardship Council", "Certified wood chain of custody", "IGBC BMR 1.5, IGBC Homes MR 5; LEED MR c3", "info.fsc.org certificate search", "Record the CoC number and claim (FSC 100%, Mix, Recycled) on the invoice."],
    ["PEFC (CoC)", "PEFC", "Certified wood chain of custody", "IGBC BMR 1.5, IGBC Homes MR 5", "pefc.org certificate search", "As FSC."],
    ["CRI Green Label Plus", "Carpet and Rug Institute", "Carpet emissions", "IGBC NB IEQ 5 (carpets), IGBC GI IE 10 (carpets)", "carpet-rug.org", "Carpet must cover >= 10% of carpet area for the point."],
    ["FloorScore", "SCS Global Services / RFCI", "Hard-surface flooring emissions", "IGBC GI IE 10 (wooden flooring)", "scsglobalservices.com", "-"],
    ["BIFMA LEVEL", "BIFMA", "Furniture sustainability", "IGBC GI IM 8 (eco-certified furniture)", "levelcertified.org", "Check the level required in the current IGBC GI text."],
    ["GREENGUARD / GREENGUARD Gold", "UL", "Product emissions", "LEED EQ c2; supporting evidence elsewhere", "spot.ul.com", "IGBC GI notes it does not prove no-added urea-formaldehyde."],
    ["Other Type 1 ecolabels (GEN members, e.g. Singapore Green Label)", "Various", "Multi-attribute", "IGBC Homes MR 3 and RHW 5 accept 'any other eco-label'; IGBC GI IM 4 accepts equivalent Type 1", "globalecolabelling.net", "Confirm acceptance with IGBC before relying on a foreign label."],
    ["EPD (ISO 14025 / EN 15804)", "Programme operators (International EPD System, etc.)", "Life-cycle impacts", "LEED MR c2; EDGE custom materials; GRIHA v6 C21 / LCA", "environdec.com and other registries", "Not an ecolabel; record validity date."],
]

GP_COLS = ["Category", "Product / range", "Manufacturer", "Claim found", "Source (title)", "Source URL", "Date of source", "Certificate no.", "Valid till", "Status"]
GREENPRO_LEADS = [
    ["Steel - TMT rebar", "Tata Tiscon TMT rebars (all rebar units)", "Tata Steel Ltd", "First rebar brand in India with GreenPro", "Tata Steel press release",
     "https://www.tatasteel.com/media/newsroom/press-releases/india/2021/tata-tiscon-becomes-the-first-rebar-brand-in-india-to-receive-greenpro-certification-1/", "2021", "", "", SR],
    ["Steel - TMT rebar", "JSW Neosteel TMT rebars", "JSW Steel Ltd", "GreenPro ecolabel for JSW Neosteel", "Business Standard",
     "https://business-standard.com/article/news-cm/jsw-steel-receives-greenpro-ecolabel-certification-for-its-tmt-rebars-brand-jsw-neosteel-121070200339_1.html", "Jul 2021", "", "", SR],
    ["Construction chemicals - tile adhesive", "UltraTech Tilefixo VT", "UltraTech Cement Ltd", "Listed in CII GreenPro database; validity shown Dec 2025 (likely lapsed unless renewed)", "CII GreenPro product page",
     "https://ciigreenpro.com/ecolabelled-products/details/construction-chemicals/ultratech-cement-limited/ultratech-tilefixo-vt/MTMwNw==", "-", "", "Dec 2025", SR],
    ["Construction chemicals - tile adhesive / grout", "UltraTech Tilefixo NT, Tilefixo YT, Powergrout", "UltraTech Cement Ltd", "Manufacturer sheet listing GreenPro; validity Dec 2024 (renewal not confirmed)", "UltraTech sheet (via web search)", "-", "-", "", "Dec 2024", SR],
    ["Construction chemicals", "Hind Crete Plus WPM (waterproofing), Hind Fix TA (tile adhesive), Hind Block Fix (block mortar), Hind Sealant PS", "Hindcon Chemicals Ltd", "Reported as GreenPro certified", "ICICI Direct company page (secondary)",
     "https://www.icicidirect.com/stocks/hindcon-chemicals-ltd-share-price", "-", "", "", SR],
    ["Adhesives - wood", "Fevicol Hi-per Star, Fevicol Relam, Fevicol Probond, Fevicol Plastiklok", "Pidilite Industries Ltd", "Listed by manufacturer as GreenPro certified", "Pidilite woodworking adhesives page",
     "https://www.pidilite.com/categories/woodworking-adhesives", "-", "", "", SR],
    ["Construction chemicals", "Roff range and HVAC product range (products not named)", "Pidilite Industries Ltd", "GreenPro certificate for Roff and HVAC ranges", "Pidilite sustainability page", "https://pigments.pidilite.com/sustainability", "-", "", "", SR],
    ["Construction chemicals - tile adhesive", "Renafix tile adhesives", "Renaatus Procon", "Listed in GreenPro Directory 2024", "CII GreenPro Directory 2024", "https://ciigreenpro.com/user-assets/img/uploads/pdfs/GreenPro%20Directory%20-2024.pdf", "2024", "", "", SR],
    ["Construction chemicals - tile adhesive", "Silico Tile Fix", "Precise Con Chem", "Listed in GreenPro Directory 2024", "CII GreenPro Directory 2024", "https://ciigreenpro.com/user-assets/img/uploads/pdfs/GreenPro%20Directory%20-2024.pdf", "2024", "", "", SR],
    ["Gypsum plaster", "HomeSure GypEx range (six products)", "Walplast Products", "GreenPro ecolabel for six gypsum plaster products", "Construction World",
     "https://www.constructionworld.in/amp/cement-news/walplast---s-gypex-range-secures-greenpro-certification/87387", "Mar 2026", "", "", SR],
    ["Construction blocks - AAC", "Biltech ACE and Siporex AAC blocks", "Biltech Building Elements", "Stated as dual certified CII GreenPro and GRIHA", "Biltech AAC blocks page", "https://biltechindia.com/solutions/aac-products/aac-blocks/", "-", "", "", SR],
    ["Construction blocks - AAC", "Aerocon AAC blocks", "BirlaNu Ltd", "GreenPro logo on product page", "BirlaNu Aerocon page", "https://www.birlanu.com/aerocon-aac-blocks", "-", "", "", SR],
    ["Construction blocks - AAC", "Maxlite, NCL, Smart Brix, Fusion, KONCRETE, XTRALITE AAC blocks", "As listed in directory (confirm manufacturer per brand)", "Listed in GreenPro Directory 2024", "CII GreenPro Directory 2024",
     "https://ciigreenpro.com/user-assets/img/uploads/pdfs/GreenPro%20Directory%20-2024.pdf", "2024", "", "", SR],
    ["False ceiling - mineral fibre tiles", "Armstrong ULTIMA, BIOGUARD ACOUSTIC, BIOGUARD PLAIN 16mm, CLASSIC Max", "Knauf (Armstrong ceilings, India)", "Product pages list GreenPro and GRIHA", "Knauf India product pages",
     "https://knauf.com/en-IN/p/product/armstrong-ultima-28981_0240", "-", "", "", SR],
    ["False ceiling - mineral fibre tiles", "Ultima RH99, Suprema RH99, Dune Max RH99", "As listed in directory", "Listed under tiles section of GreenPro directory", "CII GreenPro Directory", "https://ciigreenpro.com/user-assets/img/uploads/pdfs/GreenPro%20Directory%20-2024.pdf", "-", "", "", SR],
    ["Tiles - ceramic / vitrified", "Wide portfolio of tiles (series not named)", "Asian Granito India Ltd", "GreenPro certification for tile products", "MGS Architecture",
     "https://www.mgsarchitecture.in/building-materials-products/floorings/4689-asian-granito-india-limited-receives-greenpro-certification-from-cii-for-sustainable-tile-products.html", "-", "", "", SR],
    ["Paints & coatings", "Product lines not confirmed", "Asian Paints Ltd; Berger Paints India Ltd (incl. ETICS division); Nippon Paint India Pvt Ltd; AkzoNobel India (Dulux)", "Companies named in GreenPro directory editions (2021 / Dec 2023)",
     "CII GreenPro Directory", "https://ciigreenpro.com/uploads/newsletters/Directory%20on%20Green%20Products,%20Materials%20&%20Technology_2021.pdf", "2021-2023", "", "", SR],
    ["Cement", "Product lines not confirmed", "Ramco, Sagar, Shree, UltraTech, JSW, Orient", "Companies named under cement in GreenPro Directory 2024", "CII GreenPro Directory 2024",
     "https://ciigreenpro.com/user-assets/img/uploads/pdfs/GreenPro%20Directory%20-2024.pdf", "2024", "", "", SR],
    ["Electrical - house wires", "House wires", "Polycab India Ltd", "First GreenPro certification for house wires", "Realty Plus", "https://www.rprealtyplus.com/article/polycab-earns-indias-first-greenpro-certification-for-eco-friendly-house-wires-122641.html", "Nov 2025", "", "", SR],
]

# ─────────────────────────────────────────────────────────────────────────────
# Other reference tables
# ─────────────────────────────────────────────────────────────────────────────
SRI_COLS = ["Item", "SRI / value", "Type", "Source", "Status"]
SRI_REF = [
    ["IGBC NB v3 - low-sloped roof (< 2:12) minimum SRI", "78", "Threshold", S_IGBC_NB + " Table 2, p. 39", V],
    ["IGBC NB v3 - steep-sloped roof (> 2:12) SRI range", "29-64", "Threshold", S_IGBC_NB + " Table 2, p. 39", V],
    ["IGBC NB v3 / Homes - non-roof hardscape SRI range", "29-64", "Threshold", S_IGBC_NB + " p. 37", V],
    ["IGBC Homes - low-sloped roof (< 1:6) / steep (> 1:6)", "78 / 29", "Threshold", S_IGBC_GH + " SD Credit 2", V],
    ["Gray asphalt shingle", "22", "Generic material", S_IGBC_GH + " SD Credit 2 table", V],
    ["Unpainted cement tile", "25", "Generic material", S_IGBC_GH, V],
    ["Light gravel on built-up roof", "37", "Generic material", S_IGBC_GH, V],
    ["White-coated gravel on built-up roof", "79", "Generic material", S_IGBC_GH, V],
    ["White cement tile", "90", "Generic material", S_IGBC_GH, V],
    ["White coating - 2 coats, 20 mm", "107", "Generic material", S_IGBC_GH, V],
    ["SRI scale anchors: standard black (SR 0.05, e 0.90) = 0; standard white (SR 0.80, e 0.90) = 100", "0 / 100", "Definition", "ASTM E1980", V],
    ["COOLROOF cool roof paint", "122 (SR 95%, e 91%)", "Vendor claim", "coolroofpaint.com", SR],
    ["KAY-COAT cool roof coating", "107", "Vendor claim", "kay-coat.com", SR],
]

REFRIG_COLS = ["Refrigerant", "Type", "ODP", "GWP AR5", "GWP AR6", "GRIHA C9 status", "Source"]
REFRIGERANTS = [
    ["R-22 (HCFC-22)", "HCFC", 0.055, 1760, 1960, "Not allowed (HCFC)", "Montreal Protocol ODP; IPCC AR5/AR6 GWP"],
    ["R-32", "HFC", 0, 677, 771, "Allowed; HFC (no v2019 HFC-free point)", "GHG Protocol GWP v2.0 (repo pack)"],
    ["R-134a", "HFC", 0, 1300, 1530, "Allowed; HFC", "GHG Protocol GWP v2.0"],
    ["R-410A (50% R-32 / 50% R-125)", "HFC blend", 0, 1924, 2256, "Allowed; HFC", "Mass-weighted from GHG Protocol GWP v2.0"],
    ["R-407C (23/25/52 R-32/125/134a)", "HFC blend", 0, 1624, 1908, "Allowed; HFC", "Mass-weighted from GHG Protocol GWP v2.0"],
    ["R-404A (44/52/4 R-125/143a/134a)", "HFC blend", 0, 3943, 4728, "Allowed; HFC", "Mass-weighted from GHG Protocol GWP v2.0"],
    ["R-1234yf", "HFO", 0, "<1", 0.501, "HFC-free", "GHG Protocol GWP v2.0"],
    ["R-1234ze(E)", "HFO", 0, "<1", 1.37, "HFC-free", "GHG Protocol GWP v2.0"],
    ["R-744 (CO2)", "Natural", 0, 1, 1, "HFC-free", "GHG Protocol GWP v2.0"],
    ["R-717 (ammonia)", "Natural", 0, 0, 0, "HFC-free", "Common reference value - verify"],
    ["R-290 (propane)", "Natural (HC)", 0, "~3 (verify)", "~0.02 (verify)", "HFC-free", "Verify against IPCC AR6 Table 7.SM.7"],
]

FIXTURE_COLS = ["Fixture", "Baseline flow / consumption", "Unit", "Duration", "Uses per FTE - male", "Uses per FTE - female"]
FIXTURES = [
    ["Water closet - full flush", 6, "LPF", "1 flush", 1, 1],
    ["Water closet - half flush", 3, "LPF", "1 flush", 0, 2],
    ["Urinal", 4, "LPF", "1 flush", 2, 0],
    ["Faucet / tap (at 3 bar)", 6, "LPM", "15 seconds", 4, 4],
    ["Health faucet (at 3 bar)", 6, "LPM", "15 seconds", 1, 1],
    ["Showerhead / handheld spray (at 3 bar)", 10, "LPM", "8 minutes", 0.1, 0.1],
]

BIS_COLS = ["Standard", "Title (short)", "Relevance", "Status"]
BIS = [
    ["IS 269", "Ordinary Portland Cement", "Base case cement for replacement calculations", VF],
    ["IS 1489 (Part 1)", "Portland Pozzolana Cement - fly ash based", "Fly ash share in PPC (GRIHA C19, IGBC RC)", VF],
    ["IS 455", "Portland Slag Cement", "Slag 25-70% by mass", VF],
    ["IS 16415", "Composite Cement", "Fly ash + slag blended cement", VF],
    ["IS 3812 (Part 1)", "Pulverized fuel ash for use as pozzolana in cement, mortar and concrete", "Fly ash quality", VF],
    ["IS 16714", "Ground granulated blast furnace slag for use in cement, mortar and concrete", "GGBS quality", VF],
    ["IS 2185 (Part 3)", "Autoclaved cellular (aerated) concrete blocks", "AAC blocks", VF],
    ["IS 12894", "Pulverized fuel ash-lime bricks", "Fly ash bricks", VF],
    ["IS 383", "Coarse and fine aggregate for concrete", "Covers manufactured sand and recycled aggregates", VF],
]

EDGE_MEMS = [
    ["MEM01", "Bottom Floor Construction", "Embodied carbon per m2 of ground floor slab; insulation via MEM11"],
    ["MEM02", "Intermediate Floor Construction", "Embodied carbon per m2 of upper floor slabs"],
    ["MEM03", "Floor Finish", "Finish layer thickness (excluding screed); predominant + second type if > 10% area"],
    ["MEM04", "Roof Construction", "Roof slab/structure; insulation via MEM09"],
    ["MEM05", "Exterior Walls", "Wall type and thickness; insulation via MEM10"],
    ["MEM06", "Interior Walls", "Wall type and thickness; area from internal wall ratio factor"],
    ["MEM07", "Window Frames", "Frame material"],
    ["MEM08", "Window Glazing", "Glazing type and thickness"],
    ["MEM09", "Roof Insulation", "Insulation material and thickness"],
    ["MEM10", "Wall Insulation", "Insulation material and thickness"],
    ["MEM11", "Floor Insulation", "Insulation material and thickness"],
]

GLAZING_COLS = ["Product", "Manufacturer", "Configuration", "VLT %", "SHGC", "U-value (W/m2K)", "Basis", "Source", "Status"]
GLAZING = [
    ["SGG Planitherm Pristine White (PLT T)", "Saint-Gobain India (Glass)", "Low-E for DGU, 4-12 mm", 75, 0.57, 1.8, "Centre of glass, DGU", "in.saint-gobain-glass.com/product/sggplanitherm", SR],
    ["SGG Planitherm Satin Blue", "Saint-Gobain India (Glass)", "Low-E for DGU", 49, 0.36, "", "Centre of glass, DGU", "IndiaMART listing (secondary)", VF],
]

SOURCES = [
    ["IGBC Green New Buildings v3.0 (Fifth Addendum)", "https://d1owjfc1d3lv0e.cloudfront.net/website-assets/frontend-assets/html_pdfs/IGBC_Green_New_Buildings_Rating_System_(Version_3.0_with_Fifth_Addendum).pdf", "Read in full for this build"],
    ["IGBC Green Homes v3.0 Abridged Reference Guide", "https://d1owjfc1d3lv0e.cloudfront.net/website-assets/frontend-assets/html_pdfs/abridged/IGBC%20Green%20Homes%20Rating%20System%20Ver%203.0.pdf", "Read; IGBC has issued Nov 2025 addenda incl. one on green products - check igbc.in/igbcgreenhomes"],
    ["IGBC Green Interiors v2 Detailed Reference Guide 2024", "https://d1owjfc1d3lv0e.cloudfront.net/website-assets/frontend-assets/html_pdfs/abridged/IGBC_GreenInteriors_Ver_2_Detailed_Reference_Guide_2024.pdf", "Read"],
    ["GRIHA V.2019 Manual Vol 1", "https://www.grihaindia.org/sites/default/files/pdf/Manuals/griha-manual-vol1.pdf", "Read"],
    ["GRIHA Version 6.0 Manual (Sep 2025)", "https://grihaindia.org/sites/default/files/2026-01/GRIHA-Version-6-V1_1%20%281%29.pdf", "Read"],
    ["EDGE User Guide Part 5 - Material Measures v3", "https://edgebuildings.com/wp-content/uploads/2024/11/Part-5-User-Guide-Material-Measures-Rev-1.pdf", "Read"],
    ["EDGE certification levels", "https://edgebuildings.com/certify/certification/", "Read (via fetch)"],
    ["CII GreenPro product directory (live)", "https://ciigreenpro.com/ecolabelled-products/get-filtered-products", "Product list (11,007 names) and detail pages are reachable; the detail page needs the category, company and product slugs plus the base64 product id, so it cannot be fetched by id alone"],
    ["CII GreenPro Directory 2024", "https://ciigreenpro.com/user-assets/img/uploads/pdfs/GreenPro%20Directory%20-2024.pdf", "Read. Lists companies by category with contacts, not product certificates. Its copyright page limits use to individual use and bars display on a website, so the extract is kept in local_only/ and not committed"],
    ["GRIHA Product Catalogue", "https://grihaindia.org/product-catalogue", "Read (landing page)"],
    ["SCAQMD Rule 1113 Table of Standards", "https://www.aqmd.gov/docs/default-source/planning/architectural-coatings/tableofstandards.pdf", "Read in full; current limits added"],
    ["SCAQMD Rule 1168 (amended 4 Nov 2022)", "https://www.aqmd.gov/docs/default-source/rule-book/reg-xi/rule-1168.pdf", "Read; Table 1 limits added"],
    ["GHG Protocol GWP values v2.0 (Aug 2024)", "https://ghgprotocol.org/sites/default/files/2024-08/Global-Warming-Potential-Values%20(August%202024).pdf", "Bundled in this repository (src/data/packs)"],
]


# ── LEED product disclosure programmes (EPD, ingredients, sourcing) ─────────
# Valuations are LEED v4.1 BD+C as reported by secondary guides (OneClickLCA, LEEDuser, Green Badger, HPDC); confirm against the USGBC
# credit language and addenda in force for the project's registration date.
DISC_COLS = ["Programme / label", "Type", "LEED v4.1 credit", "How LEED values it (v4.1, SOURCE-REPORTED)", "Who operates it / registry",
             "How to verify a product", "India coverage", "Also useful for", "Status"]
DISC = [
    ["EPD - product-specific Type III (ISO 14025, EN 15804 / ISO 21930)", "Environmental Product Declaration", "MR c2 Option 1",
     "1.5 products when third-party (externally) verified; 1 product if only internally critically reviewed",
     "Programme operators: International EPD System (EPD-IES), IBU, UL Environment, ASTM, NSF, SCS, Smart EPD, EPD Norge, others",
     "Open the registry page and check the EPD number, owner, product, scope (cradle-to-gate minimum) and validity date",
     "Strong: 450+ India EPDs on the International EPD System (folder file epd_india_international_epd_system.csv)",
     "IGBC/GRIHA innovation, GRIHA v6 LCA, EDGE custom materials, One Click LCA / EC3 embodied carbon", SR],
    ["EPD - industry-wide (sector) Type III", "Environmental Product Declaration", "MR c2 Option 1", "1 product",
     "Trade associations through a programme operator", "Check that the manufacturer is listed as a participant in the sector EPD",
     "Limited for India", "Embodied carbon baselines", SR],
    ["Critically reviewed LCA (ISO 14044)", "Life-cycle assessment", "MR c2 Option 1", "1 product (cradle-to-gate minimum, publicly available)",
     "Manufacturer", "Ask for the LCA report and the critical-review statement", "Some Indian manufacturers", "-", SR],
    ["Embodied carbon / LCA optimisation", "Optimisation report or action plan", "MR c2 Option 2",
     "By cost; products with a compliant optimisation report or action plan. Read the current credit text for the valuation", "Manufacturer",
     "Ask for the optimisation report / action plan referenced to the EPD", "Rare", "-", VF],
    ["Health Product Declaration (HPD v2.x)", "Material ingredient disclosure", "MR c4 Option 1",
     "1 product; 1.5 products when third-party verified. Expired HPD v1.0 does not count", "HPD Collaborative - hpdrepository.hpd-collaborative.org",
     "Search the HPD Public Repository by manufacturer / product; check version, disclosure threshold (100 or 1000 ppm) and expiry",
     "Few Indian manufacturers; many multinational brands sold in India", "WELL X06 / X07 (materials transparency)", SR],
    ["Declare label (ILFI)", "Material ingredient disclosure", "MR c4 Option 1 (and Option 2 per level)",
     "Counts as ingredient reporting; LBC Red List Free / Compliant levels may also count toward optimisation. Confirm level valuation",
     "International Living Future Institute - declare.living-future.org", "Search the Declare database; check label expiry and level",
     "Few Indian manufacturers", "WELL X06 / X07, Living Building Challenge", SR],
    ["Cradle to Cradle Certified (v3 / v4)", "Multi-attribute certification", "MR c4 Option 1 (Material Health certificate), MR c3/c4 Option 2",
     "Counts for ingredient reporting; Silver or higher reported at 1.5 products in some guides. Confirm against USGBC text",
     "Cradle to Cradle Products Innovation Institute - c2ccertified.org/certified-products", "Search the C2C registry; download the certificate and check expiry and level",
     "Few Indian manufacturers", "WELL X06 / X07", SR],
    ["GreenScreen for Safer Chemicals / Chemical Hazard Assessment", "Chemical hazard assessment", "MR c4 Option 2 (optimisation)",
     "Products with GreenScreen benchmarked ingredients; read the current credit text", "Clean Production Action", "Ask the manufacturer for the GreenScreen report",
     "Rare", "-", VF],
    ["Corporate Sustainability Report (GRI, UN Global Compact, ISO 26000, OECD)", "Raw material sourcing / extraction report", "MR c3 Option 1",
     "1 product (self-declared); 1.5 when third-party verified", "Manufacturer", "Check the report covers the manufacturer's raw-material extraction and is current",
     "Common for large Indian manufacturers (BRSR / sustainability reports)", "ESG / BRSR", SR],
    ["FSC (Chain of Custody)", "Responsible wood sourcing", "MR c3 Option 2", "Valued by cost (leadership extraction practices)",
     "Forest Stewardship Council - info.fsc.org", "Search the FSC certificate database by certificate code; COC code must appear on the invoice",
     "Many Indian plywood / furniture / paper suppliers", "IGBC certified wood, GRIHA", SR],
    ["Recycled content (ISO 14021)", "Self-declared / verified claim", "MR c3 Option 2", "Valued by cost: post-consumer + 1/2 pre-consumer",
     "Manufacturer", "Manufacturer letter or EPD stating pre/post split", "Common", "IGBC BMR 1.3, GRIHA", SR],
    ["Extended producer responsibility / take-back", "Sourcing", "MR c3 Option 2", "Valued by cost at 50%", "Manufacturer",
     "Take-back programme document", "Limited", "-", SR],
    ["UL GREENGUARD / GREENGUARD Gold", "Low-emitting (VOC emissions) certification", "EQ c2 Low-Emitting Materials (not MR)",
     "Emissions testing per CDPH Standard Method v1.2", "UL Solutions - spot.ul.com (SPOT database)", "Search UL SPOT; keep the certificate PDF with expiry",
     "Many multinational and some Indian brands", "IGBC / GRIHA low-emitting interiors, WELL X06", SR],
    ["CDPH Standard Method v1.2 compliant test report", "VOC emissions test", "EQ c2 Low-Emitting Materials", "Required evaluation for most categories",
     "Accredited labs (UL, SCS Indoor Advantage, Eurofins Indoor Air Comfort Gold etc.)", "Test report naming CDPH v1.2-2017 and the exposure scenario",
     "Mostly multinational brands", "WELL X06", SR],
    ["UL ECOLOGO / UL 2818 / UL 2768", "Multi-attribute ecolabel / emissions", "EQ c2 (emissions), MR (some categories)", "As per category", "UL Solutions - spot.ul.com",
     "Search UL SPOT", "Some", "-", SR],
    ["GreenPro (CII)", "Type-1 ecolabel (India)", "Not a LEED credit route; use for IGBC BMR 4 / GRIHA", "-", "CII-GBC - ciigreenpro.com",
     "Use tools/greenpro_check.py or the directory", "India-wide", "IGBC, GRIHA", SR],
]

EPD_REGISTRY_COLS = ["Registry", "URL", "What it holds", "Machine-readable?", "Used in this build"]
EPD_REGISTRY = [
    ["International EPD System (EPD-IES, Sweden)", "https://www.environdec.com/library", "Largest set of India EPDs (filter country = India)", "Public search pages; scraped by tools/epd_library.py", "Yes - 457 India EPDs"],
    ["IBU (Institut Bauen und Umwelt, Germany)", "https://ibu-epd.com/en/published-epds/", "European building-product EPDs; some multinational brands sold in India", "Search page (JavaScript)", "Lookup source only"],
    ["UL Environment / UL SPOT", "https://spot.ul.com", "UL EPDs, GREENGUARD, ECOLOGO", "Blocks automated access", "Lookup source only"],
    ["ASTM International EPD programme", "https://www.astm.org/products-services/certification/environmental-product-declarations.html", "North American EPDs", "Blocks automated access", "Lookup source only"],
    ["NSF Sustainability EPDs", "https://info.nsf.org/Certified/Sustain/", "EPDs and sustainability certifications", "Public listing", "Lookup source only"],
    ["SCS Global Services", "https://www.scsglobalservices.com/certified-green-products-guide", "EPDs, Indoor Advantage, recycled content certification", "Search page", "Lookup source only"],
    ["Smart EPD", "https://www.smartepd.com", "Digital EPDs, growing India content", "Not reachable from this build", "Lookup source only"],
    ["EC3 (Building Transparency)", "https://buildingtransparency.org/ec3", "Aggregates EPDs from many programmes incl. EPD-IES; embodied-carbon comparison", "Free account + API key needed", "Recommended for embodied-carbon comparison"],
    ["ECO Platform", "https://www.eco-platform.org", "Umbrella of European programme operators; ECO Portal data", "Not reachable from this build", "Lookup source only"],
    ["HPD Public Repository", "https://hpdrepository.hpd-collaborative.org", "Health Product Declarations", "SharePoint search; no anonymous query API", "Lookup source only"],
    ["Declare (ILFI)", "https://declare.living-future.org", "Declare ingredient labels", "Search page (JavaScript)", "Lookup source only"],
    ["Cradle to Cradle Certified registry", "https://c2ccertified.org/certified-products", "C2C certificates", "Search page (JavaScript)", "Lookup source only"],
    ["FSC certificate database", "https://info.fsc.org", "FSC CoC / FM certificates by code", "Search page", "Lookup source only"],
    ["mindful MATERIALS", "https://www.mindfulmaterials.com", "Free product library aggregating EPD/HPD/Declare/C2C", "Search page", "Lookup source only"],
]

SOURCES += [
    ["International EPD System - EPD Library (country = India)", "https://www.environdec.com/library?c=IN", "457 India EPDs listed in folder 14 (metadata only; download each EPD PDF from the link)"],
    ["OneClickLCA help - LEED v4.1 BD+C MRc2 EPD credit", "https://help.oneclicklca.com/en/articles/275688-leed-v4-1-bd-c-mrc2-building-product-disclosure-and-optimization-bdpo-epd-credit-international-north-america", "EPD valuation (1.5 / 1); note on v4.1 internal-review wording"],
    ["LEEDuser - LEED v4.1 MRc2", "https://leeduser.buildinggreen.com/credit/Hospitality-NC-v4.1/MRc2", "EPD credit valuation"],
    ["Glass Magazine - Deciphering LEED credits: EPDs", "https://glassmagazine.com/blog/2022/deciphering-leed-credits-environmental-product-declarations", "Industry-wide vs product-specific valuation"],
    ["HPDC - LEED v4.1 and HPDs", "https://hpdc.freshdesk.com/support/solutions/articles/8000079154", "HPD 1.5x for third-party verification; v1.0 expired"],
    ["Green Badger - LEED Guide to EPD and MIR Options 1-2", "https://getgreenbadger.com/wp-content/uploads/2024/04/LEED-Guide-to-EPD-and-MIR-Options-1-2.pdf", "Product-count thresholds"],
]
