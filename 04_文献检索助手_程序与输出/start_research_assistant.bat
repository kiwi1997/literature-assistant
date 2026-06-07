@echo off
setlocal
cd /d "%~dp0"
for %%I in ("%~dp0..") do set "SCAN_ROOT=%%~fI"
echo Research Assistant will scan:
echo   %SCAN_ROOT%
echo.
echo Opening http://127.0.0.1:8765
start "" "http://127.0.0.1:8765"
py "%~dp0research_assistant_web.py" --root "%SCAN_ROOT%" --out "%~dp0literature_assistant_web_output" --port 8765
pause
