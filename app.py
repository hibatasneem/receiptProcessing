import streamlit as st
import cv2
import numpy as np
from PIL import Image
import easyocr
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import re
from datetime import datetime
import json
import google.generativeai as genai
import os

# Page configuration
st.set_page_config(
    page_title="Smart Receipt Analyzer",
    page_icon="🧾",
    layout="wide"
)

# Initialize EasyOCR reader (cached to avoid reloading)
@st.cache_resource
def load_ocr_reader():
    return easyocr.Reader(['en'], gpu=False)

# Image preprocessing functions
def preprocess_image(image):
    """Apply various preprocessing techniques to improve OCR accuracy"""
    # Convert PIL Image to numpy array
    img_array = np.array(image)
    
    # Convert to grayscale
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    
    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Apply adaptive thresholding
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY, 11, 2
    )
    
    # Apply morphological operations to clean up
    kernel = np.ones((1, 1), np.uint8)
    morph = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    
    # Increase contrast
    contrast = cv2.convertScaleAbs(morph, alpha=1.5, beta=0)
    
    return contrast

def perform_ocr(image):
    """Perform OCR on preprocessed image"""
    reader = load_ocr_reader()
    
    # Preprocess the image
    processed_img = preprocess_image(image)
    
    # Perform OCR
    results = reader.readtext(processed_img)
    
    # Extract text
    extracted_text = []
    for detection in results:
        text = detection[1]
        confidence = detection[2]
        extracted_text.append({
            'text': text,
            'confidence': confidence
        })
    
    return extracted_text, processed_img

def parse_receipt_text(ocr_results):
    """Parse OCR results to extract structured data"""
    items = []
    
    # Combine all text
    full_text = ' '.join([item['text'] for item in ocr_results])
    
    # Pattern to match item with price (various formats)
    # Matches patterns like: "Item Name 12.99" or "Item Name $12.99" or "Item Name Rs 12.99"
    patterns = [
        r'([A-Za-z][A-Za-z\s&\'-]+)\s+(?:Rs\.?|PKR|₨|\$)?\s*(\d+\.?\d*)',
        r'([A-Za-z][A-Za-z\s&\'-]+)\s+(\d+\.\d{2})',
        r'([A-Za-z][A-Za-z\s&\'-]+)\s+(\d+)',
    ]
    
    # Try to extract individual lines
    for ocr_item in ocr_results:
        text = ocr_item['text']
        confidence = ocr_item['confidence']
        
        # Skip very short text or low confidence
        if len(text) < 3 or confidence < 0.5:
            continue
        
        # Try each pattern
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                item_name = match.group(1).strip()
                price = float(match.group(2))
                
                # Filter out likely non-items (dates, totals, etc.)
                skip_words = ['total', 'subtotal', 'tax', 'date', 'time', 'cash', 'change', 'receipt']
                if not any(word in item_name.lower() for word in skip_words) and len(item_name) > 2:
                    items.append({
                        'item': item_name,
                        'price': price,
                        'quantity': 1  # Default quantity
                    })
                break
    
    # If no items found, try a more aggressive approach
    if not items:
        # Look for any price-like numbers
        price_pattern = r'(\d+\.?\d*)'
        text_parts = []
        
        for ocr_item in ocr_results:
            text = ocr_item['text'].strip()
            if text and ocr_item['confidence'] > 0.6:
                text_parts.append(text)
        
        # Try to pair text with numbers
        for i, text in enumerate(text_parts):
            if re.match(r'^[A-Za-z]', text) and len(text) > 2:
                # Check next few items for a price
                for j in range(i+1, min(i+3, len(text_parts))):
                    price_match = re.match(r'^(?:Rs\.?|PKR|₨|\$)?\s*(\d+\.?\d*)$', text_parts[j])
                    if price_match:
                        try:
                            price = float(price_match.group(1))
                            if 0 < price < 100000:  # Reasonable price range
                                items.append({
                                    'item': text,
                                    'price': price,
                                    'quantity': 1
                                })
                                break
                        except:
                            pass
    
    return items

def categorize_items(items):
    """Categorize items based on keywords"""
    categories = {
        'Groceries': ['milk', 'bread', 'egg', 'butter', 'cheese', 'yogurt', 'flour', 'sugar', 'salt', 'oil', 'rice', 'pasta'],
        'Snacks': ['chips', 'chocolate', 'candy', 'cookie', 'biscuit', 'wafer', 'snack', 'crisp', 'popcorn'],
        'Beverages': ['water', 'juice', 'soda', 'coffee', 'tea', 'drink', 'cola', 'pepsi', 'sprite', 'fanta'],
        'Meat & Seafood': ['chicken', 'beef', 'mutton', 'fish', 'meat', 'lamb', 'pork', 'seafood', 'shrimp'],
        'Fruits & Vegetables': ['apple', 'banana', 'orange', 'tomato', 'potato', 'onion', 'carrot', 'fruit', 'vegetable'],
        'Bakery': ['cake', 'pastry', 'donut', 'muffin', 'croissant', 'bun', 'roll'],
        'Personal Care': ['soap', 'shampoo', 'toothpaste', 'tissue', 'lotion', 'cream', 'deodorant'],
        'Household': ['detergent', 'cleaner', 'bleach', 'paper', 'towel', 'bag', 'wrap', 'foil'],
        'Other': []
    }
    
    categorized_items = []
    
    for item in items:
        item_name_lower = item['item'].lower()
        category_found = False
        
        for category, keywords in categories.items():
            if category == 'Other':
                continue
            for keyword in keywords:
                if keyword in item_name_lower:
                    categorized_items.append({
                        **item,
                        'category': category
                    })
                    category_found = True
                    break
            if category_found:
                break
        
        if not category_found:
            categorized_items.append({
                **item,
                'category': 'Other'
            })
    
    return categorized_items

