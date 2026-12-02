"""Product rows into the workbook grids.

Grids are found by their header row (column B) on every credit sheet, so the same code works for all six
workbooks: plumbing fixtures, low-VOC products, eco-labelled products, refrigerant equipment, SRI finishes
and material / BOQ lines. Rows are added below what is already there, never over it, and a product already
in the grid is not added again. Every written row carries a cell comment naming the source file (and
'pending senior review' when the file was matched automatically). Drop-down cells only take an allowed entry.
"""
import re, difflib
from openpyxl.comments import Comment

FIX_CATS = [("WC - full flush", ["full flush", "wc full", "4.5 lpf full", "full"]), ("WC - half flush", ["half flush", "half"]),
            ("Urinal", ["urinal"]), ("Health faucet", ["health faucet", "jet spray"]), ("Showerhead / hand-held spray", ["shower", "hand shower"]),
            ("Kitchen sink", ["sink", "kitchen"]), ("Faucet / tap", ["faucet", "tap", "basin mixer", "pillar cock", "bib"])]
VOC_TYPES = [("primer", ["primer"]), ("anti-corrosive", ["anti-corrosive", "anticorrosive", "anti-rust", "metallic"]), ("adhesive", ["adhesive", "glue"]),
             ("sealant", ["sealant", "silicone"]), ("wood", ["wood", "varnish", "lacquer"]), ("flat", ["flat", "matt", "mat", "emulsion"]),
             ("non-flat", ["non-flat", "gloss", "satin", "enamel"]), ("floor", ["floor", "epoxy"]), ("waterproofing", ["waterproof"])]


def _cell_text(v):
    return "" if v is None else str(v).strip()


def find_grids(wb, list_options):
    """[{kind, ws, header_row, cols{role: col}, first, last, options{col: [..]}}]"""
    out = []
    for ws in wb.worksheets:
        if not ws.protection.sheet:
            continue
        for r in range(1, ws.max_row):
            h = _cell_text(ws.cell(r, 2).value).lower()
            if not h or len(h) > 45 or ws.cell(r + 1, 2).protection.locked is not False:
                continue
            hdr = {c: _cell_text(ws.cell(r, c).value).lower() for c in range(2, 16)}
            joined = " | ".join(hdr.values())

            def col(*words):
                for c, t in hdr.items():
                    if t and any(w in t for w in words):
                        return c
                return None
            kind = None
            if h.startswith("make and model") and "fixture category" in joined:
                kind = "fixture"
            elif "voc" in joined and ("product" in h):
                kind = "voc"
            elif ("refrigerant" in joined) and (h.startswith("equipment") or "hvac" in h):
                kind = "refrigerant"
            elif "sri" in joined and ("hardscape" in h or "roof finish" in h):
                kind = "sri"
            elif h.startswith("product") and ("eco-label" in joined or "certification" in joined):
                kind = "ecolabel"
            elif h.startswith("material") and "quantity" in joined:
                kind = "material"
            if not kind:
                continue
            last = r + 1
            while last + 1 <= ws.max_row and ws.cell(last + 1, 2).protection.locked is False:
                last += 1
            cols = {"name": 2, "cat": col("fixture category", "product type", "material type", "category", "type"), "qty": col("quantity", "number of units"),
                    "flow": col("cutsheet flow"), "press": col("test pressure"), "voc": col("voc"), "refr": col("refrigerant"),
                    "gwp": col("gwp"), "odp": col("odp"), "sri": col("sri"), "area": col("area"), "cert": col("certificate no", "certificate ref"),
                    "label": col("certification", "eco-label"), "unit": col("boq unit", "unit"), "cost": col("material cost", "cost (rs)")}
            cols = {k: v for k, v in cols.items() if v and (k == "name" or v != 2)}
            opts = {c: list_options.get((ws.title, "%s%d" % (ws.cell(r + 1, c).column_letter, r + 1)), []) for c in cols.values()}
            out.append({"kind": kind, "ws": ws, "row": r, "cols": cols, "first": r + 1, "last": last, "options": opts})
    return out


def _pick(value, options):
    if not options:
        return value
    if value in options:
        return value
    low = {o.lower(): o for o in options}
    if value:
        rx = re.compile(r"(?<![\w-])%s(?![\w])" % re.escape(value.lower()))
        hits = [o for o in options if rx.search(o.lower())]
        if hits:
            return min(hits, key=len)
    m = difflib.get_close_matches(value.lower(), list(low), n=1, cutoff=0.55)
    return low[m[0]] if m else None


