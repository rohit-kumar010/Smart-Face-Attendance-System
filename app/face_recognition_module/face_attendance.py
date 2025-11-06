"""
Smart Face Attendance System - Face Attendance Module
Real-time face recognition and automatic attendance marking
"""

import cv2
import time
from datetime import datetime, date
from collections import defaultdict

from app import config
from app.backend.user_manager import user_manager
from app.backend.attendance_manager import attendance_manager
from app.backend.logger import get_logger, log_face_recognition, log_attendance
from app.face_recognition_module.face_engine import face_engine

# Get logger
logger = get_logger("face_attendance")

class FaceAttendanceMarker:
    """Handles real-time face recognition and attendance marking"""
    
    def __init__(self):
        """Initialize face attendance marker"""
        self.camera = None
        self.is_active = False
        self.recognition_results = []
        self.marked_today = set()  # Track who's been marked today
        self.class_id = None
        self.subject_id = None
        self.marked_by = None
        self.confidence_threshold = 0.6  # Minimum confidence to mark attendance
        
        # Load face database
        logger.info("Loading face database...")
        face_engine.load_all_encodings()
        logger.info(f"Loaded {len(face_engine.known_face_ids)} registered faces")
    
    # ============================================================
    # CAMERA OPERATIONS
    # ============================================================
    
    def start_camera(self, camera_index=0):
        """
        Start webcam for attendance
        
        Args:
            camera_index: Camera device index
            
        Returns:
            bool: Success status
        """
        try:
            logger.info(f"Starting camera {camera_index} for attendance...")
            
            self.camera = cv2.VideoCapture(camera_index)
            
            if not self.camera.isOpened():
                logger.error(f"Failed to open camera {camera_index}")
                return False
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            
            self.is_active = True
            logger.info("Camera started for attendance marking")
            return True
            
        except Exception as e:
            logger.error(f"Error starting camera: {e}")
            return False
    
    def stop_camera(self):
        """Stop webcam"""
        try:
            if self.camera is not None:
                self.camera.release()
                self.is_active = False
                logger.info("Camera stopped")
                return True
        except Exception as e:
            logger.error(f"Error stopping camera: {e}")
            return False
    
    def get_frame(self):
        """Get current camera frame"""
        if not self.is_active or self.camera is None:
            return None
        
        ret, frame = self.camera.read()
        if ret:
            return frame
        return None
    
    # ============================================================
    # FACE RECOGNITION
    # ============================================================
    
    def recognize_faces_in_frame(self, frame):
        """
        Recognize all faces in current frame
        
        Args:
            frame: Camera frame (BGR)
            
        Returns:
            list: Recognition results with locations and IDs
        """
        try:
            # Recognize faces
            results = face_engine.recognize_faces(frame, tolerance=self.confidence_threshold)
            
            # Add student names
            for result in results:
                if result["match"]:
                    student = user_manager.get_user(result["user_id"])
                    if student:
                        result["name"] = student["name"]
                        result["email"] = student["email"]
                    else:
                        result["name"] = "Unknown"
                else:
                    result["name"] = "Unknown"
            
            return results
            
        except Exception as e:
            logger.error(f"Error recognizing faces: {e}")
            return []
    
    def get_frame_with_recognition(self):
        """
        Get frame with face recognition overlay
        
        Returns:
            tuple: (frame, recognition_results)
        """
        frame = self.get_frame()
        if frame is None:
            return None, []
        
        # Recognize faces
        results = self.recognize_faces_in_frame(frame)
        
        # Draw boxes and labels
        for result in results:
            location = result["location"]
            top, right, bottom, left = location
            
            # Determine box color based on match status
            if result["match"]:
                # Check if already marked today
                if result["user_id"] in self.marked_today:
                    color = (0, 255, 255)  # Yellow - Already marked
                    status_text = "Already Marked"
                else:
                    color = (0, 255, 0)  # Green - Matched
                    status_text = "Recognized"
            else:
                color = (0, 0, 255)  # Red - Unknown
                status_text = "Unknown"
            
            # Draw rectangle
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            
            # Prepare label
            if result["match"]:
                label = f"{result['name']} ({result['confidence']:.1f}%)"
            else:
                label = "Unknown Face"
            
            # Draw label background
            label_y = top - 35 if top > 35 else bottom + 35
            cv2.rectangle(frame, (left, label_y - 25), (right, label_y), color, cv2.FILLED)
            
            # Draw label text
            cv2.putText(frame, label, (left + 6, label_y - 6),
                       cv2.FONT_HERSHEY_DUPLEX, 0.5, (255, 255, 255), 1)
            
            # Draw status
            cv2.putText(frame, status_text, (left + 6, label_y - 18),
                       cv2.FONT_HERSHEY_DUPLEX, 0.4, (255, 255, 255), 1)
        
        return frame, results
    
    # ============================================================
    # ATTENDANCE MARKING
    # ============================================================
    
    def setup_attendance_session(self, class_id, subject_id, marked_by=None):
        """
        Setup attendance session
        
        Args:
            class_id: Class ID
            subject_id: Subject ID
            marked_by: User ID who is marking (teacher/admin)
            
        Returns:
            dict: Setup result
        """
        try:
            logger.info(f"Setting up attendance session for class {class_id}, subject {subject_id}")
            
            self.class_id = class_id
            self.subject_id = subject_id
            self.marked_by = marked_by
            
            # Load students who already have attendance today
            today = date.today().strftime("%Y-%m-%d")
            existing_attendance = attendance_manager.get_class_attendance(
                class_id, subject_id, today
            )
            
            # Store in marked_today set
            self.marked_today = set([att["student_id"] for att in existing_attendance])
            
            logger.info(f"Session setup complete. {len(self.marked_today)} students already marked today")
            
            return {
                "success": True,
                "message": "Attendance session started",
                "already_marked": len(self.marked_today)
            }
            
        except Exception as e:
            logger.error(f"Error setting up attendance session: {e}")
            return {
                "success": False,
                "message": f"Failed to setup session: {str(e)}"
            }
    
    def mark_attendance_for_recognized_face(self, user_id, confidence):
        """
        Mark attendance for a recognized face
        
        Args:
            user_id: Student ID
            confidence: Recognition confidence
            
        Returns:
            dict: Marking result
        """
        try:
            # Check if session is setup
            if self.class_id is None or self.subject_id is None:
                return {
                    "success": False,
                    "message": "Attendance session not setup"
                }
            
            # Check if already marked today
            if user_id in self.marked_today:
                logger.debug(f"Student {user_id} already marked today")
                return {
                    "success": False,
                    "message": "Already marked today",
                    "reason": "duplicate"
                }
            
            # Get student info
            student = user_manager.get_user(user_id)
            if not student:
                return {
                    "success": False,
                    "message": "Student not found"
                }
            
            # Mark attendance
            today = date.today().strftime("%Y-%m-%d")
            now = datetime.now().strftime("%H:%M:%S")
            
            result = attendance_manager.mark_attendance(
                student_id=user_id,
                class_id=self.class_id,
                subject_id=self.subject_id,
                date_str=today,
                time_str=now,
                status="Present",
                marked_by=self.marked_by,
                method="Face Recognition"
            )
            
            if result["success"]:
                # Add to marked_today set
                self.marked_today.add(user_id)
                
                logger.info(f"Attendance marked for {student['name']} (ID: {user_id}, Confidence: {confidence:.1f}%)")
                log_face_recognition(user_id, "ATTENDANCE_MARKED", True, 
                                   f"Confidence: {confidence:.1f}%")
                
                return {
                    "success": True,
                    "message": f"Attendance marked for {student['name']}",
                    "student_name": student["name"],
                    "confidence": confidence
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error marking attendance for user {user_id}: {e}")
            return {
                "success": False,
                "message": f"Error marking attendance: {str(e)}"
            }
    
    def auto_mark_attendance_from_frame(self, recognition_results):
        """
        Automatically mark attendance for all recognized faces
        
        Args:
            recognition_results: List of recognition results
            
        Returns:
            dict: Marking summary
        """
        marked_count = 0
        already_marked_count = 0
        failed_count = 0
        results = []
        
        for result in recognition_results:
            if result["match"]:
                user_id = result["user_id"]
                confidence = result["confidence"]
                
                marking_result = self.mark_attendance_for_recognized_face(user_id, confidence)
                
                if marking_result["success"]:
                    marked_count += 1
                    results.append({
                        "user_id": user_id,
                        "status": "marked",
                        "message": marking_result["message"]
                    })
                elif marking_result.get("reason") == "duplicate":
                    already_marked_count += 1
                    results.append({
                        "user_id": user_id,
                        "status": "already_marked",
                        "message": marking_result["message"]
                    })
                else:
                    failed_count += 1
                    results.append({
                        "user_id": user_id,
                        "status": "failed",
                        "message": marking_result["message"]
                    })
        
        return {
            "marked": marked_count,
            "already_marked": already_marked_count,
            "failed": failed_count,
            "results": results
        }
    
    # ============================================================
    # LIVE ATTENDANCE SESSION
    # ============================================================
    
    def run_live_attendance_session(self, class_id, subject_id, marked_by=None, 
                                   duration_seconds=60, auto_mark=True, 
                                   frame_callback=None):
        """
        Run live attendance marking session
        
        Args:
            class_id: Class ID
            subject_id: Subject ID
            marked_by: User ID who is marking
            duration_seconds: Session duration
            auto_mark: Automatically mark attendance when faces recognized
            frame_callback: Callback function(frame, results) for GUI display
            
        Returns:
            dict: Session summary
        """
        try:
            logger.info(f"Starting live attendance session (duration: {duration_seconds}s)")
            
            # Setup session
            setup_result = self.setup_attendance_session(class_id, subject_id, marked_by)
            if not setup_result["success"]:
                return setup_result
            
            # Start camera
            if not self.start_camera():
                return {
                    "success": False,
                    "message": "Failed to start camera"
                }
            
            # Session tracking
            start_time = time.time()
            frame_count = 0
            recognition_count = 0
            marked_students = set()
            
            try:
                while (time.time() - start_time) < duration_seconds:
                    # Get frame with recognition
                    frame, results = self.get_frame_with_recognition()
                    
                    if frame is None:
                        continue
                    
                    frame_count += 1
                    
                    # Process recognition results
                    if results:
                        recognition_count += len([r for r in results if r["match"]])
                        
                        # Auto mark if enabled
                        if auto_mark:
                            marking_summary = self.auto_mark_attendance_from_frame(results)
                            marked_students.update([
                                r["user_id"] for r in marking_summary["results"] 
                                if r["status"] == "marked"
                            ])
                    
                    # Call frame callback for GUI display
                    if frame_callback:
                        frame_callback(frame, results)
                    
                    # Small delay to prevent CPU overload
                    time.sleep(0.033)  # ~30 FPS
                
                # Session complete
                logger.info(f"Attendance session completed. Marked {len(marked_students)} students")
                
                return {
                    "success": True,
                    "message": f"Session completed. Marked {len(marked_students)} students",
                    "duration": duration_seconds,
                    "frames_processed": frame_count,
                    "recognitions": recognition_count,
                    "students_marked": len(marked_students),
                    "marked_student_ids": list(marked_students)
                }
                
            finally:
                self.stop_camera()
                
        except Exception as e:
            logger.error(f"Error in live attendance session: {e}")
            self.stop_camera()
            return {
                "success": False,
                "message": f"Session error: {str(e)}"
            }
    
    # ============================================================
    # MANUAL OPERATIONS
    # ============================================================
    
    def mark_single_attendance_manual(self, student_id):
        """
        Manually mark attendance for a student
        
        Args:
            student_id: Student ID
            
        Returns:
            dict: Marking result
        """
        return self.mark_attendance_for_recognized_face(student_id, 100.0)
    
    def get_session_summary(self):
        """Get current session summary"""
        return {
            "class_id": self.class_id,
            "subject_id": self.subject_id,
            "marked_by": self.marked_by,
            "marked_count": len(self.marked_today),
            "marked_students": list(self.marked_today),
            "is_active": self.is_active
        }
    
    def reload_face_database(self):
        """Reload face database"""
        logger.info("Reloading face database...")
        face_engine.load_all_encodings()
        logger.info(f"Reloaded {len(face_engine.known_face_ids)} registered faces")
        return {
            "success": True,
            "message": f"Loaded {len(face_engine.known_face_ids)} faces"
        }
    
    def get_unmarked_students(self):
        """Get list of students not yet marked in current session"""
        if self.class_id is None:
            return []
        
        # Get all students in class
        all_students = user_manager.search_users(role="Student", class_id=self.class_id)
        
        # Filter out marked students
        unmarked = [
            student for student in all_students 
            if student["id"] not in self.marked_today
        ]
        
        return unmarked
    
    def get_marked_students(self):
        """Get list of students marked in current session"""
        if not self.marked_today:
            return []
        
        marked_students = []
        for student_id in self.marked_today:
            student = user_manager.get_user(student_id)
            if student:
                marked_students.append(student)
        
        return marked_students
    
    # ============================================================
    # BATCH PROCESSING
    # ============================================================
    
    def process_image_for_attendance(self, image, class_id, subject_id, marked_by=None):
        """
        Process a single image for attendance marking
        
        Args:
            image: Image to process (numpy array)
            class_id: Class ID
            subject_id: Subject ID
            marked_by: User ID who is marking
            
        Returns:
            dict: Processing result
        """
        try:
            # Setup session
            self.setup_attendance_session(class_id, subject_id, marked_by)
            
            # Recognize faces
            results = self.recognize_faces_in_frame(image)
            
            # Mark attendance
            marking_summary = self.auto_mark_attendance_from_frame(results)
            
            return {
                "success": True,
                "faces_detected": len(results),
                "faces_recognized": len([r for r in results if r["match"]]),
                "attendance_marked": marking_summary["marked"],
                "already_marked": marking_summary["already_marked"],
                "results": results,
                "marking_summary": marking_summary
            }
            
        except Exception as e:
            logger.error(f"Error processing image: {e}")
            return {
                "success": False,
                "message": f"Error: {str(e)}"
            }
    
    # ============================================================
    # UTILITIES
    # ============================================================
    
    def get_statistics(self):
        """Get attendance statistics for current session"""
        if self.class_id is None:
            return None
        
        # Get all students in class
        all_students = user_manager.search_users(role="Student", class_id=self.class_id)
        total_students = len(all_students)
        marked_count = len(self.marked_today)
        unmarked_count = total_students - marked_count
        
        # Calculate percentage
        percentage = (marked_count / total_students * 100) if total_students > 0 else 0.0
        
        return {
            "total_students": total_students,
            "marked": marked_count,
            "unmarked": unmarked_count,
            "percentage": round(percentage, 2),
            "class_id": self.class_id,
            "subject_id": self.subject_id
        }
    
    def set_confidence_threshold(self, threshold):
        """Set minimum confidence threshold for attendance marking"""
        if 0 < threshold <= 1:
            self.confidence_threshold = threshold
            logger.info(f"Confidence threshold set to {threshold}")
            return True
        return False

# ============================================================
# GLOBAL INSTANCE
# ============================================================
face_attendance_marker = FaceAttendanceMarker()

# ============================================================
# CONVENIENCE FUNCTIONS
# ============================================================

def start_attendance_session(class_id, subject_id, marked_by=None, duration=60, frame_callback=None):
    """Shortcut to start live attendance session"""
    return face_attendance_marker.run_live_attendance_session(
        class_id, subject_id, marked_by, duration, auto_mark=True, frame_callback=frame_callback
    )

def mark_attendance_from_image(image, class_id, subject_id, marked_by=None):
    """Shortcut to process image for attendance"""
    return face_attendance_marker.process_image_for_attendance(
        image, class_id, subject_id, marked_by
    )

def get_session_statistics():
    """Shortcut to get session statistics"""
    return face_attendance_marker.get_statistics()

def reload_faces():
    """Shortcut to reload face database"""
    return face_attendance_marker.reload_face_database()

# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Face Attendance Module Test")
    print("=" * 60)
    print()
    
    print(f"Face Database Loaded: {len(face_engine.known_face_ids)} faces")
    print(f"Confidence Threshold: {face_attendance_marker.confidence_threshold}")
    print(f"Camera Active: {face_attendance_marker.is_active}")
    
    print()
    print("Testing camera access...")
    if face_attendance_marker.start_camera():
        print("✓ Camera started successfully")
        
        print("\nTesting face recognition...")
        frame = face_attendance_marker.get_frame()
        if frame is not None:
            results = face_attendance_marker.recognize_faces_in_frame(frame)
            print(f"✓ Recognized {len([r for r in results if r['match']])} face(s)")
        
        face_attendance_marker.stop_camera()
        print("✓ Camera stopped")
    else:
        print("✗ Camera not available (normal if no webcam connected)")
    
    print()
    print("=" * 60)
    print("✓ Face Attendance Module initialized successfully!")
    print("=" * 60)
