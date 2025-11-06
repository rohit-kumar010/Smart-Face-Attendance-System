"""
Smart Face Attendance System - Attendance Marking Screen
Mark attendance using live face recognition or manual entry
"""

import customtkinter as ctk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk
import threading
from datetime import datetime

from app import config
from app.backend.user_manager import user_manager
from app.backend.class_subject_manager import class_manager, subject_manager
from app.backend.attendance_manager import attendance_manager
from app.face_recognition_module.face_attendance import face_attendance_marker
from app.backend.logger import get_logger

# Get logger
logger = get_logger("attendance_marking_screen")

class AttendanceMarkingScreen(ctk.CTkFrame):
    """Attendance marking screen with face recognition and manual entry"""
    
    def __init__(self, parent, current_user):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        
        self.current_user = current_user
        self.camera_active = False
        self.recognition_active = False
        self.camera_thread = None
        self.cap = None
        
        self.selected_class = None
        self.selected_subject = None
        self.recognized_students = {}
        self.manual_attendance = {}
        
        # Create UI
        self.create_ui()
        
        # Load classes
        self.load_classes()
        
        logger.info(f"Attendance marking screen opened by {current_user['name']}")
    
    def create_ui(self):
        """Create user interface"""
        
        # Title bar
        title_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=10, height=70)
        title_frame.pack(fill="x", pady=(0, 10))
        title_frame.pack_propagate(False)
        
        content = ctk.CTkFrame(title_frame, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=15)
        
        ctk.CTkLabel(
            content,
            text="✅ Mark Attendance",
            font=("Arial Bold", 20),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        # Date and time
        current_datetime = datetime.now().strftime("%B %d, %Y  %I:%M %p")
        ctk.CTkLabel(
            content,
            text=current_datetime,
            font=("Arial", 13),
            text_color=config.COLORS["text_secondary"]
        ).pack(side="right")
        
        # Main content
        content_container = ctk.CTkFrame(self, fg_color="transparent")
        content_container.pack(fill="both", expand=True)
        
        # Left side - Camera and recognition
        left_frame = ctk.CTkFrame(content_container, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.create_camera_section(left_frame)
        self.create_recognition_results_section(left_frame)
        
        # Right side - Class selection and manual entry
        right_frame = ctk.CTkFrame(content_container, fg_color="transparent")
        right_frame.pack(side="right", fill="both", padx=(10, 0))
        
        self.create_class_selection_section(right_frame)
        self.create_manual_attendance_section(right_frame)
    
    def create_camera_section(self, parent):
        """Create camera preview section"""
        camera_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        camera_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Header
        header = ctk.CTkFrame(camera_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header,
            text="📹 Live Camera Feed",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        self.camera_status_label = ctk.CTkLabel(
            header,
            text="● Camera Off",
            font=("Arial Bold", 12),
            text_color=config.COLORS["error"]
        )
        self.camera_status_label.pack(side="right")
        
        # Camera preview
        self.camera_display = ctk.CTkFrame(
            camera_frame,
            fg_color=config.COLORS["background"],
            corner_radius=10,
            width=720,
            height=480
        )
        self.camera_display.pack(padx=20, pady=(0, 10))
        self.camera_display.pack_propagate(False)
        
        self.camera_label = ctk.CTkLabel(
            self.camera_display,
            text="📷\n\nSelect class and subject\nthen click 'Start Recognition'",
            font=("Arial", 16),
            text_color=config.COLORS["text_secondary"]
        )
        self.camera_label.pack(expand=True)
        
        # Controls
        controls_frame = ctk.CTkFrame(camera_frame, fg_color="transparent")
        controls_frame.pack(fill="x", padx=20, pady=(10, 20))
        
        self.start_recognition_btn = ctk.CTkButton(
            controls_frame,
            text="🎯 Start Recognition",
            command=self.start_recognition,
            height=50,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"],
            font=("Arial Bold", 15),
            state="disabled"
        )
        self.start_recognition_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))
        
        self.stop_recognition_btn = ctk.CTkButton(
            controls_frame,
            text="⏹️ Stop Recognition",
            command=self.stop_recognition,
            height=50,
            fg_color=config.COLORS["error"],
            hover_color=config.COLORS["error_dark"],
            font=("Arial Bold", 15),
            state="disabled"
        )
        self.stop_recognition_btn.pack(side="left", expand=True, fill="x", padx=5)
        
        self.save_attendance_btn = ctk.CTkButton(
            controls_frame,
            text="💾 Save Attendance",
            command=self.save_attendance,
            height=50,
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_dark"],
            font=("Arial Bold", 15),
            state="disabled"
        )
        self.save_attendance_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))
    
    def create_recognition_results_section(self, parent):
        """Create recognized students display"""
        results_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        results_frame.pack(fill="both", pady=(10, 0))
        
        # Header
        header = ctk.CTkFrame(results_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header,
            text="✓ Recognized Students",
            font=("Arial Bold", 16),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        self.recognized_count_label = ctk.CTkLabel(
            header,
            text="0 students",
            font=("Arial", 12),
            text_color=config.COLORS["success"]
        )
        self.recognized_count_label.pack(side="right")
        
        # Results list
        self.results_container = ctk.CTkScrollableFrame(
            results_frame,
            fg_color="transparent",
            height=150
        )
        self.results_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
    
    def create_class_selection_section(self, parent):
        """Create class and subject selection"""
        selection_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        selection_frame.pack(fill="x", pady=(0, 10))
        
        # Header
        header = ctk.CTkFrame(selection_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header,
            text="📋 Session Details",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        ).pack(anchor="w")
        
        # Form
        form_container = ctk.CTkFrame(selection_frame, fg_color="transparent", width=400)
        form_container.pack(fill="both", padx=20, pady=(10, 20))
        form_container.pack_propagate(False)
        
        # Date
        ctk.CTkLabel(
            form_container,
            text="Date:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.date_label = ctk.CTkLabel(
            form_container,
            text=datetime.now().strftime("%Y-%m-%d"),
            font=("Arial", 13),
            text_color=config.COLORS["primary"]
        )
        self.date_label.pack(anchor="w", pady=(0, 10))
        
        # Class selection
        ctk.CTkLabel(
            form_container,
            text="Select Class *",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.class_dropdown = ctk.CTkOptionMenu(
            form_container,
            values=["Select Class"],
            height=40,
            command=self.on_class_selected
        )
        self.class_dropdown.pack(fill="x", pady=(0, 10))
        
        # Subject selection
        ctk.CTkLabel(
            form_container,
            text="Select Subject *",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.subject_dropdown = ctk.CTkOptionMenu(
            form_container,
            values=["Select Subject"],
            height=40,
            command=self.on_subject_selected
        )
        self.subject_dropdown.pack(fill="x", pady=(0, 10))
        
        # Period/Time
        ctk.CTkLabel(
            form_container,
            text="Period/Session:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.period_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="e.g., Period 1, Morning Session",
            height=40
        )
        self.period_entry.pack(fill="x", pady=(0, 10))
        
        # Session info
        self.session_info_frame = ctk.CTkFrame(form_container, fg_color=config.COLORS["background"], corner_radius=8)
        self.session_info_frame.pack(fill="x", pady=(10, 0))
        
        info_content = ctk.CTkFrame(self.session_info_frame, fg_color="transparent")
        info_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            info_content,
            text="Session Info:",
            font=("Arial Bold", 11),
            text_color=config.COLORS["text"]
        ).pack(anchor="w")
        
        self.total_students_label = ctk.CTkLabel(
            info_content,
            text="Total Students: -",
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"]
        )
        self.total_students_label.pack(anchor="w", pady=(5, 0))
        
        self.present_label = ctk.CTkLabel(
            info_content,
            text="Present: 0",
            font=("Arial", 11),
            text_color=config.COLORS["success"]
        )
        self.present_label.pack(anchor="w")
        
        self.absent_label = ctk.CTkLabel(
            info_content,
            text="Absent: 0",
            font=("Arial", 11),
            text_color=config.COLORS["error"]
        )
        self.absent_label.pack(anchor="w")
    
    def create_manual_attendance_section(self, parent):
        """Create manual attendance entry"""
        manual_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        manual_frame.pack(fill="both", expand=True, pady=(10, 0))
        
        # Header
        header = ctk.CTkFrame(manual_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header,
            text="✍️ Manual Attendance",
            font=("Arial Bold", 16),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        # Search
        search_frame = ctk.CTkFrame(manual_frame, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        self.manual_search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search student...",
            height=35
        )
        self.manual_search_entry.pack(fill="x")
        self.manual_search_entry.bind("<KeyRelease>", lambda e: self.search_manual_students())
        
        # Students list
        self.manual_students_container = ctk.CTkScrollableFrame(
            manual_frame,
            fg_color="transparent"
        )
        self.manual_students_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
    
    def load_classes(self):
        """Load classes for selection"""
        try:
            classes = class_manager.get_all_classes()
            
            if classes:
                class_names = [cls["name"] for cls in classes]
                self.classes_data = classes
                self.class_dropdown.configure(values=class_names)
            else:
                self.class_dropdown.configure(values=["No Classes"])
        
        except Exception as e:
            logger.error(f"Error loading classes: {e}")
            messagebox.showerror("Error", f"Failed to load classes: {str(e)}")
    
    def on_class_selected(self, class_name):
        """Handle class selection"""
        try:
            # Find selected class
            self.selected_class = next((c for c in self.classes_data if c["name"] == class_name), None)
            
            if not self.selected_class:
                return
            
            # Load subjects for this class
            subjects = subject_manager.get_all_subjects()
            
            if subjects:
                subject_names = [f"{s['name']} ({s['code']})" for s in subjects]
                self.subjects_data = subjects
                self.subject_dropdown.configure(values=subject_names)
            else:
                self.subject_dropdown.configure(values=["No Subjects"])
            
            # Load students for manual attendance
            self.load_class_students()
            
        except Exception as e:
            logger.error(f"Error selecting class: {e}")
            messagebox.showerror("Error", f"Failed to load class data: {str(e)}")
    
    def on_subject_selected(self, subject_name):
        """Handle subject selection"""
        try:
            # Extract subject name from display format
            actual_name = subject_name.split(" (")[0]
            self.selected_subject = next((s for s in self.subjects_data if s["name"] == actual_name), None)
            
            # Enable start recognition if class and subject selected
            if self.selected_class and self.selected_subject:
                self.start_recognition_btn.configure(state="normal")
        
        except Exception as e:
            logger.error(f"Error selecting subject: {e}")
    
    def load_class_students(self):
        """Load students for manual attendance"""
        if not self.selected_class:
            return
        
        try:
            students = user_manager.search_users({
                "role": "Student",
                "class_id": self.selected_class["class_id"]
            })
            
            self.class_students = students
            self.total_students_label.configure(text=f"Total Students: {len(students)}")
            
            self.display_manual_students(students)
        
        except Exception as e:
            logger.error(f"Error loading students: {e}")
    
    def display_manual_students(self, students):
        """Display students for manual marking"""
        # Clear existing
        for widget in self.manual_students_container.winfo_children():
            widget.destroy()
        
        if not students:
            ctk.CTkLabel(
                self.manual_students_container,
                text="No students in this class",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            ).pack(pady=30)
            return
        
        # Display students
        for student in students:
            self.create_manual_student_card(student)
    
    def create_manual_student_card(self, student):
        """Create student card for manual attendance"""
        card = ctk.CTkFrame(
            self.manual_students_container,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        card.pack(fill="x", pady=3)
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=12, pady=10)
        
        # Student info
        info_frame = ctk.CTkFrame(content, fg_color="transparent")
        info_frame.pack(side="left", fill="x", expand=True)
        
        name_label = ctk.CTkLabel(
            info_frame,
            text=student["name"],
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        name_label.pack(anchor="w")
        
        id_label = ctk.CTkLabel(
            info_frame,
            text=f"ID: {student['id']}",
            font=("Arial", 10),
            text_color=config.COLORS["text_secondary"],
            anchor="w"
        )
        id_label.pack(anchor="w")
        
        # Status buttons
        buttons_frame = ctk.CTkFrame(content, fg_color="transparent")
        buttons_frame.pack(side="right")
        
        present_btn = ctk.CTkButton(
            buttons_frame,
            text="✓",
            width=40,
            height=30,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"],
            command=lambda: self.mark_manual_attendance(student["id"], "Present")
        )
        present_btn.pack(side="left", padx=2)
        
        absent_btn = ctk.CTkButton(
            buttons_frame,
            text="✗",
            width=40,
            height=30,
            fg_color=config.COLORS["error"],
            hover_color=config.COLORS["error_dark"],
            command=lambda: self.mark_manual_attendance(student["id"], "Absent")
        )
        absent_btn.pack(side="left", padx=2)
    
    def search_manual_students(self):
        """Search students for manual marking"""
        if not hasattr(self, 'class_students'):
            return
        
        search_text = self.manual_search_entry.get().strip().lower()
        
        if not search_text:
            self.display_manual_students(self.class_students)
            return
        
        filtered = [
            s for s in self.class_students
            if search_text in s["name"].lower() or search_text in str(s["id"])
        ]
        
        self.display_manual_students(filtered)
    
    def mark_manual_attendance(self, student_id, status):
        """Mark attendance manually"""
        self.manual_attendance[student_id] = status
        self.update_attendance_stats()
        self.save_attendance_btn.configure(state="normal")
        
        logger.info(f"Manual attendance marked: Student {student_id} - {status}")
    
    def start_recognition(self):
        """Start face recognition attendance"""
        if not self.selected_class or not self.selected_subject:
            messagebox.showwarning("Missing Info", "Please select class and subject!")
            return
        
        try:
            # Start camera
            self.cap = cv2.VideoCapture(0)
            
            if not self.cap.isOpened():
                raise Exception("Could not open camera")
            
            self.camera_active = True
            self.recognition_active = True
            
            # Update UI
            self.camera_status_label.configure(
                text="● Recognition Active",
                text_color=config.COLORS["success"]
            )
            self.start_recognition_btn.configure(state="disabled")
            self.stop_recognition_btn.configure(state="normal")
            self.save_attendance_btn.configure(state="normal")
            
            # Start recognition thread
            self.camera_thread = threading.Thread(target=self.run_recognition, daemon=True)
            self.camera_thread.start()
            
            logger.info("Face recognition started")
        
        except Exception as e:
            logger.error(f"Error starting recognition: {e}")
            messagebox.showerror("Error", f"Failed to start recognition: {str(e)}")
    
    def run_recognition(self):
        """Run face recognition loop"""
        while self.recognition_active:
            try:
                ret, frame = self.cap.read()
                
                if not ret:
                    break
                
                # Recognize faces
                recognized = face_attendance_marker.recognize_faces_in_frame(frame)
                
                # Mark recognized students
                for student_id, student_name, confidence in recognized:
                    if student_id not in self.recognized_students:
                        self.recognized_students[student_id] = {
                            "name": student_name,
                            "time": datetime.now().strftime("%H:%M:%S"),
                            "confidence": confidence
                        }
                        self.update_recognized_display()
                        self.update_attendance_stats()
                
                # Draw on frame
                for student_id, student_name, confidence in recognized:
                    # Get face location (assuming face_attendance_marker provides this)
                    # For now, just show recognition status
                    cv2.putText(frame, f"{student_name} ({confidence:.2f})", 
                               (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                # Convert and display
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_resized = cv2.resize(frame_rgb, (720, 480))
                img = Image.fromarray(frame_resized)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.camera_label.configure(image=imgtk, text="")
                self.camera_label.image = imgtk
            
            except Exception as e:
                logger.error(f"Error in recognition loop: {e}")
                break
    
    def stop_recognition(self):
        """Stop face recognition"""
        self.recognition_active = False
        self.camera_active = False
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        self.camera_status_label.configure(
            text="● Camera Off",
            text_color=config.COLORS["error"]
        )
        self.start_recognition_btn.configure(state="normal")
        self.stop_recognition_btn.configure(state="disabled")
        
        self.camera_label.configure(
            text="📷\n\nRecognition stopped\nClick 'Start Recognition' to resume"
        )
        
        logger.info("Face recognition stopped")
    
    def update_recognized_display(self):
        """Update recognized students display"""
        # Clear existing
        for widget in self.results_container.winfo_children():
            widget.destroy()
        
        if not self.recognized_students:
            return
        
        # Display recognized students
        for student_id, data in self.recognized_students.items():
            card = ctk.CTkFrame(
                self.results_container,
                fg_color=config.COLORS["background"],
                corner_radius=6
            )
            card.pack(fill="x", pady=2)
            
            content = ctk.CTkFrame(card, fg_color="transparent")
            content.pack(fill="x", padx=10, pady=8)
            
            ctk.CTkLabel(
                content,
                text=data["name"],
                font=("Arial Bold", 11),
                text_color=config.COLORS["text"]
            ).pack(side="left")
            
            ctk.CTkLabel(
                content,
                text=data["time"],
                font=("Arial", 10),
                text_color=config.COLORS["text_secondary"]
            ).pack(side="right")
        
        self.recognized_count_label.configure(
            text=f"{len(self.recognized_students)} student{'s' if len(self.recognized_students) != 1 else ''}"
        )
    
    def update_attendance_stats(self):
        """Update attendance statistics"""
        if not hasattr(self, 'class_students'):
            return
        
        total = len(self.class_students)
        present = len(self.recognized_students) + len([s for s in self.manual_attendance.values() if s == "Present"])
        absent = len([s for s in self.manual_attendance.values() if s == "Absent"])
        
        self.present_label.configure(text=f"Present: {present}")
        self.absent_label.configure(text=f"Absent: {absent}")
    
    def save_attendance(self):
        """Save all attendance records"""
        if not self.selected_class or not self.selected_subject:
            messagebox.showwarning("Missing Info", "Please select class and subject!")
            return
        
        if not self.recognized_students and not self.manual_attendance:
            messagebox.showwarning("No Data", "No attendance data to save!")
            return
        
        try:
            date = datetime.now().strftime("%Y-%m-%d")
            saved_count = 0
            
            # Save recognized students as Present
            for student_id in self.recognized_students.keys():
                success = attendance_manager.mark_attendance(
                    student_id,
                    self.selected_class["class_id"],
                    self.selected_subject["subject_id"],
                    date,
                    "Present",
                    marked_by=self.current_user["id"]
                )
                if success:
                    saved_count += 1
            
            # Save manual attendance
            for student_id, status in self.manual_attendance.items():
                if student_id not in self.recognized_students:  # Avoid duplicates
                    success = attendance_manager.mark_attendance(
                        student_id,
                        self.selected_class["class_id"],
                        self.selected_subject["subject_id"],
                        date,
                        status,
                        marked_by=self.current_user["id"]
                    )
                    if success:
                        saved_count += 1
            
            messagebox.showinfo("Success", f"Saved attendance for {saved_count} student(s)!")
            logger.info(f"Saved attendance: {saved_count} records")
            
            # Reset
            self.recognized_students = {}
            self.manual_attendance = {}
            self.update_recognized_display()
            self.update_attendance_stats()
            self.save_attendance_btn.configure(state="disabled")
        
        except Exception as e:
            logger.error(f"Error saving attendance: {e}")
            messagebox.showerror("Error", f"Failed to save attendance: {str(e)}")
    
    def __del__(self):
        """Cleanup"""
        if self.camera_active:
            self.stop_recognition()
