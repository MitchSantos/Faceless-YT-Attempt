@echo off
rem Works through series\backlog.txt: scripts, then renders of the scripts that pass. Safe to stop and restart.
rem Extra options go straight to tools.batch, e.g.  run_overnight.bat --scripts-only   or   --hours 8 --max 4
cd /d "%~dp0.."
set PYTHONUTF8=1
if not exist logs mkdir logs
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmm"') do set STAMP=%%i
echo Logging to logs\batch_%STAMP%.log
powershell -NoProfile -Command "& '.venv\Scripts\python.exe' -m tools.batch %* 2>&1 | Tee-Object -FilePath 'logs\batch_%STAMP%.log'"
echo.
echo Done. Open series\backlog_report.md to see what is waiting for you.
pause
