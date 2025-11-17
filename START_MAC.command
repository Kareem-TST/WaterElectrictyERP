#!/bin/bash
# ============================================
# WEB Bonaire N.V. - Mac/Linux Launch Script
# ============================================

# Change to script directory
cd "$(dirname "$0")"

echo ""
echo "============================================"
echo "WEB BONAIRE N.V. UTILITY MANAGEMENT SYSTEM"
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/downloads/"
    read -p "Press Enter to exit..."
    exit 1
fi

echo "[1/4] Checking Python installation..."
python3 --version

echo ""
echo "[2/4] Installing required packages..."
pip3 install -r requirements.txt --quiet

if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install packages"
    read -p "Press Enter to exit..."
    exit 1
fi

echo ""
echo "[3/4] Checking database..."
if [ ! -f web_bonaire.db ]; then
    echo "Database not found. Creating and seeding demo data..."
    python3 -c "from app import app, db; from seed_data import seed_all; seed_all(app)"
else
    echo "Database found. Using existing data."
fi

echo ""
echo "[4/4] Starting WEB Bonaire system..."
echo ""
echo "============================================"
echo "System will open in your browser at:"
echo "http://localhost:5000"
echo "============================================"
echo ""
echo "Demo Login Credentials:"
echo "------------------------"
echo "Customer Care:     maria.cc / demo123"
echo "TSP Engineer:      carlos.tsp / demo123"
echo "Finance Manager:   finance.manager / fm123"
echo "Warehouse:         luis.warehouse / demo123"
echo "Technician:        tech.bue / demo123"
echo "Admin:             admin / admin123"
echo "============================================"
echo ""
echo "Press CTRL+C to stop the server"
echo ""

# Open browser after 3 seconds
(sleep 3 && open http://localhost:5000) &

# Start the Flask application
python3 app.py
