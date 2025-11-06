"""
Smart Face Attendance System - Face Registration Module
Handles face capture, encoding generation, and registration
"""

import cv2
import time
from datetime import datetime
from pathlib import Path

from app import config
from app.backend.user_manager import user_manager
from app.backend.logger import get_logger, log_face_recognition
from app.face_recognition_module.face_engine import face_engine

# Get logger
logger = get_logger("face_registration")

class FaceRegistration:
    """Handles face registration workflow"""
    
    def __init__(self):
        """Initialize face registration"""
        self.camera = None
        self.is_camera_active = False
        self.captured_images = []
        self.required_images = 5  # Number of images to capture
        self.capture_delay = 1.0  # Seconds between captures
    
    # ============================================================
    # CAMERA OPERATIONS
    # ============================================================
    
    def start_camera(self, camera_index=0):
        """
        Start webcam
        
        Args:
            camera_index: Camera device index (0 for default)
            
        Returns:
            bool: Success status
        """
        try:
            logger.info(f"Starting camera {camera_index}...")
            
            self.camera = cv2.VideoCapture(camera_index)
            
            if not self.camera.isOpened():
                logger.error(f"Failed to open camera {camera_index}")
                return False
            
            # Set camera properties for better quality
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            
            self.is_camera_active = True
            logger.info("Camera started successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error starting camera: {e}")
            return False
    
    def stop_camera(self):
        """Stop webcam"""
        try:
            if self.camera is not None:
                self.camera.release()
                self.is_camera_active = False
                logger.info("Camera stopped")
                return True
        except Exception as e:
            logger.error(f"Error stopping camera: {e}")
            return False
    
    def get_frame(self):
        """
        Get current camera frame
        
        Returns:
            numpy array: Current frame or None
        """
        if not self.is_camera_active or self.camera is None:
            return None
        
        ret, frame = self.camera.read()
        if ret:
            return frame
        return None
    
    def get_frame_with_detection(self):
        """
        Get frame with face detection overlay
        
        Returns:
            tuple: (frame, face_locations, face_count)
        """
        frame = self.get_frame()
        if frame is None:
            return None, [], 0
        
        # Detect faces
        face_locations = face_engine.detect_faces(frame, model="hog")
        
        # Draw boxes around detected faces
        for face_location in face_locations:
            top, right, bottom, left = face_location
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # Add "Face Detected" label
            cv2.putText(
                frame, 
                "Face Detected", 
                (left, top - 10), 
                cv2.FONT_HERSHEY_SIMPLEX, 
                0.6, 
                (0, 255, 0), 
                2
            )
        
        return frame, face_locations, len(face_locations)
    
    # ============================================================
    # FACE CAPTURE
    # ============================================================
    
    def capture_image(self):
        """
        Capture current frame
        
        Returns:
            numpy array: Captured image or None
        """
        frame = self.get_frame()
        if frame is None:
            logger.warning("Failed to capture frame")
            return None
        
        # Check if face is detected
        face_locations = face_engine.detect_faces(frame, model="hog")
        
        if not face_locations:
            logger.warning("No face detected in frame")
            return None
        
        if len(face_locations) > 1:
            logger.warning(f"Multiple faces detected ({len(face_locations)}). Please ensure only one person is in frame.")
            return None
        
        # Save to captured images
        self.captured_images.append(frame.copy())
        logger.info(f"Image captured successfully ({len(self.captured_images)}/{self.required_images})")
        
        return frame
    
    def capture_multiple_images(self, count=5, delay=1.0, progress_callback=None):
        """
        Capture multiple images automatically
        
        Args:
            count: Number of images to capture
            delay: Delay between captures in seconds
            progress_callback: Optional callback function(current, total, message)
            
        Returns:
            dict: Capture result
        """
        try:
            logger.info(f"Starting automatic capture of {count} images...")
            self.captured_images = []
            self.required_images = count
            
            captured_count = 0
            failed_attempts = 0
            max_failed_attempts = 10
            
            while captured_count < count and failed_attempts < max_failed_attempts:
                # Get frame with face detection
                frame, face_locations, face_count = self.get_frame_with_detection()
                
                if frame is None:
                    failed_attempts += 1
                    continue
                
                # Check face count
                if face_count == 0:
                    if progress_callback:
                        progress_callback(captured_count, count, "No face detected. Please look at the camera.")
                    failed_attempts += 1
                    time.sleep(0.5)
                    continue
                
                if face_count > 1:
                    if progress_callback:
                        progress_callback(captured_count, count, f"Multiple faces detected ({face_count}). Ensure only one person is visible.")
                    failed_attempts += 1
                    time.sleep(0.5)
                    continue
                
                # Capture image
                image = self.capture_image()
                if image is not None:
                    captured_count += 1
                    if progress_callback:
                        progress_callback(captured_count, count, f"Captured image {captured_count}/{count}")
                    
                    # Wait before next capture
                    time.sleep(delay)
                else:
                    failed_attempts += 1
            
            if captured_count >= count:
                logger.info(f"Successfully captured {captured_count} images")
                return {
                    "success": True,
                    "message": f"Captured {captured_count} images successfully",
                    "captured_count": captured_count,
                    "images": self.captured_images
                }
            else:
                logger.error(f"Failed to capture enough images. Got {captured_count}/{count}")
                return {
                    "success": False,
                    "message": f"Failed to capture enough images. Only got {captured_count}/{count}",
                    "captured_count": captured_count,
                    "images": self.captured_images
                }
                
        except Exception as e:
            logger.error(f"Error during image capture: {e}")
            return {
                "success": False,
                "message": f"Error during capture: {str(e)}",
                "captured_count": len(self.captured_images)
            }
    
    def clear_captured_images(self):
        """Clear all captured images"""
        self.captured_images = []
        logger.debug("Cleared captured images")
    
    # ============================================================
    # FACE REGISTRATION
    # ============================================================
    
    def register_face(self, user_id, images=None, num_jitters=1):
        """
        Register face for a user
        
        Args:
            user_id: User ID
            images: List of images (if None, uses self.captured_images)
            num_jitters: Number of re-samples for encoding generation
            
        Returns:
            dict: Registration result
        """
        try:
            logger.info(f"Registering face for user {user_id}...")
            
            # Get user info
            user = user_manager.get_user(user_id)
            if not user:
                return {
                    "success": False,
                    "message": "User not found"
                }
            
            user_name = user.get("name", "Unknown")
            
            # Use provided images or captured images
            if images is None:
                images = self.captured_images
            
            if not images:
                return {
                    "success": False,
                    "message": "No images available for registration"
                }
            
            logger.info(f"Processing {len(images)} images for {user_name}...")
            
            # Generate encodings from all images
            encodings = face_engine.generate_multiple_encodings(images, num_jitters=num_jitters)
            
            if not encodings:
                log_face_recognition(user_id, "FACE_REGISTRATION_FAILED", False, "Failed to generate encodings")
                return {
                    "success": False,
                    "message": "Failed to generate face encodings. Please ensure your face is clearly visible."
                }
            
            # Calculate average encoding
            average_encoding = face_engine.average_encodings(encodings)
            
            if average_encoding is None:
                log_face_recognition(user_id, "FACE_REGISTRATION_FAILED", False, "Failed to average encodings")
                return {
                    "success": False,
                    "message": "Failed to process face encodings"
                }
            
            # Save encoding to database
            success = face_engine.save_face_encoding(user_id, average_encoding, user_name)
            
            if not success:
                log_face_recognition(user_id, "FACE_REGISTRATION_FAILED", False, "Failed to save encoding")
                return {
                    "success": False,
                    "message": "Failed to save face encoding to database"
                }
            
            # Update user's face registration status
            update_result = user_manager.update_face_registration_status(user_id, "Yes")
            
            if not update_result["success"]:
                logger.warning(f"Failed to update face registration status for user {user_id}")
            
            # Reload face database
            face_engine.reload_database()
            
            logger.info(f"Face registered successfully for {user_name} (ID: {user_id})")
            log_face_recognition(user_id, "FACE_REGISTERED", True, f"Registered with {len(encodings)} images")
            
            return {
                "success": True,
                "message": f"Face registered successfully for {user_name}",
                "user_id": user_id,
                "user_name": user_name,
                "images_processed": len(images),
                "encodings_generated": len(encodings)
            }
            
        except Exception as e:
            logger.error(f"Error registering face for user {user_id}: {e}")
            log_face_recognition(user_id, "FACE_REGISTRATION_ERROR", False, str(e))
            return {
                "success": False,
                "message": f"Error during face registration: {str(e)}"
            }
    
    def update_face_registration(self, user_id, images=None, num_jitters=1):
        """
        Update existing face registration
        
        Args:
            user_id: User ID
            images: New images
            num_jitters: Number of re-samples
            
        Returns:
            dict: Update result
        """
        logger.info(f"Updating face registration for user {user_id}...")
        
        # Delete old encoding
        face_engine.delete_face_encoding(user_id)
        
        # Register new face
        return self.register_face(user_id, images, num_jitters)
    
    def delete_face_registration(self, user_id):
        """
        Delete face registration
        
        Args:
            user_id: User ID
            
        Returns:
            dict: Deletion result
        """
        try:
            logger.info(f"Deleting face registration for user {user_id}...")
            
            # Delete encoding file
            success = face_engine.delete_face_encoding(user_id)
            
            if not success:
                return {
                    "success": False,
                    "message": "Face encoding not found"
                }
            
            # Update user's face registration status
            user_manager.update_face_registration_status(user_id, "No")
            
            # Reload face database
            face_engine.reload_database()
            
            logger.info(f"Face registration deleted for user {user_id}")
            log_face_recognition(user_id, "FACE_DELETED", True, "Registration removed")
            
            return {
                "success": True,
                "message": "Face registration deleted successfully"
            }
            
        except Exception as e:
            logger.error(f"Error deleting face registration for user {user_id}: {e}")
            return {
                "success": False,
                "message": f"Error deleting face registration: {str(e)}"
            }
    
    # ============================================================
    # REGISTRATION WORKFLOW
    # ============================================================
    
    def complete_registration_workflow(self, user_id, camera_index=0, num_images=5, capture_delay=1.0, progress_callback=None):
        """
        Complete face registration workflow
        
        Args:
            user_id: User ID
            camera_index: Camera device index
            num_images: Number of images to capture
            capture_delay: Delay between captures
            progress_callback: Progress callback function
            
        Returns:
            dict: Registration result
        """
        try:
            # Get user
            user = user_manager.get_user(user_id)
            if not user:
                return {
                    "success": False,
                    "message": "User not found"
                }
            
            logger.info(f"Starting registration workflow for {user['name']} (ID: {user_id})")
            
            # Start camera
            if not self.start_camera(camera_index):
                return {
                    "success": False,
                    "message": "Failed to start camera"
                }
            
            try:
                # Capture images
                capture_result = self.capture_multiple_images(num_images, capture_delay, progress_callback)
                
                if not capture_result["success"]:
                    return capture_result
                
                # Register face
                registration_result = self.register_face(user_id, num_jitters=2)
                
                return registration_result
                
            finally:
                # Always stop camera
                self.stop_camera()
                
        except Exception as e:
            logger.error(f"Error in registration workflow: {e}")
            self.stop_camera()
            return {
                "success": False,
                "message": f"Error during registration: {str(e)}"
            }
    
    # ============================================================
    # VALIDATION
    # ============================================================
    
    def validate_image_quality(self, image):
        """
        Validate image quality for registration
        
        Args:
            image: Image to validate
            
        Returns:
            dict: Validation result
        """
        try:
            # Check if image is not None
            if image is None:
                return {
                    "valid": False,
                    "message": "Invalid image"
                }
            
            # Check image size
            height, width = image.shape[:2]
            if width < 200 or height < 200:
                return {
                    "valid": False,
                    "message": "Image too small. Please move closer to camera."
                }
            
            # Detect faces
            face_locations = face_engine.detect_faces(image, model="hog")
            
            if not face_locations:
                return {
                    "valid": False,
                    "message": "No face detected"
                }
            
            if len(face_locations) > 1:
                return {
                    "valid": False,
                    "message": f"Multiple faces detected ({len(face_locations)})"
                }
            
            # Check face size
            top, right, bottom, left = face_locations[0]
            face_width = right - left
            face_height = bottom - top
            
            min_face_size = 100
            if face_width < min_face_size or face_height < min_face_size:
                return {
                    "valid": False,
                    "message": "Face too small. Please move closer to camera."
                }
            
            return {
                "valid": True,
                "message": "Image quality is good",
                "face_location": face_locations[0]
            }
            
        except Exception as e:
            logger.error(f"Error validating image quality: {e}")
            return {
                "valid": False,
                "message": f"Validation error: {str(e)}"
            }
    
    # ============================================================
    # UTILITY METHODS
    # ============================================================
    
    def get_registration_status(self, user_id):
        """Get face registration status for user"""
        user = user_manager.get_user(user_id)
        if not user:
            return None
        
        return {
            "user_id": user_id,
            "user_name": user["name"],
            "face_registered": user.get("face_registered", "No"),
            "has_encoding_file": (config.FACE_DB_DIR / f"user_{user_id}.pkl").exists()
        }

