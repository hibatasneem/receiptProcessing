@echo off
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║         🧾 SMART RECEIPT ANALYZER - SETUP SCRIPT 🧾          ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

REM Check Python version
echo 📋 Checking Python version...
python --version
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo ✅ Python is installed
echo.

REM Ask about virtual environment
echo 🔧 Would you like to create a virtual environment? (recommended)
echo    This keeps dependencies isolated from your system Python.
set /p create_venv="Create virtual environment? (y/n): "

if /i "%create_venv%"=="y" (
    echo Creating virtual environment...
    python -m venv venv
    
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
    
    echo ✅ Virtual environment created and activated
    echo    To activate it in the future, run: venv\Scripts\activate.bat
    echo.
)

REM Upgrade pip
echo 📦 Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo.
echo 📥 Installing dependencies...
echo    This may take 5-10 minutes as it downloads OCR models...
echo.

pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Installation failed. Please check the error messages above.
    pause
    exit /b 1
)

echo.
echo ✅ All dependencies installed successfully!
echo.

REM Create sample receipt
echo 📸 Creating sample receipt for testing...
python create_sample_receipt.py

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                    ✅ SETUP COMPLETE! ✅                      ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo 🚀 You can now run the application:
echo.
echo    Option 1 - Web Interface (Recommended):
echo    streamlit run app.py
echo.
echo    Option 2 - Command Line:
echo    python receipt_analyzer_cli.py sample_receipt.jpg
echo.
echo 💡 Tips:
echo    - A sample receipt has been created: sample_receipt.jpg
echo    - For AI advice, get a free Gemini API key from:
echo      https://makersuite.google.com/app/apikey
echo.
echo 📖 For more information, see README.md
echo.
pause
