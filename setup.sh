#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════
#   THE SUBSCRIPTION VAMPIRE SLAYER — ONE-CLICK SETUP (macOS/Linux)
# ═══════════════════════════════════════════════════════════════════════

clear

echo ""
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║   🧛  THE SUBSCRIPTION VAMPIRE SLAYER — SETUP WIZARD  💀     ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ ERROR: Python 3 is not installed"
    echo ""
    echo "Please install Python 3.7+ using:"
    echo "  macOS (Homebrew): brew install python3"
    echo "  Ubuntu/Debian:    sudo apt-get install python3 python3-venv"
    echo "  Fedora:           sudo dnf install python3"
    exit 1
fi

echo "✅ Python detected"
python3 --version
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists, skipping..."
else
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi
echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Install requirements
echo "📥 Installing dependencies from requirements.txt..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ ERROR: Failed to install dependencies"
    exit 1
fi
echo "✅ Dependencies installed successfully"
echo ""

# Show startup info
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                    SETUP COMPLETE! ✅                        ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""
echo "🚀 Starting the application..."
echo ""
echo "📡  Server will run on: http://localhost:5000"
echo "🌐  Frontend available at: http://localhost:5000/static/index.html"
echo ""
echo "Press CTRL+C in this window to stop the server"
echo ""

# Run the app
python run.py
