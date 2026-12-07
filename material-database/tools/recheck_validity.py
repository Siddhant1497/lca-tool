#!/usr/bin/env python3
"""Expiry watch: flag expired / expiring certificates and recheck them on the live registries.

What it checks
  1. 14_EPD_and_Product_Disclosures/epd_india_international_epd_system.csv  (EPD list, International EPD System)
  2. 02_GreenPro_and_Ecolabels/greenpro_product_leads.csv                     (GreenPro leads, read-only; results go to
                                                                               greenpro_leads_validity_check.csv)
  3. Any project register you pass with --register (ecolabel tracker, EPD register, BOQ export...)

For each row it works out a status against today (and the invoice date, when a register gives one):
    Valid                       more than --warn-days left
    Expiring in N days          inside the warning window: start asking the manufacturer for the renewal
    Renewed (was <old date>)    it had expired or was expiring, the registry now shows a later date; the date is updated
    Expired - not renewed       the registry still shows it expired, or the product is gone from the registry
    Expired now, valid on invoice date
                                OK for the submission: a certificate only has to be valid when the material was bought
    Recheck manually            no machine-readable registry (HPD, Declare, C2C, UL SPOT, FSC...); the registry link is given

EPDs that are expired and not renewed are moved out of the main list into epd_india_expired_archive.csv (not deleted).
Archived rows are rechecked on every run and move back if the EPD is renewed. Every change is appended to
validity_check_log.csv so you can see what changed and when.

Usage
    python3 tools/recheck_validity.py                      # EPD list + GreenPro leads
    python3 tools/recheck_validity.py --register my_project_tracker.csv
    python3 tools/recheck_validity.py --warn-days 120 --offline   # status only, no website checks
"""
import argparse
import csv
import json
import os
import re
import shutil
import sys
import time
import urllib.request
from datetime import date, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)

EPD_CSV = os.path.join(ROOT, "14_EPD_and_Product_Disclosures", "epd_india_international_epd_system.csv")
EPD_ARCHIVE = os.path.join(ROOT, "14_EPD_and_Product_Disclosures", "epd_india_expired_archive.csv")
GP_LEADS = os.path.join(ROOT, "02_GreenPro_and_Ecolabels", "greenpro_product_leads.csv")
GP_OUT = os.path.join(ROOT, "02_GreenPro_and_Ecolabels", "greenpro_leads_validity_check.csv")
LOG = os.path.join(ROOT, "validity_check_log.csv")
UA = "Mozilla/5.0 (compatible; validity-recheck/1.0)"
TODAY = date.today()

MANUAL = {  # label keyword -> where to recheck by hand
    "hpd": "https://hpdrepository.hpd-collaborative.org",
    "declare": "https://declare.living-future.org",
    "c2c": "https://c2ccertified.org/certified-products", "cradle": "https://c2ccertified.org/certified-products",
    "greenguard": "https://spot.ul.com", "ecologo": "https://spot.ul.com", "ul ": "https://spot.ul.com",
    "fsc": "https://info.fsc.org", "pefc": "https://www.pefc.org/find-certified",
    "griha": "https://www.grihaindia.org", "igbc": "https://igbc.in",
    "ibu": "https://ibu-epd.com/en/published-epds/", "floorscore": "https://www.scsglobalservices.com/certified-green-products-guide",
    "indoor advantage": "https://www.scsglobalservices.com/certified-green-products-guide",
}


# ── dates ────────────────────────────────────────────────────────────────────
def parse_date(s):
    """Accepts 2026-12-31, 31-12-2026, 31/12/2026, 'December 2026', 'Dec 2026' (month -> last day)."""
    s = (s or "").strip()
    if not s or s in ("-",):
        return None
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    for fmt in ("%B %Y", "%b %Y"):
        try:
            d = datetime.strptime(s, fmt)
            import calendar
            return date(d.year, d.month, calendar.monthrange(d.year, d.month)[1])
        except ValueError:
            pass
    return None


def base_status(valid_until, warn_days, invoice=None):
    if valid_until is None:
        return "Validity missing", ""
    days = (valid_until - TODAY).days
    if days < 0:
        if invoice and valid_until >= invoice:
            return "Expired now, valid on invoice date", days
        return "Expired", days
    if days <= warn_days:
        return f"Expiring in {days} days", days
    return "Valid", days


# ── registries ───────────────────────────────────────────────────────────────
def fetch(url):
    for a in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception:
            time.sleep(2 * (a + 1))
    return ""


