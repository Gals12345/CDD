@echo off
echo ============================================================
echo Timestamp Fix Utility
echo ============================================================
echo.
echo This will convert all UTC timestamps to your local time
echo A backup will be created automatically
echo.
pause

python fix_timestamps.py

echo.
echo ============================================================
echo.
pause
