#!/usr/bin/env python3
"""Check products against the live CII GreenPro directory (ciigreenpro.com).

For each product name it searches the site's own product search, then reads the product detail page
for the certificate ID, category, manufacturer and validity. It does one request at a time with a
pause between them, and caches answers in local_only/greenpro_cache.json so a product is only
looked up once.

Usage
    python3 tools/greenpro_check.py "UltraTech Premium Composite" "Fevicol Probond"
    python3 tools/greenpro_check.py --csv my_products.csv --out checked.csv
    python3 tools/greenpro_check.py --self-test

CSV input columns (header row required): Product, and optionally Manufacturer, Invoice date (YYYY-MM-DD).
Output columns: Query, Match, Certificate ID, Category, Manufacturer, Valid till, Status, Detail page.

Status is:
    Valid           validity runs to or past the invoice date (or today when no date is given)
    Expired         validity ended before that date
    Not listed      the site's search found no product with that name; the product may be spelled
                    differently, may sit under the manufacturer's name, or may no longer be certified
    Check manually  several close matches, or the detail page could not be read

The site shows validity as a month and year, so the script treats a certificate as valid to the end of
that month. Always download the certificate PDF from the site for the submission file. This script
does not replace it.
"""
import argparse
import base64
import calendar
import csv
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, datetime

BASE = "https://ciigreenpro.com/ecolabelled-products"
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_PATH = os.path.join(HERE, "..", "local_only", "greenpro_cache.json")
PAUSE = 0.5  # seconds between requests; be polite to the site
UA = "Mozilla/5.0 (compatible; greenpro-check/1.0; individual use)"

