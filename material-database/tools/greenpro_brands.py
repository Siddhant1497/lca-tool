#!/usr/bin/env python3
"""Every GreenPro-certified product of chosen manufacturers, with certificate number and validity.

    python3 tools/greenpro_brands.py                       # all brands in BRANDS
    python3 tools/greenpro_brands.py --brand kajaria --brand "saint gobain"
    python3 tools/greenpro_brands.py --no-details          # product names only (fast)

Uses the GreenPro directory's own "products by manufacturer" pages (manufacturer -> categories -> products),
so it finds products whose names do not contain the brand. The directory is for individual use and not for
public display, so the full list is written to local_only/ (gitignored). Only per-brand counts go into the repo.
"""
import argparse
import csv
import html
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import greenpro_check as G  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "local_only", "greenpro_brand_listings.csv")
SUMMARY = os.path.join(ROOT, "15_Manufacturer_Product_Data", "greenpro_listing_counts_by_brand.csv")

# (brand shown in the output, words that must appear in the GreenPro manufacturer name, category)
BRANDS = [
    ("Asian Paints", ["asian paints"], "Paints"), ("Berger Paints", ["berger paints"], "Paints"),
    ("Nippon Paint", ["nippon paint"], "Paints"), ("AkzoNobel (Dulux)", ["akzonobel", "akzo nobel"], "Paints"),
    ("Kansai Nerolac", ["nerolac"], "Paints"), ("Jotun", ["jotun"], "Paints"), ("Indigo Paints", ["indigo paints"], "Paints"),
    ("Shalimar Paints", ["shalimar paints"], "Paints"),
    ("Pidilite", ["pidilite"], "Adhesives / chemicals"), ("Sika", ["sika"], "Adhesives / chemicals"),
    ("Fosroc", ["fosroc"], "Adhesives / chemicals"), ("MYK Laticrete", ["laticrete"], "Adhesives / chemicals"),
    ("Saint-Gobain Weber", ["weber"], "Adhesives / chemicals"), ("Ardex Endura", ["ardex"], "Adhesives / chemicals"),
    ("UltraTech", ["ultratech"], "Cement / RMC"), ("ACC", ["acc limited"], "Cement / RMC"), ("Ambuja Cements", ["ambuja cement"], "Cement"),
    ("Shree Cement", ["shree cement"], "Cement"), ("Dalmia", ["dalmia"], "Cement"), ("JK Lakshmi", ["jk lakshmi"], "Cement"),
    ("JK Cement", ["jk cement", "j.k. cement"], "Cement"), ("Ramco", ["ramco"], "Cement / boards"),
    ("JSW Cement", ["jsw cement"], "Cement / GGBS"), ("Nuvoco", ["nuvoco"], "Cement / RMC"), ("Birla", ["birla"], "Cement / blocks"),
    ("Aerocon / HIL", ["hil limited", "hil ltd"], "Blocks / boards"), ("Magicrete", ["magicrete"], "AAC blocks"),
    ("Tata Steel", ["tata steel"], "Steel"), ("Tata BlueScope", ["bluescope"], "Roofing"), ("JSW Steel", ["jsw steel"], "Steel"),
    ("JSPL", ["jindal steel"], "Steel"), ("SAIL", ["steel authority"], "Steel"), ("AM/NS India", ["arcelormittal"], "Steel"),
    ("Saint-Gobain Glass", ["saint gobain - glass", "saint-gobain glass"], "Glass"), ("Saint-Gobain Gyproc", ["gyproc"], "Gypsum"),
    ("Saint-Gobain (other)", ["saint gobain india", "saint-gobain india"], "Building products"),
    ("AIS Glass", ["asahi india"], "Glass"), ("Knauf / Armstrong India", ["knauf", "armstrong"], "Ceilings / gypsum"),
    ("USG Boral", ["usg boral", "boral"], "Gypsum / ceilings"), ("Rockwool India", ["rockwool"], "Insulation"),
    ("Twiga", ["twiga"], "Insulation"), ("Kingspan Jindal", ["kingspan"], "Insulated panels"),
    ("Kajaria", ["kajaria"], "Tiles / sanitaryware"), ("Somany", ["somany"], "Tiles"), ("Orientbell", ["orient bell", "orientbell"], "Tiles"),
    ("Asian Granito", ["asian granito"], "Tiles"), ("Nitco", ["nitco"], "Tiles"), ("RAK Ceramics", ["rak ceramics"], "Tiles"),
    ("Simpolo", ["simpolo"], "Tiles"), ("H & R Johnson (Prism Johnson)", ["prism johnson", "h & r johnson", "h&r johnson"], "Tiles / sanitaryware"), ("Varmora", ["varmora"], "Tiles"),
    ("Jaquar", ["jaquar"], "Fixtures"), ("Kohler", ["kohler"], "Fixtures"), ("Hindware", ["hindware", "brilloca"], "Fixtures"),
    ("Cera", ["cera sanitaryware"], "Fixtures"), ("Roca / Parryware", ["roca bathroom", "parryware"], "Fixtures"), ("Grohe / LIXIL", ["lixil", "grohe"], "Fixtures"), ("Hansgrohe", ["hansgrohe"], "Fixtures"),
    ("Greenply", ["greenply"], "Wood panels"), ("Century Plyboards", ["century plyboards"], "Wood panels"),
    ("Greenlam", ["greenlam"], "Laminates"), ("Merino", ["merino"], "Laminates"), ("Action Tesa", ["action tesa"], "Wood panels"),
    ("Stylam", ["stylam"], "Laminates"), ("Everest Industries", ["everest industries"], "Fibre cement / roofing"),
    ("Visaka", ["visaka"], "Fibre cement"), ("Godrej", ["godrej"], "Furniture / locks"), ("Featherlite", ["featherlite"], "Furniture"),
    ("Interface", ["interface"], "Carpet tiles"), ("Daikin", ["daikin"], "HVAC"), ("Blue Star", ["blue star"], "HVAC"),
    ("Voltas", ["voltas"], "HVAC"), ("Havells", ["havells"], "Electrical"), ("Polycab", ["polycab"], "Cables"),
    ("Finolex", ["finolex"], "Cables / pipes"), ("Supreme", ["supreme industries"], "Pipes"), ("Astral", ["astral"], "Pipes"),
    ("Prince Pipes", ["prince pipes"], "Pipes"), ("Schneider Electric", ["schneider"], "Electrical"), ("Legrand", ["legrand"], "Electrical"),
    ("Hindalco", ["hindalco"], "Aluminium"), ("Wienerberger", ["wienerberger"], "Bricks / roof tiles"),
]


