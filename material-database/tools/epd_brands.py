#!/usr/bin/env python3
"""EPDs on the International EPD System for brands sold in India (any country of manufacture).

    python3 tools/epd_brands.py --out 14_EPD_and_Product_Disclosures/epd_brands_sold_in_india.csv
    python3 tools/epd_brands.py --brand "Hilti" --brand "Sika"

A brand's EPD is kept only when the EPD owner (company tag) contains the brand's match word, so a product that merely
mentions the brand in its title is not counted. Metadata only; download the EPD PDF from the link.
"""
import argparse
import csv
import os
import re
import sys
import time
import urllib.parse
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import epd_library as L  # noqa: E402

# (search text, words that must appear in the EPD owner name, India category)
BRANDS = [
    ("Asian Paints", ["asian paints"], "Paints"), ("Berger", ["berger"], "Paints"), ("Nippon Paint", ["nippon paint"], "Paints"),
    ("AkzoNobel", ["akzo"], "Paints"), ("Jotun", ["jotun"], "Paints"), ("Kansai Nerolac", ["nerolac", "kansai"], "Paints"),
    ("Pidilite", ["pidilite"], "Adhesives / chemicals"), ("Sika", ["sika"], "Adhesives / chemicals"), ("Fosroc", ["fosroc"], "Adhesives / chemicals"),
    ("Mapei", ["mapei"], "Adhesives / chemicals"), ("Laticrete", ["laticrete"], "Adhesives / chemicals"), ("BASF", ["basf", "master builders"], "Adhesives / chemicals"),
    ("Saint-Gobain Weber", ["weber"], "Adhesives / chemicals"), ("Ardex", ["ardex"], "Adhesives / chemicals"), ("Henkel", ["henkel"], "Adhesives / chemicals"),
    ("Hilti", ["hilti"], "Anchors / firestop"),
    ("UltraTech", ["ultratech"], "Cement"), ("ACC Limited", ["acc limited", "acc ltd"], "Cement"), ("Ambuja", ["ambuja"], "Cement"),
    ("Holcim", ["holcim"], "Cement"), ("Shree Cement", ["shree cement"], "Cement"), ("Dalmia", ["dalmia"], "Cement"), ("JK Lakshmi", ["jk lakshmi"], "Cement"),
    ("JK Cement", ["jk cement"], "Cement"), ("Ramco", ["ramco"], "Cement / boards"), ("JSW Cement", ["jsw cement"], "Cement"), ("Nuvoco", ["nuvoco"], "Cement"),
    ("Heidelberg", ["heidelberg"], "Cement"), ("Birla", ["birla"], "Cement / blocks"),
    ("Tata Steel", ["tata steel"], "Steel"), ("JSW Steel", ["jsw steel"], "Steel"), ("Steel Authority of India", ["steel authority"], "Steel"),
    ("Jindal", ["jindal"], "Steel"), ("ArcelorMittal", ["arcelormittal"], "Steel"), ("APL Apollo", ["apl apollo"], "Steel tubes"),
    ("Hindalco", ["hindalco"], "Aluminium"), ("Vedanta", ["vedanta"], "Aluminium / copper"), ("Hydro", ["hydro"], "Aluminium systems"),
    ("Schuco", ["schüco", "schuco"], "Facades / windows"), ("Technal", ["technal"], "Facades / windows"), ("Reynaers", ["reynaers"], "Facades / windows"),
    ("Saint-Gobain", ["saint-gobain", "saint gobain"], "Glass / gypsum / insulation"), ("Gyproc", ["gyproc", "saint-gobain"], "Gypsum"),
    ("AIS", ["asahi"], "Glass"), ("AGC", ["agc"], "Glass"), ("Guardian Glass", ["guardian"], "Glass"), ("Pilkington", ["pilkington", "nsg"], "Glass"),
    ("Knauf", ["knauf"], "Gypsum / ceilings / insulation"), ("USG Boral", ["usg", "boral"], "Gypsum / ceilings"), ("Armstrong", ["armstrong"], "Ceilings"),
    ("Rockfon", ["rockfon", "rockwool"], "Ceilings / insulation"), ("Rockwool", ["rockwool"], "Insulation"), ("Owens Corning", ["owens corning"], "Insulation"),
    ("Kingspan", ["kingspan"], "Insulated panels"), ("Ecophon", ["ecophon"], "Ceilings"), ("Hunter Douglas", ["hunter douglas"], "Ceilings / facades"),
    ("Kajaria", ["kajaria"], "Tiles"), ("Somany", ["somany"], "Tiles"), ("Orientbell", ["orient bell", "orientbell"], "Tiles"), ("Asian Granito", ["asian granito"], "Tiles"),
    ("Nitco", ["nitco"], "Tiles"), ("RAK Ceramics", ["rak ceramics"], "Tiles"), ("Simpolo", ["simpolo"], "Tiles"), ("Johnson Tiles", ["johnson"], "Tiles"),
    ("Interface", ["interface"], "Carpet tiles"), ("Tarkett", ["tarkett"], "Flooring"), ("Forbo", ["forbo"], "Flooring"), ("Gerflor", ["gerflor"], "Flooring"),
    ("Jaquar", ["jaquar"], "Fixtures"), ("Kohler", ["kohler"], "Fixtures"), ("Grohe", ["grohe"], "Fixtures"), ("Hansgrohe", ["hansgrohe"], "Fixtures"),
    ("Roca", ["roca"], "Fixtures"), ("Geberit", ["geberit"], "Fixtures / pipes"), ("Toto", ["toto"], "Fixtures"), ("Hindware", ["hindware", "somany home"], "Fixtures"),
    ("Cera Sanitaryware", ["cera"], "Fixtures"),
    ("Greenply", ["greenply"], "Wood panels"), ("Century Plyboards", ["century"], "Wood panels"), ("Greenlam", ["greenlam"], "Laminates"),
    ("Merino", ["merino"], "Laminates"), ("Action Tesa", ["action tesa"], "Wood panels"), ("Egger", ["egger"], "Wood panels"), ("Stylam", ["stylam"], "Laminates"),
    ("Everest Industries", ["everest"], "Fibre cement / roofing"), ("Visaka", ["visaka"], "Fibre cement boards"), ("HIL", ["hil limited"], "Fibre cement / blocks"),
    ("Tata Bluescope", ["bluescope"], "Roofing"), ("JSW Coated", ["jsw coated"], "Roofing"),
    ("Godrej", ["godrej"], "Furniture / locks"), ("Featherlite", ["featherlite"], "Furniture"), ("Steelcase", ["steelcase"], "Furniture"),
    ("Herman Miller", ["herman miller", "millerknoll"], "Furniture"), ("Haworth", ["haworth"], "Furniture"), ("Kokuyo", ["kokuyo"], "Furniture"),
    ("Daikin", ["daikin"], "HVAC"), ("Carrier", ["carrier"], "HVAC"), ("Trane", ["trane"], "HVAC"), ("Blue Star", ["blue star"], "HVAC"),
    ("Voltas", ["voltas"], "HVAC"), ("Schneider Electric", ["schneider"], "Electrical"), ("ABB", ["abb"], "Electrical"), ("Siemens", ["siemens"], "Electrical"),
    ("Legrand", ["legrand"], "Electrical"), ("Polycab", ["polycab"], "Cables"), ("Havells", ["havells"], "Electrical / lighting"),
    ("Signify", ["signify", "philips"], "Lighting"), ("Otis", ["otis"], "Lifts"), ("KONE", ["kone"], "Lifts"), ("Schindler", ["schindler"], "Lifts"),
    ("Supreme Industries", ["supreme"], "Pipes"), ("Astral", ["astral"], "Pipes"), ("Finolex", ["finolex"], "Pipes / cables"), ("Prince Pipes", ["prince pipes"], "Pipes"),
]


