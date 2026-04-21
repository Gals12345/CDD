@echo off
echo ============================================================
echo Adding Sample Treatment Recommendations
echo ============================================================
echo.

cd admin-panel
python add_treatment_example.py

echo.
echo ============================================================
echo.
echo To add more treatments:
echo   1. Edit admin-panel/add_treatment_example.py
echo   2. Add your disease treatments to the list
echo   3. Run this script again
echo.
echo Or use the admin panel web interface (coming soon)
echo.

pause
