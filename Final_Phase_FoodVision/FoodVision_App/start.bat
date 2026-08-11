@echo off
cd /d "%~dp0"
echo ============================================
echo   FoodVision - Starting Application...
echo ============================================
echo.
echo Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies. Is Python installed and in PATH?
    pause
    exit /b 1
)
echo.
echo Starting server at http://localhost:8000
echo Open your browser and go to: http://localhost:8000
echo Press Ctrl+C to stop
echo.
python app.py
if %errorlevel% neq 0 (
    echo.
    echo ERROR: Server crashed. Check the error above.
    pause
)
