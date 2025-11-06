"""
Test script to verify all dependencies are installed correctly
"""

import sys

def test_imports():
    """Test importing all required packages"""
    
    print("Testing imports...")
    print("=" * 60)
    
    tests = [
        ("CustomTkinter (GUI)", "customtkinter"),
        ("Pandas (Data)", "pandas"),
        ("OpenPyXL (Excel)", "openpyxl"),
        ("NumPy (Arrays)", "numpy"),
        ("Pillow (Images)", "PIL"),
        ("OpenCV (Vision)", "cv2"),
        ("Matplotlib (Charts)", "matplotlib"),
        ("Seaborn (Charts)", "seaborn"),
        ("BCrypt (Security)", "bcrypt"),
        ("ReportLab (PDF)", "reportlab"),
        ("Face Recognition", "face_recognition"),
        ("DLib", "dlib"),
    ]
    
    passed = 0
    failed = 0
    
    for name, module in tests:
        try:
            __import__(module)
            print(f"✓ {name:30} ... OK")
            passed += 1
        except ImportError as e:
            print(f"✗ {name:30} ... FAILED ({str(e)})")
            failed += 1
    
    print("=" * 60)
    print(f"\nResults: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("\n🎉 All dependencies installed successfully!")
        return 0
    else:
        print(f"\n⚠️  {failed} dependencies missing")
        return 1

if __name__ == "__main__":
    sys.exit(test_imports())
