@echo off
cd /d "%~dp0"
python apply_guarded.py "%~1"
pause