# Category names from the site's own category list (id order not needed; the detail URL takes a slug).
CATEGORIES = [
    "Architectural Films", "Architectural Products", "Automotive Steel", "Boards and Panels", "Cables and Wires", "Carpet Tile", "Cement",
    "Cleaning Products", "Construction Aggregate", "Construction and Demolition Waste Products", "Construction Blocks",
    "Construction Blocks for External Uses", "Construction Chemicals", "Consumer Products", "Cooling Tower", "Copper Tubes", "Doors and Windows",
    "Electrical Devices", "False Ceiling", "Furniture", "Ground Granulated Blast Furnace Slag", "Health and Wellbeing Products and Technologies IAQ",
    "High Performance Glass", "Industrial Products", "Innovative Technologies", "Insulation", "Laminates", "Lighting", "Paints and Coatings", "Pipes",
    "Plumbing Fixtures", "Ready Mix Concrete", "Ready Mix Plaster", "Roofing Sheets", "Solar Photovoltaic Module",
    "Steel Rebars Used for Concrete Reinforcement", "Steel Wires and Strands", "Structural Steel", "Tiles",
    "Ventilation Fans and Air Handling Units", "Waste Water Treatment System",
]
SLUGS = [re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-") for c in CATEGORIES]

# Words in a product query that hint at a category, so the likely slug is tried first.
HINTS = [
    (("paint", "emulsion", "primer", "putty", "coating", "enamel", "distemper"), "paints-and-coatings"),
    (("adhesive", "grout", "waterproof", "sealant", "tile fix", "tilefix", "admixture"), "construction-chemicals"),
    (("cement", "ppc", "opc", "psc"), "cement"), (("slag", "ggbs"), "ground-granulated-blast-furnace-slag"),
    (("aac", "block", "brick"), "construction-blocks"), (("rmc", "ready mix", "readymix"), "ready-mix-concrete"),
    (("rebar", "tmt"), "steel-rebars-used-for-concrete-reinforcement"), (("ceiling",), "false-ceiling"),
    (("board", "panel", "gypsum", "plaster"), "boards-and-panels"), (("tile",), "tiles"), (("carpet",), "carpet-tile"),
    (("glass", "glazing"), "high-performance-glass"), (("insulation", "rockwool", "glass wool"), "insulation"),
    (("furniture", "chair", "workstation"), "furniture"), (("door", "window"), "doors-and-windows"),
    (("faucet", "tap", "shower", "wc", "flush", "sanitary"), "plumbing-fixtures"), (("laminate",), "laminates"),
]


def _req(url, data=None):
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    r = urllib.request.Request(url, data=body, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(r, timeout=45) as resp:
                return resp.read().decode("utf-8", "ignore")
        except Exception:
            time.sleep(2 * (attempt + 1))
    return ""


def _pause():
    time.sleep(PAUSE)


def load_cache():
    try:
        with open(CACHE_PATH, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"search": {}, "detail": {}}


def save_cache(c):
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(c, f, indent=1)


def search(keyword, cache):
    key = keyword.lower().strip()
    if key in cache["search"]:
        return cache["search"][key]
    _pause()
    raw = _req(f"{BASE}/get-filtered-products", {"keyword": keyword})
    try:
        res = json.loads(raw)
    except Exception:
        res = []
    cache["search"][key] = res
    return res


STOP = {"the", "and", "pvt", "ltd", "limited", "india", "all", "range", "products", "product", "series", "units", "not", "named", "incl"}


def _words(text):
    return [w.lower() for w in re.findall(r"[A-Za-z0-9]{3,}", text) if w.lower() not in STOP]


def best_candidates(query, cache):
    """Substring search on the full name. If nothing, search on single words, but only keep a result that contains the
    first word of the query and (when the query has more words) at least one of the others, so a brand-less word like
    'rebars' or 'house' cannot pull in an unrelated product."""
    q = re.sub(r"\s+", " ", query).strip()
    res = search(q, cache)
    if res:
        return res
    words = _words(q)
    if not words:
        return []
    first, rest = words[0], words[1:]
    def ok(name):
        n = name.lower()
        return first in n and (not rest or any(w in n for w in rest))
    for w in sorted(set(words), key=len, reverse=True)[:3]:
        res = [r for r in search(w, cache) if ok(r["value"])]
        if res:
            return sorted(res, key=lambda r: -sum(x in r["value"].lower() for x in words))[:6]
    return []


def parse_detail(page):
    x = re.sub(r"<script.*?</script>|<style.*?</style>", "", page, flags=re.S)
    x = html.unescape(re.sub(r"<[^>]+>", "\n", x))
    lines = [l.strip() for l in x.splitlines() if l.strip()]
    if "Product ID" not in lines:
        return None
    def val(label):
        for i, l in enumerate(lines):
            if l == label + ":" and i + 2 < len(lines) and lines[i + 1] == ":":
                v = lines[i + 2]
                return "" if v.endswith(":") or v in ("Product Name", "Category Name", "Manufacturer", "Validity", "Contact Manufacturer") else v
        return ""
    d = {"certificate_id": val("Product ID"), "name": val("Product Name"), "category": val("Category Name"),
         "manufacturer": val("Manufacturer"), "validity": val("Validity")}
    return d if d["certificate_id"] else None


def detail(pid, query, cache, hint=""):
    k = str(pid)
    if k in cache["detail"] and cache["detail"][k]:
        return cache["detail"][k]
    b64 = base64.b64encode(k.encode()).decode()
    ql = (query + " " + hint).lower()
    ordered = []
    for words, slug in HINTS:
        if any(w in ql for w in words) and slug not in ordered:
            ordered.append(slug)
    # then the categories that have matched most often before (learned in the cache), then the rest
    freq = cache.setdefault("slug_freq", {})
    for d in cache["detail"].values():
        if d and d.get("url") and not freq.get("_seeded"):
            sl = d["url"].split("/details/")[1].split("/")[0]
            freq[sl] = freq.get(sl, 0) + 1
    freq["_seeded"] = 1
    ordered += sorted((s for s in SLUGS if s not in ordered), key=lambda s: -freq.get(s, 0))
    for slug in ordered:
        _pause()
        d = parse_detail(_req(f"{BASE}/details/{slug}/x/y/{b64}"))
        if d:
            d["url"] = f"{BASE}/details/{slug}/x/y/{b64}"
            cache["detail"][k] = d
            freq[slug] = freq.get(slug, 0) + 1
            return d
    cache["detail"][k] = None
    return None


def valid_until(text):
    """'December 2026' -> 2026-12-31."""
    try:
        d = datetime.strptime(text.strip(), "%B %Y")
        return date(d.year, d.month, calendar.monthrange(d.year, d.month)[1])
    except Exception:
        return None


def check(query, manufacturer, invoice, cache, max_candidates=3, hint=""):
    out = {"Query": query, "Match": "", "Certificate ID": "", "Category": "", "Manufacturer": "", "Valid till": "", "Status": "", "Detail page": ""}
    cands = best_candidates(query, cache)
    if manufacturer:
        m = manufacturer.lower().split()[0]
        pref = [c for c in cands if m in c["value"].lower()]
        cands = pref or cands
    if not cands:
        out["Status"] = "Not listed"
        return out
    exact = [c for c in cands if c["value"].lower() == query.lower().strip()]
    pick = exact[:1] or cands[:max_candidates]
    rows = []
    for c in pick:
        d = detail(c["id"], query, cache, hint)
        if d:
            rows.append(d)
    if not rows:
        out["Status"] = "Check manually"
        return out
    if len(rows) > 1 and not exact:
        out["Match"] = " | ".join(r["name"] for r in rows)
        out["Certificate ID"] = " | ".join(r["certificate_id"] for r in rows)
        out["Valid till"] = " | ".join(r["validity"] for r in rows)
        out["Manufacturer"] = " | ".join(sorted({r["manufacturer"] for r in rows}))
        out["Category"] = " | ".join(sorted({r["category"] for r in rows}))
        out["Status"] = "Check manually"
        out["Detail page"] = rows[0]["url"]
        return out
    r = rows[0]
    out.update({"Match": r["name"], "Certificate ID": r["certificate_id"], "Category": r["category"], "Manufacturer": r["manufacturer"],
                "Valid till": r["validity"], "Detail page": r["url"]})
    end = valid_until(r["validity"])
    ref = invoice or date.today()
    out["Status"] = ("Valid" if end and end >= ref else "Expired") if end else "Check manually"
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("products", nargs="*")
    ap.add_argument("--csv")
    ap.add_argument("--out", default="")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    cache = load_cache()
    if a.self_test:
        r = check("UltraTech Premium, Composite Cement", "", None, cache)
        print(r)
        ok = r["Certificate ID"].startswith("GP") and r["Status"] in ("Valid", "Expired")
        save_cache(cache)
        print("self-test", "passed" if ok else "FAILED")
        sys.exit(0 if ok else 1)
    jobs = [(p, "", None) for p in a.products]
    if a.csv:
        with open(a.csv, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                inv = row.get("Invoice date", "").strip()
                try:
                    inv = datetime.strptime(inv, "%Y-%m-%d").date() if inv else None
                except ValueError:
                    inv = None
                jobs.append((row.get("Product", "").strip(), row.get("Manufacturer", "").strip(), inv))
    if not jobs:
        ap.error("give product names or --csv")
    results = []
    for p, m, inv in jobs:
        if not p:
            continue
        r = check(p, m, inv, cache)
        results.append(r)
        save_cache(cache)
        print(f"{r['Status']:<14} {p}  ->  {r['Certificate ID'] or '-'}  {r['Valid till']}")
    if a.out:
        with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
            w.writeheader()
            w.writerows(results)
        print("Wrote", a.out)


if __name__ == "__main__":
    main()
