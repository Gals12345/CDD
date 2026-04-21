@echo off
echo ============================================================
echo Install Latest APK with Model Update Features
echo ============================================================
echo.

echo Checking for connected device...
adb devices

echo.
echo Installing APK...
adb install -r app\build\outputs\apk\debug\app-debug.apk

if %errorlevel% equ 0 (
    echo.
    echo ============================================================
    echo ✅ APK INSTALLED SUCCESSFULLY!
    echo ============================================================
    echo.
    echo NEW FEATURES:
    echo   ✓ Model update shows number of classes
    echo   ✓ Shows detectable disease names
    echo   ✓ Current model displays class count
    echo   ✓ Real-time timestamps (local time)
    echo.
    echo NEXT STEPS:
    echo   1. Open the app on your device
    echo   2. Go to Settings
    echo   3. Check "Detectable Classes" count
    echo   4. Click "Check for Updates"
    echo   5. See the new model info with class details
    echo.
    echo ADMIN PANEL:
    echo   - Activate your new 72%% accuracy model
    echo   - It will show 9 classes
    echo   - Android app will detect it automatically
    echo.
) else (
    echo.
    echo ============================================================
    echo ❌ INSTALLATION FAILED
    echo ============================================================
    echo.
    echo TROUBLESHOOTING:
    echo   1. Make sure device is connected via USB
    echo   2. Enable USB debugging on device
    echo   3. Check "adb devices" shows your device
    echo   4. Try: adb kill-server then adb start-server
    echo.
)

pause
