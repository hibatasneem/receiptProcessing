"""
Receipt Analyzer - Command Line Version
Processes receipt images and generates spending analysis
"""

import cv2
import numpy as np
from PIL import Image
import easyocr
import pandas as pd
import re
import json
from datetime import datetime
import os
import sys

class ReceiptAnalyzer:
    def __init__(self):
        """Initialize the receipt analyzer with OCR reader"""
        print("Initializing OCR reader...")
        self.reader = easyocr.Reader(['en'], gpu=False)
        print("OCR reader ready!")
        
    def preprocess_image(self, image_path):
        """Apply preprocessing techniques to improve OCR accuracy"""
        print(f"Preprocessing image: {image_path}")
        
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not read image: {image_path}")
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply adaptive thresholding
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Apply morphological operations
        kernel = np.ones((1, 1), np.uint8)
        morph = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        # Increase contrast
        contrast = cv2.convertScaleAbs(morph, alpha=1.5, beta=0)
        
        return contrast
    
    def perform_ocr(self, image_path):
        """Perform OCR on the receipt image"""
        print("Performing OCR...")
        
        # Preprocess
        processed_img = self.preprocess_image(image_path)
        
        # Perform OCR
        results = self.reader.readtext(processed_img)
        
        # Extract text with confidence
        extracted_text = []
        for detection in results:
            text = detection[1]
            confidence = detection[2]
            extracted_text.append({
                'text': text,
                'confidence': confidence
            })
            print(f"  Detected: {text} (confidence: {confidence:.2f})")
        
        print(f"OCR complete! Found {len(extracted_text)} text elements.")
        return extracted_text
    
    def parse_receipt_text(self, ocr_results):
        """Parse OCR results to extract structured data"""
        print("\nParsing receipt data...")
        items = []
        
        # Patterns to match item with price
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
                    
                    # Filter out likely non-items
                    skip_words = ['total', 'subtotal', 'tax', 'date', 'time', 'cash', 'change', 'receipt']
                    if not any(word in item_name.lower() for word in skip_words) and len(item_name) > 2:
                        items.append({
                            'item': item_name,
                            'price': price,
                            'quantity': 1
                        })
                        print(f"  Found item: {item_name} - Rs {price}")
                        break
        
        # Alternative parsing if no items found
        if not items:
            print("  Using alternative parsing method...")
            text_parts = [item['text'].strip() for item in ocr_results if item['confidence'] > 0.6]
            
            for i, text in enumerate(text_parts):
                if re.match(r'^[A-Za-z]', text) and len(text) > 2:
                    for j in range(i+1, min(i+3, len(text_parts))):
                        price_match = re.match(r'^(?:Rs\.?|PKR|₨|\$)?\s*(\d+\.?\d*)$', text_parts[j])
                        if price_match:
                            try:
                                price = float(price_match.group(1))
                                if 0 < price < 100000:
                                    items.append({
                                        'item': text,
                                        'price': price,
                                        'quantity': 1
                                    })
                                    print(f"  Found item: {text} - Rs {price}")
                                    break
                            except:
                                pass
        
        print(f"\nParsed {len(items)} items successfully!")
        return items
    
    def categorize_items(self, items):
        """Categorize items based on keywords"""
        print("\nCategorizing items...")
        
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
                        print(f"  {item['item']} → {category}")
                        category_found = True
                        break
                if category_found:
                    break
            
            if not category_found:
                categorized_items.append({
                    **item,
                    'category': 'Other'
                })
                print(f"  {item['item']} → Other")
        
        return categorized_items
    
    def analyze_spending(self, categorized_items):
        """Analyze spending patterns"""
        print("\n" + "="*60)
        print("SPENDING ANALYSIS")
        print("="*60)
        
        if not categorized_items:
            print("No items to analyze!")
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
        
        # Print summary
        print(f"\n📊 TOTAL SPENDING: Rs {total_spending:.2f}")
        print(f"📦 TOTAL ITEMS: {len(df)}")
        print(f"💰 AVERAGE ITEM PRICE: Rs {df['price'].mean():.2f}")
        
        print("\n📈 CATEGORY BREAKDOWN:")
        print("-" * 60)
        for _, row in analysis.iterrows():
            print(f"{row['Category']:20} | Rs {row['Total Spending']:8.2f} | {row['Percentage']:5.1f}% | {row['Item Count']} items")
        
        return {
            'total_spending': total_spending,
            'category_analysis': analysis,
            'item_count': len(df),
            'avg_item_price': df['price'].mean(),
            'items_df': df
        }
    
    def generate_insights(self, analysis, categorized_items):
        """Generate basic insights without LLM"""
        print("\n" + "="*60)
        print("💡 INSIGHTS & RECOMMENDATIONS")
        print("="*60)
        
        total = analysis['total_spending']
        categories = analysis['category_analysis']
        
        # Top spending category
        top_category = categories.iloc[0]
        print(f"\n🎯 Top Spending Category: {top_category['Category']}")
        print(f"   Amount: Rs {top_category['Total Spending']:.2f} ({top_category['Percentage']:.1f}% of total)")
        
        # Identify potential overspending
        print("\n⚠️  Spending Alerts:")
        for _, cat in categories.iterrows():
            if cat['Percentage'] > 40:
                print(f"   • {cat['Category']} accounts for {cat['Percentage']:.1f}% of your spending")
                print(f"     Consider if this aligns with your budget priorities")
        
        # Budget recommendations
        print("\n💡 Recommendations:")
        print("   1. Review your top spending category for optimization opportunities")
        print("   2. Compare prices across different stores for frequently bought items")
        print("   3. Consider buying in bulk for non-perishable items")
        print("   4. Track your spending over time to identify patterns")
        
        # Savings opportunities
        print("\n💰 Potential Savings:")
        expensive_items = sorted(categorized_items, key=lambda x: x['price'], reverse=True)[:3]
        print("   Top 3 most expensive items:")
        for i, item in enumerate(expensive_items, 1):
            print(f"   {i}. {item['item']}: Rs {item['price']:.2f}")
            print(f"      Consider: Generic brands, bulk buying, or sales")
    
    def save_results(self, analysis, categorized_items):
        """Save analysis results to files"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save items to CSV
        df = pd.DataFrame(categorized_items)
        csv_filename = f'receipt_analysis_{timestamp}.csv'
        df.to_csv(csv_filename, index=False)
        print(f"\n✅ Results saved to: {csv_filename}")
        
        # Save summary to JSON
        summary = {
            'timestamp': timestamp,
            'total_spending': float(analysis['total_spending']),
            'item_count': int(analysis['item_count']),
            'avg_item_price': float(analysis['avg_item_price']),
            'categories': analysis['category_analysis'].to_dict('records'),
            'items': categorized_items
        }
        
        json_filename = f'receipt_summary_{timestamp}.json'
        with open(json_filename, 'w') as f:
            json.dump(summary, f, indent=2)
        print(f"✅ Summary saved to: {json_filename}")
        
        return csv_filename, json_filename
    
    def process_receipt(self, image_path):
        """Main processing pipeline"""
        print("\n" + "="*60)
        print("🧾 RECEIPT ANALYZER - PROCESSING PIPELINE")
        print("="*60 + "\n")
        
        try:
            # Step 1: OCR
            ocr_results = self.perform_ocr(image_path)
            
            # Step 2: Parse
            items = self.parse_receipt_text(ocr_results)
            
            if not items:
                print("\n❌ ERROR: Could not extract items from receipt.")
                print("Tips:")
                print("  - Ensure the image is clear and well-lit")
                print("  - Check that text is readable")
                print("  - Try a different image")
                return None
            
            # Step 3: Categorize
            categorized_items = self.categorize_items(items)
            
            # Step 4: Analyze
            analysis = self.analyze_spending(categorized_items)
            
            # Step 5: Generate insights
            self.generate_insights(analysis, categorized_items)
            
            # Step 6: Save results
            self.save_results(analysis, categorized_items)
            
            print("\n" + "="*60)
            print("✅ PROCESSING COMPLETE!")
            print("="*60 + "\n")
            
            return analysis
            
        except Exception as e:
            print(f"\n❌ ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            return None


def main():
    """Main function"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║         🧾 SMART RECEIPT ANALYZER - CLI VERSION 🧾           ║
║                                                              ║
║  AI-Powered Expense Tracking & Budgeting Assistant          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Check command line arguments
    if len(sys.argv) < 2:
        print("Usage: python receipt_analyzer_cli.py <receipt_image_path>")
        print("\nExample: python receipt_analyzer_cli.py sample_receipt.jpg")
        
        # Check for sample images
        sample_images = [f for f in os.listdir('.') if f.endswith(('.jpg', '.jpeg', '.png', '.bmp'))]
        if sample_images:
            print(f"\n📸 Found {len(sample_images)} image(s) in current directory:")
            for img in sample_images:
                print(f"   • {img}")
            print("\nTry: python receipt_analyzer_cli.py " + sample_images[0])
        
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    # Check if file exists
    if not os.path.exists(image_path):
        print(f"❌ ERROR: File not found: {image_path}")
        sys.exit(1)
    
    # Initialize analyzer
    analyzer = ReceiptAnalyzer()
    
    # Process receipt
    result = analyzer.process_receipt(image_path)
    
    if result:
        print("\n🎉 Success! Check the generated CSV and JSON files for detailed results.")
    else:
        print("\n⚠️  Processing failed. Please check the errors above.")


if __name__ == "__main__":
    main()
