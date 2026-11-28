@echo off
cd /d "%~dp0"
python -m streamlit run app.py
if errorlevel 1 echo Dashboard could not start. Run SETUP_WINDOWS.bat first.
pause
