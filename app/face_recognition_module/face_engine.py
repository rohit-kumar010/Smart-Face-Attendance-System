"""
Smart Face Attendance System - Face Recognition Engine (Core Module)
Handles face detection, encoding generation, and face matching using dlib and face_recognition
"""

import face_recognition
import cv2
import numpy as np
import pickle
import os
from pathlib import Path
from datetime import datetime

from app import config
from app.backend.logger import get_logger, log_face_recognition

# Get logger
logger = get_logger("face_engine")

class FaceRecognitionEngine:
    """Core face recognition engine"""
    
    def __init__(self):
        """Initialize face recognition engine"""
        self.face_database_dir = config.FACE_DB_DIR
        self.tolerance = config.FACE_RECOGNITION_TOLERANCE
        self.model = config.FACE_RECOGNITION_MODEL
        self.known_face_encodings = []
        self.known_face_ids = []
        
        # Ensure face database directory exists
        os.makedirs(self.face_database_dir, exist_ok=True)
        
        logger.info(f"Face Recognition Engine initialized")
        logger.info(f"Model: {self.model}, Tolerance: {self.tolerance}")
    
    # ============================================================
    # FACE DETECTION
    # ============================================================
    
    def detect_faces(self, image, model="hog"):
        """
        Detect faces in an image
        
        Args:
            image: numpy array (BGR format from OpenCV)
            model: Detection model - "hog" (faster, CPU) or "cnn" (accurate, needs GPU)
            
        Returns:
            list: List of face locations [(top, right, bottom, left), ...]
        """
        try:
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Detect faces
            face_locations = face_recognition.face_locations(rgb_image, model=model)
            
            logger.debug(f"Detected {len(face_locations)} face(s) using {model} model")
            return face_locations
            
        except Exception as e:
            logger.error(f"Face detection error: {e}")
            return []
    
    def detect_faces_and_landmarks(self, image, model="hog"):
        """
        Detect faces and facial landmarks
        
        Args:
            image: numpy array (BGR format)
            model: Detection model
            
        Returns:
            tuple: (face_locations, face_landmarks)
        """
        try:
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Detect faces
            face_locations = face_recognition.face_locations(rgb_image, model=model)
            
            # Get facial landmarks
            face_landmarks_list = face_recognition.face_landmarks(rgb_image, face_locations)
            
            logger.debug(f"Detected {len(face_locations)} face(s) with landmarks")
            return face_locations, face_landmarks_list
            
        except Exception as e:
            logger.error(f"Face detection with landmarks error: {e}")
            return [], []
    
    def get_largest_face(self, face_locations):
        """
        Get the largest face from detected faces
        
        Args:
            face_locations: List of face locations
            
        Returns:
            tuple: Largest face location or None
        """
        if not face_locations:
            return None
        
        # Calculate area for each face
        areas = []
        for (top, right, bottom, left) in face_locations:
            width = right - left
            height = bottom - top
            area = width * height
            areas.append(area)
        
        # Return face with largest area
        largest_index = areas.index(max(areas))
        return face_locations[largest_index]
    
    # ============================================================
    # FACE ENCODING
    # ============================================================
    
    def generate_encoding(self, image, face_location=None, num_jitters=1):
        """
        Generate face encoding from image
        
        Args:
            image: numpy array (BGR format)
            face_location: Optional face location (top, right, bottom, left)
            num_jitters: Number of times to re-sample (higher = more accurate but slower)
            
        Returns:
            numpy array: 128-dimensional face encoding or None
        """
        try:
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # If no face location provided, detect faces
            if face_location is None:
                face_locations = self.detect_faces(image, model=self.model)
                if not face_locations:
                    logger.warning("No face detected for encoding")
                    return None
                # Use largest face
                face_location = self.get_largest_face(face_locations)
            
            # Generate encoding
            face_encodings = face_recognition.face_encodings(
                rgb_image,
                known_face_locations=[face_location],
                num_jitters=num_jitters
            )
            
            if face_encodings:
                logger.debug("Face encoding generated successfully")
                return face_encodings[0]
            else:
                logger.warning("Failed to generate face encoding")
                return None
                
        except Exception as e:
            logger.error(f"Encoding generation error: {e}")
            return None
    
    def generate_multiple_encodings(self, images, num_jitters=1):
        """
        Generate encodings for multiple images of the same person
        
        Args:
            images: List of numpy arrays (BGR format)
            num_jitters: Number of re-samples per image
            
        Returns:
            list: List of face encodings
        """
        encodings = []
        
        for i, image in enumerate(images):
            logger.debug(f"Processing image {i+1}/{len(images)}")
            encoding = self.generate_encoding(image, num_jitters=num_jitters)
            if encoding is not None:
                encodings.append(encoding)
        
        logger.info(f"Generated {len(encodings)} encodings from {len(images)} images")
        return encodings
    
    def average_encodings(self, encodings):
        """
        Calculate average of multiple encodings
        
        Args:
            encodings: List of face encodings
            
        Returns:
            numpy array: Average encoding
        """
        if not encodings:
            return None
        
        return np.mean(encodings, axis=0)
    
    # ============================================================
    # FACE MATCHING
    # ============================================================
    
    def compare_faces(self, known_encoding, unknown_encoding, tolerance=None):
        """
        Compare two face encodings
        
        Args:
            known_encoding: Known face encoding
            unknown_encoding: Unknown face encoding to compare
            tolerance: Matching tolerance (lower = stricter, default from config)
            
        Returns:
            tuple: (is_match, distance)
        """
        if tolerance is None:
            tolerance = self.tolerance
        
        # Calculate face distance
        face_distance = face_recognition.face_distance([known_encoding], unknown_encoding)[0]
        
        # Check if match
        is_match = face_distance <= tolerance
        
        # Calculate confidence percentage (inverse of distance)
        confidence = (1 - face_distance) * 100
        
        logger.debug(f"Face comparison: distance={face_distance:.3f}, match={is_match}, confidence={confidence:.1f}%")
        
        return is_match, face_distance, confidence
    
    def find_best_match(self, unknown_encoding, known_encodings, known_ids, tolerance=None):
        """
        Find best matching face from known faces
        
        Args:
            unknown_encoding: Unknown face encoding
            known_encodings: List of known face encodings
            known_ids: List of corresponding user IDs
            tolerance: Matching tolerance
            
        Returns:
            dict: Best match info or None
        """
        if not known_encodings:
            logger.warning("No known encodings to compare")
            return None
        
        if tolerance is None:
            tolerance = self.tolerance
        
        # Calculate distances to all known faces
        face_distances = face_recognition.face_distance(known_encodings, unknown_encoding)
        
        # Get best match index
        best_match_index = np.argmin(face_distances)
        best_distance = face_distances[best_match_index]
        
        # Check if within tolerance
        if best_distance <= tolerance:
            confidence = (1 - best_distance) * 100
            
            match_info = {
                "user_id": known_ids[best_match_index],
                "distance": float(best_distance),
                "confidence": float(confidence),
                "match": True
            }
            
            logger.info(f"Best match found: User ID {match_info['user_id']}, confidence {confidence:.1f}%")
            return match_info
        else:
            logger.info(f"No match found (best distance: {best_distance:.3f})")
            return None
    
    def recognize_faces(self, image, tolerance=None):
        """
        Recognize all faces in an image
        
        Args:
            image: numpy array (BGR format)
            tolerance: Matching tolerance
            
        Returns:
            list: List of recognition results
        """
        try:
            # Detect faces
            face_locations = self.detect_faces(image, model=self.model)
            
            if not face_locations:
                return []
            
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Generate encodings for all detected faces
            face_encodings = face_recognition.face_encodings(rgb_image, face_locations)
            
            # Match each face
            results = []
            for i, (face_encoding, face_location) in enumerate(zip(face_encodings, face_locations)):
                # Find best match
                match = self.find_best_match(
                    face_encoding,
                    self.known_face_encodings,
                    self.known_face_ids,
                    tolerance
                )
                
                result = {
                    "face_number": i + 1,
                    "location": face_location,
                    "encoding": face_encoding
                }
                
                if match:
                    result.update(match)
                else:
                    result["match"] = False
                    result["user_id"] = None
                
                results.append(result)
            
            logger.info(f"Recognized {len([r for r in results if r['match']])} out of {len(results)} faces")
            return results
            
        except Exception as e:
            logger.error(f"Face recognition error: {e}")
            return []
    
    # ============================================================
    # DATABASE OPERATIONS
    # ============================================================
    
    def save_face_encoding(self, user_id, encoding, user_name=""):
        """
        Save face encoding to file
        
        Args:
            user_id: User ID
            encoding: Face encoding
            user_name: User name (optional, for logging)
            
        Returns:
            bool: Success status
        """
        try:
            file_path = self.face_database_dir / f"user_{user_id}.pkl"
            
            # Prepare data to save
            data = {
                "user_id": user_id,
                "encoding": encoding,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "user_name": user_name
            }
            
            # Save to pickle file
            with open(file_path, 'wb') as f:
                pickle.dump(data, f)
            
            logger.info(f"Face encoding saved for user {user_id} ({user_name})")
            log_face_recognition(user_id, "FACE_REGISTERED", True, f"Encoding saved to {file_path.name}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error saving face encoding for user {user_id}: {e}")
            log_face_recognition(user_id, "FACE_REGISTRATION_FAILED", False, str(e))
            return False
    
    def load_face_encoding(self, user_id):
        """
        Load face encoding from file
        
        Args:
            user_id: User ID
            
        Returns:
            dict: Face data or None
        """
        try:
            file_path = self.face_database_dir / f"user_{user_id}.pkl"
            
            if not file_path.exists():
                logger.warning(f"Face encoding file not found for user {user_id}")
                return None
            
            # Load from pickle file
            with open(file_path, 'rb') as f:
                data = pickle.load(f)
            
            logger.debug(f"Face encoding loaded for user {user_id}")
            return data
            
        except Exception as e:
            logger.error(f"Error loading face encoding for user {user_id}: {e}")
            return None
    
    def delete_face_encoding(self, user_id):
        """
        Delete face encoding file
        
        Args:
            user_id: User ID
            
        Returns:
            bool: Success status
        """
        try:
            file_path = self.face_database_dir / f"user_{user_id}.pkl"
            
            if file_path.exists():
                file_path.unlink()
                logger.info(f"Face encoding deleted for user {user_id}")
                log_face_recognition(user_id, "FACE_DELETED", True, "Encoding file removed")
                return True
            else:
                logger.warning(f"Face encoding file not found for user {user_id}")
                return False
                
        except Exception as e:
            logger.error(f"Error deleting face encoding for user {user_id}: {e}")
            return False
    
    def load_all_encodings(self):
        """
        Load all face encodings from database
        
        Returns:
            tuple: (encodings_list, user_ids_list)
        """
        try:
            encodings = []
            user_ids = []
            
            # Get all .pkl files
            pkl_files = list(self.face_database_dir.glob("user_*.pkl"))
            
            logger.info(f"Loading {len(pkl_files)} face encodings...")
            
            for file_path in pkl_files:
                try:
                    with open(file_path, 'rb') as f:
                        data = pickle.load(f)
                    
                    encodings.append(data["encoding"])
                    user_ids.append(data["user_id"])
                    
                except Exception as e:
                    logger.error(f"Error loading {file_path.name}: {e}")
                    continue
            
            logger.info(f"Loaded {len(encodings)} face encodings")
            
            # Store in class variables for quick access
            self.known_face_encodings = encodings
            self.known_face_ids = user_ids
            
            return encodings, user_ids
            
        except Exception as e:
            logger.error(f"Error loading all encodings: {e}")
            return [], []
    
    def reload_database(self):
        """Reload face database"""
        logger.info("Reloading face database...")
        return self.load_all_encodings()
    
    def get_registered_users_count(self):
        """Get count of users with registered faces"""
        pkl_files = list(self.face_database_dir.glob("user_*.pkl"))
        return len(pkl_files)
    
    # ============================================================
    # IMAGE PROCESSING UTILITIES
    # ============================================================
    
    def draw_face_box(self, image, face_location, label="", color=(0, 255, 0), thickness=2):
        """
        Draw bounding box around face
        
        Args:
            image: numpy array (BGR format)
            face_location: (top, right, bottom, left)
            label: Text label to display
            color: Box color (BGR)
            thickness: Line thickness
            
        Returns:
            numpy array: Image with box drawn
        """
        top, right, bottom, left = face_location
        
        # Draw rectangle
        cv2.rectangle(image, (left, top), (right, bottom), color, thickness)
        
        # Draw label if provided
        if label:
            # Draw background for text
            cv2.rectangle(image, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            
            # Draw text
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(image, label, (left + 6, bottom - 6), font, 0.6, (255, 255, 255), 1)
        
        return image
    
    def draw_landmarks(self, image, face_landmarks, color=(0, 255, 0)):
        """
        Draw facial landmarks on image
        
        Args:
            image: numpy array (BGR format)
            face_landmarks: Dictionary of facial features
            color: Landmark color (BGR)
            
        Returns:
            numpy array: Image with landmarks drawn
        """
        for facial_feature in face_landmarks.keys():
            points = face_landmarks[facial_feature]
            for point in points:
                cv2.circle(image, point, 2, color, -1)
        
        return image
    
    def crop_face(self, image, face_location, padding=20):
        """
        Crop face region from image
        
        Args:
            image: numpy array (BGR format)
            face_location: (top, right, bottom, left)
            padding: Padding around face in pixels
            
        Returns:
            numpy array: Cropped face image
        """
        top, right, bottom, left = face_location
        
        # Add padding
        top = max(0, top - padding)
        right = min(image.shape[1], right + padding)
        bottom = min(image.shape[0], bottom + padding)
        left = max(0, left - padding)
        
        # Crop
        face_image = image[top:bottom, left:right]
        
        return face_image
    
    def resize_image(self, image, width=None, height=None):
        """
        Resize image while maintaining aspect ratio
        
        Args:
            image: numpy array
            width: Target width
            height: Target height
            
        Returns:
            numpy array: Resized image
        """
        if width is None and height is None:
            return image
        
        h, w = image.shape[:2]
        
        if width is not None:
            aspect_ratio = width / w
            new_height = int(h * aspect_ratio)
            return cv2.resize(image, (width, new_height))
        
        if height is not None:
            aspect_ratio = height / h
            new_width = int(w * aspect_ratio)
            return cv2.resize(image, (new_width, height))
    
    def enhance_image(self, image):
        """
        Enhance image quality for better face detection
        
        Args:
            image: numpy array (BGR format)
            
        Returns:
            numpy array: Enhanced image
        """
        # Convert to LAB color space
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        
        # Split channels
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) to L channel
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        
        # Merge channels
        lab = cv2.merge([l, a, b])
        
        # Convert back to BGR
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        
        return enhanced

