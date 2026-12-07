#!/usr/bin/env python3
"""Pull green-credit values out of manufacturers' technical data sheets (PDF or HTML).

    python3 tools/tds_harvest.py --urls urls.csv --out harvested.csv

urls.csv columns: Brand, Product, Category, URL
For each URL it downloads the document, converts it to text (pdftotext) and looks for:
VOC (g/L), recycled content (%), fly ash / slag share (%), SRI, solar reflectance, VLT, SHGC, U-value, flow rate (LPM / LPF),
formaldehyde emission class (E0 / E1 / NAUF), NRC, light reflectance, GreenPro / GRIHA / IGBC / LEED mentions.
Every value is written with the exact text it came from, so it can be checked before use. Nothing is guessed:
a field the document does not state stays empty.
"""
import argparse
import csv
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

UA = "Mozilla/5.0 (compatible; tds-harvest/1.0)"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "local_only", "tds_cache")

NUM = r"(?:<\s*|≤\s*|less than\s*|max\.?\s*|below\s*)?\d+(?:\.\d+)?(?:\s*[-–to]+\s*\d+(?:\.\d+)?)?"
PATTERNS = {
    "VOC (g/L)": [rf"VOC[^\n]{{0,80}}?({NUM})\s*(?:g\s*/\s*l(?:it(?:re|er))?|gm\s*/\s*l|gpl)\b", rf"({NUM})\s*g\s*/\s*l[^\n]{{0,30}}VOC"],
    "VOC claim": [r"((?:zero|low|ultra[- ]low|no[- ]added)\s*VOC[^\n]{0,60})", r"(VOC[- ]free[^\n]{0,40})"],
    "Recycled content (%)": [rf"recycled\s+(?:content|material)[^\n]{{0,60}}?({NUM})\s*%", rf"({NUM})\s*%\s*(?:of\s+)?recycled"],
    "Pre/post-consumer": [r"((?:pre|post)[- ]consumer[^\n]{0,80})"],
    "Fly ash / slag (%)": [rf"(?:fly\s*ash|slag|GGBS)[^\n]{{0,50}}?({NUM})\s*%"],
    "SRI": [rf"\bSRI\b[^\n]{{0,40}}?({NUM})", rf"Solar Reflectance Index[^\n]{{0,40}}?({NUM})"],
    "Solar reflectance": [rf"solar reflectance(?! index)[^\n]{{0,30}}?({NUM})"],
    "VLT (%)": [rf"(?:VLT|visible light transmi\w+|light transmi\w+)[^\n]{{0,30}}?({NUM})\s*%?"],
    "SHGC": [rf"(?:SHGC|solar heat gain coefficient|g[- ]value)[^\n]{{0,30}}?(0?\.\d+)"],
    "U-value (W/m2K)": [rf"U[- ]?value[^\n]{{0,40}}?(\d+(?:\.\d+)?)\s*W"],
    "Flow rate": [rf"({NUM})\s*(?:lpm|l\s*/\s*min|litres? per minute|lpf|l\s*/\s*flush)"],
    "Formaldehyde class": [r"\b(E0|E1|E2|CARB\s*(?:P2|Phase\s*2)|NAUF|no[- ]added[- ]urea[- ]formaldehyde|ULEF)\b"],
    "NRC": [rf"\bNRC\b[^\n]{{0,20}}?(0?\.\d+)"],
    "Light reflectance (%)": [rf"light reflectance[^\n]{{0,30}}?({NUM})\s*%?", rf"\bLR\b[^\n]{{0,15}}?({NUM})\s*%"],
    "Green label / rating mentions": [r"(GreenPro|Green Pro|GRIHA|IGBC|LEED|GREENGUARD|EPD|Green Assure|Eco[- ]?label|CDPH)"],
}


def fetch(url):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest())
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return open(path, "rb").read()
    for a in range(2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
                data = r.read()
            open(path, "wb").write(data)
            return data
        except urllib.error.HTTPError:
            return b""
        except Exception:
            time.sleep(2)
    return b""


def to_text(data):
    if data[:4] == b"%PDF":
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            f.write(data)
            name = f.name
        try:
            return subprocess.run(["pdftotext", "-layout", name, "-"], capture_output=True, text=True, timeout=120).stdout
        finally:
            os.unlink(name)
    t = data.decode("utf-8", "ignore")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S | re.I)
    return re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", "\n", t))


def extract(text):
    out = {}
    flat = re.sub(r"[ \t]+", " ", text)
    for field, pats in PATTERNS.items():
        hits = []
        for p in pats:
            for m in re.finditer(p, flat, re.I):
                v = m.group(1).strip()
                ctx = flat[max(0, m.start() - 40): m.end() + 40].replace("\n", " ").strip()
                hits.append((v, ctx))
        if field == "Green label / rating mentions":
            out[field] = ", ".join(sorted({h[0].upper().replace("GREEN PRO", "GREENPRO") for h in hits}))
        elif hits:
            vals = list(dict.fromkeys(h[0] for h in hits))[:3]
            out[field] = " | ".join(vals)
            out[field + " - source text"] = hits[0][1][:200]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--urls", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.urls, encoding="utf-8-sig") as f:
        jobs = list(csv.DictReader(f))
    rows = []
    for j in jobs:
        data = fetch(j["URL"])
        text = to_text(data) if data else ""
        row = {"Brand": j["Brand"], "Product": j["Product"], "Category": j["Category"], "Document URL": j["URL"],
               "Fetched": "yes" if text.strip() else "no (blocked or not a text document)"}
        row.update(extract(text) if text else {})
        rows.append(row)
        print(f"{row['Fetched'][:3]:<4} {j['Brand']:<14} {j['Product'][:40]:<40} " + "; ".join(f"{k}={v}" for k, v in row.items()
              if k in ("VOC (g/L)", "Recycled content (%)", "VLT (%)", "SHGC", "U-value (W/m2K)", "SRI", "Flow rate", "Formaldehyde class") and v), file=sys.stderr, flush=True)
        time.sleep(0.5)
    cols = []
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print("Wrote", a.out, len(rows), file=sys.stderr)


if __name__ == "__main__":
    main()
