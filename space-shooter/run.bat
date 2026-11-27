@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating local Python environment...
    python -m venv .venv || goto :error
    ".venv\Scripts\python.exe" -m pip install --quiet -r requirements.txt || goto :error
)

".venv\Scripts\python.exe" main.py
if errorlevel 1 pause
exit /b 0

:error
echo.
echo Setup failed. Install Python 3.10+ and try again.
pause
exit /b 1
