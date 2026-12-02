"""Fill the IGBC narrative Word file from a completed calculation workbook.

Usage:  python3 merge_narratives.py <filled workbook.xlsx> <output.docx> <builder folder> <content.js>

Steps: recalculate a copy of the workbook (LibreOffice), read every defined name the narratives use,
format it the way the narrative asks, read the credit targets from the Scorecard, then build the Word file.
Credits targeted 'No' are left out. Every workbook figure is highlighted and listed under its credit for
confirmation by the project lead; nothing is treated as final until confirmed.
"""
import sys, os, re, json, shutil, subprocess, tempfile, datetime
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
RECALC = "/root/.claude/skills/synced/61f5681e-407a-4ab5-bb13-c683fe3b471e_2aa6caa8-d278-4d79-a09e-4f0d814388b7/xlsx/scripts/recalc.py"
TOK = re.compile(r"\{\{([A-Za-z0-9_]+)\|([^}]*)\}\}")


def fmt(v, f):
    if v is None or v == "":
        return ""
    if f == "@" or isinstance(v, str):
        return str(v)
    try:
        x = float(v)
    except (TypeError, ValueError):
        return str(v)
    pct = f.endswith("%")
    if pct:
        x *= 100
        f = f[:-1]
    dec = len(f.split(".")[1]) if "." in f else 0
    sep = "," in f
    s = ("{:,.%df}" if sep else "{:.%df}") % dec
    out = s.format(x)
    return out + ("%" if pct else "")


def resolve(wb, name):
    dn = wb.defined_names.get(name)
    if dn is None:
        return None
    m = re.match(r"^'?(.*?)'?!\$?([A-Z]+)\$?(\d+)$", dn.attr_text)
    if not m:
        return None
    return wb[m.group(1)]["%s%s" % (m.group(2), m.group(3))].value


def rng_values(wb, name):
    dn = wb.defined_names.get(name)
    m = re.match(r"^'?(.*?)'?!\$?([A-Z]+)\$?(\d+):\$?([A-Z]+)\$?(\d+)$", dn.attr_text)
    ws = wb[m.group(1)]
    return [ws["%s%d" % (m.group(2), r)].value for r in range(int(m.group(3)), int(m.group(5)) + 1)]


def main(src, out, folder, content):
    folder = os.path.abspath(folder)
    tmp = tempfile.mkdtemp()
    work = os.path.join(tmp, "work.xlsx")
    shutil.copy(src, work)
    res = subprocess.run([sys.executable, RECALC, work, "300"], capture_output=True, text=True)
    info = json.loads(res.stdout[res.stdout.index("{"):]) if "{" in res.stdout else {}
    wb = load_workbook(work, data_only=True)
    secs = json.loads(subprocess.run(["node", "-e", "console.log(JSON.stringify(require('./%s').SECTIONS))" % content], cwd=folder, capture_output=True, text=True, check=True).stdout)
    tokens = set()
    for S in secs:
        for c in S["credits"]:
            for t in [c["intent"], c["result"]] + c["approach"] + c["evidence"]:
                tokens.update(TOK.findall(t))
    values, missing = {}, []
    for name, f in tokens:
        v = resolve(wb, name)
        s = fmt(v, f)
        if s == "":
            missing.append(name)
        values[name] = s
    labels = {}
    if "Name Index" in wb.sheetnames:
        ni = wb["Name Index"]
        for r in range(4, ni.max_row + 1):
            if ni["B%d" % r].value:
                labels[ni["B%d" % r].value] = "%s (%s)" % (ni["C%d" % r].value, ni["D%d" % r].value)
    ids = rng_values(wb, "SC_ID")
    tg = rng_values(wb, "SC_TARGET")
    targets = {i: t for i, t in zip(ids, tg) if i}
    payload = {"labels": labels, "values": values, "targets": targets, "project": str(resolve(wb, "Proj_Name") or "the project"),
               "generated": datetime.date.today().strftime("%d %b %Y")}
    jf = os.path.join(tmp, "values.json")
    json.dump(payload, open(jf, "w"))
    env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
    subprocess.run(["node", "build_docx.js", os.path.abspath(out), jf], cwd=folder, check=True, env=env)
    print("Narratives written to", out)
    print("Workbook recalculation:", info.get("status"), "errors:", info.get("total_errors"))
    print("Figures filled from workbook:", len([k for k in values if values[k]]), "of", len(values))
    if missing:
        print("Not yet filled in the workbook:", ", ".join(sorted(missing)))
    print("Credits left out (target No):", ", ".join(k for k, t in targets.items() if t == "No") or "none")


if __name__ == "__main__":
    main(*sys.argv[1:])