INDIA = {"India"}
NEAR = {"South Asia", "Asia", "South East Asia", "Middle East", "United Arab Emirates", "Oman", "Bahrain", "Qatar", "Saudi Arabia",
        "Kuwait", "Sri Lanka", "Bangladesh", "Nepal", "Vietnam", "Thailand", "Malaysia", "Indonesia", "Singapore", "Global", "Africa"}


def owner_match(owner_text, owners):
    """Whole-word match, so 'berger' does not pick up Wienerberger and 'roca' does not pick up Ferrocarril."""
    t = owner_text.lower()
    return any(re.search(r"(?<![a-z])" + re.escape(o) + r"(?![a-z])", t) for o in owners)


def region(country):
    """India = made in India; Asia / ME / Global = same supply region or a global average EPD (check the plant);
    Other = EPD for a plant outside the region (use only for imported products from that plant)."""
    return "India" if country in INDIA else ("Asia / ME / Global" if country in NEAR or not country else "Other")


def refilter(path):
    """Re-apply owner matching and the region tag to an existing output, without searching again."""
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    owners = {b[0]: b[1] for b in BRANDS}
    keep = [r for r in rows if owner_match(r["EPD owner (manufacturer)"], owners.get(r["Brand searched"], [r["Brand searched"].lower()]))]
    for r in keep:
        r["Region"] = region(r.get("Country of EPD", ""))
    order = {"India": 0, "Asia / ME / Global": 1, "Other": 2}
    keep.sort(key=lambda r: (order[r["Region"]], r["Brand category"], r["Brand searched"], r["Product / EPD title"]))
    return rows, keep


