"""Test if face_recognition library works"""

print("Step 1: Attempting to import face_recognition...")
try:
    import face_recognition
    print("✓ face_recognition imported successfully!")
    print(f"Version: {face_recognition.__version__ if hasattr(face_recognition, '__version__') else 'Unknown'}")
except Exception as e:
    print(f"✗ Failed to import face_recognition: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

print("\nStep 2: Attempting to import dlib...")
try:
    import dlib
    print("✓ dlib imported successfully!")
    print(f"Version: {dlib.__version__ if hasattr(dlib, '__version__') else 'Unknown'}")
    print(f"CUDA available: {dlib.CUDA_AVAILABLE if hasattr(dlib, 'CUDA_AVAILABLE') else 'Unknown'}")
except Exception as e:
    print(f"✗ Failed to import dlib: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

print("\nStep 3: Testing face_recognition basic function...")
try:
    # Try to call a basic function
    import numpy as np
    test_image = np.zeros((100, 100, 3), dtype=np.uint8)
    face_locations = face_recognition.face_locations(test_image)
    print(f"✓ face_recognition.face_locations() works! Found {len(face_locations)} faces in test image")
except Exception as e:
    print(f"✗ Failed to use face_recognition: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

print("\n" + "="*60)
print("✓✓✓ ALL TESTS PASSED! face_recognition library is working!")
print("="*60)
