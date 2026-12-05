# Green Material Database

Reference library and submission workbook for material credits in IGBC, GRIHA, EDGE and LEED. Built for use in real submissions, so every row says how far it can be trusted.

## Start here

- `13_Submission_Templates/Green_Material_Database_and_Submission_Workbook.xlsx`: project material register, credit calculations and the full reference library in one file.
- `13_Submission_Templates/Letter_*_TEMPLATE.docx`: declaration letters for manufacturers (recycled content, local distance, VOC and no-added-urea-formaldehyde).

## Folders

| Folder | Contents |
|---|---|
| `00_Credit_Criteria` | Every material-related credit across IGBC NB v3, Green Homes v3, Green Interiors v2, GRIHA v2019 and v6, EDGE v3, LEED v4.1 |
| `01_Recycled_Content` | Recycled content by material type, ISO 14021 definitions, IGBC and LEED valuation |
| `02_GreenPro_and_Ecolabels` | Accepted eco-labels, GreenPro product leads, certificate tracker |
| `03_Paints_and_Coatings_Low_VOC` | IGBC and GRIHA VOC limits for paints and coatings, paint register |
| `04_Adhesives_and_Sealants_Low_VOC` | IGBC and GRIHA VOC limits for adhesives and sealants |
| `05_Wood_Composite_Wood_Furniture_Flooring` | FSC/PEFC, rapidly renewable wood, no-added-urea-formaldehyde, furniture emission limits, flooring labels |
| `06_Local_Materials` | 400 km (IGBC NB, Homes), 500 km road (IGBC Interiors) |
| `07_Alternative_Materials_Fly_Ash_GGBS` | Fly ash, GGBS, slag cement, RCA, C&D waste, BIS standards |
| `08_Heat_Island_SRI_Roofing_Paving` | SRI thresholds and reference values |
| `09_Insulation_and_Refrigerants_ODP_GWP` | CFC/HCFC/HFC-free rules, ODP and GWP table |
| `10_Water_Fixtures` | IGBC baseline flow rates |
| `11_Glazing` | VLT, SHGC and U-value data |
| `12_EDGE_and_Embodied_Carbon` | EDGE MEM01-MEM11, LEED product disclosure credits |

## Status of each row

- `VERIFIED-OFFICIAL`: read from the official manual named in the Source column, with page or clause.
- `SOURCE-REPORTED`: seen on a manufacturer, press or directory page. The certificate was not seen. Get it before use.
- `TYPICAL-RANGE`: a range for the material type. Never submit it as a product value.
- `VERIFY`: from a secondary source; check the standard or reference guide.

## Rebuild

```bash
python3 material-database/build_database.py
```

Data lives in `seed_data.py`. Re-running overwrites the generated files, so work in a copy of the workbook.

## Gaps

Manufacturers' data sheets and the USGBC credit library were not reachable from the build environment. The GreenPro list is a set of leads. SCAQMD 1113 and 1168 limits are now included. ECSBC/ECBC envelope limits are not included.

## Checking products against GreenPro (live)

`tools/greenpro_check.py` looks products up on ciigreenpro.com and returns the certificate ID, category,
manufacturer, validity and a Valid / Expired status against the invoice date.

```bash
python3 tools/greenpro_check.py "UltraTech Premium, Composite Cement"
python3 tools/greenpro_check.py --csv products.csv --out checked.csv   # columns: Product, Manufacturer, Invoice date (YYYY-MM-DD)
```

Paste Certificate ID and Valid till into the Material Register. A broad name (for example "Fevicol") returns
several certified products and is flagged "Check manually"; use the full product name from the invoice.
The site gives validity as month and year, so the script treats it as valid to month end. Download the
certificate PDF from the detail page for the submission file. Answers are cached in `local_only/`
(not committed, per the directory's terms).