def environdec_page(epd_ref):
    """epd_ref: library URL, 'EPD-IES-0004326:001', 'S-P-04326' or '4326'. Returns dict or None."""
    m = re.search(r"/library/(?:epd)?(\d+)", epd_ref) or re.search(r"(?:EPD-IES-|S-P-)0*(\d+)", epd_ref) or re.fullmatch(r"\s*(\d+)\s*", epd_ref)
    if not m:
        return None
    url = f"https://www.environdec.com/library/epd{int(m.group(1))}"
    page = fetch(url)
    parts = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', page, re.S)
    txt = ""
    for p in parts:
        try:
            txt += json.loads('"' + p + '"')
        except Exception:
            pass
    pairs = dict(re.findall(r'\["\$","th",null,\{"children":"([^"]+)"\}\],\["\$","td",null,\{(?:"className":"[^"]*",)?"children":"([^"]*)"', txt))
    if not pairs.get("Registration number"):
        return {"url": url, "found": False}
    return {"url": url, "found": True, "status": pairs.get("Status", ""), "number": pairs.get("Registration number", ""),
            "version": pairs.get("Version date", ""), "valid_until": pairs.get("Validity date", ""), "company": pairs.get("Company name", "")}


def greenpro_lookup(product, manufacturer, cache, hint=""):
    import greenpro_check as g
    return g.check(product, manufacturer, None, cache, max_candidates=2, hint=hint)


def environdec_replacement(title, owner, after):
    """Search the library for a newer EPD with the same title and owner (re-registered under a new number)."""
    import epd_library as L
    import urllib.parse
    q = re.sub(r"[^\w\s-]", " ", title).strip()
    rows = L.parse(fetch(f"https://www.environdec.com/library?{urllib.parse.urlencode({'q': q, 'pageSize': 50})}"))
    best = None
    for r in rows:
        tags = " ".join(r.get("_tags", [])).lower()
        own = (owner or "").lower().split()[0] if owner else ""
        nv = parse_date(r.get("Valid until"))
        if r["Product / EPD title"].strip().lower() == title.strip().lower() and (not own or own in tags) and nv and (after is None or nv > after) and nv >= TODAY:
            if best is None or nv > parse_date(best["Valid until"]):
                best = r
    return best


# ── log ──────────────────────────────────────────────────────────────────────
LOG_COLS = ["Checked on", "Source", "Item", "Reference", "Old valid until", "New valid until", "Result"]
_log = []


def log(source, item, ref, old, new, result):
    _log.append([TODAY.isoformat(), source, item, ref, old, new, result])


