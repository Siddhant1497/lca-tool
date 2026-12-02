"""Build the browser Narrative Builder page from the narrative content files and the two worked examples.

  python3 make_web.py <template.html> <out.html> key=sample.xlsx [key=sample.xlsx ...]
The sample workbooks must already be recalculated (cached values present).
"""
import sys, os, json, subprocess
from openpyxl import load_workbook
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from merge_narratives import fmt, resolve, rng_values, TOK

HERE = os.path.dirname(os.path.abspath(__file__))
RATINGS = {"nb": ("IGBC Green New Buildings V4.0", os.path.join(HERE, "..", "nbb"), "nb_narr_content.js"),
           "homes": ("IGBC Green Homes V3.0", os.path.join(HERE, "..", "build"), "narr_content.js"),
           "nb3": ("IGBC Green New Buildings V3.0", os.path.join(HERE, "..", "nb3b"), "nb3_narr_content.js"),
           "fac": ("IGBC Green Factory Building V2.0", os.path.join(HERE, "..", "facb"), "fac_narr_content.js"),
           "wh": ("IGBC Green Logistics Parks and Warehouses V1.0", os.path.join(HERE, "..", "whb"), "wh_narr_content.js"),
           "svc": ("IGBC Green Service Buildings (Pilot)", os.path.join(HERE, "..", "svb"), "svc_narr_content.js")}


def payload(key, sample):
    title, folder, content = RATINGS[key]
    secs = json.loads(subprocess.run(["node", "-e", "console.log(JSON.stringify(require('./%s').SECTIONS))" % content], cwd=folder,
                                     capture_output=True, text=True, check=True).stdout)
    toks = set()
    for S in secs:
        for c in S["credits"]:
            for t in [c["intent"], c["result"]] + c["approach"] + c["evidence"]:
                toks.update(TOK.findall(t))
    wb = load_workbook(sample, data_only=True)
    values = {"%s|%s" % (n, f): fmt(resolve(wb, n), f) for n, f in toks}
    labels = {}
    ni = wb["Name Index"]
    for r in range(4, ni.max_row + 1):
        if ni["B%d" % r].value:
            labels[ni["B%d" % r].value] = "%s (%s)" % (ni["C%d" % r].value, ni["D%d" % r].value)
    labels = {k: v for k, v in labels.items() if any(k == n for n, _ in toks)}
    ids, tg = rng_values(wb, "SC_ID"), rng_values(wb, "SC_TARGET")
    s = dict(values=values, labels=labels, targets={i: t for i, t in zip(ids, tg) if i}, project=str(resolve(wb, "Proj_Name")), blank=0, total=len(toks),
             totals=dict(pts=resolve(wb, "Total_Points"), level=resolve(wb, "Cert_Level"), mand=resolve(wb, "Mandatory_All"), stage=resolve(wb, "Proj_Stage")))
    return dict(title=title, sections=secs, tokens=sorted(toks), sample=s)


if __name__ == "__main__":
    tpl, out = sys.argv[1:3]
    data = {}
    for arg in sys.argv[3:]:
        k, path = arg.split("=", 1)
        data[k] = payload(k, path)
    html = open(tpl).read().replace("/*DATA*/null", json.dumps(data, ensure_ascii=False, default=str).replace("</", "<\\/"))
    open(out, "w").write(html)
    print("written", out, len(html), "bytes")
