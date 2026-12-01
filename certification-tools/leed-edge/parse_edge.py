"""Extract EDGE v3 measures (code, name, intention, design-stage and post-construction documents) from the
official EDGE User Guide Parts 3, 4 and 5 (Rev 1) text, into edge_measures.json."""
import re, sys, json
HEAD = re.compile(r"^\s*((EEM|WEM|MEM)\d{2})\s*[–\-]?\s*(.+?)\s*$")
NOISE = re.compile(r"©\s*International Finance|Official Document|EDGE Part \d|^\s*\d+\s*$")
def clean(lines):
    return [l.rstrip() for l in lines if not NOISE.search(l)]
def bullets(block):
    out, cur = [], None
    for l in block:
        s = l.strip()
        if not s:
            continue
        if s.startswith(("▪", "•", "-", "o ")) or re.match(r"^[a-z]\.\s", s):
            if cur: out.append(cur)
            cur = re.sub(r"^(▪|•|-|o |[a-z]\.)\s*", "", s)
        elif cur is not None:
            cur += " " + s
    if cur: out.append(cur)
    return [re.sub(r"\s+", " ", b).strip().rstrip(";").removesuffix(" and").removesuffix(" or").strip() for b in out if len(b) > 8]
res = []
for path, cat in ((sys.argv[1], "Energy"), (sys.argv[2], "Water"), (sys.argv[3], "Materials")):
    L = clean(open(path, encoding="utf-8").read().splitlines())
    idx = [(i, HEAD.match(l)) for i, l in enumerate(L) if HEAD.match(l) and "...." not in l and len(l.strip()) < 90 and HEAD.match(l).group(3)[:1].isupper()]
    seen = {}
    for i, m in idx:   # keep the last heading of each code (the section, not the table of contents)
        seen[m.group(1)] = (i, m.group(3).strip(" –-"))
    order = sorted(seen.items(), key=lambda x: x[1][0])
    for k, (code, (start, name)) in enumerate(order):
        end = order[k + 1][1][0] if k + 1 < len(order) else len(L)
        sec = L[start:end]
        def find(pat, frm=0):
            for j in range(frm, len(sec)):
                if re.search(pat, sec[j], re.I): return j
            return None
        it = find(r"^\s*Intention\s*$")
        intent = ""
        if it is not None:
            para = []
            for l in sec[it + 1:]:
                if not l.strip():
                    if para: break
                    continue
                para.append(l.strip())
            intent = " ".join(para)
            intent = " ".join(re.split(r"(?<=[.])\s", intent)[:2])[:400]
        cg = find(r"^\s*Compliance Guidance")
        design, post = [], []
        if cg is not None:
            d0 = find(r"^\s*(Preliminary|Design) Stage Certification", cg)
            p0 = find(r"^\s*Post[\s-]*Construction Stage Certification", cg)
            e0 = find(r"^\s*Existing Building", cg)
            if d0 is not None:
                blk = sec[d0 + 1:(p0 if p0 else (e0 or len(sec)))]
                design = bullets(blk) or [" ".join(x.strip() for x in blk if x.strip())[:200]]
            if p0 is not None:
                blk = sec[p0 + 1:(e0 if e0 and e0 > p0 else len(sec))]
                post = bullets(blk) or [" ".join(x.strip() for x in blk if x.strip())[:200]]
            same = re.search(r"Same as ((EEM|WEM|MEM)\d{2})", " ".join(sec[cg:cg + 4]))
            if same:
                design, post = ["SAME:" + same.group(1)], []
        res.append({"code": code, "name": name, "category": cat, "intent": intent, "design": design[:12], "post": post[:12]})
by = {r["code"]: r for r in res}
for r in res:
    if r["design"][:1] and r["design"][0].startswith("SAME:"):
        src = by[r["design"][0][5:]]
        r["design"], r["post"] = list(src["design"]), list(src["post"])
        r["note"] = "Compliance guidance same as " + src["code"]
json.dump(res, open(sys.argv[4], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(res), "measures")
for r in res: print(r["code"], r["name"][:45].ljust(46), len(r["design"]), len(r["post"]))
