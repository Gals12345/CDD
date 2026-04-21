@echo off
echo Creating Treatment Recommendations Table...
echo.

cd admin-panel
python -c "from app_simple import db, app; app.app_context().push(); db.create_all(); print('✓ Treatment table created successfully')"

if %errorlevel% equ 0 (
    echo.
    echo ✓ Database updated!
    echo.
    echo You can now:
    echo   1. Start admin panel: START_ADMIN_REAL_TRAINING.bat
    echo   2. Add treatments in the admin panel
    echo   3. Android app will fetch treatments automatically
) else (
    echo.
    echo ✗ Failed to create table
)

pause
