@echo off
REM ============================================
REM WEB Bonaire N.V. - Windows Launch Script
REM ============================================

echo.
echo ============================================
echo WEB BONAIRE N.V. UTILITY MANAGEMENT SYSTEM
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Checking Python installation...
python --version

echo.
echo [2/4] Installing required packages...
pip install -r requirements.txt --quiet

if errorlevel 1 (
    echo ERROR: Failed to install packages
    pause
    exit /b 1
)

echo.
echo [3/4] Checking database...
if not exist web_bonaire.db (
    echo Database not found. Creating and seeding demo data...
    python -c "from app import app, db; from seed_data import seed_all; seed_all(app)"
) else (
    echo Database found. Using existing data.
)

echo.
echo [4/4] Starting WEB Bonaire system...
echo.
echo ============================================
echo System will open in your browser at:
echo http://localhost:5000
echo ============================================
echo.
echo Demo Login Credentials:
echo ------------------------
echo Customer Care:     maria.cc / demo123
echo TSP Engineer:      carlos.tsp / demo123
echo Finance Manager:   finance.manager / fm123
echo Warehouse:         luis.warehouse / demo123
echo Technician:        tech.bue / demo123
echo Admin:             admin / admin123
echo ============================================
echo.
echo Press CTRL+C to stop the server
echo.

REM Start the Flask application
python app.py

pause