def flush_log():
    if not _log:
        return
    new = not os.path.exists(LOG)
    with open(LOG, "a", encoding="utf-8-sig" if new else "utf-8", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(LOG_COLS)
        w.writerows(_log)


def read_csv(path):
    if not os.path.exists(path):
        return [], []
    with open(path, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), list(r)


def write_csv(path, cols, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


# ── 1. EPD list ──────────────────────────────────────────────────────────────
STATUS_COLS = ["Status", "Days to expiry", "Last checked", "Recheck note"]


def check_epd_list(warn_days, offline):
    cols, rows = read_csv(EPD_CSV)
    acols, arch = read_csv(EPD_ARCHIVE)
    if not rows and not arch:
        print("EPD list not found; run tools/epd_library.py first")
        return
    cols = [c for c in (cols or acols) if not c.startswith("Status on ")]
    cols = [c for c in cols if c not in STATUS_COLS] + STATUS_COLS
    keep, archive = [], []
    for r in rows + arch:
        for k in [k for k in r if k and k.startswith("Status on ")]:
            r.pop(k)
        if "/library/collection/" in r.get("Library page", ""):
            r.update({"Status": "Collection (group page, not an EPD)", "Days to expiry": "", "Last checked": TODAY.isoformat(), "Recheck note": ""})
            keep.append(r)
            continue
        vu = parse_date(r.get("Valid until"))
        st, days = base_status(vu, warn_days)
        note = r.get("Recheck note", "") if st == "Valid" else ""
        if st != "Valid" and not offline:
            d = environdec_page(r.get("Library page") or r.get("EPD number", ""))
            time.sleep(1.0)
            if d is None or not d.get("found"):
                st, note = "Expired - not renewed" if st == "Expired" else st, "Not found on registry (withdrawn or moved)"
            else:
                nv = parse_date(d["valid_until"])
                if nv and vu and nv > vu:
                    log("EPD-IES", r["Product / EPD title"], d["number"], r["Valid until"], d["valid_until"], "Renewed")
                    r["Valid until"], r["EPD number"], r["Version date"] = d["valid_until"], d["number"], d["version"] or r["Version date"]
                    note = f"Renewed (was {vu.isoformat()})"
                    st, days = base_status(nv, warn_days)
                elif st == "Expired":
                    rep = environdec_replacement(r["Product / EPD title"], r.get("EPD owner (manufacturer)", ""), vu)
                    time.sleep(1.0)
                    if rep:
                        log("EPD-IES", r["Product / EPD title"], rep["EPD number"], r["Valid until"], rep["Valid until"], "Replaced by new registration")
                        note = f"Replaced by {rep['EPD number']} (old {r.get('EPD number', '')} expired {vu})"
                        r.update({"EPD number": rep["EPD number"], "Valid until": rep["Valid until"], "Version date": rep["Version date"],
                                  "Library page": rep["Library page"], "PDF download": rep["PDF download"]})
                        st, days = base_status(parse_date(rep["Valid until"]), warn_days)
                    else:
                        st = "Expired - not renewed"
                        note = f"Registry status: {d['status'] or 'Expired'}; no newer EPD for this product found (checked {TODAY.isoformat()})"
                else:
                    note = f"Registry still shows {d['valid_until']}; ask the manufacturer about renewal"
        if st.startswith("Expired") and "not renewed" not in st and not offline:
            st = "Expired - not renewed"
        r.update({"Status": st, "Days to expiry": days, "Last checked": TODAY.isoformat(), "Recheck note": note})
        if st.startswith("Expired"):
            if r not in arch:
                log("EPD-IES", r["Product / EPD title"], r.get("EPD number", ""), r.get("Valid until", ""), "", "Moved to expired archive")
            archive.append(r)
        else:
            if r in arch:
                log("EPD-IES", r["Product / EPD title"], r.get("EPD number", ""), "", r.get("Valid until", ""), "Restored from archive")
            keep.append(r)
    write_csv(EPD_CSV, cols, keep)
    write_csv(EPD_ARCHIVE, cols, archive)
    exp = sum(1 for r in keep if r["Status"].startswith("Expiring"))
    print(f"EPD list: {len(keep)} current ({exp} expiring within {warn_days} days), {len(archive)} in expired archive")


# ── 2. GreenPro leads ────────────────────────────────────────────────────────
def check_greenpro_leads(warn_days, offline):
    cols, rows = read_csv(GP_LEADS)
    if not rows:
        return
    cache = None
    if not offline:
        import greenpro_check as g
        cache = g.load_cache()
    out = []
    for r in rows:
        vu = parse_date(r.get("Valid till"))
        st, days = base_status(vu, warn_days)
        live = {}
        if not offline and st != "Valid":
            live = greenpro_lookup(r["Product / range"].split(",")[0].split("(")[0].strip(), r.get("Manufacturer", ""), cache, r.get("Category", ""))
            g.save_cache(cache)
            lv = parse_date(live.get("Valid till", "").split(" | ")[0])
            if live.get("Status") == "Valid" and lv:
                st, days = base_status(lv, warn_days)
                if vu and lv > vu:
                    st = f"Renewed (was {r.get('Valid till')})" if st == "Valid" else st
                    log("GreenPro", r["Product / range"], live.get("Certificate ID", ""), r.get("Valid till", ""), live.get("Valid till", ""), "Renewed")
            elif live.get("Status") == "Check manually":
                st = "Recheck manually (several matches)"
            elif live.get("Status") in ("Not listed", "Expired"):
                st = "Expired - not renewed" if vu else "Not found on GreenPro"
        out.append({"Product / range": r["Product / range"], "Manufacturer": r.get("Manufacturer", ""), "Valid till (lead)": r.get("Valid till", ""),
                    "Status": st, "Days to expiry": days, "GreenPro match": live.get("Match", ""), "Certificate ID": live.get("Certificate ID", ""),
                    "Valid till (live)": live.get("Valid till", ""), "Detail page": live.get("Detail page", ""), "Last checked": TODAY.isoformat()})
    write_csv(GP_OUT, list(out[0].keys()), out)
    print(f"GreenPro leads: {len(out)} checked -> {os.path.relpath(GP_OUT, ROOT)}")


# ── 3. project registers ─────────────────────────────────────────────────────
def pick(cols, *names):
    low = {c.lower(): c for c in cols}
    for n in names:
        for lc, c in low.items():
            if n in lc:
                return c
    return None


def check_register(path, warn_days, offline):
    cols, rows = read_csv(path)
    if not rows:
        print("Empty or missing register:", path)
        return
    c_prod = pick(cols, "product", "material")
    c_man = pick(cols, "manufacturer")
    c_lab = pick(cols, "label", "disclosure type", "eco-label", "certificate type")
    c_no = pick(cols, "certificate no", "epd / hpd", "epd number", "cert. no", "certificate id")
    c_val = pick(cols, "valid till", "valid until", "validity")
    c_inv = pick(cols, "invoice date", "purchase date")
    if not c_val:
        print("No 'Valid till' / 'Valid until' column in", path)
        return
    shutil.copy(path, path + ".bak")
    cache = None
    for r in rows:
        vu = parse_date(r.get(c_val))
        inv = parse_date(r.get(c_inv)) if c_inv else None
        st, days = base_status(vu, warn_days, inv)
        label = (r.get(c_lab) or "").lower() if c_lab else ""
        ref = (r.get(c_no) or "") if c_no else ""
        note = ""
        if st not in ("Valid", "Expired now, valid on invoice date") and not offline:
            if "epd-ies" in ref.lower() or "s-p-" in ref.lower() or "environdec" in ref.lower():
                d = environdec_page(ref)
                time.sleep(1.0)
                if d and d.get("found"):
                    nv = parse_date(d["valid_until"])
                    if nv and (vu is None or nv > vu):
                        log("EPD-IES", r.get(c_prod, ""), d["number"], r.get(c_val, ""), d["valid_until"], "Renewed")
                        r[c_val] = d["valid_until"]
                        note = f"Renewed on registry (was {vu})"
                        st, days = base_status(nv, warn_days, inv)
                    else:
                        note = f"Registry: {d['status']} until {d['valid_until']}"
                else:
                    note = "Not found on environdec.com"
            elif "greenpro" in label or ref.upper().startswith("GP"):
                import greenpro_check as g
                cache = cache or g.load_cache()
                live = greenpro_lookup(r.get(c_prod, ""), r.get(c_man, "") if c_man else "", cache)
                g.save_cache(cache)
                ids = live.get("Certificate ID", "").split(" | ")
                vals = live.get("Valid till", "").split(" | ")
                lv = None
                for i, v in zip(ids, vals):
                    if not ref or i.strip().upper() == ref.strip().upper():
                        lv = parse_date(v)
                        break
                if lv and (vu is None or lv > vu):
                    log("GreenPro", r.get(c_prod, ""), ref or live.get("Certificate ID", ""), r.get(c_val, ""), lv.isoformat(), "Renewed")
                    r[c_val] = lv.isoformat()
                    note = f"Renewed on ciigreenpro.com (was {vu})"
                    st, days = base_status(lv, warn_days, inv)
                else:
                    note = f"ciigreenpro.com: {live.get('Status', '')} {live.get('Valid till', '')}".strip()
            else:
                url = next((u for k, u in MANUAL.items() if k in label or k in ref.lower()), "the issuing registry")
                note = f"Recheck manually at {url}"
                st = st + " - recheck manually"
        r.update({"Status (expiry watch)": st, "Days to expiry": days, "Last checked": TODAY.isoformat(), "Recheck note": note})
    extra = [c for c in ("Status (expiry watch)", "Days to expiry", "Last checked", "Recheck note") if c not in cols]
    write_csv(path, cols + extra, rows)
    bad = [r for r in rows if r["Status (expiry watch)"].startswith(("Expired -", "Expired", "Expiring", "Validity"))
           and not r["Status (expiry watch)"].startswith("Expired now, valid")]
    print(f"{os.path.basename(path)}: {len(rows)} rows, {len(bad)} need action (backup: {os.path.basename(path)}.bak)")
    for r in bad:
        print("   ", r["Status (expiry watch)"], "|", r.get(c_prod, ""), "|", r.get(c_val, ""), "|", r["Recheck note"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--register", action="append", default=[], help="project register CSV to check (repeatable)")
    ap.add_argument("--warn-days", type=int, default=90)
    ap.add_argument("--offline", action="store_true", help="status only, no website rechecks")
    ap.add_argument("--skip-library", action="store_true", help="only check the --register files")
    a = ap.parse_args()
    if not a.skip_library:
        check_epd_list(a.warn_days, a.offline)
        check_greenpro_leads(a.warn_days, a.offline)
    for p in a.register:
        check_register(p, a.warn_days, a.offline)
    flush_log()
    print(f"Log: {os.path.relpath(LOG, ROOT)} ({len(_log)} new entries)")


if __name__ == "__main__":
    main()
