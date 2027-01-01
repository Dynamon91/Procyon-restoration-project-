@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python apply_guarded.py "%~1"
) else (
  py -3 apply_guarded.py "%~1"
)
pause
