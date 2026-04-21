@echo off
setlocal enabledelayedexpansion

echo ============================================================
echo Crop Disease Detection - APK Builder
echo REAL TRAINING INTEGRATION
echo ============================================================
echo.

:: Check if Gradle wrapper exists
if not exist "gradlew.bat" (
    echo ERROR: gradlew.bat not found!
    echo Make sure you're running this from the project root directory.
    pause
    exit /b 1
)

:: Clean previous builds
echo [1/5] Cleaning previous builds...
call gradlew.bat clean
if %errorlevel% neq 0 (
    echo ERROR: Clean failed!
    pause
    exit /b 1
)
echo ✓ Clean completed
echo.

:: Check TensorFlow setup for real training
echo [2/5] Verifying real training setup...
python test_tensorflow_setup.py >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: TensorFlow not properly configured
    echo Real training may not work in admin panel
    echo Continue anyway? (Y/N)
    set /p continue=
    if /i not "!continue!"=="Y" exit /b 1
) else (
    echo ✓ TensorFlow verified - Real training ready
)
echo.

:: Build debug APK
echo [3/5] Building debug APK...
echo This may take 1-2 minutes...
call gradlew.bat assembleDebug
if %errorlevel% neq 0 (
    echo ERROR: Build failed!
    echo Check the error messages above.
    pause
    exit /b 1
)
echo ✓ Debug APK built successfully
echo.

:: Build release APK (unsigned)
echo [4/5] Building release APK...
call gradlew.bat assembleRelease
if %errorlevel% neq 0 (
    echo WARNING: Release build failed (this is optional)
    echo Debug APK is still available
) else (
    echo ✓ Release APK built successfully
)
echo.

:: Display build results
echo [5/5] Build Summary
echo ============================================================
echo.

set DEBUG_APK=app\build\outputs\apk\debug\app-debug.apk
set RELEASE_APK=app\build\outputs\apk\release\app-release-unsigned.apk

if exist "%DEBUG_APK%" (
    echo ✓ DEBUG APK: %DEBUG_APK%
    for %%A in ("%DEBUG_APK%") do (
        set size=%%~zA
        set /a size_mb=!size! / 1048576
        echo   Size: !size_mb! MB
    )
    echo.
) else (
    echo ✗ DEBUG APK: Not found
    echo.
)

if exist "%RELEASE_APK%" (
    echo ✓ RELEASE APK: %RELEASE_APK%
    for %%A in ("%RELEASE_APK%") do (
        set size=%%~zA
        set /a size_mb=!size! / 1048576
        echo   Size: !size_mb! MB
    )
    echo.
) else (
    echo   RELEASE APK: Not built (optional)
    echo.
)

echo ============================================================
echo BUILD COMPLETE!
echo ============================================================
echo.
echo Next Steps:
echo.
echo 1. Install APK:
echo    INSTALL_LATEST_APK.bat
echo.
echo 2. Start Admin Panel with Real Training:
echo    START_ADMIN_REAL_TRAINING.bat
echo.
echo 3. Train a real model:
echo    - Upload your dataset (ZIP with class folders)
echo    - Configure training (epochs: 15-20, batch: 16-32)
echo    - Start training (30-60 minutes)
echo    - Activate the trained model
echo.
echo 4. Test in Android app:
echo    - Open app → Settings
echo    - Check for updates
echo    - Download the real trained model
echo    - Test disease detection
echo.
echo ============================================================
echo.

pause
