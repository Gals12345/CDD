@echo off
echo ============================================================
echo Building APK - Dynamic Detection (No Hardcoded Data)
echo ============================================================
echo.

echo Changes Applied:
echo   ✓ Removed all hardcoded treatment recommendations
echo   ✓ Removed hardcoded mock labels
echo   ✓ All output based on actual model predictions
echo   ✓ Disease names extracted from model labels
echo   ✓ Crop types extracted from model labels
echo   ✓ No fake data - only real model output
echo.

call BUILD_APK_REAL_TRAINING.bat

if %errorlevel% neq 0 (
    echo Build failed!
    pause
    exit /b 1
)

echo.
echo ============================================================
echo SUCCESS - Dynamic Detection APK Built!
echo ============================================================
echo.
echo All detection output now comes from:
echo   - Trained model predictions
echo   - Actual dataset labels
echo   - Scanned image analysis
echo.
echo No hardcoded data!
echo.
echo Install: INSTALL_LATEST_APK.bat
echo.

pause