def _cat(text, table):
    t = text.lower()
    for name, words in table:
        if any(w in t for w in words):
            return name
    return ""


def fixture_rows(text):
    rows = []
    for line in text.splitlines():
        if not re.search(r"lpm|l/min|lpf|litres? per (minute|flush)|liters? per (minute|flush)|l/flush", line, re.I):
            continue
        parts = [p.strip() for p in re.split(r"\s\|\s|\t", line) if p.strip()]
        model = next((p for p in parts if re.search(r"[A-Za-z]", p) and re.search(r"\d", p) and not re.search(r"lpm|lpf|litre|liter|bar", p, re.I)), "")
        desc = parts[0] if parts else line
        press = re.search(r"at\s*(\d(?:\.\d)?)\s*bar", line, re.I)
        qty = re.search(r"(\d+)\s*(?:nos|no\.|pcs)\b", line, re.I)
        dual = re.search(r"(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)\s*(?:litres?|liters?|l)\s*(?:per\s*)?flush", line, re.I)
        name = (desc + (" – " + model if model and model not in desc else ""))[:80]
        if dual:
            rows.append({"name": name, "cat": "WC - full flush", "flow": float(dual.group(1)), "press": float(press.group(1)) if press else None, "qty": int(qty.group(1)) if qty else None, "quote": line.strip()[:150]})
            rows.append({"name": name, "cat": "WC - half flush", "flow": float(dual.group(2)), "press": float(press.group(1)) if press else None, "qty": int(qty.group(1)) if qty else None, "quote": line.strip()[:150]})
            continue
        m = re.search(r"(\d+(?:\.\d+)?)\s*(?:lpm|l/min|lpf|litres? per (?:minute|flush)|liters? per (?:minute|flush)|l/flush)", line, re.I)
        if m:
            rows.append({"name": name, "cat": _cat(desc + " " + line, FIX_CATS), "flow": float(m.group(1)), "press": float(press.group(1)) if press else None,
                         "qty": int(qty.group(1)) if qty else None, "quote": line.strip()[:150]})
    return rows[:60]


def product_name(text, d):
    who = re.search(r"(?:awarded to|manufactured by|manufacturer|make|brand)\s*[:\-]?\s*(?:m/s\.?\s*)?([A-Z][A-Za-z0-9&.\- ]{2,40}?)(?:\s+for\b|,|\n|$)", text)
    what = re.search(r"(?:\bfor\b|product(?: name)?\s*[:\-]|\bitem\s*[:\-]|sample tested\s*[:\-]|description\s*[:\-])\s*([A-Za-z0-9][A-Za-z0-9 &().,\-/]{3,50})", text, re.I)
    parts = [x.group(1).strip() for x in (who, what) if x]
    if parts:
        return " – ".join(parts)[:80]
    import os
    return " ".join(re.findall(r"[A-Za-z]{3,}", os.path.splitext(os.path.basename(d["rel"]))[0]))[:80]


def fval(d, key):
    return next((f["value"] for f in d.get("fields", []) if f["key"] == key), None)


def rows_for(kind, d, text, mat_totals):
    if kind == "fixture" and d.get("type") in ("fixture", "datasheet"):
        return fixture_rows(text)
    if kind == "voc" and fval(d, "voc"):
        nm = product_name(text, d)
        return [{"name": nm, "cat": _cat(nm + " " + text[:2000], VOC_TYPES), "voc": float(fval(d, "voc")), "quote": "VOC %s g/L" % fval(d, "voc")}]
    if kind == "ecolabel" and d.get("type") == "ecolabel" and fval(d, "cert_no"):
        vu = d.get("valid_until") or ""
        return [{"name": product_name(text, d), "label": "GreenPro" if "greenpro" in text.lower() else "Eco-label",
                 "cert": "%s%s" % (fval(d, "cert_no"), (", valid till " + vu) if vu else ""), "quote": "certificate " + fval(d, "cert_no")}]
    if kind == "refrigerant" and fval(d, "refrigerant"):
        return [{"name": product_name(text, d), "refr": fval(d, "refrigerant"), "gwp": fval(d, "gwp"), "odp": fval(d, "odp"), "quote": "refrigerant " + fval(d, "refrigerant")}]
    if kind == "sri" and fval(d, "sri") and d.get("type") in ("sri", "test_report", "datasheet", "invoice"):
        area = next((it["qty"] for it in d.get("items", []) if it["unit"] == "m2"), None)
        return [{"name": product_name(text, d), "sri": float(fval(d, "sri")), "area": area, "quote": "SRI %s" % fval(d, "sri"), "merge": "sri:%s" % fval(d, "sri")}]
    return []