def search_brand(text, owners, max_pages=10):
    out, seen = [], set()
    for page in range(1, max_pages + 1):
        qs = {"q": text, "pageSize": 100}
        if page > 1:
            qs["page"] = page
        rows = L.parse(L.fetch(f"{L.BASE}/library?{urllib.parse.urlencode(qs)}"))
        new = [r for r in rows if r["Library page"] not in seen]
        if not new:
            break
        for r in new:
            seen.add(r["Library page"])
            tags = " ".join(r["_tags"]).lower()
            if owner_match(tags, owners):
                out.append(r)
        time.sleep(1.2)
        if len(rows) < 100:
            break
    return out


def save(path, rows):
    if not rows:
        return
    cols = list(rows[0].keys())
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brand", action="append", default=[])
    ap.add_argument("--out", default="")
    ap.add_argument("--refilter", help="re-apply owner matching / region to this existing CSV and split it (no web calls)")
    a = ap.parse_args()
    if a.refilter:
        rows, keep = refilter(a.refilter)
        split(a.refilter, keep)
        print(f"{len(rows)} -> {len(keep)} rows after whole-word owner matching", file=sys.stderr)
        return
    brands = [b for b in BRANDS if not a.brand or b[0] in a.brand] + [(x, [x.lower()], "") for x in a.brand if x not in [b[0] for b in BRANDS]]
    rows, seen = [], set()
    today = date.today().isoformat()
    for text, owners, cat in brands:
        found = search_brand(text, owners)
        n = 0
        for r in found:
            if r["Library page"] in seen:
                continue
            seen.add(r["Library page"])
            tags = list(r["_tags"])
            e = L.enrich(dict(r))
            country = tags[2] if len(tags) > 3 else ""
            e = {"Brand searched": text, "Brand category": cat, **e, "Country of EPD": country}
            vu = e.get("Valid until", "")
            e["Status"] = "Valid" if vu and vu >= today else ("Expired" if vu else "Check")
            e["Region"] = region(country)
            rows.append(e)
            n += 1
        print(f"{text:<28} {n:>4} EPDs", file=sys.stderr, flush=True)
        if a.out and rows:
            save(a.out, rows)
    if a.out and rows:
        save(a.out, rows)
        _, keep = refilter(a.out)
        split(a.out, keep)
        print("Wrote", a.out, len(keep), file=sys.stderr)


def split(path, keep):
    """path: India + Asia / ME / Global EPDs (the ones to look at first). *_other_regions.csv: plants elsewhere."""
    near = [r for r in keep if r["Region"] != "Other"]
    far = [r for r in keep if r["Region"] == "Other"]
    save(path, near)
    if far:
        save(path.replace(".csv", "_other_regions.csv"), far)


if __name__ == "__main__":
    main()
