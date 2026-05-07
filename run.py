#!/usr/bin/env python
"""
Evidence Management System - Police Department Edition
Runs the Flask web application on http://localhost:5000
"""

from app import app

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🛡️  EVIDENCE MANAGEMENT SYSTEM - BLOCKCHAIN EDITION")
    print("="*60)
    print("\n📍 Access the application at: http://localhost:5000")
    print("\n⚙️  Running in debug mode...")
    print("\nPress CTRL+C to stop the server\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
