@echo off
rem Runs the Evidence Desk full loop on one project every night, even when nobody is at the PC (the PC must be on).
rem Double-click, then paste the project folder and workbook paths when asked.
cd /d "%~dp0"
set /p FOLDER=Project folder (full path): 
set /p WBK=Calculation workbook (full path): 
set /p NAME=Short name for this project (letters and numbers, no spaces): 
set /p RUNAT=Time to run each night (HH:MM, e.g. 22:30): 
set FOLDER=%FOLDER:"=%
set WBK=%WBK:"=%
set PYEXE=python
where py >nul 2>nul && set PYEXE=py -3
set RUNNER=%~dp0nightly_%NAME%.bat
(
 echo @echo off
 echo cd /d "%~dp0"
 echo if not exist "%FOLDER%\_evidence_desk" mkdir "%FOLDER%\_evidence_desk"
 echo %PYEXE% evidence_desk.py --loop "%FOLDER%" "%WBK%" ^> "%FOLDER%\_evidence_desk\nightly_log.txt" 2^>^&1
) > "%RUNNER%"
schtasks /Create /F /SC DAILY /ST %RUNAT% /TN "EvidenceDesk_%NAME%" /TR "\"%RUNNER%\""
if errorlevel 1 (
 echo Could not create the task. Right-click this file and choose Run as administrator.
) else (
 echo Scheduled: EvidenceDesk_%NAME% runs every night at %RUNAT%.
 echo Results: %FOLDER%\_evidence_desk\outputs   Log: %FOLDER%\_evidence_desk\nightly_log.txt
 echo To stop it: schtasks /Delete /TN EvidenceDesk_%NAME% /F
)
pause
