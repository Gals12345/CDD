@echo off
echo ========================================
echo Command-Line Dataset Uploader
echo ========================================
echo.
echo This tool uploads large datasets directly
echo without using the web interface.
echo.
echo Drag and drop your ZIP file here, or
echo type the path manually.
echo.
pause

cd admin-panel
python upload_dataset_cli.py

echo.
pause
