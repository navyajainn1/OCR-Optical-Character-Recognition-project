#!/bin/bash
# NEXUS OCR - Quick Start Script

echo "╔════════════════════════════════════════════╗"
echo "║   ⚡ NEXUS OCR - Quick Start Script       ║"
echo "╚════════════════════════════════════════════╝"
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python found: $(python3 --version)"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment exists"
fi

echo ""
echo "🔌 Activating virtual environment..."
source venv/bin/activate

echo "✓ Virtual environment activated"
echo ""

# Install requirements
echo "📥 Installing dependencies..."
pip install -r requirements.txt

echo "✓ Dependencies installed"
echo ""

# Create uploads folder
mkdir -p uploads
echo "✓ Upload folder created"
echo ""

echo "╔════════════════════════════════════════════╗"
echo "║  🚀 Starting NEXUS OCR Server...          ║"
echo "║  Visit: http://localhost:5000            ║"
echo "╚════════════════════════════════════════════╝"
echo ""

python app.py
