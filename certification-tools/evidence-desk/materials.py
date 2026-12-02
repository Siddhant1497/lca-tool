"""Material quantities from purchase invoices, challans and delivery notes, added up across files.

Each invoice line with a quantity and unit becomes an item. Items of the same material and unit are grouped
across invoices (fuzzy name match) and totalled. The same invoice found twice (same invoice number and
supplier GSTIN, for example a scan and an e-mailed PDF) is counted once. Superseded and rejected files are
left out. The totals are for checking against the workbook's material sheet; they are not written by themselves.
"""
import re, difflib

UNIT_MAP = [(r"sq\.?\s*m(?:t|tr|eter|etre)?s?|sqm|m2|m²", "m2"), (r"sq\.?\s*ft|sft|square feet", "sq ft"), (r"cu\.?\s*m|cum|m3|m³", "m3"),
            (r"kgs?|kilograms?", "kg"), (r"mt|tonnes?|tons?|metric tons?", "t"), (r"bags?", "bags"), (r"nos?\.?|numbers?|pcs|pieces|units?|ea", "nos"),
            (r"rmt|rm|running metres?|running meters?|r\.m\.?", "rm"), (r"ltrs?|litres?|liters?|l", "L"), (r"sets?", "sets"), (r"rolls?", "rolls"),
            (r"boxes|box", "boxes"), (r"metres?|meters?|mtrs?", "m"), (r"kw|kwp", "kW")]
UNIT_RX = "|".join("(?:%s)" % u for u, _ in UNIT_MAP)
NUM = r"(\d{1,3}(?:,\d{2,3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
QTY_RX = re.compile(NUM + r"\s*(" + UNIT_RX + r")\b", re.I)
LABEL_ITEM = re.compile(r"^\s*(?:item|description|material|product|particulars)\s*[:\-]\s*(.+)$", re.I)
LABEL_QTY = re.compile(r"^\s*(?:qty|quantity|quantity supplied)\s*[:\-]\s*" + NUM + r"\s*(" + UNIT_RX + r")\b", re.I)
SKIP_LINE = re.compile(r"(total|sub ?total|grand|amount|tax|gst|cgst|sgst|igst|freight|discount|round|balance|rate|price|bank|ifsc|a/c|account)", re.I)
STOP = set("the of and for with in to a an no nos qty pcs size sizes type grade make brand model hsn sac item sl sr".split())


def norm_unit(u):
    u = u.lower().strip()
    for rx, n in UNIT_MAP:
        if re.fullmatch(rx, u, re.I):
            return n
    return u


def key_of(desc):
    w = [x for x in re.findall(r"[a-z][a-z0-9\-]+", desc.lower()) if x not in STOP and not re.fullmatch(r"\d+x\d+", x)]
    return " ".join(w[:8])


def extract_items(text):
    """[{'desc', 'qty', 'unit', 'quote'}] from invoice text."""
    items = []
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    lab_items = [m.group(1).strip() for m in (LABEL_ITEM.match(l) for l in lines) if m]
    lab_qty = [m for m in (LABEL_QTY.match(l) for l in lines) if m]
    if lab_items and len(lab_items) == len(lab_qty):
        for desc, q in zip(lab_items, lab_qty):
            items.append({"desc": desc[:120], "qty": float(q.group(1).replace(",", "")), "unit": norm_unit(q.group(2)), "quote": q.group(0)[:160]})
        return items
    for i, l in enumerate(lines):
        if SKIP_LINE.search(l) or LABEL_QTY.match(l):
            continue
        m = QTY_RX.search(l)
        if not m:
            continue
        desc = l[:m.start()]
        desc = re.sub(r"^\s*\d{1,3}[.)]?\s+", "", desc)              # serial number
        desc = re.sub(r"\b\d{4,8}\b", " ", desc)                      # HSN / SAC codes
        desc = re.sub(r"[|:;,]+", " ", desc).strip()
        if len(re.sub(r"[^A-Za-z]", "", desc)) < 3 and i > 0:
            desc = lines[i - 1]
        if len(re.sub(r"[^A-Za-z]", "", desc)) < 3:
            continue
        try:
            q = float(m.group(1).replace(",", ""))
        except ValueError:
            continue
        if q <= 0:
            continue
        items.append({"desc": " ".join(desc.split())[:120], "qty": q, "unit": norm_unit(m.group(2)), "quote": l[:160]})
    return items[:200]


def aggregate(docs):
    """Returns (totals, lines). Uses approved, auto and needs-fix files that are not superseded; unreviewed
    files are included but marked, so totals show up while the scan runs."""
    seen_inv = {}
    lines = []
    for d in docs:
        if not d.get("items"):
            continue
        dec = d.get("decision") or {}
        if dec.get("status") == "rejected" or (d.get("version") or {}).get("role") == "superseded":
            continue
        inv = next((f["value"] for f in d.get("fields", []) if f["key"] == "invoice_no"), "")
        gst = next((f["value"] for f in d.get("fields", []) if f["key"] == "gstin"), "")
        ident = (inv, gst) if inv else None
        dup_of = seen_inv.get(ident) if ident else None
        if ident and not dup_of:
            seen_inv[ident] = d["rel"]
        status = {"approved": "Approved", "auto": "Auto – pending review", "needs_fix": "Needs fix"}.get(dec.get("status"), "Not reviewed")
        for it in d["items"]:
            lines.append({"file": d["rel"], "invoice": inv, "gstin": gst, "desc": it["desc"], "qty": it["qty"], "unit": it["unit"], "quote": it["quote"],
                          "status": status, "counted": not dup_of, "note": ("Same invoice as %s – not counted again" % dup_of) if dup_of else ""})
    groups = []
    for ln in lines:
        k = key_of(ln["desc"])
        g = next((g for g in groups if g["unit"] == ln["unit"] and (g["key"] == k or difflib.SequenceMatcher(None, g["key"], k).ratio() >= 0.8)), None)
        if g is None:
            g = {"key": k, "material": ln["desc"], "unit": ln["unit"], "total": 0.0, "files": [], "invoices": set(), "pending": False}
            groups.append(g)
        ln["group"] = g["material"]
        if ln["counted"]:
            g["total"] += ln["qty"]
            g["files"].append(ln["file"])
            if ln["invoice"]:
                g["invoices"].add(ln["invoice"])
            if ln["status"] != "Approved":
                g["pending"] = True
    totals = [{"material": g["material"], "unit": g["unit"], "total": round(g["total"], 3), "n_files": len(set(g["files"])),
               "invoices": ", ".join(sorted(g["invoices"])), "files": "; ".join(sorted(set(g["files"]))),
               "status": "Includes files not yet signed off" if g["pending"] else "All sources signed off"} for g in groups]
    totals.sort(key=lambda x: x["material"].lower())
    return totals, lines