def match(name, words):
    """Whole-word match: 'grohe' must not pick up Hansgrohe, 'roca' must not pick up Envirocare."""
    t = name.lower()
    return any(re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", t) for w in words)


def manufacturers():
    page = G._req(f"{G.BASE}/manufacturer")
    m = re.search(r"var manufacturer_list=(\[.*?\]);", page, re.S)
    import json
    return json.loads(m.group(1)) if m else []


def categories(mid, mname):
    G._pause()
    page = G._req(f"{G.BASE}/get-categories", {"manufacturer_id": mid, "manufacturer_name": mname})
    return re.findall(r"getProducts\('(\d+)','([^']*)','\d+','[^']*'\)", page or "")


def products(cid, cname, mid, mname):
    G._pause()
    page = G._req(f"{G.BASE}/get-products", {"category_id": cid, "category_name": cname, "manufacturer_id": mid,
                                              "manufacturer_name": mname, "from_page": "manufacturer"})
    out = []
    for url, inner in re.findall(r'href="(https://ciigreenpro\.com/ecolabelled-products/details/[^"]+)"[^>]*>(.*?)</a>', page or "", re.S):
        name = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", inner))).strip()
        if name and url not in [o[0] for o in out]:
            out.append((html.unescape(url), name))
    if not out:  # anchors wrap images only: fall back to the URLs
        for url in dict.fromkeys(re.findall(r'href="(https://ciigreenpro\.com/ecolabelled-products/details/[^"]+)"', page or "")):
            out.append((html.unescape(url), url.rstrip("/").split("/")[-2].replace("-", " ").upper()))
    return out


def note(entries, n):
    if not entries:
        return "Not in the GreenPro manufacturer list (search the directory under the legal entity name to be sure)"
    if not n:
        return "Manufacturer registered but no live product listing (certificates lapsed or not renewed): ask the supplier for a current certificate"
    return "Live listings: confirm the exact product, certificate no. and validity on its detail page"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brand", action="append", default=[], help="only brands whose name contains this text")
    ap.add_argument("--no-details", action="store_true", help="skip the per-product certificate / validity pages")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    brands = [b for b in BRANDS if not a.brand or any(x.lower() in b[0].lower() for x in a.brand)]
    mlist = manufacturers()
    print(f"{len(mlist)} manufacturers in the GreenPro directory", file=sys.stderr)
    cache = G.load_cache()
    today = date.today().isoformat()
    rows, summary = [], []
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    for brand, words, bcat in brands:
        hits = [m for m in mlist if match(m["value"], words)]
        n = valid = 0
        for m in hits:
            items = [(cname, url, name) for cid, cname in categories(m["id"], m["value"])
                     for url, name in products(cid, cname, m["id"], m["value"])]
            todo = [u for _, u, _ in items if not a.no_details and cache["detail"].get(u) is None]

            def fetch(u):
                G._pause()
                d = G.parse_detail(G._req(u) or "") or {}
                if d:
                    d["url"] = u
                return u, d
            with ThreadPoolExecutor(6) as ex:
                for u, d in ex.map(fetch, todo):
                    cache["detail"][u] = d
            for cname, url, name in items:
                row = {"Brand": brand, "Brand category": bcat, "GreenPro manufacturer": m["value"], "GreenPro category": cname,
                       "Product": name, "Certificate no.": "", "Valid until": "", "Status": "", "Detail page": url}
                if not a.no_details:
                    d = cache["detail"].get(url) or {}
                    row["Certificate no."] = d.get("certificate_id", "")
                    if d.get("name"):
                        row["Product"] = d["name"]
                    vd = G.valid_until(d.get("validity", "")) if d.get("validity") else None
                    vu = vd.isoformat() if vd else ""
                    row["Valid until"] = vu or d.get("validity", "")
                    row["Status"] = ("Valid" if vu >= today else "Expired") if vu else "Check"
                    valid += row["Status"] == "Valid"
                rows.append(row)
                n += 1
        summary.append({"Brand": brand, "Brand category": bcat, "GreenPro manufacturer entries": "; ".join(m["value"] for m in hits),
                        "Products listed": n, "Valid today": valid if not a.no_details else "", "Checked on": today, "Note": note(len(hits), n)})
        print(f"{brand:<26} {len(hits):>2} mfr entries {n:>4} products {valid:>4} valid", file=sys.stderr, flush=True)
        G.save_cache(cache)
        for path, data in ((a.out, rows), (SUMMARY, summary)):
            if data:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8-sig", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
                    w.writeheader()
                    w.writerows(data)
    print("Wrote", a.out, len(rows), "and", SUMMARY, file=sys.stderr)


if __name__ == "__main__":
    main()
