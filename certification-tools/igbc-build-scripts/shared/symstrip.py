"""Crop strips around > / < symbols in a PDF so underlines (>= / <=) can be checked by eye.
  python3 symstrip.py file.pdf out_prefix page [page ...]"""
import sys, subprocess, re, html
from PIL import Image, ImageDraw
pdf, out, pages = sys.argv[1], sys.argv[2], [int(p) for p in sys.argv[3:]]
DPI = 130
strips = []
for p in pages:
    xml = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), "-bbox", pdf, "-"], capture_output=True, text=True).stdout
    pw = float(re.search(r'<page width="([\d.]+)" height="([\d.]+)"', xml).group(1))
    words = re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', xml)
    ys = sorted({round(float(w[1])) for w in words if re.match(r'^[<>≥≤]', html.unescape(w[4]))})
    if not ys:
        continue
    subprocess.run(["pdftoppm", "-f", str(p), "-l", str(p), "-png", "-r", str(DPI), "-singlefile", pdf, "/tmp/_sym"], check=True)
    im = Image.open("/tmp/_sym.png")
    k = DPI / 72.0
    merged = []
    for y in ys:
        if merged and y - merged[-1][1] < 14:
            merged[-1][1] = y
        else:
            merged.append([y, y])
    for a, b in merged:
        crop = im.crop((0, int((a - 4) * k), im.width, int((b + 14) * k)))
        lab = Image.new("RGB", (im.width, crop.height + 14), "white")
        lab.paste(crop, (0, 14))
        ImageDraw.Draw(lab).text((4, 0), "p%d" % p, fill="red")
        strips.append(lab)
W = max(s.width for s in strips)
n = 0
cur, hh = [], 0
def flush(cur, n):
    H = sum(s.height for s in cur)
    c = Image.new("RGB", (W, H), "white"); y = 0
    for s in cur:
        c.paste(s, (0, y)); y += s.height
    c.save("%s_%d.png" % (out, n))
for s in strips:
    if hh + s.height > 1900 and cur:
        flush(cur, n); n += 1; cur, hh = [], 0
    cur.append(s); hh += s.height
if cur:
    flush(cur, n); n += 1
print(n, "images", len(strips), "strips")
