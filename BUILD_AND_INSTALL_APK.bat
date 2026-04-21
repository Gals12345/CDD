@echo off
echo ============================================================
echo Quick Build and Install - Real Training APK
echo ============================================================
echo.

:: Build the APK
call BUILD_APK_REAL_TRAINING.bat
if %errorlevel% neq 0 (
    echo Build failed!
    pause
    exit /b 1
)

echo.
echo ============================================================
echo Installing APK to connected device...
echo ============================================================
echo.

:: Install the APK
call INSTALL_LATEST_APK.bat

echo.
echo ============================================================
echo DONE!
echo ============================================================
echo.
echo Your device now has the latest APK with real training support.
echo.
echo Start the admin panel to train and deploy models:
echo    START_ADMIN_REAL_TRAINING.bat
echo.

pause
