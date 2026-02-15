"""
Sample Receipt Generator
Creates a realistic receipt image for testing the analyzer
"""

from PIL import Image, ImageDraw, ImageFont
import random

def create_sample_receipt(filename='sample_receipt.jpg'):
    """Create a sample receipt image"""
    
    # Create image
    width, height = 600, 1000
    img = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(img)
    
    # Try to use a monospace font, fallback to default
    try:
        font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 24)
        font_medium = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 18)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 14)
    except:
        font_large = ImageFont.load_default()
        font_medium = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # Store name
    y_position = 30
    draw.text((width//2, y_position), "FRESH MART", fill='black', 
              font=font_large, anchor='mt')
    
    y_position += 40
    draw.text((width//2, y_position), "123 Main Street", fill='black', 
              font=font_small, anchor='mt')
    
    y_position += 25
    draw.text((width//2, y_position), "Tel: 021-1234567", fill='black', 
              font=font_small, anchor='mt')
    
    # Date and time
    y_position += 40
    draw.line([(50, y_position), (width-50, y_position)], fill='black', width=2)
    y_position += 20
    draw.text((width//2, y_position), "Date: 15-02-2026  Time: 14:30", fill='black', 
              font=font_small, anchor='mt')
    
    y_position += 30
    draw.line([(50, y_position), (width-50, y_position)], fill='black', width=2)
    
    # Items
    items = [
        ("Milk 1L", 250.00),
        ("Bread Whole Wheat", 120.00),
        ("Eggs Dozen", 280.00),
        ("Chicken Breast 1kg", 850.00),
        ("Tomatoes 500g", 80.00),
        ("Potatoes 1kg", 60.00),
        ("Rice Basmati 5kg", 1200.00),
        ("Cooking Oil 1L", 450.00),
        ("Tea Bags", 350.00),
        ("Sugar 1kg", 180.00),
        ("Chocolate Bar", 150.00),
        ("Chips", 100.00),
        ("Orange Juice 1L", 280.00),
        ("Soap Bar", 90.00),
        ("Tissues Box", 120.00),
    ]
    
    y_position += 30
    draw.text((60, y_position), "ITEM", fill='black', font=font_medium)
    draw.text((width-150, y_position), "PRICE", fill='black', font=font_medium)
    
    y_position += 30
    draw.line([(50, y_position), (width-50, y_position)], fill='black', width=1)
    
    total = 0
    y_position += 20
    
    for item_name, price in items:
        total += price
        draw.text((60, y_position), item_name, fill='black', font=font_small)
        draw.text((width-150, y_position), f"Rs {price:.2f}", fill='black', font=font_small)
        y_position += 25
    
    # Total
    y_position += 20
    draw.line([(50, y_position), (width-50, y_position)], fill='black', width=2)
    y_position += 25
    draw.text((60, y_position), "TOTAL:", fill='black', font=font_large)
    draw.text((width-150, y_position), f"Rs {total:.2f}", fill='black', font=font_large)
    
    # Footer
    y_position += 60
    draw.line([(50, y_position), (width-50, y_position)], fill='black', width=1)
    y_position += 25
    draw.text((width//2, y_position), "Thank you for shopping!", fill='black', 
              font=font_small, anchor='mt')
    y_position += 25
    draw.text((width//2, y_position), "Visit us again!", fill='black', 
              font=font_small, anchor='mt')
    
    # Save image
    img.save(filename)
    print(f"✅ Sample receipt created: {filename}")
    print(f"   Total items: {len(items)}")
    print(f"   Total amount: Rs {total:.2f}")
    
    return filename

if __name__ == "__main__":
    create_sample_receipt()
