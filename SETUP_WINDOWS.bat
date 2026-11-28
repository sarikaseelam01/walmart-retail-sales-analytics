@echo off
cd /d "%~dp0"
echo Building the Walmart analytics project...
python scripts\download_data.py || goto :error
python scripts\build_warehouse.py || goto :error
python -m unittest discover -s tests -v || goto :error
python scripts\export_powerbi.py || goto :error
python -m pip install -r requirements-dashboard.txt || goto :error
echo.
echo Setup complete. Double-click RUN_DASHBOARD_WINDOWS.bat to open the dashboard.
pause
exit /b 0
:error
echo Setup did not complete. Please copy the error shown above.
pause
exit /b 1
