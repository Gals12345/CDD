@echo off
echo ============================================================
echo QUICK START - Real Training APK
echo ============================================================
echo.
echo This will:
echo   1. Verify your environment
echo   2. Build the APK
echo   3. Install to your device
echo   4. Start the admin panel
echo.
echo Make sure:
echo   - Your Android device is connected via USB
echo   - USB debugging is enabled
echo   - Admin panel dependencies are installed
echo.
pause
echo.

:: Step 1: Verify environment
echo ============================================================
echo Step 1: Verifying Environment
echo ============================================================
echo.
call VERIFY_BUILD_ENVIRONMENT.bat
if %errorlevel% neq 0 (
    echo.
    echo Environment verification failed!
    echo Please fix the issues and try again.
    pause
    exit /b 1
)

:: Step 2: Build APK
echo.
echo ============================================================
echo Step 2: Building APK
echo ============================================================
echo.
call BUILD_APK_REAL_TRAINING.bat
if %errorlevel% neq 0 (
    echo.
    echo Build failed!
    pause
    exit /b 1
)

:: Step 3: Install APK
echo.
echo ============================================================
echo Step 3: Installing APK
echo ============================================================
echo.
call INSTALL_LATEST_APK.bat
if %errorlevel% neq 0 (
    echo.
    echo Installation failed!
    echo Make sure your device is connected and USB debugging is enabled.
    pause
    exit /b 1
)

:: Step 4: Start admin panel
echo.
echo ============================================================
echo Step 4: Starting Admin Panel
echo ============================================================
echo.
echo Opening admin panel in 3 seconds...
echo.
echo You can now:
echo   1. Login (admin / admin123)
echo   2. Upload your dataset
echo   3. Train a real model
echo   4. Activate and download to your device
echo.
timeout /t 3 /nobreak >nul

start cmd /k "cd admin-panel && python app_simple.py"
timeout /t 2 /nobreak >nul
start http://localhost:5000

echo.
echo ============================================================
echo QUICK START COMPLETE!
echo ============================================================
echo.
echo Admin Panel: http://localhost:5000
echo Login: admin / admin123
echo.
echo Your Android app is installed and ready!
echo The admin panel is running in a separate window.
echo.
echo Next: Upload dataset and train your first real model!
echo.

pause
