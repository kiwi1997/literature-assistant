@echo off
setlocal
cd /d "%~dp0"
for %%I in ("%~dp0..") do set "SCAN_ROOT=%%~fI"
set "ZOTERO_STORAGE=C:\Users\wqh\Zotero\storage"
echo Research Assistant will scan:
echo   %SCAN_ROOT%
echo Extra Zotero PDF root:
echo   %ZOTERO_STORAGE%
echo.
echo Opening http://127.0.0.1:8765
start "" "http://127.0.0.1:8765"
py "%~dp0research_assistant_web.py" --root "%SCAN_ROOT%" --extra-root "%ZOTERO_STORAGE%" --out "%~dp0literature_assistant_web_output" --port 8765
pause
