@echo off
echo ========================================
echo Installing Final APK with Dynamic Treatments
echo ========================================
echo.
echo Features included:
echo  ✓ Real TensorFlow training
echo  ✓ 70%% confidence threshold
echo  ✓ Dynamic treatment downloading
echo  ✓ Offline treatment support (bundled + downloadable)
echo  ✓ Improved treatment matching
echo  ✓ Treatment status label in Settings
echo.
pause

echo Installing APK...
adb install -r app\build\outputs\apk\debug\app-debug.apk

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo How to use treatments:
echo.
echo 1. Start admin panel:
echo    cd admin-panel
echo    python app_simple.py
echo.
echo 2. Open Android app
echo.
echo 3. Go to Settings
echo    - You'll see "Treatments: Using bundled treatments"
echo.
echo 4. Click "Check for Updates"
echo    - Downloads model, labels, AND treatments
echo    - Status will change to "✓ 4 treatments downloaded"
echo.
echo 5. Scan a papaya leaf
echo    - You'll see the correct treatment from database!
echo.
echo ========================================
pause
