#!/usr/bin/env python3
"""Bulk-list every product on the CII GreenPro directory into local_only/greenpro_products.csv.
Step 1 enumerates product ids with many short keyword searches; step 2 reads each detail page.
Resumable (uses local_only/greenpro_cache.json). For individual use; output stays in local_only/ (not committed)."""
import csv, itertools, os, string, sys, time, base64, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import greenpro_check as g

g.PAUSE = 0.4
OUT = os.path.join(g.HERE, "..", "local_only", "greenpro_products.csv")
cache = g.load_cache()
ids = {}
kws = list(string.ascii_lowercase) + list(string.digits)
for i, k in enumerate(kws):
    for r in g.search(k, cache):
        ids[str(r["id"])] = r["value"]
    if i % 40 == 0:
        g.save_cache(cache); print("enumerate", i, len(ids), flush=True)
g.save_cache(cache)
print("ids found", len(ids), flush=True)
import threading
from concurrent.futures import ThreadPoolExecutor
freq = {}
lock = threading.Lock()
def order(pid):
    b64 = base64.b64encode(pid.encode()).decode()
    with lock:
        slugs = sorted(g.SLUGS, key=lambda s: -freq.get(s, 0))
    for s in slugs:
        time.sleep(0.3)
        d = g.parse_detail(g._req(f"{g.BASE}/details/{s}/x/y/{b64}"))
        if d:
            with lock:
                freq[s] = freq.get(s, 0) + 1
            d["url"] = f"{g.BASE}/details/{s}/x/y/{b64}"
            return d
    return None
todo = [p for p in sorted(ids, key=int) if not cache["detail"].get(p)]
done = 0
def work(pid):
    global done
    d = order(pid)
    with lock:
        cache["detail"][pid] = d
        done += 1
        if done % 50 == 0:
            g.save_cache(cache); print("detail", done, "of", len(todo), flush=True)
with ThreadPoolExecutor(4) as ex:
    list(ex.map(work, todo))
g.save_cache(cache)
rows = [dict(id=p, **d) for p, d in cache["detail"].items() if d]
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "certificate_id", "name", "category", "manufacturer", "validity", "url"], extrasaction="ignore")
    w.writeheader(); w.writerows(sorted(rows, key=lambda r: (r["category"], r["manufacturer"], r["name"])))
print("DONE rows", len(rows), "of ids", len(ids), flush=True)
