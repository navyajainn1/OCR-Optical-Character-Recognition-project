@echo off
REM NEXUS OCR - Quick Start Script for Windows

cls
echo.
echo ╔════════════════════════════════════════════╗
echo ║   ⚡ NEXUS OCR - Quick Start Script       ║
echo ╚════════════════════════════════════════════╝
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH.
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

echo ✓ Python found: 
python --version
echo.

REM Create virtual environment if it doesn't exist
if not exist "venv\" (
    echo 📦 Creating virtual environment...
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment exists
)

echo.
echo 🔌 Activating virtual environment...
call venv\Scripts\activate.bat
echo ✓ Virtual environment activated
echo.

REM Install requirements
echo 📥 Installing dependencies...
pip install -r requirements.txt
echo ✓ Dependencies installed
echo.

REM Create uploads folder
if not exist "uploads\" (
    mkdir uploads
)
echo ✓ Upload folder created
echo.

REM Important note about Tesseract
echo ⚠️  IMPORTANT:
echo Make sure Tesseract-OCR is installed!
echo Download from: https://github.com/UB-Mannheim/tesseract/wiki
echo.

echo ╔════════════════════════════════════════════╗
echo ║  🚀 Starting NEXUS OCR Server...          ║
echo ║  Visit: http://localhost:5000            ║
echo ║  Press Ctrl+C to stop the server         ║
echo ╚════════════════════════════════════════════╝
echo.

python app.py
pause