def analyze_spending(categorized_items):
    """Analyze spending patterns"""
    if not categorized_items:
        return None
    
    df = pd.DataFrame(categorized_items)
    
    # Calculate total spending per category
    category_spending = df.groupby('category')['price'].sum().reset_index()
    category_spending.columns = ['Category', 'Total Spending']
    category_spending = category_spending.sort_values('Total Spending', ascending=False)
    
    # Calculate overall total
    total_spending = df['price'].sum()
    
    # Calculate percentages
    category_spending['Percentage'] = (category_spending['Total Spending'] / total_spending * 100).round(2)
    
    # Item count per category
    category_counts = df.groupby('category').size().reset_index()
    category_counts.columns = ['Category', 'Item Count']
    
    # Merge
    analysis = category_spending.merge(category_counts, on='Category')
    
    return {
        'total_spending': total_spending,
        'category_analysis': analysis,
        'item_count': len(df),
        'avg_item_price': df['price'].mean()
    }

def get_llm_advice(analysis, categorized_items):
    """Get personalized budgeting advice from Gemini LLM"""
    
    # Prepare data summary for LLM
    summary = {
        'total_spending': analysis['total_spending'],
        'total_items': analysis['item_count'],
        'average_price': analysis['avg_item_price'],
        'categories': analysis['category_analysis'].to_dict('records'),
        'items': categorized_items[:20]  # Send first 20 items
    }
    
    prompt = f"""
As a financial advisor, analyze this receipt and provide personalized budgeting advice.

Receipt Summary:
- Total Spending: Rs {summary['total_spending']:.2f}
- Total Items: {summary['total_items']}
- Average Item Price: Rs {summary['average_price']:.2f}

Category Breakdown:
{json.dumps(summary['categories'], indent=2)}

Sample Items:
{json.dumps(summary['items'], indent=2)}

Please provide:
1. **Overall Assessment**: Brief overview of the spending pattern
2. **Key Insights**: 3-4 specific observations about the purchases
3. **Budget Recommendations**: Practical advice on how to optimize spending
4. **Savings Opportunities**: Specific areas where money could be saved
5. **Healthy Alternatives**: If applicable, suggest healthier or more economical choices

Keep the advice practical, specific, and actionable. Use a friendly, supportive tone.
"""
    
    try:
        # Configure Gemini API
        api_key = os.getenv('GEMINI_API_KEY', '')
        
        if not api_key:
            return """
**⚠️ LLM Analysis Unavailable**

To get AI-powered budgeting advice, please set your Gemini API key:
1. Get a free API key from: https://makersuite.google.com/app/apikey
2. Set it as an environment variable: `GEMINI_API_KEY=your_key_here`

**Quick Insights Based on Your Receipt:**
- Total Spending: Rs {:.2f}
- You purchased {} items across {} categories
- Consider reviewing your highest spending category for potential savings
""".format(summary['total_spending'], summary['total_items'], len(summary['categories']))
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)
        
        return response.text
    
    except Exception as e:
        return f"""
**Analysis Summary (LLM unavailable: {str(e)})**

**Spending Overview:**
- Total: Rs {summary['total_spending']:.2f}
- Items: {summary['total_items']}
- Average per item: Rs {summary['average_price']:.2f}

**Top Categories:**
{chr(10).join([f"- {cat['Category']}: Rs {cat['Total Spending']:.2f} ({cat['Percentage']}%)" for cat in summary['categories'][:3]])}

**Quick Tips:**
- Review your highest spending categories
- Look for bulk buying opportunities
- Consider generic brands for savings
- Plan meals to reduce impulse purchases
"""

