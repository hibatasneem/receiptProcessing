# 🚀 QUICK START GUIDE

## For Windows Users

1. **Extract the ZIP file** to a folder
2. **Open Command Prompt** in that folder (Shift + Right-click → "Open command window here")
3. **Run the setup script:**
   ```
   setup.bat
   ```
4. **Start the app:**
   ```
   streamlit run app.py
   ```

## For Mac/Linux Users

1. **Extract the ZIP file** to a folder
2. **Open Terminal** in that folder
3. **Run the setup script:**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```
4. **Start the app:**
   ```bash
   streamlit run app.py
   ```

## Manual Installation (if setup script fails)

```bash
# Install dependencies
pip install -r requirements.txt

# Create sample receipt
python create_sample_receipt.py

# Run the app
streamlit run app.py
```

## Command Line Usage

```bash
python receipt_analyzer_cli.py sample_receipt.jpg
```

## Getting Gemini API Key (Optional - for AI advice)

1. Visit: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key
4. In the web app: Paste it in the sidebar
5. In CLI: Set environment variable
   - Windows: `set GEMINI_API_KEY=your_key_here`
   - Mac/Linux: `export GEMINI_API_KEY=your_key_here`

## Troubleshooting

**Problem: "pip not found"**
- Use `pip3` instead of `pip`
- Or: `python -m pip` or `python3 -m pip`

**Problem: "streamlit not found"**
- Ensure you've run the installation
- Try: `python -m streamlit run app.py`

**Problem: Installation is slow**
- This is normal! OCR libraries are large
- First installation takes 5-10 minutes
- Be patient and wait for completion

**Problem: "No module named 'cv2'"**
- Run: `pip install opencv-python-headless`

## Need Help?

1. Read the full README.md
2. Check system requirements: Python 3.8+
3. Ensure all dependencies installed
4. Try with the sample receipt first

---

**Remember**: The first run will be slower as it downloads OCR models. Subsequent runs are much faster!

**Happy Analyzing! 🎉**
