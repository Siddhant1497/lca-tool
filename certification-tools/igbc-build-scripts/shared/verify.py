"""Verification suite: checks the workbook's points logic against values typed from the IGBC guide.

  python3 verify.py <sample workbook.xlsx> <spec module> <results.json> [work folder]

The spec module defines CASES = [(credit, test, source, glob, sets, expect), ...]
  glob   : project-level overrides that define the scenario (e.g. {"Is_Tenant": 1})
  sets   : named cells forced to a test value (the metric that feeds the ladder)
  expect : named cells and the value the guide says they must show
Expected values are typed from the guide, never read from the workbook, so a wrong Guideline Values
entry or a wrong formula shows up as a failure. Cases run in batches (one case per credit per batch),
each batch on a fresh copy of the sample; all batches are recalculated in one LibreOffice session.
"""
import sys, os, re, json, importlib, datetime
from openpyxl import load_workbook

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def addr(wb, name):
    dn = wb.defined_names.get(name)
    if dn is None:
        raise KeyError("Name not found: " + name)
    m = re.match(r"^'?(.*?)'?!\$?([A-Z]+)\$?(\d+)$", dn.attr_text)
    if not m:
        raise KeyError("Name is not a single cell: " + name)
    return m.group(1), "%s%s" % (m.group(2), m.group(3))


def same(a, b):
    if isinstance(b, (int, float)) and not isinstance(b, bool):
        return isinstance(a, (int, float)) and abs(a - b) <= 1e-6 * max(1.0, abs(b))
    return str(a) == str(b)


def batches(cases):
    """Pack cases into recalculation batches. Cases with no forced value run together in one batch; otherwise a case joins
    a batch only when it shares the scenario and none of its forced or checked names is forced by another case in it."""
    out = []
    base = [i for i, c in enumerate(cases) if not c[4] and not c[3]]
    if base:
        out.append(base)
    groups = {}
    for i, c in enumerate(cases):
        if i not in base:
            groups.setdefault(json.dumps(c[3], sort_keys=True), []).append(i)
    for idx in groups.values():
        rounds = []
        for i in idx:
            sets, chk = set(cases[i][4]), set(cases[i][5])
            for rd in rounds:
                if not (sets & (rd["sets"] | rd["chk"])) and not (chk & rd["sets"]) and cases[i][0] not in rd["credits"]:
                    rd["ids"].append(i); rd["sets"] |= sets; rd["chk"] |= chk; rd["credits"].add(cases[i][0])
                    break
            else:
                rounds.append(dict(ids=[i], sets=set(sets), chk=set(chk), credits={cases[i][0]}))
        out.extend(rd["ids"] for rd in rounds)
    return out


def run(sample, cases, work):
    from batchcalc import batch_recalc
    os.makedirs(work, exist_ok=True)
    results = [None] * len(cases)
    plan = batches(cases)
    files = []
    for n, idx in enumerate(plan):
        wb = load_workbook(sample)
        for i in idx:
            for nm, v in list(cases[i][3].items()) + list(cases[i][4].items()):
                sh, a = addr(wb, nm)
                wb[sh][a].value = v
        f = os.path.join(work, "vb%d.xlsx" % n)
        wb.save(f)
        files.append(f)
    batch_recalc(files)
    for f, idx in zip(files, plan):
        wv = load_workbook(f, data_only=True)
        for i in idx:
            got = {}
            ok = True
            for nm, exp in cases[i][5].items():
                sh, a = addr(wv, nm)
                v = wv[sh][a].value
                got[nm] = v
                ok = ok and same(v, exp)
            results[i] = dict(credit=cases[i][0], test=cases[i][1], source=cases[i][2], scenario=cases[i][3], inputs=cases[i][4],
                              expected=cases[i][5], actual=got, passed=bool(ok))
        os.remove(f)
    return results


if __name__ == "__main__":
    sample, spec, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    work = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.abspath(outp)), "_verify")
    sys.path.insert(0, os.path.dirname(os.path.abspath(spec)))
    mod = importlib.import_module(os.path.splitext(os.path.basename(spec))[0])
    res = run(sample, mod.CASES, work)
    data = dict(date=datetime.date.today().strftime("%d %b %Y"), rating=mod.RATING, results=res)
    json.dump(data, open(outp, "w"), indent=1, default=str)
    bad = [r for r in res if not r["passed"]]
    print("tests:", len(res), "passed:", len(res) - len(bad), "failed:", len(bad))
    for r in bad:
        print("FAIL", r["credit"], "|", r["test"], "| expected", r["expected"], "| got", r["actual"])
