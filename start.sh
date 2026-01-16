#!/bin/bash

# CV Parsing System - Quick Start Script
# This script sets up and runs the CV Parsing application

set -e  # Exit on error

echo "================================"
echo "CV Parsing System - Quick Start"
echo "================================"
echo ""

# Check Python version
echo "[1/5] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python $PYTHON_VERSION found"
echo ""

# Create virtual environment if it doesn't exist
echo "[2/5] Setting up virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "[3/5] Installing dependencies..."
pip install -q -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Check for API key
echo "[4/5] Checking Gemini API Key..."
if [ -z "$GEMINI_API_KEY" ]; then
    echo "⚠️  GEMINI_API_KEY environment variable is not set"
    echo "   Please set it before running the application:"
    echo ""
    echo "   export GEMINI_API_KEY='your-api-key-here'"
    echo ""
    echo "   Get your free API key from: https://makersuite.google.com/app/apikey"
    echo ""
    read -p "   Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✓ API key is set"
fi
echo ""

# Create uploads directory if it doesn't exist
echo "[5/5] Preparing application..."
mkdir -p uploads
echo "✓ Application ready"
echo ""

echo "================================"
echo "Starting CV Parsing System..."
echo "================================"
echo ""
echo "🚀 Application will be available at: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run the application
python run.py
