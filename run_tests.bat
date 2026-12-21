@echo off
REM Run the automated test-suite (uses temporary databases only).
cd /d "%~dp0"
call venv\Scripts\activate.bat
pip install -r requirements-dev.txt
python -m pytest tests -q
pause
