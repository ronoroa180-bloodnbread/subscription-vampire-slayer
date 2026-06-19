#!/usr/bin/env python
"""
╔══════════════════════════════════════════════════════════════════╗
║          THE SUBSCRIPTION VAMPIRE SLAYER — MAIN ENTRY            ║
║        Full-Stack Web Application for Subscription Management    ║
╚══════════════════════════════════════════════════════════════════╝

QUICK START:
    1. Install: pip install -r requirements.txt
    2. Run:     python run.py
    3. Open:    http://localhost:5000/static/index.html

FEATURES:
    ✅ Add, View, Update, Delete subscriptions (CRUD)
    ✅ Analyze spending with advanced Python analytics
    ✅ Savings simulator using recursive backtracking
    ✅ Financial health reports with personalized advice
    ✅ OOP with polymorphic yearly_cost() calculations
    ✅ Custom exception handling for data validation
    ✅ Responsive Bootstrap UI
    ✅ REST API with CORS support
"""

import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.dirname(__file__))

from app import app, init_db

if __name__ == '__main__':
    print("\n" + "="*70)
    print("  🧛  THE SUBSCRIPTION VAMPIRE SLAYER — BACKEND API")
    print("="*70)
    print("\n  📡  Starting Flask server on http://localhost:5000")
    print("  🌐  Frontend:  http://localhost:5000/static/index.html")
    print("  📊  API:       http://localhost:5000/api/subscriptions")
    print("\n  Press CTRL+C to stop the server.\n")
    print("="*70 + "\n")
    
    init_db()
    app.run(debug=True, port=5000, host='0.0.0.0')
