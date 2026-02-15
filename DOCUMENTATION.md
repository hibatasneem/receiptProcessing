# 📚 DETAILED DOCUMENTATION

## Table of Contents
1. [System Architecture](#system-architecture)
2. [Processing Pipeline](#processing-pipeline)
3. [API Reference](#api-reference)
4. [Configuration](#configuration)
5. [Advanced Usage](#advanced-usage)
6. [Performance Optimization](#performance-optimization)

---

## System Architecture

### Components

```
┌─────────────────────────────────────────────────────────┐
│                  Receipt Analyzer System                 │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐    ┌──────────────┐                  │
│  │   Web UI     │    │   CLI Tool   │                  │
│  │  (Streamlit) │    │   (Python)   │                  │
│  └──────┬───────┘    └──────┬───────┘                  │
│         │                   │                           │
│         └───────────┬───────┘                           │
│                     │                                   │
│         ┌───────────▼───────────┐                       │
│         │   Core Processing     │                       │
│         │   ┌───────────────┐   │                       │
│         │   │ 1. OCR Engine │   │                       │
│         │   └───────┬───────┘   │                       │
│         │   ┌───────▼───────┐   │                       │
│         │   │ 2. Parser     │   │                       │
│         │   └───────┬───────┘   │                       │
│         │   ┌───────▼───────┐   │                       │
│         │   │ 3. Categorize │   │                       │
│         │   └───────┬───────┘   │                       │
│         │   ┌───────▼───────┐   │                       │
│         │   │ 4. Analyze    │   │                       │
│         │   └───────┬───────┘   │                       │
│         │   ┌───────▼───────┐   │                       │
│         │   │ 5. LLM Advice │   │                       │
│         │   └───────────────┘   │                       │
│         └───────────────────────┘                       │
│                     │                                   │
│         ┌───────────▼───────────┐                       │
│         │   Output Generation   │                       │
│         │   - CSV               │                       │
│         │   - JSON              │                       │
│         │   - Visualizations    │                       │
│         └───────────────────────┘                       │
└─────────────────────────────────────────────────────────┘
```

### Technology Stack

- **Frontend**: Streamlit (Python web framework)
- **Image Processing**: OpenCV, Pillow
- **OCR**: EasyOCR (deep learning-based)
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly
- **LLM**: Google Gemini API
- **Language**: Python 3.8+

---

## Processing Pipeline

### 1. Image Preprocessing

**Purpose**: Enhance image quality for better OCR accuracy

**Steps**:
```python
1. Load image → RGB format
2. Convert to grayscale
3. Apply Gaussian blur (5x5 kernel)
4. Adaptive thresholding
5. Morphological operations (closing)
6. Contrast enhancement (alpha=1.5)
```

**Parameters**:
- Blur kernel size: (5, 5)
- Threshold block size: 11
- Threshold constant: 2
- Contrast alpha: 1.5

### 2. OCR Extraction

**Engine**: EasyOCR with English language model

**Process**:
```python
1. Initialize reader (cached)
2. Process preprocessed image
3. Extract text with bounding boxes
4. Calculate confidence scores
5. Filter low-confidence results (<0.5)
```

**Output**: List of text elements with confidence scores

### 3. Data Parsing

**Patterns Used**:
```regex
Pattern 1: ([A-Za-z][A-Za-z\s&\'-]+)\s+(?:Rs\.?|PKR|₨|\$)?\s*(\d+\.?\d*)
Pattern 2: ([A-Za-z][A-Za-z\s&\'-]+)\s+(\d+\.\d{2})
Pattern 3: ([A-Za-z][A-Za-z\s&\'-]+)\s+(\d+)
```

**Validation**:
- Item name: Min 3 characters
- Price: Numeric, reasonable range (0 < price < 100000)
- Skip keywords: total, subtotal, tax, date, time, etc.

### 4. Expense Categorization

**Categories and Keywords**:
```python
Groceries: milk, bread, egg, butter, cheese, yogurt, flour, sugar, salt, oil, rice, pasta
Snacks: chips, chocolate, candy, cookie, biscuit, wafer, snack, crisp, popcorn
Beverages: water, juice, soda, coffee, tea, drink, cola, pepsi, sprite, fanta
Meat & Seafood: chicken, beef, mutton, fish, meat, lamb, pork, seafood, shrimp
Fruits & Vegetables: apple, banana, orange, tomato, potato, onion, carrot, fruit, vegetable
Bakery: cake, pastry, donut, muffin, croissant, bun, roll
Personal Care: soap, shampoo, toothpaste, tissue, lotion, cream, deodorant
Household: detergent, cleaner, bleach, paper, towel, bag, wrap, foil
Other: [anything not matched above]
```

**Algorithm**:
```python
For each item:
  For each category:
    For each keyword in category:
      If keyword in item_name.lower():
        Assign to category
        Break
  If not assigned:
    Assign to "Other"
```

### 5. Spending Analysis

**Metrics Calculated**:
- Total spending (sum of all prices)
- Category totals (grouped by category)
- Percentage per category (category_total / total * 100)
- Item count (total and per category)
- Average item price (total / item_count)

**Statistical Analysis**:
- Spending distribution
- Category ranking
- Outlier detection (items >2x average)

### 6. LLM Integration

**API**: Google Gemini Pro

**Prompt Structure**:
```
Context: Receipt analysis results
Task: Generate personalized budgeting advice
Output Format:
  1. Overall Assessment
  2. Key Insights (3-4 points)
  3. Budget Recommendations
  4. Savings Opportunities
  5. Healthy Alternatives
```

**Error Handling**:
- API key validation
- Fallback to basic analysis
- Network error handling
- Rate limit management

---

## API Reference

### ReceiptAnalyzer Class

#### `__init__()`
Initialize the analyzer with OCR reader.

```python
analyzer = ReceiptAnalyzer()
```

#### `preprocess_image(image_path)`
Apply preprocessing to improve OCR accuracy.

**Parameters**:
- `image_path` (str): Path to receipt image

**Returns**:
- Preprocessed image (numpy array)

#### `perform_ocr(image_path)`
Extract text from receipt image.

**Parameters**:
- `image_path` (str): Path to receipt image

**Returns**:
- List of dictionaries with 'text' and 'confidence' keys

#### `parse_receipt_text(ocr_results)`
Parse OCR results to extract items and prices.

**Parameters**:
- `ocr_results` (list): Output from perform_ocr()

**Returns**:
- List of items with 'item', 'price', 'quantity'

#### `categorize_items(items)`
Categorize items based on keywords.

**Parameters**:
- `items` (list): Output from parse_receipt_text()

**Returns**:
- List of items with added 'category' field

#### `analyze_spending(categorized_items)`
Perform spending analysis.

**Parameters**:
- `categorized_items` (list): Output from categorize_items()

**Returns**:
- Dictionary with analysis results

#### `generate_insights(analysis, categorized_items)`
Generate basic insights without LLM.

**Parameters**:
- `analysis` (dict): Output from analyze_spending()
- `categorized_items` (list): Categorized items

**Returns**:
- None (prints to console)

#### `save_results(analysis, categorized_items)`
Save analysis results to files.

**Parameters**:
- `analysis` (dict): Analysis results
- `categorized_items` (list): Categorized items

**Returns**:
- Tuple of (csv_filename, json_filename)

#### `process_receipt(image_path)`
Complete processing pipeline.

**Parameters**:
- `image_path` (str): Path to receipt image

**Returns**:
- Analysis results dictionary or None

---

## Configuration

### Environment Variables

```bash
# Google Gemini API Key (optional)
export GEMINI_API_KEY="your_api_key_here"

# OCR Language (default: 'en')
export OCR_LANGUAGE="en"

# GPU Support (default: False)
export USE_GPU="False"
```

### Custom Categories

Edit `app.py` or `receipt_analyzer_cli.py`:

```python
categories = {
    'Your Category': ['keyword1', 'keyword2'],
    'Another Category': ['word1', 'word2', 'word3'],
    # Add more categories...
}
```

### Preprocessing Parameters

Adjust in `preprocess_image()` function:

```python
# Blur kernel size
blurred = cv2.GaussianBlur(gray, (5, 5), 0)  # Change (5,5)

# Threshold parameters
thresh = cv2.adaptiveThreshold(
    blurred, 255, 
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,  # or ADAPTIVE_THRESH_MEAN_C
    cv2.THRESH_BINARY, 
    11,  # Block size (must be odd)
    2    # Constant
)

# Contrast enhancement
contrast = cv2.convertScaleAbs(morph, 
    alpha=1.5,  # Contrast multiplier
    beta=0      # Brightness offset
)
```

---

## Advanced Usage

### Batch Processing

Process multiple receipts:

```python
import os
from receipt_analyzer_cli import ReceiptAnalyzer

analyzer = ReceiptAnalyzer()

for filename in os.listdir('receipts/'):
    if filename.endswith(('.jpg', '.png')):
        print(f"Processing {filename}...")
        analyzer.process_receipt(f'receipts/{filename}')
```

### Custom Output Format

Modify `save_results()`:

```python
def save_results(self, analysis, categorized_items):
    # Add custom fields
    summary = {
        'date': datetime.now().isoformat(),
        'store': 'Extract from OCR',
        'total': analysis['total_spending'],
        'items': categorized_items,
        # Add more fields...
    }
    
    # Save in different formats
    with open('output.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    # Or save to database
    # db.save(summary)
```

### Integration with Other Systems

```python
from receipt_analyzer_cli import ReceiptAnalyzer
import requests

analyzer = ReceiptAnalyzer()

# Process receipt
result = analyzer.process_receipt('receipt.jpg')

# Send to external API
response = requests.post(
    'https://your-api.com/expenses',
    json=result
)

# Or save to database
# db.expenses.insert(result)
```

---

## Performance Optimization

### Speed Improvements

1. **GPU Acceleration**:
```python
reader = easyocr.Reader(['en'], gpu=True)  # Requires CUDA
```

2. **Image Size Reduction**:
```python
def resize_image(img, max_width=1000):
    height, width = img.shape[:2]
    if width > max_width:
        ratio = max_width / width
        new_height = int(height * ratio)
        return cv2.resize(img, (max_width, new_height))
    return img
```

3. **Parallel Processing**:
```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=4) as executor:
    results = executor.map(analyzer.process_receipt, image_files)
```

### Memory Optimization

1. **Process images one at a time**
2. **Clear cache after processing**:
```python
import gc
gc.collect()
```

3. **Use image streaming** for large batches

### Accuracy Improvements

1. **Higher resolution images** (but not too large)
2. **Good lighting** - avoid shadows
3. **Flat surface** - no wrinkles or folds
4. **Clear text** - ensure receipt quality
5. **Multiple preprocessing** strategies
6. **Fine-tune thresholds** for specific receipt types

---

## Troubleshooting

### Common Issues

**Low OCR Accuracy**:
- Increase image resolution
- Adjust preprocessing parameters
- Try different threshold methods
- Use multiple OCR passes

**Incorrect Categorization**:
- Add more keywords to categories
- Use fuzzy matching for similar words
- Implement machine learning classifier

**Slow Processing**:
- Enable GPU acceleration
- Reduce image size
- Cache OCR models
- Process in parallel

**API Errors**:
- Check API key validity
- Verify network connection
- Handle rate limits
- Implement retry logic

---

## Best Practices

1. **Image Quality**: Always use clear, well-lit images
2. **Validation**: Verify extracted data manually for critical applications
3. **Error Handling**: Implement robust error handling for production use
4. **Logging**: Add logging for debugging and monitoring
5. **Testing**: Test with diverse receipt types
6. **Security**: Protect API keys and sensitive data
7. **Backups**: Save original images alongside results
8. **Updates**: Keep dependencies updated

---

For more information, see README.md and QUICKSTART.md
