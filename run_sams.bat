@echo off
REM Start SAMS. Double-click this file. The app opens in your browser at http://localhost:8501
cd /d "%~dp0"
if not exist venv\Scripts\activate.bat (
  echo Please run setup_windows.bat first.
  pause
  exit /b 1
)
call venv\Scripts\activate.bat
streamlit run Home.py
pause
