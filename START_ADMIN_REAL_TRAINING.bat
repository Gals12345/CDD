@echo off
echo ============================================================
echo Crop Disease Detection Admin Panel
echo REAL TRAINING MODE
echo ============================================================
echo.

cd admin-panel

echo Checking Python and TensorFlow...
python -c "import tensorflow as tf; print(f'TensorFlow {tf.__version__} ready')" 2>nul
if %errorlevel% neq 0 (
    echo.
    echo ERROR: TensorFlow is not installed
    echo.
    echo Install with: pip install tensorflow
    echo.
    pause
    exit /b 1
)

echo.
echo Starting Admin Panel...
echo.
echo Dashboard: http://localhost:5000
echo Login: admin / admin123
echo.
echo Press Ctrl+C to stop
echo.

timeout /t 2 /nobreak >nul
start http://localhost:5000

python app_simple.py

pause
