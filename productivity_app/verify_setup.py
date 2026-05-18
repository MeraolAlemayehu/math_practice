#!/usr/bin/env python3
"""
Productivity Dashboard - Setup Verification Script
Checks that everything is installed and configured correctly
"""

import sys
import os
import subprocess
from pathlib import Path

def print_status(status, message):
    """Print status message with emoji"""
    emoji = "✅" if status else "❌"
    print(f"{emoji} {message}")
    return status

def check_python_version():
    """Check Python version is 3.8+"""
    version = sys.version_info
    is_valid = version.major == 3 and version.minor >= 8
    return print_status(is_valid, f"Python {version.major}.{version.minor} installed")

def check_required_packages():
    """Check all required packages are installed"""
    required = ['flask', 'flask_sqlalchemy', 'sqlalchemy', 'werkzeug']
    all_installed = True
    
    for package in required:
        try:
            __import__(package.replace('-', '_'))
            print_status(True, f"{package} installed")
        except ImportError:
            print_status(False, f"{package} NOT installed - run: pip install -r requirements.txt")
            all_installed = False
    
    return all_installed

def check_project_structure():
    """Check that all project files exist"""
    base_path = Path(__file__).parent / 'productivity_app'
    
    required_files = [
        'app.py',
        'requirements.txt',
        'setup.py',
        'README.md',
        'static/css/main.css',
        'static/js/app.js',
        'models/__init__.py',
        'models/task.py',
        'models/category.py',
        'models/schedule.py',
        'models/flashcard.py',
        'models/thesis.py',
        'models/productivity.py',
        'routes/__init__.py',
        'routes/dashboard.py',
        'routes/tasks.py',
        'routes/schedule.py',
        'routes/flashcards.py',
        'routes/thesis.py',
        'routes/analytics.py',
        'routes/api.py',
        'database/__init__.py',
        'templates/base.html',
        'templates/dashboard.html',
    ]
    
    all_exist = True
    print("\nChecking project structure...")
    
    for file_path in required_files:
        full_path = base_path / file_path
        exists = full_path.exists()
        status = "✓" if exists else "✗"
        if not exists:
            all_exist = False
            print(f"  {status} {file_path} - MISSING")
        else:
            print(f"  {status} {file_path}")
    
    return all_exist

def check_port_available():
    """Check if port 5000 is available"""
    try:
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', 5000))
        sock.close()
        
        available = result != 0
        if available:
            print_status(True, "Port 5000 is available")
        else:
            print_status(False, "Port 5000 is already in use")
        return available
    except:
        print_status(True, "Could not check port (may be OK)")
        return True

def check_database():
    """Check if database exists"""
    base_path = Path(__file__).parent / 'productivity_app'
    db_path = base_path / 'productivity.db'
    
    exists = db_path.exists()
    if exists:
        print_status(True, f"Database exists at {db_path}")
    else:
        print_status(False, "Database not found - run: python setup.py")
    
    return exists

def main():
    """Run all checks"""
    print("=" * 60)
    print("Productivity Dashboard - Setup Verification")
    print("=" * 60 + "\n")
    
    checks = [
        ("Python Version", check_python_version()),
        ("Required Packages", check_required_packages()),
        ("Project Structure", check_project_structure()),
        ("Port Availability", check_port_available()),
        ("Database", check_database()),
    ]
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in checks if result)
    total = len(checks)
    
    for check_name, result in checks:
        print(f"{'✅' if result else '❌'} {check_name}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n✨ Everything looks good! You're ready to go!")
        print("\nNext steps:")
        print("1. cd productivity_app")
        print("2. python app.py")
        print("3. Open http://localhost:5000 in your browser")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please see above for details.")
        print("\nQuick fixes:")
        print("- Install packages: pip install -r requirements.txt")
        print("- Create database: python setup.py")
        print("- Change port: Edit app.py last line to use port 8000")
        return 1

if __name__ == '__main__':
    sys.exit(main())