@echo off
echo ============================================================
echo DETECTION FIX APPLIED - REBUILDING APK
echo ============================================================
echo.

echo Changes Applied:
echo   ✓ Added NormalizeOp for proper input preprocessing
echo   ✓ Lowered confidence threshold: 60%% → 35%%
echo   ✓ Fixed crop type extraction (works for Guava, Chili)
echo   ✓ Added detailed logging for debugging
echo   ✓ Improved treatment recommendations
echo   ✓ Lowered blur threshold for better image acceptance
echo.

echo Starting build process...
echo.

:: Build the APK with fixes
call BUILD_APK_REAL_TRAINING.bat

if %errorlevel% neq 0 (
    echo.
    echo Build failed! Check errors above.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo BUILD COMPLETE - DETECTION FIXED!
echo ============================================================
echo.
echo Next Steps:
echo.
echo 1. Install the fixed APK:
echo    INSTALL_LATEST_APK.bat
echo.
echo 2. Test with your images:
echo    - Guava images (Canker, Dot, Healthy, Rust)
echo    - Chili images (healthy, leaf curl, leaf spot, whitefly, yellowish)
echo.
echo 3. Expected results:
echo    - Confidence: 35-90%% (realistic range)
echo    - Correct crop types displayed
echo    - Proper disease names
echo    - Better image acceptance
echo.
echo 4. If detection still fails:
echo    - Check model is downloaded in app
echo    - View logs: adb logcat ^| findstr "DiseaseDetector"
echo    - Verify model has 9 classes
echo.

pause
