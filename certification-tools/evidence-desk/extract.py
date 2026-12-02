"""Read text out of project documents, on this computer only.

PDF text layer: pdfplumber. Scanned PDFs and images: Tesseract OCR (if installed), pages rendered with pypdfium2.
Word: python-docx. Excel: openpyxl. E-mail (.eml), text and CSV: standard library.
Optional local model through Ollama (http://localhost:11434). Nothing is sent over the internet.
"""
import os, re, json, shutil, email, urllib.request
from email import policy

MAX_CHARS = 60000
OCR_PAGES = 12
SKIP_EXT = {".rvt": "Revit model: export sheets to PDF",
            ".skp": "SketchUp model: export views to PDF", ".zip": "Archive: unzip into the folder", ".rar": "Archive: extract into the folder",
            ".7z": "Archive: extract into the folder", ".msg": "Outlook message: save as PDF or .eml", ".mp4": "Video: not read", ".mov": "Video: not read"}
IMG_EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp"}
READ_EXT = {".pdf", ".docx", ".xlsx", ".xlsm", ".csv", ".txt", ".eml", ".pptx"} | IMG_EXT

_tess = None


def tesseract():
    """Find Tesseract once. Returns the pytesseract module or None."""
    global _tess
    if _tess is not None:
        return _tess or None
    try:
        import pytesseract
        cmd = shutil.which("tesseract")
        for p in (r"C:\Program Files\Tesseract-OCR\tesseract.exe", r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
                  os.path.expandvars(r"%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe")):
            if not cmd and os.path.exists(p):
                cmd = p
        if not cmd:
            _tess = False
            return None
        pytesseract.pytesseract.tesseract_cmd = cmd
        pytesseract.get_tesseract_version()
        _tess = pytesseract
    except Exception:
        _tess = False
    return _tess or None


def ocr_image(img):
    t = tesseract()
    if not t:
        return ""
    try:
        return t.image_to_string(img.convert("L"))
    except Exception:
        return ""


def read_pdf(path):
    notes = []
    text, pages = "", 0
    try:
        # pdfium reads the text layer page by page with little memory, even for heavy vector drawings
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(path)
        pages = len(pdf)
        parts = []
        for i in range(min(pages, 200)):
            pg = pdf[i]
            tp = pg.get_textpage()
            parts.append(tp.get_text_range() or "")
            tp.close()
            pg.close()
            if sum(map(len, parts)) > MAX_CHARS:
                break
        pdf.close()
        text = "\n".join(parts).replace("\r\n", "\n")
    except Exception:
        try:
            import pdfplumber
            with pdfplumber.open(path) as pdf:
                pages = len(pdf.pages)
                parts = []
                for p in pdf.pages[:200]:
                    parts.append(p.extract_text() or "")
                    p.close()
                    if sum(map(len, parts)) > MAX_CHARS:
                        break
                text = "\n".join(parts)
        except Exception as e:
            notes.append("PDF text layer could not be read (%s)" % type(e).__name__)
    if len(text.strip()) < 40 * max(1, min(pages, 5)):
        if tesseract():
            try:
                import pypdfium2 as pdfium
                doc = pdfium.PdfDocument(path)
                parts = []
                for i in range(min(len(doc), OCR_PAGES)):
                    pg = doc[i]
                    w, h = pg.get_size()
                    parts.append(ocr_image(pg.render(scale=min(2.0, 3500.0 / max(w, h, 1))).to_pil()))  # cap large drawing sheets at ~3500 px
                text = (text + "\n" + "\n".join(parts)).strip()
                notes.append("Scanned PDF: OCR on %d of %d page(s)" % (min(len(doc), OCR_PAGES), len(doc)))
            except Exception as e:
                notes.append("OCR failed (%s)" % type(e).__name__)
        else:
            notes.append("Little or no text layer. Install Tesseract OCR to read scans.")
    return text, pages, notes


def read_docx(path):
    import docx
    d = docx.Document(path)
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            parts.append(" | ".join(c.text for c in row.cells))
    return "\n".join(parts)


def read_xlsx(path):
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=True)
    parts, n = [], 0
    for ws in wb.worksheets:
        parts.append("## " + ws.title)
        for row in ws.iter_rows(values_only=True):
            vals = [str(v) for v in row if v not in (None, "")]
            if vals:
                parts.append(" | ".join(vals))
                n += 1
            if n > 3000:
                break
    wb.close()
    return "\n".join(parts)


def read_pptx(path):
    try:
        from pptx import Presentation
    except ImportError:
        return ""
    prs = Presentation(path)
    return "\n".join(sh.text_frame.text for s in prs.slides for sh in s.shapes if sh.has_text_frame)


def read_eml(path):
    with open(path, "rb") as f:
        m = email.message_from_binary_file(f, policy=policy.default)
    body = m.get_body(preferencelist=("plain", "html"))
    txt = body.get_content() if body else ""
    return "From: %s\nTo: %s\nDate: %s\nSubject: %s\n\n%s" % (m["from"], m["to"], m["date"], m["subject"], re.sub(r"<[^>]+>", " ", txt))