# ============================================================
# GLOBAL INSTANCE
# ============================================================
face_registration = FaceRegistration()

# ============================================================
# CONVENIENCE FUNCTIONS
# ============================================================

def register_user_face(user_id, camera_index=0, num_images=5, progress_callback=None):
    """Shortcut to register user face"""
    return face_registration.complete_registration_workflow(
        user_id, camera_index, num_images, progress_callback=progress_callback
    )

def update_user_face(user_id, images=None):
    """Shortcut to update user face"""
    return face_registration.update_face_registration(user_id, images)

def delete_user_face(user_id):
    """Shortcut to delete user face"""
    return face_registration.delete_face_registration(user_id)

def get_user_registration_status(user_id):
    """Shortcut to get registration status"""
    return face_registration.get_registration_status(user_id)

# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Face Registration Module Test")
    print("=" * 60)
    print()
    
    print("Testing camera access...")
    if face_registration.start_camera(0):
        print("✓ Camera started successfully")
        
        print("\nCapturing test frame...")
        frame = face_registration.get_frame()
        if frame is not None:
            print(f"✓ Frame captured: {frame.shape}")
        
        face_registration.stop_camera()
        print("✓ Camera stopped")
    else:
        print("✗ Failed to start camera")
    
    print()
    print("=" * 60)
    print("✓ Face Registration Module initialized successfully!")
    print("=" * 60)
