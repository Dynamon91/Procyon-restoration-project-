@echo off
cd /d "%~dp0"
py -3 apply_guarded.py "%~1"
if errorlevel 1 (
  echo Patch not applied. Source and saves were not changed.
)
pause
