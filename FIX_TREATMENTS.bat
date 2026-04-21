@echo off
echo ========================================
echo Fix Treatments - Quick Install
echo ========================================
echo.
echo This will:
echo 1. Install the updated APK with better treatment matching
echo 2. You need to update the model in the app to get treatments
echo.
pause

echo Installing APK...
adb install -r app\build\outputs\apk\debug\app-debug.apk

echo.
echo ========================================
echo IMPORTANT: Next Steps
echo ========================================
echo.
echo 1. Make sure admin panel is running:
echo    cd admin-panel
echo    python app_simple.py
echo.
echo 2. Open the Android app
echo.
echo 3. Go to Settings (gear icon)
echo.
echo 4. Click "Check for Updates"
echo    - This will download the model AND treatments.json
echo.
echo 5. Scan a papaya leaf with disease
echo    - You should now see the correct treatment!
echo.
echo ========================================
echo Treatments in Database:
echo ========================================
python -c "import sqlite3; conn = sqlite3.connect('admin-panel/admin_panel.db'); cursor = conn.cursor(); cursor.execute('SELECT disease_name FROM treatment_recommendation'); rows = cursor.fetchall(); [print(f'  ✓ {r[0]}') for r in rows]; conn.close()"
echo.
echo ========================================
pause
