"""Submission pack: signed-off evidence arranged credit by credit, ready to upload.

Only files you approved (not automatic matches, not older versions, not rejected) go in. For each credit tab:
  * every file copied and renamed  <tab>_<nn>_<document type>_<original name>;
  * one combined PDF: a cover page listing the credits, documents and the figures found with their page numbers,
    then every PDF and photo in order, bookmarked by document. Word and Excel files are copied alongside.
The pack also holds the index (Excel), the narratives and the reviewed workbook, and is zipped for upload.
"""
import os, re, shutil, zipfile, datetime


def _safe(s, n=60):
    return re.sub(r"[^A-Za-z0-9 &()._,\-]+", "_", s).strip()[:n]


def _pages_for(path, needles):
    """{needle: [page numbers]} by searching the PDF text page by page."""
    found = {n: [] for n in needles if n}
    if not found:
        return found
    try:
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(path)
        for i in range(min(len(pdf), 300)):
            pg = pdf[i]
            tp = pg.get_textpage()
            t = " ".join((tp.get_text_range() or "").split()).lower()
            tp.close()
            pg.close()
            for n in found:
                if n.lower() in t:
                    found[n].append(i + 1)
        pdf.close()
    except Exception:
        pass
    return found


def _cover(path, title, credits, rows):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(path, pagesize=A4)
    w, h = A4
    y = h - 60
    c.setFont("Times-Bold", 16)
    c.drawString(50, y, title[:80])
    y -= 22
    c.setFont("Times-Roman", 11)
    for cr in credits:
        c.drawString(50, y, cr[:95])
        y -= 15
    y -= 10
    c.setFont("Times-Bold", 12)
    c.drawString(50, y, "Documents in this file")
    y -= 18
    for no, name, typ, cites in rows:
        if y < 80:
            c.showPage()
            y = h - 60
        c.setFont("Times-Bold", 10.5)
        c.drawString(50, y, ("%02d  %s" % (no, name))[:100])
        y -= 13
        c.setFont("Times-Roman", 10)
        c.drawString(72, y, typ[:90])
        y -= 13
        for ct in cites[:8]:
            c.drawString(72, y, ("• " + ct)[:100])
            y -= 12
        y -= 4
    c.setFont("Times-Italic", 9)
    c.drawString(50, 30, "Prepared with IGBC Evidence Desk on %s from signed-off documents." % datetime.date.today().strftime("%d %b %Y"))
    c.save()


def build(state, out_dir, extras, types):
    from pypdf import PdfWriter, PdfReader
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    pack = os.path.join(out_dir, "Submission_Pack")
    if os.path.isdir(pack):
        shutil.rmtree(pack)
    os.makedirs(pack)
    rows_by = {r["row"]: r for r in state["map"]["rows"]}
    by_tab = {}
    skipped = []
    for d in state["docs"]:
        dec = d.get("decision") or {}
        if dec.get("status") != "approved" or (d.get("version") or {}).get("role") == "superseded":
            if dec.get("status") == "auto":
                skipped.append(d["rel"])
            continue
        for tab in dict.fromkeys(rows_by[r]["tab"] for r in dec.get("rows", []) if r in rows_by):
            by_tab.setdefault(tab, []).append(d)
    index = []
    for tab in state["map"]["tabs"]:
        ds = by_tab.get(tab)
        if not ds:
            continue
        folder = os.path.join(pack, _safe(tab))
        os.makedirs(folder, exist_ok=True)
        writer = PdfWriter()
        cover_rows, merged = [], []
        for n, d in enumerate(ds, 1):
            src = os.path.join(state["folder"], d["rel"])
            typ = types.get((d.get("decision") or {}).get("type") or d.get("type"), "Document")
            short = re.split(r"\s*[/(]", typ)[0].strip()
            name = "%s_%02d_%s_%s" % (_safe(tab, 20), n, _safe(short, 30), _safe(os.path.basename(d["rel"]), 80))
            dst = os.path.join(folder, name)
            try:
                shutil.copy2(src, dst)
            except OSError as e:
                index.append([tab, n, d["rel"], "", typ, "Could not copy (%s)" % e.__class__.__name__, ""])
                continue
            vals = [f for f in (d.get("decision") or {}).get("fields", []) if f.get("accept") or f.get("source") == "drawing"] or d.get("fields", [])[:8]
            cites = []
            if d["ext"] == ".pdf":
                pages = _pages_for(src, [str(f["value"]) for f in vals])
                for f in vals:
                    pg = pages.get(str(f["value"])) or []
                    cites.append("%s: %s %s%s" % (f["label"], f["value"], f.get("unit", ""), (" – page %s" % ", ".join(map(str, pg[:3]))) if pg else ""))
                merged.append((d, src, "pdf"))
            else:
                cites = ["%s: %s %s" % (f["label"], f["value"], f.get("unit", "")) for f in vals]
                if d["ext"] in (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp"):
                    merged.append((d, src, "img"))
            cover_rows.append((n, os.path.basename(d["rel"]), typ + ("" if d["ext"] in (".pdf", ".jpg", ".jpeg", ".png", ".tif", ".tiff") else " – attached separately"), cites))
            index.append([tab, n, d["rel"], os.path.relpath(dst, pack), typ, "; ".join(cites)[:500], (d.get("decision") or {}).get("at", "")])
        cover = os.path.join(folder, "_cover.pdf")
        _cover(cover, "%s – %s" % (state["map"]["title"], tab), state["map"]["credits"].get(tab, []), cover_rows)
        for p in PdfReader(cover).pages:
            writer.add_page(p)
        for d, src, kind in merged:
            start = len(writer.pages)
            try:
                if kind == "pdf":
                    for p in PdfReader(src).pages:
                        writer.add_page(p)
                else:
                    from PIL import Image
                    tmp = os.path.join(folder, "_img.pdf")
                    with Image.open(src) as im:
                        im.convert("RGB").save(tmp, "PDF", resolution=150)
                    for p in PdfReader(tmp).pages:
                        writer.add_page(p)
                    os.remove(tmp)
                writer.add_outline_item(os.path.basename(d["rel"])[:80], start)
            except Exception:
                continue
        with open(os.path.join(folder, "%s_Combined.pdf" % _safe(tab, 30)), "wb") as f:
            writer.write(f)
        os.remove(cover)
    for p in extras:
        if p and os.path.exists(p):
            shutil.copy2(p, pack)
    wb = Workbook()
    ws = wb.active
    ws.title = "Index"
    ws.append(["Credit tab", "No.", "Original file", "File in pack", "Document type", "Figures cited (with PDF page)", "Signed off"])
    for r in index:
        ws.append(r)
    for c in ws[1]:
        c.font = Font(name="Times New Roman", bold=True)
        c.fill = PatternFill("solid", fgColor="DCEFE3")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name="Times New Roman")
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for col, wdt in zip("ABCDEFG", (16, 6, 40, 50, 26, 70, 16)):
        ws.column_dimensions[col].width = wdt
    ws.freeze_panes = "A2"
    if skipped:
        ws2 = wb.create_sheet("Not included yet")
        ws2.append(["Matched automatically, waiting for your sign-off"])
        for s in skipped:
            ws2.append([s])
    wb.save(os.path.join(pack, "00_Index.xlsx"))
    zpath = pack + ".zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(pack):
            for fn in files:
                full = os.path.join(root, fn)
                z.write(full, os.path.relpath(full, out_dir))
    return {"folder": pack, "zip": zpath, "tabs": len([t for t in by_tab]), "files": len(index), "waiting": len(skipped)}
