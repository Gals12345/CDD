@echo off
echo ========================================
echo Installing APK with Bundled Treatments
echo ========================================
echo.
echo This APK includes:
echo - Treatments bundled in assets folder
echo - Improved matching logic
echo - Works offline immediately
echo.
echo Treatments included:
echo   ✓ Bacterial Spot (Papaya)
echo   ✓ papaya_bacterial_spot (Papaya)
echo   ✓ Fungal (Papaya)
echo   ✓ papaya_fungal (Papaya)
echo.
pause

echo.
echo Installing APK...
adb install -r app\build\outputs\apk\debug\app-debug.apk

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo The app now has treatments bundled in.
echo Just scan a papaya leaf and you should
echo see the correct treatment immediately!
echo.
echo No need to "Check for Updates" anymore.
echo Treatments are already in the app.
echo ========================================
pause
