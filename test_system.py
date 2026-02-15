#!/usr/bin/env python3
"""
Test script to verify installation
"""

import sys

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing imports...")
    print("-" * 60)
    
    required_modules = {
        'cv2': 'opencv-python-headless',
        'PIL': 'Pillow',
        'easyocr': 'easyocr',
        'pandas': 'pandas',
        'plotly': 'plotly',
        'numpy': 'numpy',
        'streamlit': 'streamlit',
        'google.generativeai': 'google-generativeai'
    }
    
    failed = []
    
    for module, package in required_modules.items():
        try:
            __import__(module)
            print(f"✅ {module:25} OK")
        except ImportError:
            print(f"❌ {module:25} FAILED (install: pip install {package})")
            failed.append(package)
    
    print("-" * 60)
    
    if failed:
        print(f"\n❌ {len(failed)} module(s) failed to import!")
        print("\nInstall missing modules with:")
        print(f"   pip install {' '.join(set(failed))}")
        return False
    else:
        print("\n✅ All modules imported successfully!")
        return True

def test_ocr_reader():
    """Test OCR reader initialization"""
    print("\n🔍 Testing OCR reader...")
    print("-" * 60)
    
    try:
        import easyocr
        print("Initializing EasyOCR reader (this may take a moment)...")
        reader = easyocr.Reader(['en'], gpu=False, verbose=False)
        print("✅ OCR reader initialized successfully!")
        return True
    except Exception as e:
        print(f"❌ OCR reader failed: {str(e)}")
        return False

def test_sample_receipt():
    """Test sample receipt creation"""
    print("\n📸 Testing sample receipt creation...")
    print("-" * 60)
    
    try:
        from create_sample_receipt import create_sample_receipt
        filename = create_sample_receipt('test_receipt.jpg')
        print(f"✅ Sample receipt created: {filename}")
        
        # Clean up
        import os
        if os.path.exists('test_receipt.jpg'):
            os.remove('test_receipt.jpg')
            print("✅ Test file cleaned up")
        
        return True
    except Exception as e:
        print(f"❌ Sample receipt creation failed: {str(e)}")
        return False

def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║              🧾 RECEIPT ANALYZER - SYSTEM TEST 🧾            ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    results = []
    
    # Test 1: Imports
    results.append(("Module Imports", test_imports()))
    
    # Test 2: OCR Reader (only if imports passed)
    if results[0][1]:
        results.append(("OCR Reader", test_ocr_reader()))
    
    # Test 3: Sample Receipt
    if results[0][1]:
        results.append(("Sample Receipt", test_sample_receipt()))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:20} {status}")
    
    print("=" * 60)
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print("\n🎉 All tests passed! System is ready to use.")
        print("\n🚀 Run the application:")
        print("   streamlit run app.py")
        print("   or")
        print("   python receipt_analyzer_cli.py sample_receipt.jpg")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        print("\n💡 Try running:")
        print("   pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(main())
