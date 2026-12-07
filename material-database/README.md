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
| `13_Submission_Templates` | Submission workbook and declaration letter templates |
| `14_EPD_and_Product_Disclosures` | 457 EPD-certified products registered for India (International EPD System), LEED v4.1 disclosure programmes (EPD, HPD, Declare, C2C, CSR, FSC, GREENGUARD/CDPH) with valuations, registries to verify, EPD register template. Also `epd_brands_sold_in_india.csv`: EPDs owned by ~115 brands sold in India from India, Asia, Middle East and global plants (other regions in `..._other_regions.csv`) |
| `15_Manufacturer_Product_Data` | Product values from manufacturers' own TDS / PIS / EPD / product pages for the main Indian brands (Asian Paints, Berger, Nippon, Nerolac, Pidilite, UltraTech, Tata, JSW, Saint-Gobain, AIS, Armstrong/Knauf, Kajaria, Somany, Jaquar, Kohler, Greenply, Century and more), split by category, each with its source link; GreenPro listing counts per brand |

## Status of each row

- `VERIFIED-OFFICIAL`: read from the official manual named in the Source column, with page or clause.
- `SOURCE-REPORTED`: seen on a manufacturer, press or directory page. The certificate was not seen. Get it before use.
- `TYPICAL-RANGE`: a range for the material type. Never submit it as a product value.
- `VERIFY`: from a secondary source; check the standard or reference guide.
- `CLAIM-ONLY` (folder 15): the manufacturer states a claim such as "Low VOC" without a number. Ask for the test report.

## Rebuild

```bash
python3 material-database/build_database.py
```

Data lives in `seed_data.py`. Refresh the India EPD list first (about 1 minute):

```bash
python3 material-database/tools/epd_library.py --country IN --out material-database/14_EPD_and_Product_Disclosures/epd_india_international_epd_system.csv
```

`--query cement` narrows the search; `--country` takes other ISO codes (AE, GB, DE...). Re-running overwrites the generated files, so work in a copy of the workbook.

## Gaps

Manufacturers' data sheets and the USGBC credit library were not reachable from the build environment. The GreenPro list is a set of leads. SCAQMD 1113 and 1168 limits are now included. ECSBC/ECBC envelope limits are not included. EPDs come from the International EPD System only; HPD, Declare, C2C and UL SPOT have no public query interface, so R16 lists them as lookup sources. Indian EPDs on other programmes (IBU, UL, Smart EPD) are not in the list. LEED v4.1 disclosure valuations come from secondary guides (OneClickLCA, LEEDuser, HPDC, Green Badger) and are marked SOURCE-REPORTED.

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

## LEED EPD / ingredient / sourcing counts

Workbook sheet `10 LEED EPD-MIR Calc`: enter permanently installed products, pick the disclosure type, and give the EPD/HPD validity and invoice date.
It values each product (1.5 for externally verified product-specific EPDs and third-party verified HPDs, 1 for others), drops expired
or non-permanent items, and counts valued products and distinct manufacturers for MR c2, MR c3 and MR c4 Option 1 (target 20 from 5
for BD+C; change to 10 for CI/C&S). Sheet `R14 EPD India` is the India EPD list with download links.

## Expiry watch: expired and renewed certificates

Certificates expire, so run this before each submission and once a month:

```bash
python3 material-database/tools/recheck_validity.py                                   # EPD list + GreenPro leads
python3 material-database/tools/recheck_validity.py --register path/to/project_tracker.csv
```

- Every row gets a status: **Valid**, **Expiring in N days** (default window 90, `--warn-days`), **Renewed**, **Expired - not renewed**,
  or **Expired now, valid on invoice date** (still fine for the submission: a certificate only has to be valid on the purchase date).
- Expired or expiring items are rechecked on the live site: EPDs on environdec.com (a renewal shows as a new version or a new
  registration for the same product and owner) and GreenPro on ciigreenpro.com. A renewed date replaces the old one.
- HPD, Declare, C2C, UL SPOT (GREENGUARD), FSC and other labels have no machine-readable registry; the row says where to recheck by hand.
- Expired, not-renewed EPDs move from `epd_india_international_epd_system.csv` to `epd_india_expired_archive.csv`. They are not
  deleted, and come back automatically if renewed later. GreenPro lead results go to `greenpro_leads_validity_check.csv`.
- Project registers are updated in place with four columns (Status, Days to expiry, Last checked, Recheck note); a `.bak` copy is kept.
  The register needs a `Valid till` / `Valid until` column; `Certificate no.`, `Label` and `Invoice date` columns are used when present.
- Every change is appended to `validity_check_log.csv` (date, item, old and new validity, result).
- In the workbook, sheet 10 and sheet R14 have an "Expiry watch (today)" column that turns amber inside the window and red when
  expired; the window is set on sheet 1 (`ExpiryWarnDays`). Sheet 2 already tests validity against the invoice date.

## Brand research (folders 14 and 15)

```bash
python3 material-database/tools/epd_brands.py --out material-database/14_EPD_and_Product_Disclosures/epd_brands_sold_in_india.csv
python3 material-database/tools/greenpro_brands.py            # every GreenPro listing of the brands (local_only/, counts in folder 15)
python3 material-database/tools/tds_harvest.py --urls my_tds_links.csv --out harvested.csv
```

- `epd_brands.py` searches the International EPD System for each brand and keeps an EPD only when the EPD owner matches the
  brand as a whole word. Each EPD is tagged with a Region: India, Asia / ME / Global, or Other. For LEED MR c2 the EPD
  must cover the plant and product actually supplied: a European Saint-Gobain or Holcim EPD does not cover an Indian plant.
- `greenpro_brands.py` walks the GreenPro directory manufacturer by manufacturer (manufacturer -> categories -> products),
  so it finds products whose names do not carry the brand. The product list stays in `local_only/` because the directory
  terms allow individual use only; the per-brand counts are in `15_Manufacturer_Product_Data/greenpro_listing_counts_by_brand.csv`.
  A manufacturer with an entry but 0 products currently has no live listing (usually lapsed certificates).
- `tds_harvest.py` downloads TDS / PIS documents and pulls VOC g/L, recycled %, fly ash / slag %, SRI, VLT, SHGC, U-value,
  flow rate, formaldehyde class, NRC and LR, each with the sentence it came from. Check every value before it goes into
  `manufacturer_data.py`. Most Indian TDSs say "Low VOC" with no number: those are kept as CLAIM-ONLY.
- Sites that refused automated downloads from the build environment: jaquar.com (403), tatatiscon.co.in (403),
  armstrongceilings.com, old.bergerpaints.com. Use their documents by hand.
