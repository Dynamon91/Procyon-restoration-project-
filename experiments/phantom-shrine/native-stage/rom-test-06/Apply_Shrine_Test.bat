@echo off
setlocal
cd /d "%~dp0"
set "PY=%LOCALAPPDATA%\Python\pythoncore-3.15-64\python.exe"
if exist "%PY%" goto usePython
where py.exe >nul 2>nul
if not errorlevel 1 goto useLauncher
where python.exe >nul 2>nul
if errorlevel 1 goto noPython
set "PY=python.exe"
:usePython
"%PY%" "%~dp0apply_guarded.py" "%~1"
goto finish
:useLauncher
py.exe -3 "%~dp0apply_guarded.py" "%~1"
goto finish
:noPython
echo Python 3 is required. You can apply the BPS using your preferred BPS patcher instead.
exit /b 1
:finish
set "RC=%ERRORLEVEL%"
pause
exit /b %RC%
