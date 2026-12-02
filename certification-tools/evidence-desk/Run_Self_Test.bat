@echo off
cd /d "%~dp0"
title IGBC Evidence Desk - self-test
echo Running the self-test on the sample folder (1-3 minutes)...
where py >nul 2>nul && (py -3 evidence_desk.py --selftest) || (python evidence_desk.py --selftest)
echo.
echo The report is saved as Self_Test_Report.txt in this folder.
pause
