"""Recalculate many workbooks in one LibreOffice session (much faster than one start-up per file).

  python3 batchcalc.py file1.xlsx file2.xlsx ...
"""
import os, sys, subprocess, tempfile, time
from pathlib import Path

SK = "/root/.claude/skills/synced/61f5681e-407a-4ab5-bb13-c683fe3b471e_2aa6caa8-d278-4d79-a09e-4f0d814388b7/xlsx/scripts"
sys.path.insert(0, SK)
from recalc import setup_libreoffice_macro  # noqa: E402
from office.soffice import get_soffice_env  # noqa: E402

MACRO = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE script:module PUBLIC "-//OpenOffice.org//DTD OfficeDocument 1.0//EN" "module.dtd">
<script:module xmlns:script="http://openoffice.org/2000/script" script:name="Module1" script:language="StarBasic">
    Sub RecalculateAndSave()
      ThisComponent.calculateAll()
      ThisComponent.store()
      ThisComponent.close(True)
    End Sub
    Sub RecalcList()
      Dim args(0) As New com.sun.star.beans.PropertyValue
      args(0).Name = "Hidden"
      args(0).Value = True
      Dim n As Integer
      n = FreeFile
      Open "%s" For Input As #n
      Do While Not EOF(n)
        Line Input #n, f
        If Len(f) > 0 Then
          doc = StarDesktop.loadComponentFromURL(ConvertToURL(f), "_blank", 0, args())
          doc.calculateAll()
          doc.store()
          doc.close(True)
        End If
      Loop
      Close #n
    End Sub
</script:module>"""


def batch_recalc(files, timeout=3600):
    files = [os.path.abspath(f) for f in files]
    with tempfile.TemporaryDirectory(prefix="batchcalc-") as tmp:
        prof = Path(tmp) / "profile"
        url, err = setup_libreoffice_macro(prof, timeout=60)
        if err:
            raise RuntimeError(err)
        lst = Path(tmp) / "files.txt"
        lst.write_text("\n".join(files) + "\n")
        (prof / "user" / "basic" / "Standard" / "Module1.xba").write_text(MACRO % lst)
        before = {f: os.stat(f).st_mtime_ns for f in files}
        t0 = time.time()
        subprocess.run(["timeout", str(timeout), "soffice", "--headless", "--norestore", "-env:UserInstallation=%s" % url,
                        "vnd.sun.star.script:Standard.Module1.RecalcList?language=Basic&location=application"],
                       capture_output=True, text=True, env=get_soffice_env())
        stale = [f for f in files if os.stat(f).st_mtime_ns == before[f]]
        if stale:
            raise RuntimeError("Not recalculated: %s" % ", ".join(os.path.basename(s) for s in stale[:5]))
        return time.time() - t0


if __name__ == "__main__":
    print("seconds:", round(batch_recalc(sys.argv[1:]), 1))
