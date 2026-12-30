@echo off
title CineWave - Start Projektu
cd /d "%~dp0"

if exist "%~dp0backend\.venv\Scripts\python.exe" goto USE_VENV_PY
where python >nul 2>&1
if not errorlevel 1 goto USE_SYS_PY
where py >nul 2>&1
if not errorlevel 1 goto USE_PY_LAUNCHER

echo [BLAD] Nie znaleziono interpretera Python w systemie PATH.
echo Zainstaluj Python 3.11+ z zaznaczona opcja Add Python to PATH.
pause
exit /b 1

:USE_VENV_PY
"%~dp0backend\.venv\Scripts\python.exe" "%~dp0launch_project.py" %*
goto CHECK_RESULT

:USE_SYS_PY
python "%~dp0launch_project.py" %*
goto CHECK_RESULT

:USE_PY_LAUNCHER
py -3 "%~dp0launch_project.py" %*

:CHECK_RESULT
if errorlevel 1 pause
