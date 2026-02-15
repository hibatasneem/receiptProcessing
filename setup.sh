#!/bin/bash

# Setup script for Receipt Analyzer

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                                                              ║"
echo "║         🧾 SMART RECEIPT ANALYZER - SETUP SCRIPT 🧾          ║"
echo "║                                                              ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

# Check Python version
echo "📋 Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python is installed"
echo ""

# Create virtual environment (optional but recommended)
echo "🔧 Would you like to create a virtual environment? (recommended)"
echo "   This keeps dependencies isolated from your system Python."
read -p "Create virtual environment? (y/n): " create_venv

if [ "$create_venv" = "y" ] || [ "$create_venv" = "Y" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    
    echo "Activating virtual environment..."
    source venv/bin/activate
    
    echo "✅ Virtual environment created and activated"
    echo "   To activate it in the future, run: source venv/bin/activate"
    echo ""
fi

# Upgrade pip
echo "📦 Upgrading pip..."
python3 -m pip install --upgrade pip

# Install requirements
echo ""
echo "📥 Installing dependencies..."
echo "   This may take 5-10 minutes as it downloads OCR models..."
echo ""

pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Installation failed. Please check the error messages above."
    exit 1
fi

echo ""
echo "✅ All dependencies installed successfully!"
echo ""

# Create sample receipt
echo "📸 Creating sample receipt for testing..."
python3 create_sample_receipt.py

echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║                    ✅ SETUP COMPLETE! ✅                      ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "🚀 You can now run the application:"
echo ""
echo "   Option 1 - Web Interface (Recommended):"
echo "   $ streamlit run app.py"
echo ""
echo "   Option 2 - Command Line:"
echo "   $ python3 receipt_analyzer_cli.py sample_receipt.jpg"
echo ""
echo "💡 Tips:"
echo "   - A sample receipt has been created: sample_receipt.jpg"
echo "   - For AI advice, get a free Gemini API key from:"
echo "     https://makersuite.google.com/app/apikey"
echo ""
echo "📖 For more information, see README.md"
echo ""
