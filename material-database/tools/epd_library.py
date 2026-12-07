#!/usr/bin/env python3
"""List EPDs from the International EPD System library (environdec.com) for a country.

    python3 tools/epd_library.py --country IN --out 14_EPD_and_Product_Disclosures/EPD_India_International_EPD_System.csv
    python3 tools/epd_library.py --country IN --query cement

Reads the public library search pages (metadata only: product, EPD number, owner, category, dates, links).
The EPD PDF itself is downloaded from the link; this script does not copy EPD content.
"""
import argparse, csv, json, re, sys, time, urllib.parse, urllib.request
from datetime import date

UA = "Mozilla/5.0 (compatible; epd-library-list/1.0)"
BASE = "https://www.environdec.com"


def fetch(url):
    for a in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception:
            time.sleep(3 * (a + 1))
    return ""


def rsc(page):
    parts = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', page, re.S)
    out = []
    for s in parts:
        try:
            out.append(json.loads('"' + s + '"'))
        except Exception:
            pass
    return "".join(out)


def parse(page):
    p = rsc(page)
    rows = []
    for chunk in p.split("EPDLibraryResultItem-module__Ik26PG__container")[1:]:
        g = lambda pat: (re.search(pat, chunk) or [None, ""])[1]
        title = g(r'EPDLibraryResultItem-module__Ik26PG__title"[^\[]*"children":\["([^"]*)"')
        if not title:
            continue
        tags = re.findall(r'\["\$","div","([^"]+)",\{"className":"SearchTag-module', chunk)
        rows.append({
            "Product / EPD title": title,
            "EPD number": g(r'fullIdentificationNumber","children":"([^"]+)"'),
            "Version date": g(r'Version date: ","([0-9-]+)"'),
            "Valid until": g(r'Validity date: ","([0-9-]+)"'),
            "_tags": list(dict.fromkeys(tags)),
            "Library page": BASE + g(r'"href":"(/library/[^"]+)"'),
            "PDF download": g(r'"href":"(https://api\.prod\.environdec\.com/api/v1/EPDLibrary/Files/EPDs/[^"]+/Documents)"'),
        })
    return rows


GROUPS = [
    ("Machinery / not a building product", r"bearing|rolling mill|tyre|pile gripper|elastomeric bearing|direct reduced iron|zymeflow|sepr|jargal"),
    ("Glass / glazing", r"glass|glazing|mirror|parsol|planilux|reflectasol|colormaxx|ora[ée]|\bmira\b|planilaque|insulated glass"),
    ("Cement / fly ash / GGBS", r"cement|\bopc\b|\bppc\b|\bpsc\b|clinker|ggbs|slag|fly ash"),
    ("Concrete / blocks / pavers / clay", r"concrete|\brmc\b|block|brick|paver|pavement|slabbing|clay"),
    ("Insulation", r"insulation|rockinsul|wool|\bxps\b|\beps\b|\bpir\b|\bpur\b"),
    ("Gypsum / boards / ceilings", r"gyp|plaster|board|ceiling|baffle|profile|joint compound|easyjoint|easyplus"),
    ("Laminates / plywood / wood", r"laminate|\bhpl\b|ply|wood|compacts"),
    ("Partitions / pods / furniture", r"partition|pod\b|booth|locker|safe|cabinet|monitor arm|bed|furniture|chair|desk|workstation|storage|seat|opos|combo bar|silent box|table|movewall|primewall"),
    ("Steel - rebar / wire / strand", r"rebar|\btmt\b|wire rod|\bwire\b|strand|rope"),
    ("Aluminium / copper / zinc", r"alumin|copper|zinc|acsr|al59"),
    ("Steel - structural / pipes / sheet", r"pipe|tube|section|beam|hollow|structural|plate|coil|steel|cold rolled|pole|mast|fenc|fastener"),
    ("Paints / coatings", r"paint|emulsion|primer|coating|enamel"),
    ("Construction chemicals / tile adhesive / waterproofing", r"waterproof|admixture|adhesive|sealant|grout|chemical|membrane|penetron|crystalline|keraflex"),
    ("Tiles / stone / quartz / flooring", r"tile|ceramic|vitrified|stone|marble|granite|quartz|floor|carpet|vinyl"),
    ("Doors / windows / facades", r"door|window|facade|façade|curtain wall|upvc"),
    ("Roofing / cladding / fibre cement", r"roof|cladding|sheet|panel|fibre cement|fiber cement|multipro"),
    ("Solar PV", r"solar|photovoltaic|\bpv\b|\bwp\b|bifacial|topcon|g12|m10"),
    ("Electrical / transformers / cables / lighting", r"transformer|switchgear|cable|electrical|breaker|lamp|luminaire|light|\bled\b|\bfan\b"),
    ("Geosynthetics / textiles", r"geo|textile|fabric|yarn|fibre|fiber|tech(ring|slope|rhombus|drain)"),
]


def enrich(r):
    tags = r.pop("_tags")
    countries = [t for t in tags if t in ("India",)]
    typ = next((t for t in tags if t.endswith("EPD")), "")
    rest = [t for t in tags if t not in countries and t != typ]
    cat = rest[0] if rest else ""
    owner = rest[1] if len(rest) > 1 else ""
    text = (r["Product / EPD title"] + " " + owner).lower()
    grp = next((g for g, pat in GROUPS if re.search(pat, text)), "Other")
    out = {"Material group": grp, "Product / EPD title": r["Product / EPD title"], "EPD owner (manufacturer)": owner.strip(), "Library category": cat,
           "EPD type": typ, "LEED v4.1 MRc2 value (see note)": 1.5 if typ == "Standard EPD" else (1 if typ else ""),
           "EPD number": r["EPD number"], "Version date": r["Version date"], "Valid until": r["Valid until"],
           "Programme operator": "International EPD System (EPD-IES)", "Library page": r["Library page"], "PDF download": r["PDF download"]}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--country", default="IN")
    ap.add_argument("--query", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--max-pages", type=int, default=200)
    a = ap.parse_args()
    allrows, seen = [], set()
    for page in range(1, a.max_pages + 1):
        qs = {"c": a.country, "pageSize": 100}
        if a.query:
            qs["q"] = a.query
        if page > 1:
            qs["page"] = page
        rows = parse(fetch(f"{BASE}/library?{urllib.parse.urlencode(qs)}"))
        new = [r for r in rows if r["Library page"] not in seen]
        if not new:
            break
        for r in new:
            seen.add(r["Library page"])
        allrows += new
        print(f"page {page}: {len(new)} (total {len(allrows)})", file=sys.stderr, flush=True)
        time.sleep(1.5)
    today = date.today().isoformat()
    allrows = [enrich(r) for r in allrows]
    for r in allrows:
        r["Status on " + today] = "Valid" if r["Valid until"] and r["Valid until"] >= today else ("Expired" if r["Valid until"] else "Check")
    if a.out and allrows:
        with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(allrows[0].keys()))
            w.writeheader(); w.writerows(allrows)
        print("Wrote", a.out, len(allrows), file=sys.stderr)
    else:
        for r in allrows:
            print(r["EPD number"], "|", r["Product / EPD title"], "|", r["Valid until"])


if __name__ == "__main__":
    main()
