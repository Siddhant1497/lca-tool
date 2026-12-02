"""Rebuild every IGBC rating: build, fill the worked example, verify against the guide, rebuild with the Verification sheet,
recalculate, write narratives and consultant templates, copy deliverables to out/.

  python3 release.py [rating key ...]      (no keys = all ratings)
"""
import os, sys, subprocess, json, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")
RC = "/root/.claude/skills/synced/61f5681e-407a-4ab5-bb13-c683fe3b471e_2aa6caa8-d278-4d79-a09e-4f0d814388b7/xlsx/scripts/recalc.py"
ENV = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())

# key: (folder, build cmd, fill cmd (blank -> sample), sample file, verify spec, narrative content, consultant spec, file prefix, template label)
RATINGS = {
    "nb4": ("nbb", ["build_nb.py", "blank.xlsx"], ["test_fill.py", "blank.xlsx", "sample.xlsx", "A"], "sample.xlsx", "verify_spec.py", "nb_narr_content.js", "spec_nb4",
            "IGBC_Green_New_Buildings_V4.0", "IGBC NB V4.0"),
    "homes": ("build", ["build_all.py", "blank.xlsx"], ["test_fill.py"], "filled.xlsx", "verify_spec.py", "narr_content.js", "spec_homes",
              "IGBC_Green_Homes_V3.0", "IGBC Homes V3.0"),
    "nb3": ("nb3b", ["build_nb3.py", "blank.xlsx"], ["test_fill.py", "blank.xlsx", "sample.xlsx"], "sample.xlsx", "verify_spec.py", "nb3_narr_content.js", "spec_nb3",
            "IGBC_Green_New_Buildings_V3.0", "IGBC NB V3.0"),
    "fac": ("facb", ["build_fac.py", "blank.xlsx"], ["test_fill.py", "blank.xlsx", "sample.xlsx"], "sample.xlsx", "verify_spec.py", "fac_narr_content.js", "spec_fac",
            "IGBC_Green_Factory_Building_V2.0", "IGBC Factory V2.0"),
    "wh": ("whb", ["build_wh.py", "blank.xlsx"], ["test_fill.py", "blank.xlsx", "sample.xlsx"], "sample.xlsx", "verify_spec.py", "wh_narr_content.js", "spec_wh",
           "IGBC_Green_Logistics_Parks_Warehouses_V1.0", "IGBC LPW V1.0"),
    "svc": ("svb", ["build_svc.py", "blank.xlsx"], ["test_fill.py", "blank.xlsx", "sample.xlsx"], "sample.xlsx", "verify_spec.py", "svc_narr_content.js", "spec_svc",
            "IGBC_Green_Service_Buildings_Pilot", "IGBC Service Buildings Pilot"),
}


def run(cmd, cwd):
    r = subprocess.run([sys.executable] + cmd if cmd[0].endswith(".py") else cmd, cwd=cwd, capture_output=True, text=True, env=ENV)
    if r.returncode != 0:
        raise SystemExit("FAILED %s in %s\n%s\n%s" % (cmd, cwd, r.stdout[-2000:], r.stderr[-3000:]))
    return r.stdout


def release(key):
    folder, build, fill, sample, spec, content, cspec, prefix, label = RATINGS[key]
    d = os.path.join(ROOT, folder)
    print("==", key)
    run(build, d)
    run(fill, d)
    shutil.rmtree(os.path.join(d, "_verify"), ignore_errors=True)
    print(run([os.path.join(ROOT, "shared", "verify.py"), sample, spec, "verify_results.json"], d).strip().splitlines()[0])
    run(build, d)
    run(fill, d)
    for f in ("blank.xlsx", sample):
        out = run([RC, f, "300"], d)
        j = json.loads(out[out.index("{"):])
        print("  %s: %s, %s formulas, %s errors" % (f, j.get("status"), j.get("total_formulas"), j.get("total_errors")))
        if j.get("total_errors"):
            print("  ERRORS:", j.get("error_summary"))
    run(["node", "build_docx.js", os.path.join(OUT, prefix + "_Narrative_Templates.docx")], d)
    msg = run([os.path.join(ROOT, "shared", "merge_narratives.py"), os.path.join(d, sample), os.path.join(OUT, prefix + "_Narratives_FILLED_from_SAMPLE.docx"), d, content], ROOT)
    print("  " + " | ".join(l for l in msg.splitlines() if l.startswith(("Figures", "Not yet"))))
    shutil.copy(os.path.join(d, "blank.xlsx"), os.path.join(OUT, prefix + "_Calculation_Workbook.xlsx"))
    shutil.copy(os.path.join(d, sample), os.path.join(OUT, prefix + "_Worked_Example_SAMPLE_DATA.xlsx"))
    tdir = os.path.join(ROOT, "templates", prefix.replace("IGBC_Green_", ""))
    shutil.rmtree(tdir, ignore_errors=True)
    run([os.path.join(ROOT, "shared", "consultant.py"), "make", os.path.join(d, "blank.xlsx"), cspec, tdir, label], ROOT)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k in (sys.argv[1:] or list(RATINGS)):
        release(k)
    run([os.path.join(ROOT, "shared", "portfolio.py"), os.path.join(ROOT, "templates", "IGBC_Portfolio_Tracker_TEMPLATE.xlsx")], ROOT)
    print("done")
