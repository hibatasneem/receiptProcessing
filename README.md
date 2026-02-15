# 🧾 Smart Receipt Analyzer

AI-Powered Expense Tracking & Budgeting Assistant

## 📋 Features

- **🔍 Smart OCR**: Automatically extracts text from receipt images
- **🏷️ Auto-Categorization**: Intelligently organizes items into meaningful categories
- **📊 Visual Analytics**: Interactive charts and spending breakdowns
- **💡 AI-Powered Advice**: Personalized budgeting recommendations using Google Gemini LLM
- **📱 Two Interfaces**: Web UI (Streamlit) and Command-Line Interface

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. **Extract the ZIP file**
   ```bash
   unzip receipt_analyzer.zip
   cd receipt_analyzer
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   **Note**: Installation may take 5-10 minutes as it downloads OCR models and deep learning libraries.

### Usage

#### Option 1: Web Interface (Recommended)

Run the Streamlit web app:

```bash
streamlit run app.py
```

This will open a browser window with the interactive interface where you can:
- Upload receipt images
- View real-time processing
- See interactive charts and analytics
- Get AI-powered budgeting advice

#### Option 2: Command Line Interface

Process receipts directly from the terminal:

```bash
python receipt_analyzer_cli.py <path_to_receipt_image>
```

Example:
```bash
python receipt_analyzer_cli.py sample_receipt.jpg
```

The CLI will:
- Process the receipt
- Display analysis in the terminal
- Save results to CSV and JSON files

## 📸 Testing with Sample Receipt

To test the app, create a sample receipt image or use any receipt photo. For best results:
- Ensure good lighting
- Avoid shadows and glare
- Capture the entire receipt
- Use higher resolution images

## 🔑 API Configuration (Optional)

For AI-powered budgeting advice, you'll need a Google Gemini API key:

1. Get a free API key from: https://makersuite.google.com/app/apikey
2. In the web app: Enter it in the sidebar
3. In CLI: Set environment variable:
   ```bash
   export GEMINI_API_KEY="your_api_key_here"
   ```

**Note**: The app works without an API key but won't provide LLM-generated advice.

## 📦 Project Structure

```
receipt_analyzer/
├── app.py                      # Streamlit web application
├── receipt_analyzer_cli.py     # Command-line interface
├── requirements.txt            # Python dependencies
├── README.md                   # This file
└── sample_receipts/            # (Optional) Sample receipt images
```

## 🛠️ Technical Details

### Technologies Used

- **Image Processing**: OpenCV, Pillow
- **OCR**: EasyOCR (supports multiple languages)
- **Data Analysis**: Pandas, NumPy
- **Visualization**: Plotly
- **LLM Integration**: Google Gemini API
- **Web Framework**: Streamlit

### Processing Pipeline

1. **Image Preprocessing**
   - Grayscale conversion
   - Noise reduction (Gaussian blur)
   - Adaptive thresholding
   - Contrast enhancement

2. **OCR Extraction**
   - Text detection and recognition
   - Confidence scoring
   - Error handling

3. **Data Parsing**
   - Pattern matching for items and prices
   - Data cleaning and validation
   - Structured data extraction

4. **Expense Categorization**
   - Keyword-based categorization
   - 8+ predefined categories
   - Automatic classification

5. **Spending Analysis**
   - Category-wise totals
   - Percentage calculations
   - Statistical insights

6. **LLM Advice Generation**
   - Context-aware prompting
   - Personalized recommendations
   - Actionable insights

## 📊 Output Files

When using the CLI, the following files are generated:

- **`receipt_analysis_YYYYMMDD_HHMMSS.csv`**: Detailed item list with categories
- **`receipt_summary_YYYYMMDD_HHMMSS.json`**: Complete analysis summary

## 🎯 Categories

The system automatically categorizes items into:

- 🛒 Groceries (milk, bread, eggs, etc.)
- 🍿 Snacks (chips, chocolate, cookies, etc.)
- 🥤 Beverages (water, juice, soda, etc.)
- 🥩 Meat & Seafood
- 🍎 Fruits & Vegetables
- 🍰 Bakery
- 🧴 Personal Care
- 🧹 Household
- 📦 Other

## 💡 Tips for Best Results

1. **Image Quality**
   - Use well-lit environments
   - Avoid shadows on the receipt
   - Keep the camera steady
   - Ensure text is in focus

2. **Receipt Condition**
   - Flatten folded receipts
   - Clean receipts work best
   - Ensure no torn sections

3. **Supported Formats**
   - PNG, JPG, JPEG, BMP
   - Recommended: JPG or PNG

## 🔧 Troubleshooting

### Common Issues

**Problem**: "Could not extract items from receipt"
- **Solution**: Try a clearer image with better lighting

**Problem**: "OCR installation failed"
- **Solution**: Install system dependencies:
  ```bash
  # Ubuntu/Debian
  sudo apt-get install tesseract-ocr
  
  # macOS
  brew install tesseract
  
  # Windows: Download from GitHub releases
  ```

**Problem**: "Module not found" errors
- **Solution**: Ensure all dependencies are installed:
  ```bash
  pip install -r requirements.txt
  ```

**Problem**: Slow processing
- **Solution**: First run is slower as it downloads OCR models. Subsequent runs are faster.

## 🌟 Advanced Features

### Custom Categories

Edit the `categories` dictionary in the code to add custom categories:

```python
categories = {
    'Your Category': ['keyword1', 'keyword2', 'keyword3'],
    # ... more categories
}
```

### Multiple Receipts

Process multiple receipts in batch:

```bash
for file in receipts/*.jpg; do
    python receipt_analyzer_cli.py "$file"
done
```

## 📈 Future Enhancements

Potential improvements:
- Database integration for historical tracking
- Multi-language support
- Receipt template recognition
- Barcode/QR code scanning
- Budget goal setting
- Expense prediction
- Mobile app version

## ⚠️ Limitations

- OCR accuracy depends on image quality
- Works best with printed receipts
- Handwritten receipts may have lower accuracy
- Requires internet for LLM advice (optional)

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the README carefully
3. Ensure all dependencies are installed
4. Try with different receipt images

## 📄 License

This project is created for educational and personal use.

## 🙏 Acknowledgments

- EasyOCR for OCR capabilities
- Google Gemini for LLM integration
- Streamlit for the web framework
- OpenCV for image processing

---

**Happy Analyzing! 🎉**

Made with ❤️ for better financial management