def fill(wb, docs, get_text, list_options, mat_totals, log):
    grids = find_grids(wb, list_options)
    use = [d for d in docs if (d.get("decision") or {}).get("status") in ("approved", "auto", "needs_fix") and (d.get("version") or {}).get("role") != "superseded"]
    written = 0
    for g in grids:
        ws, cols = g["ws"], g["cols"]
        existing = {(_cell_text(ws.cell(r, 2).value).lower(), _cell_text(ws.cell(r, cols["cat"]).value).lower() if "cat" in cols else "") for r in range(g["first"], g["last"] + 1) if ws.cell(r, 2).value}
        nxt = next((r for r in range(g["first"], g["last"] + 1) if ws.cell(r, 2).value in (None, "")), None)
        cands = []
        if g["kind"] == "material":
            cands = [({"rel": "material totals from invoices", "decision": {"status": "auto"}}, {"name": t["material"], "qty": t["total"], "unit": t["unit"], "quote": "%s %s from %s" % (t["total"], t["unit"], t["files"][:120])}) for t in mat_totals]
        else:
            for d in use:
                for row in rows_for(g["kind"], d, get_text(d), mat_totals):
                    cands.append((d, row))
        merged, keep = {}, []
        for d, row in cands:  # the test report and the invoice of the same SRI product become one row: name from the report, area from the invoice
            mk = row.get("merge")
            if mk and mk in merged:
                m = merged[mk][1]
                if not m.get("area") and row.get("area"):
                    m["area"] = row["area"]
                if d.get("type") != "invoice" and merged[mk][0].get("type") == "invoice":
                    row["area"] = row.get("area") or m.get("area")
                    merged[mk] = (d, row)
                    keep[[k for k, x in enumerate(keep) if x[1].get("merge") == mk][0]] = (d, row)
                continue
            if mk:
                merged[mk] = (d, row)
            keep.append((d, row))
        cands = keep
        for d, row in cands:
            key = (row["name"].lower(), (row.get("cat") or "").lower())
            if key in existing or nxt is None:
                if nxt is None and key not in existing:
                    log.append(("Skipped", "%s grid" % ws.title, "Grid full; '%s' not added" % row["name"]))
                continue
            vals = {"name": row["name"], "cat": row.get("cat"), "qty": row.get("qty"), "flow": row.get("flow"), "press": row.get("press"),
                    "voc": row.get("voc"), "refr": row.get("refr"), "gwp": row.get("gwp"), "odp": row.get("odp"), "sri": row.get("sri"),
                    "area": row.get("area"), "cert": row.get("cert"), "label": row.get("label"), "unit": row.get("unit")}
            for role, c in cols.items():
                v = vals.get(role)
                if v in (None, ""):
                    continue
                cell = ws.cell(nxt, c)
                if cell.protection.locked is not False or (isinstance(cell.value, str) and cell.value.startswith("=")):
                    continue
                if isinstance(v, str) and g["options"].get(c):
                    pv = _pick(v, g["options"][c])
                    if pv is None:
                        continue
                    v = pv
                try:
                    v = float(v) if role in ("gwp", "odp") else v
                except (TypeError, ValueError):
                    pass
                cell.value = v
            pending = (d.get("decision") or {}).get("status") == "auto"
            ws.cell(nxt, 2).comment = Comment("Evidence Desk: from %s%s\n%s" % (d["rel"], " – pending senior review" if pending else "", row.get("quote", "")[:200]), "Evidence Desk")
            log.append(("Grid", "%s row %d" % (ws.title, nxt), "%s (%s) from %s%s" % (row["name"], g["kind"], d["rel"], " – pending review" if pending else "")))
            existing.add(key)
            written += 1
            nxt = next((r for r in range(nxt + 1, g["last"] + 1) if ws.cell(r, 2).value in (None, "")), None)
    return written
