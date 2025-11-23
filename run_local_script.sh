#!/bin/bash

# Communication Scorer AI - Local Setup and Run Script
# This script automates the setup and running of the application

echo "=========================================="
echo "Communication Scorer AI - Setup Script"
echo "=========================================="
echo ""

# Check Python installation
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✓ Python $PYTHON_VERSION found"

# Check Java installation
echo "Checking Java installation..."
if ! command -v java &> /dev/null; then
    echo "⚠️  Java is not installed. LanguageTool requires Java."
    echo "   Please install Java and run this script again."
    exit 1
fi
echo "✓ Java found"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip --quiet

# Install dependencies
echo ""
echo "Installing dependencies (this may take a few minutes)..."
pip install -r requirements.txt --quiet

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Create logs directory
mkdir -p logs

# Run tests (optional)
read -p "Would you like to run tests before starting? (y/n): " run_tests
if [ "$run_tests" = "y" ] || [ "$run_tests" = "Y" ]; then
    echo ""
    echo "Running tests..."
    python test_app.py
    if [ $? -ne 0 ]; then
        echo "⚠️  Some tests failed. Continue anyway? (y/n)"
        read continue
        if [ "$continue" != "y" ] && [ "$continue" != "Y" ]; then
            exit 1
        fi
    fi
fi

# Start the application
echo ""
echo "=========================================="
echo "Starting Communication Scorer AI..."
echo "=========================================="
echo ""
echo "The application will be available at:"
echo "  → http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python app.py