@echo off
echo ============================================================
echo Build Environment Verification
echo ============================================================
echo.

set ERRORS=0

:: Check Java
echo [1/6] Checking Java...
java -version >nul 2>&1
if %errorlevel% neq 0 (
    echo ✗ Java not found
    echo   Install JDK 8 or higher
    set /a ERRORS+=1
) else (
    java -version 2>&1 | findstr /C:"version"
    echo ✓ Java installed
)
echo.

:: Check Python
echo [2/6] Checking Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ✗ Python not found
    echo   Install Python 3.8 or higher
    set /a ERRORS+=1
) else (
    python --version
    echo ✓ Python installed
)
echo.

:: Check TensorFlow
echo [3/6] Checking TensorFlow...
python -c "import tensorflow as tf; print(f'TensorFlow {tf.__version__}')" 2>nul
if %errorlevel% neq 0 (
    echo ✗ TensorFlow not found
    echo   Install with: pip install tensorflow
    set /a ERRORS+=1
) else (
    echo ✓ TensorFlow installed
)
echo.

:: Check ADB
echo [4/6] Checking ADB...
adb version >nul 2>&1
if %errorlevel% neq 0 (
    echo ✗ ADB not found
    echo   Install Android SDK Platform Tools
    set /a ERRORS+=1
) else (
    adb version | findstr /C:"Android Debug Bridge"
    echo ✓ ADB installed
)
echo.

:: Check Gradle
echo [5/6] Checking Gradle...
if not exist "gradlew.bat" (
    echo ✗ Gradle wrapper not found
    echo   Make sure you're in the project root directory
    set /a ERRORS+=1
) else (
    echo ✓ Gradle wrapper found
)
echo.

:: Check project structure
echo [6/6] Checking project structure...
if not exist "app\build.gradle" (
    echo ✗ app/build.gradle not found
    set /a ERRORS+=1
) else (
    echo ✓ app/build.gradle found
)

if not exist "admin-panel\app_simple.py" (
    echo ✗ admin-panel/app_simple.py not found
    set /a ERRORS+=1
) else (
    echo ✓ admin-panel/app_simple.py found
)
echo.

:: Summary
echo ============================================================
echo VERIFICATION SUMMARY
echo ============================================================
echo.

if %ERRORS% equ 0 (
    echo ✓ ALL CHECKS PASSED!
    echo.
    echo Your environment is ready to build APK with real training.
    echo.
    echo Run: BUILD_APK_REAL_TRAINING.bat
) else (
    echo ✗ %ERRORS% ERROR(S) FOUND
    echo.
    echo Please fix the errors above before building.
)
echo.

pause