# Streamlit UI
def main():
    st.title("🧾 Smart Receipt Analyzer")
    st.markdown("### AI-Powered Expense Tracking & Budgeting Assistant")
    
    # Sidebar
    with st.sidebar:
        st.header("📋 About")
        st.info("""
        This app helps you:
        - 📸 Extract text from receipts using OCR
        - 🏷️ Categorize expenses automatically
        - 📊 Analyze spending patterns
        - 💡 Get AI-powered budgeting advice
        """)
        
        st.header("⚙️ Settings")
        show_preprocessed = st.checkbox("Show preprocessed image", value=False)
        show_raw_ocr = st.checkbox("Show raw OCR output", value=False)
        
        st.header("🔑 API Configuration")
        api_key = st.text_input("Gemini API Key (optional)", type="password", 
                                help="Get your free key from https://makersuite.google.com/app/apikey")
        if api_key:
            os.environ['GEMINI_API_KEY'] = api_key
    
    # Main content
    uploaded_file = st.file_uploader(
        "Upload Receipt Image", 
        type=['png', 'jpg', 'jpeg', 'bmp'],
        help="Upload a clear image of your receipt"
    )
    
    if uploaded_file is not None:
        # Display original image
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📸 Original Receipt")
            image = Image.open(uploaded_file)
            st.image(image, use_container_width=True)
        
        # Process button
        if st.button("🚀 Analyze Receipt", type="primary"):
            with st.spinner("Processing receipt..."):
                # Perform OCR
                ocr_results, processed_img = perform_ocr(image)
                
                with col2:
                    if show_preprocessed:
                        st.subheader("🔧 Preprocessed Image")
                        st.image(processed_img, use_container_width=True)
                
                if show_raw_ocr:
                    with st.expander("📝 Raw OCR Output"):
                        st.json(ocr_results)
                
                # Parse receipt
                items = parse_receipt_text(ocr_results)
                
                if not items:
                    st.error("❌ Could not extract items from receipt. Please try with a clearer image.")
                    st.info("💡 Tips: Ensure good lighting, avoid shadows, and capture the entire receipt clearly.")
                    return
                
                st.success(f"✅ Successfully extracted {len(items)} items!")
                
                # Categorize items
                categorized_items = categorize_items(items)
                
                # Analyze spending
                analysis = analyze_spending(categorized_items)
                
                # Display results in tabs
                tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🛍️ Items", "📈 Analytics", "💡 AI Advice"])
                
                with tab1:
                    st.subheader("💰 Spending Summary")
                    
                    metric_col1, metric_col2, metric_col3 = st.columns(3)
                    with metric_col1:
                        st.metric("Total Spending", f"Rs {analysis['total_spending']:.2f}")
                    with metric_col2:
                        st.metric("Total Items", analysis['item_count'])
                    with metric_col3:
                        st.metric("Avg Price", f"Rs {analysis['avg_item_price']:.2f}")
                    
                    st.subheader("🏷️ Category Breakdown")
                    st.dataframe(
                        analysis['category_analysis'],
                        use_container_width=True,
                        hide_index=True
                    )
                
                with tab2:
                    st.subheader("🛍️ All Items")
                    items_df = pd.DataFrame(categorized_items)
                    items_df = items_df[['item', 'price', 'category', 'quantity']]
                    items_df.columns = ['Item', 'Price (Rs)', 'Category', 'Quantity']
                    st.dataframe(items_df, use_container_width=True, hide_index=True)
                    
                    # Download button
                    csv = items_df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download as CSV",
                        data=csv,
                        file_name=f"receipt_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                
                with tab3:
                    st.subheader("📈 Spending Analytics")
                    
                    # Pie chart
                    fig_pie = px.pie(
                        analysis['category_analysis'],
                        values='Total Spending',
                        names='Category',
                        title='Spending Distribution by Category',
                        hole=0.4
                    )
                    st.plotly_chart(fig_pie, use_container_width=True)
                    
                    # Bar chart
                    fig_bar = px.bar(
                        analysis['category_analysis'],
                        x='Category',
                        y='Total Spending',
                        title='Category-wise Spending',
                        color='Total Spending',
                        color_continuous_scale='Blues'
                    )
                    st.plotly_chart(fig_bar, use_container_width=True)
                    
                    # Item count by category
                    fig_items = px.bar(
                        analysis['category_analysis'],
                        x='Category',
                        y='Item Count',
                        title='Number of Items per Category',
                        color='Item Count',
                        color_continuous_scale='Greens'
                    )
                    st.plotly_chart(fig_items, use_container_width=True)
                
                with tab4:
                    st.subheader("💡 AI-Powered Budgeting Advice")
                    
                    with st.spinner("Generating personalized advice..."):
                        advice = get_llm_advice(analysis, categorized_items)
                        st.markdown(advice)
                    
                    st.divider()
                    st.caption("💡 This advice is AI-generated. Always consult with a financial advisor for important decisions.")
    
    else:
        # Landing page
        st.markdown("""
        ### 🚀 Get Started
        
        Upload a receipt image to begin analyzing your expenses!
        
        **Features:**
        - 🔍 **Smart OCR**: Extracts text from receipt images automatically
        - 🏷️ **Auto-Categorization**: Organizes items into meaningful categories
        - 📊 **Visual Analytics**: Interactive charts and graphs
        - 🤖 **AI Advice**: Personalized budgeting recommendations
        
        **Tips for best results:**
        - Use clear, well-lit images
        - Ensure the entire receipt is visible
        - Avoid shadows and glare
        - Higher resolution images work better
        """)
        
        # Sample images section
        st.markdown("### 📸 Sample Receipts")
        st.info("Don't have a receipt handy? Try the app with a sample receipt image!")

if __name__ == "__main__":
    main()
