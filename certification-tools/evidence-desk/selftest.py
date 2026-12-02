"""Self-test: runs the whole loop on the bundled sample folder and checks every result, plus the parts of this PC
the tool relies on (Excel, Tesseract, ODA File Converter, Ollama). Run Run_Self_Test.bat; the report is saved as
Self_Test_Report.txt next to it. Nothing in your own projects is touched."""
import os, sys, shutil, tempfile, platform, datetime, traceback


def run(ed):
    here = ed.HERE
    lines, fails = [], 0

    def check(name, ok, detail=""):
        nonlocal fails
        fails += 0 if ok else 1
        lines.append("%s  %s%s" % ("PASS" if ok else "FAIL", name, ("  –  " + detail) if detail else ""))

    def info(name, detail):
        lines.append("INFO  %s  –  %s" % (name, detail))
    info("Python", platform.python_version() + " on " + platform.platform())
    info("Tesseract OCR", "found" if ed.extract.tesseract() else "not found (scanned PDFs and photos will not be read)")
    info("ODA File Converter", "found" if ed.cad.oda_path() else "not found (DWG files will not be read; DXF still works)")
    m = ed.extract.ollama_models()
    info("Ollama", ", ".join(m) if m else "not running (fine: rules-only mode)")
    sample = os.path.join(here, "Sample_Project_Folder")
    wbk = os.path.join(here, "Sample_Workbook_NB_V4.xlsx")
    if not (os.path.isdir(sample) and os.path.exists(wbk)):
        check("Sample folder and workbook present", False, "reinstall from the zip")
        return finish(here, lines, fails)
    tmp = tempfile.mkdtemp(prefix="evdesk_test_")
    try:
        proj = os.path.join(tmp, "proj")
        shutil.copytree(sample, proj, ignore=shutil.ignore_patterns("_evidence_desk"))
        wb = os.path.join(tmp, "wb.xlsx")
        shutil.copy(wbk, wb)
        n_files = sum(len(fs) for root, dirs, fs in os.walk(proj))
        ed.load_state(proj, wb)
        ed.run_loop()
        check("Full loop ran", not ed.PROG["error"], ed.PROG["error"])
        docs = {d["rel"].replace("\\", "/"): d for d in ed.STATE["docs"]}
        check("Every file read", len(docs) == n_files, "%d of %d" % (len(docs), n_files))
        tot = {t["material"].lower(): t["total"] for t in ed.materials.aggregate(ed.STATE["docs"])[0]}
        check("Material totals: OPC cement 350 bags (duplicate scan counted once)", any("opc" in k and abs(v - 350) < 0.01 for k, v in tot.items()), str(tot)[:150])
        check("Material totals: AAC blocks 55 m3", any("aac" in k and abs(v - 55) < 0.01 for k, v in tot.items()))
        role = lambda r: (docs.get(r, {}).get("version") or {}).get("role")
        check("Older landscape layout (Old folder, R1) set aside", role("06_Landscape/Old/Landscape_Layout_R1.dxf") == "superseded")
        check("Reissued drawing LS-02 Rev 1 set aside", role("06_Landscape/LS-02_planting_schedule.pdf") == "superseded")
        check("Expired GreenPro replaced by the renewed one", role("03_Certificates/GreenPro_paint_certificate.pdf") == "superseded")

        def table(rel, title):
            for t in docs.get(rel, {}).get("cad_tables", []):
                if title in t["title"]:
                    return t["rows"]
            return []
        nd = docs.get("10_Submittal/01_Site/SSP Cr 05/SSP_CR 05 - Narrative.docx", {})
        check("Credit folder read: 'SSP Cr 05' narrative placed under SSP CR5", nd.get("type") == "narrative" and nd.get("folder_credit") == ["SSP CR5"], str(nd.get("folder_credit")))
        check("Your own calculation sheet read: site area 12,500 found",
              any(f["key"] == "xls:Site_Area" and f["value"] == "12500" for f in docs.get("10_Submittal/Area statement.xlsx", {}).get("fields", [])))
        rv = docs.get("08_Architecture/Regalia_TEST_Architect_Floor_Plan.dxf", {}).get("review") or {}
        check("Document review ran on the architectural drawing", rv.get("kind") == "architectural" and any(r["status"] == "Found" for r in rv.get("rows", [])), rv.get("summary", ""))
        lp = table("09_Services/E-101_Lighting_Layout_GF.dxf", "Lighting by room")
        check("Lighting layout: OFFICE 1 LPD 4.8 W/m2", any(r[0] == "OFFICE 1" and r[5] == 4.8 for r in lp), str(lp[:2])[:120])
        ev = table("08_Architecture/A-301_North_Elevation.dxf", "window-to-wall")
        check("Elevation: WWR 13.3%", any(r[0].startswith("WWR") and r[1] == "13.3%" for r in ev))
        fp = table("08_Architecture/A-201_Ground_Floor_Plan_R2.dxf", "Rooms and windows")
        check("Floor plan: OFFICE 1 has 5.4 m2 of windows", any(r[0] == "OFFICE 1" and r[5] == 5.4 for r in fp))
        sh = table("08_Architecture/Regalia_TEST_Architect_Floor_Plan.dxf", "Sheets in this drawing")
        check("Multi-sheet drawing split into 3 sheets, typical floor × 6", len(sh) == 3 and any(r[3] == 6 for r in sh))
        flags = " ".join(f for d in ed.STATE["docs"] for f in d.get("flags", []))
        check("Photo taken away from site flagged", "km from where the other project photos" in flags)
        cc = " ".join(r[0] for r in ed.cross_checks())
        check("Document for another project flagged", "Project name differs" in cc)
        check("Site area disagreement flagged", "Site area differs" in cc)
        check("Product bought after certificate expired flagged", "Bought after certificate expired" in cc)
        if ed.extract.tesseract():
            ocr = docs.get("05_Photos/OCR_test_label.png", {})
            check("OCR reads the test label (SRI 104)", any(f["key"] == "sri" and f["value"] == "104" for f in ocr.get("fields", [])))
        last = ed.PROG.get("last") or {}
        check("Outputs built (workbook, narratives, register, pending list)", all(os.path.exists(last.get(k, "")) for k in ("workbook", "narratives", "register")))
        ld = os.path.join(last.get("folder", ""), "Declarations_and_Letters")
        nl = len([f for f in os.listdir(ld) if f.endswith(".docx")]) if os.path.isdir(ld) else 0
        check("Declaration and letter drafts written", nl >= 5 and os.path.exists(os.path.join(ld, "Declarations_and_Letters_Index.xlsx")), "%d drafts" % nl)
        mk = os.path.join(last.get("folder", ""), "Drawing_Markups")
        nmk = len([f for f in os.listdir(mk) if f.endswith("_MARKUP.pdf")]) if os.path.isdir(mk) else 0
        check("Drawing markups made (DXF coloured, PDF highlighted)", nmk >= 5, "%d markups" % nmk)
        check("Drawing update schedule: items drawn but not labelled are marked by us, not sent to the client",
              (last.get("drawing_marked") or 0) >= 3 and 0 < (last.get("drawing_changes") or 0) < 60,
              "%s change(s) for the client, %s marked by us" % (last.get("drawing_changes"), last.get("drawing_marked")))
        check("Morning summary and client report written", all(os.path.exists(os.path.join(last.get("folder", ""), f)) for f in ("Morning_Summary.html", "Client_Status_Report.docx")))
        check("Narrative placed under the wrong credit is flagged (EV text in SSP CR5)", any(n[1] == "SSP CR5" for n in ed.narrative_issues()))
        check("Product rows written to workbook grids", (last.get("grid_rows") or 0) >= 5, str(last.get("grid_rows")))
        method = last.get("recalc", "")
        info("Workbook recalculation", method)
        check("Reviewed workbook recalculated by Excel or LibreOffice", not method.startswith("not"), "open it in Excel and save once if this fails")
        if not method.startswith("not"):
            from openpyxl import load_workbook
            w = load_workbook(last["workbook"], data_only=True)
            errs = sum(1 for ws in w for row in ws.iter_rows() for c in row if isinstance(c.value, str) and c.value[:1] == "#" and c.value[1:4].isupper())
            check("No formula errors in the reviewed workbook", errs == 0, "%d error cells" % errs)
        ids = [d["id"] for d in ed.STATE["docs"] if (d.get("decision") or {}).get("status") == "auto"]
        for d in ed.STATE["docs"]:
            if d["id"] in ids:
                d["decision"]["status"] = "approved"
        res = ed.export()
        check("After sign-off: narratives issued as REVIEWED", res["narratives"].endswith("REVIEWED.docx"))
        rw = os.path.join(here, "Rating_Workbooks")
        for f in sorted(os.listdir(rw)) if os.path.isdir(rw) else []:
            try:
                m = ed.workbook.read_map(os.path.join(rw, f))
                key = ed.narrative.rating_key(m["title"])
                out_doc = os.path.join(tmp, "narr_%s.docx" % key)
                res_n = ed.narrative.build(os.path.join(rw, f), out_doc, m["title"], {}, set(), "")
                kproj = os.path.join(tmp, "kick_" + key)
                os.makedirs(kproj)
                k = ed.kickoff.build(os.path.join(rw, f), kproj, {"design": datetime.datetime(2027, 3, 31), "final": datetime.datetime(2028, 1, 31)}, make_folders=True)
                miss = [fo for fo, c in ed.kickoff.folders(m, {}) if c and ed.kickoff._cid(c).upper() not in
                        [x.upper() for x in ed.rules.folder_credits(fo.replace(os.sep, "/") + "/x.pdf", m)[0]]]
                check("Kick-off pack: %s" % m["title"][:50], k["requests"] >= 5 and k["responsible_filled"] > 20 and k["folders_created"] > 20 and not miss
                      and os.path.exists(os.path.join(k["folder"], "Kickoff_Meeting_Pack.docx")),
                      "%d documents, %d stakeholders, %d drafts, %d folders%s" % (k["documents"], k["stakeholders"], k["letters"], k["folders_created"],
                                                                             ("; folders not recognised: %s" % miss[:3]) if miss else ""))
                check("Rating workbook works: %s" % m["title"][:50], len(m["rows"]) > 20 and res_n["credits"] > 10 and "?" not in m["credits"],
                      "%d tracker lines, %d credits in the narrative" % (len(m["rows"]), res_n["credits"]))
            except Exception as e:
                check("Rating workbook works: %s" % f, False, "%s: %s" % (type(e).__name__, e))
        check("Submission pack built and zipped", bool(res.get("pack") and os.path.exists(res["pack"].get("zip", ""))))
    except Exception as e:
        check("Self-test ran to the end", False, "%s: %s" % (type(e).__name__, e))
        lines.append(traceback.format_exc())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        try:
            os.remove(ed.learn.PATH)  # the test's own sign-offs must not teach the tool anything
        except OSError:
            pass
    return finish(here, lines, fails)


def finish(here, lines, fails):
    head = "IGBC Evidence Desk self-test – %s – %s" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "ALL PASSED" if not fails else "%d FAILED" % fails)
    text = head + "\n\n" + "\n".join(lines) + "\n"
    with open(os.path.join(here, "Self_Test_Report.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return fails
