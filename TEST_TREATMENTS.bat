@echo off
echo ========================================
echo Testing Treatments System
echo ========================================
echo.

echo Step 1: Check treatments in database
echo ----------------------------------------
python -c "import sqlite3; conn = sqlite3.connect('admin-panel/admin_panel.db'); cursor = conn.cursor(); cursor.execute('SELECT disease_name, crop_type FROM treatment_recommendation'); rows = cursor.fetchall(); print(f'Total treatments: {len(rows)}'); [print(f'  - {r[0]} ({r[1]})') for r in rows]; conn.close()"
echo.

echo Step 2: Generate treatments.json file
echo ----------------------------------------
python generate_treatments_json.py
echo.

echo Step 3: Install updated APK
echo ----------------------------------------
adb install -r app\build\outputs\apk\debug\app-debug.apk
echo.

echo ========================================
echo Next Steps:
echo ========================================
echo 1. Open the Android app
echo 2. Go to Settings
echo 3. Click "Check for Updates"
echo 4. The app will download treatments.json
echo 5. Scan a papaya leaf with disease
echo 6. You should see the correct treatment
echo ========================================
pause