# ============================================================
# GLOBAL ENGINE INSTANCE
# ============================================================
face_engine = FaceRecognitionEngine()

# ============================================================
# CONVENIENCE FUNCTIONS
# ============================================================

def detect_faces(image, model="hog"):
    """Shortcut to detect faces"""
    return face_engine.detect_faces(image, model)

def generate_encoding(image, face_location=None, num_jitters=1):
    """Shortcut to generate encoding"""
    return face_engine.generate_encoding(image, face_location, num_jitters)

def recognize_faces(image, tolerance=None):
    """Shortcut to recognize faces"""
    return face_engine.recognize_faces(image, tolerance)

def load_all_encodings():
    """Shortcut to load all encodings"""
    return face_engine.load_all_encodings()

# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Face Recognition Engine Test")
    print("=" * 60)
    print()
    
    print(f"Face Database Directory: {face_engine.face_database_dir}")
    print(f"Recognition Model: {face_engine.model}")
    print(f"Tolerance: {face_engine.tolerance}")
    print(f"Registered Users: {face_engine.get_registered_users_count()}")
    print()
    
    # Try to load all encodings
    print("Loading face encodings...")
    encodings, user_ids = face_engine.load_all_encodings()
    print(f"Loaded {len(encodings)} encoding(s)")
    print()
    
    print("=" * 60)
    print("✓ Face Recognition Engine initialized successfully!")
    print("=" * 60)
