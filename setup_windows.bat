@echo off
REM One-time setup for SAMS on Windows. Double-click this file.
cd /d "%~dp0"
set PY=
where py >nul 2>nul && set PY=py
if "%PY%"=="" where python >nul 2>nul && set PY=python
if "%PY%"=="" (
  echo Python was not found. Install Python 3.11 or newer from https://www.python.org/downloads/
  echo and tick "Add python.exe to PATH" during installation, then run this file again.
  pause
  exit /b 1
)
if not exist venv (
  echo Creating virtual environment...
  %PY% -m venv venv
  if errorlevel 1 ( echo Could not create the virtual environment. & pause & exit /b 1 )
)
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 ( echo Package installation failed. Check your internet connection. & pause & exit /b 1 )
if not exist .env copy .env.example .env >nul
echo.
echo Setup finished.  Start the app with run_sams.bat
pause
