import sys
import os

# Find site-packages
site_packages = [p for p in sys.path if 'site-packages' in p][0]
print(f"Site-packages: {site_packages}")

# Check face_recognition_models
face_rec_models = os.path.join(site_packages, 'face_recognition_models', 'models')
print(f"\nModels directory: {face_rec_models}")
print(f"Exists: {os.path.exists(face_rec_models)}")

if os.path.exists(face_rec_models):
    files = os.listdir(face_rec_models)
    print(f"Files in models directory ({len(files)}):")
    for f in files:
        fpath = os.path.join(face_rec_models, f)
        size = os.path.getsize(fpath) / (1024*1024)  # MB
        print(f"  - {f} ({size:.2f} MB)")
else:
    print("Models directory does not exist!")
