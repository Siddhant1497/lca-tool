@echo off
cd /d "%~dp0"
echo Installing IGBC Evidence Desk components (one time)...
where py >nul 2>nul && (py -3 -m pip install --upgrade -r requirements.txt) || (python -m pip install --upgrade -r requirements.txt)
if errorlevel 1 (
  echo.
  echo Python was not found or the install failed. Install Python 3.11 or newer from python.org and tick "Add python.exe to PATH".
) else (
  echo.
  echo Done. Start the tool with Start_Evidence_Desk.bat
)
pause