def read_any(path):
    """Returns dict(text, pages, notes, kind)."""
    ext = os.path.splitext(path)[1].lower()
    notes, pages, kind = [], 0, "document"
    text = ""
    try:
        if ext == ".pdf":
            text, pages, notes = read_pdf(path)
        elif ext == ".docx":
            text = read_docx(path)
        elif ext in (".xlsx", ".xlsm"):
            text, kind = read_xlsx(path), "spreadsheet"
        elif ext == ".pptx":
            text = read_pptx(path)
            if not text:
                notes.append("Install python-pptx to read PowerPoint files")
        elif ext == ".eml":
            text = read_eml(path)
        elif ext in (".txt", ".csv"):
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                text = f.read(MAX_CHARS)
        elif ext in IMG_EXT:
            kind = "image"
            from PIL import Image
            with Image.open(path) as im:
                if tesseract():
                    text = ocr_image(im)
                else:
                    notes.append("Image: install Tesseract OCR to read any text in it")
    except Exception as e:
        notes.append("Could not read file (%s: %s)" % (type(e).__name__, str(e)[:80]))
    return {"text": (text or "")[:MAX_CHARS], "pages": pages, "notes": notes, "kind": kind}


# ---------- optional local model (Ollama) ----------
OLLAMA = "http://127.0.0.1:11434"


def ollama_models():
    try:
        with urllib.request.urlopen(OLLAMA + "/api/tags", timeout=2) as r:
            return [m["name"] for m in json.loads(r.read())["models"]]
    except Exception:
        return []


def ollama_review(model, text, filename, type_list, rows, timeout=300):
    """Ask the local model for type, tracker lines and values. Every value must quote the document;
    values whose quote is not found in the text are dropped, so the model cannot invent figures."""
    row_lines = "\n".join("%d | %s | %s" % (r["row"], r["tab"], r["doc"][:150]) for r in rows)
    prompt = (
        "You review documents for an IGBC green building submission. Use only what the document says.\n"
        "Document file name: %s\n\nDocument types (pick one id):\n%s\n\n"
        "Document Tracker lines (row | credit tab | document needed):\n%s\n\n"
        "Return JSON only: {\"doc_type\": id, \"rows\": [row numbers this document supports, best first, at most 5],"
        " \"summary\": one sentence on what the document is, \"values\": [{\"field\": short name, \"value\": number or text,"
        " \"unit\": unit, \"quote\": exact words copied from the document that contain the value}]}.\n"
        "Include product make/model, quantities, ratings, certificate numbers, validity dates and test results. "
        "If unsure, leave it out.\n\nDOCUMENT TEXT:\n%s"
    ) % (filename, "\n".join("%s: %s" % (k, v) for k, v in type_list), row_lines, text[:9000])
    body = json.dumps({"model": model, "prompt": prompt, "format": "json", "stream": False,
                       "options": {"temperature": 0, "num_ctx": 8192}}).encode()
    req = urllib.request.Request(OLLAMA + "/api/generate", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        res = json.loads(json.loads(r.read())["response"])
    flat = " ".join(text.split()).lower()
    vals = []
    for v in res.get("values", []) or []:
        q = " ".join(str(v.get("quote", "")).split()).lower()
        if q and q in flat and str(v.get("value", "")).strip():
            vals.append({"key": "llm:" + str(v.get("field", "value"))[:40], "label": str(v.get("field", "value"))[:60],
                         "unit": str(v.get("unit", ""))[:20], "value": str(v.get("value"))[:80], "quote": str(v.get("quote"))[:300], "source": "local model"})
    valid_rows = {r["row"] for r in rows}
    out_rows = [int(x) for x in (res.get("rows") or []) if str(x).isdigit() and int(x) in valid_rows][:5]
    return {"doc_type": res.get("doc_type"), "rows": out_rows, "summary": str(res.get("summary", ""))[:300], "values": vals}


def xls_pairs(path, limit=4000):
    """(sheet, cell, label, value) for every number in a workbook that has a text label to its left on the same row."""
    out = []
    try:
        from openpyxl import load_workbook
        from openpyxl.utils import get_column_letter
        wb = load_workbook(path, read_only=True, data_only=True)
        for ws in wb.worksheets:
            for ri, row in enumerate(ws.iter_rows(values_only=True), 1):
                label = None
                for ci, v in enumerate(row[:40], 1):
                    if isinstance(v, str) and len(v.strip()) >= 4 and re.search(r"[A-Za-z]{3,}", v):
                        label = v.strip()
                    elif isinstance(v, (int, float)) and not isinstance(v, bool) and label:
                        out.append((ws.title, "%s%d" % (get_column_letter(ci), ri), label[:120], float(v)))
                        label = None
                if len(out) >= limit:
                    break
            if len(out) >= limit:
                break
        wb.close()
    except Exception:
        pass
    return out
