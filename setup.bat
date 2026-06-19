@echo off
REM ═══════════════════════════════════════════════════════════════════════
REM   THE SUBSCRIPTION VAMPIRE SLAYER — ONE-CLICK SETUP (Windows)
REM ═══════════════════════════════════════════════════════════════════════

cls
echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║   🧛  THE SUBSCRIPTION VAMPIRE SLAYER — SETUP WIZARD  💀     ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python 3.7+ from: https://www.python.org
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo ✅ Python detected
python --version
echo.

REM Create virtual environment
echo 📦 Creating virtual environment...
if exist venv (
    echo Virtual environment already exists, skipping...
) else (
    python -m venv venv
    echo ✅ Virtual environment created
)
echo.

REM Activate virtual environment
echo 🔌 Activating virtual environment...
call venv\Scripts\activate.bat
echo ✅ Virtual environment activated
echo.

REM Install requirements
echo 📥 Installing dependencies from requirements.txt...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo ✅ Dependencies installed successfully
echo.

REM Show startup info
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║                    SETUP COMPLETE! ✅                        ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.
echo 🚀 Starting the application...
echo.
echo 📡  Server will run on: http://localhost:5000
echo 🌐  Frontend available at: http://localhost:5000/static/index.html
echo.
echo Press CTRL+C in this window to stop the server
echo.

REM Run the app
python run.py
