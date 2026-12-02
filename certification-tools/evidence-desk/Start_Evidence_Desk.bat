@echo off
cd /d "%~dp0"
title IGBC Evidence Desk - close this window to stop
where py >nul 2>nul && (py -3 evidence_desk.py) || (python evidence_desk.py)
pause
