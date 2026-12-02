"""Narrative Drafts sheet: every narrative bullet rebuilt live from workbook values (same source as the Word templates)."""
import json, math, re, subprocess, os
from common import *
import lib
from lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
TOK = re.compile(r"\{\{([A-Za-z0-9_]+)\|([^}]*)\}\}|\[\[(.+?)\]\]")


def load_sections(js="nb_narr_content.js"):
    out = subprocess.run(["node", "-e", "console.log(JSON.stringify(require('./%s').SECTIONS))" % js], cwd=HERE, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def _lit(s):
    """Excel string literal(s), split under the 255-character limit."""
    s = s.replace('"', '""')
    parts = [s[i:i + 240] for i in range(0, len(s), 240)] or [""]
    return "&".join('"%s"' % p for p in parts)


def to_formula(text):
    pieces, last = [], 0
    for m in TOK.finditer(text):
        if m.start() > last:
            pieces.append(_lit(text[last:m.start()]))
        name, fmt, manual = m.group(1), m.group(2), m.group(3)
        if name:
            ph = _lit("[" + name + "]")
            if fmt == "@":
                pieces.append('IFERROR(IF(%s&""="",%s,%s&""),%s)' % (name, ph, name, ph))
            else:
                pieces.append('IFERROR(IF(%s&""="",%s,TEXT(%s,"%s")),%s)' % (name, ph, name, fmt, ph))
        else:
            pieces.append(_lit("[" + manual + "]"))
        last = m.end()
    if last < len(text):
        pieces.append(_lit(text[last:]))
    return "=" + "&".join(pieces)


def narrative_drafts():
    sh = S("Narrative Drafts", tab="7030A0", widths={"A": 2, "B": 14, "C": 150}, standard=False)
    sh.span_end = "C"
    sh.cpl = 165
    sh.head("Narrative Drafts – first-submission narratives built live from this workbook",
            "Each line rebuilds itself from the calculation tabs. Values in [Name] brackets are still empty in the workbook; text in [brackets] is for the project team to type "
            "(drawing numbers, dates, products). Copy into the IGBC submission only after the project lead confirms every figure. The Word version is produced by the merge script.")
    sections = load_sections()
    for S_ in sections:
        sh.section(S_["title"])
        for c in S_["credits"]:
            r = sh.r
            sh.cell("B%d" % r, c["id"], "hdr")
            tgt = '' if c["id"] == "Project" else '&"   |   Target: "&IFERROR(INDEX(SC_TARGET,MATCH("%s",SC_ID,0)),"")' % c["id"]
            sh.cell("C%d" % r, '="%s%s"%s' % (c["name"].replace('"', '""'), (" (" + c["pts"] + ")") if c["pts"] else "", tgt), "hdr")
            sh.r += 1
            lines = [("Intent", c["intent"])] + [("Approach", a) for a in c["approach"]] + [("Evidence", e) for e in c["evidence"]] + [("Result", c["result"])]
            for lab, t in lines:
                r = sh.r
                sh.cell("B%d" % r, lab, border=True, italic=True)
                sh.cell("C%d" % r, to_formula(t), "calc")
                plain = TOK.sub("xxxxxxxxxx", t)
                sh.ws.row_dimensions[r].height = 15.5 * max(1, math.ceil(len(plain) / 150))
                sh.r += 1
            sh.r += 1
    sh.freeze("A4")
    return sh
