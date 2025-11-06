print("Testing face_recognition_models import...")
try:
    import face_recognition_models
    print(f"✓ Successfully imported! Location: {face_recognition_models.__file__}")
    
    print("\nTesting model location functions...")
    try:
        model1 = face_recognition_models.pose_predictor_model_location()
        print(f"✓ pose_predictor_model_location: {model1}")
    except Exception as e:
        print(f"✗ pose_predictor_model_location failed: {e}")
    
    try:
        model2 = face_recognition_models.pose_predictor_five_point_model_location()
        print(f"✓ pose_predictor_five_point_model_location: {model2}")
    except Exception as e:
        print(f"✗ pose_predictor_five_point_model_location failed: {e}")
    
    try:
        model3 = face_recognition_models.cnn_face_detector_model_location()
        print(f"✓ cnn_face_detector_model_location: {model3}")
    except Exception as e:
        print(f"✗ cnn_face_detector_model_location failed: {e}")
    
    try:
        model4 = face_recognition_models.face_recognition_model_location()
        print(f"✓ face_recognition_model_location: {model4}")
    except Exception as e:
        print(f"✗ face_recognition_model_location failed: {e}")
    
except Exception as e:
    print(f"✗ Failed to import: {e}")
    import traceback
    traceback.print_exc()
