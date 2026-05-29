@echo off
setlocal
cd /d "%~dp0"

echo [1/4] Creating virtual environment...
if not exist .venv (
  py -3.10 -m venv .venv
  if errorlevel 1 (
    echo Failed to create venv with py -3.10. Trying python...
    python -m venv .venv
  )
)

echo [2/4] Activating environment...
call .venv\Scripts\activate.bat

echo [3/4] Upgrading pip...
python -m pip install --upgrade pip

echo [4/4] Installing dependencies...
pip install -r requirements.txt

echo.
echo Setup finished.
echo Run start_demo.bat to launch the local chat demo.
pause
