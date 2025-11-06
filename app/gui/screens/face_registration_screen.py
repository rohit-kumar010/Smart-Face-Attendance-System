"""
Smart Face Attendance System - Face Registration Screen
Register student/teacher faces with webcam capture and quality validation
"""

import customtkinter as ctk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk
import threading

from app import config
from app.backend.user_manager import user_manager
from app.face_recognition_module.face_registration import face_registration
from app.face_recognition_module.face_engine import face_engine
from app.backend.logger import get_logger

# Get logger
logger = get_logger("face_registration_screen")

class FaceRegistrationScreen(ctk.CTkFrame):
    """Face registration screen with live camera preview"""
    
    def __init__(self, parent, current_user):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        
        self.current_user = current_user
        self.camera_active = False
        self.camera_thread = None
        self.cap = None
        self.selected_user = None
        self.captured_images = []
        
        # Create UI
        self.create_ui()
        
        # Load users for selection
        self.load_users()
        
        logger.info(f"Face registration screen opened by {current_user['name']}")
    
    def create_ui(self):
        """Create user interface"""
        
        # Title bar
        title_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=10, height=70)
        title_frame.pack(fill="x", pady=(0, 10))
        title_frame.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="📸 Face Registration",
            font=("Arial Bold", 20),
            text_color=config.COLORS["text"]
        )
        title_label.pack(pady=20, padx=20, anchor="w")
        
        # Main content area
        content_container = ctk.CTkFrame(self, fg_color="transparent")
        content_container.pack(fill="both", expand=True)
        
        # Left side - User selection and controls
        left_frame = ctk.CTkFrame(content_container, fg_color="white", corner_radius=10)
        left_frame.pack(side="left", fill="both", padx=(0, 10))
        
        self.create_user_selection_section(left_frame)
        
        # Right side - Camera preview and capture
        right_frame = ctk.CTkFrame(content_container, fg_color="white", corner_radius=10)
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        self.create_camera_section(right_frame)
    
    def create_user_selection_section(self, parent):
        """Create user selection and info section"""
        # Header
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header,
            text="Select User",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        ).pack(anchor="w")
        
        # Search box
        search_frame = ctk.CTkFrame(parent, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=(10, 0))
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search by name or ID...",
            height=40
        )
        self.search_entry.pack(fill="x", pady=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self.search_users())
        
        # Role filter
        self.role_filter = ctk.CTkOptionMenu(
            search_frame,
            values=["All Users", "Students", "Teachers"],
            height=40,
            command=self.filter_users
        )
        self.role_filter.pack(fill="x")
        self.role_filter.set("Students")
        
        # Users list
        list_label = ctk.CTkLabel(
            parent,
            text="Users without face registration:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text_secondary"]
        )
        list_label.pack(anchor="w", padx=20, pady=(15, 5))
        
        self.users_list_container = ctk.CTkScrollableFrame(
            parent,
            fg_color="transparent",
            width=350,
            height=300
        )
        self.users_list_container.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        # Selected user info
        self.user_info_frame = ctk.CTkFrame(parent, fg_color=config.COLORS["background"], corner_radius=10)
        self.user_info_frame.pack(fill="x", padx=20, pady=(10, 0))
        
        info_content = ctk.CTkFrame(self.user_info_frame, fg_color="transparent")
        info_content.pack(fill="x", padx=15, pady=15)
        
        ctk.CTkLabel(
            info_content,
            text="Selected User:",
            font=("Arial Bold", 13),
            text_color=config.COLORS["text"]
        ).pack(anchor="w")
        
        self.selected_user_label = ctk.CTkLabel(
            info_content,
            text="No user selected",
            font=("Arial", 12),
            text_color=config.COLORS["text_secondary"]
        )
        self.selected_user_label.pack(anchor="w", pady=(5, 0))
        
        # Registration status
        self.registration_status_label = ctk.CTkLabel(
            info_content,
            text="",
            font=("Arial Bold", 11),
            text_color=config.COLORS["info"]
        )
        self.registration_status_label.pack(anchor="w", pady=(10, 0))
        
        # Instructions
        instructions_frame = ctk.CTkFrame(parent, fg_color="transparent")
        instructions_frame.pack(fill="x", padx=20, pady=(15, 20))
        
        ctk.CTkLabel(
            instructions_frame,
            text="📋 Instructions:",
            font=("Arial Bold", 13),
            text_color=config.COLORS["text"]
        ).pack(anchor="w")
        
        instructions_text = """
1. Select a user from the list
2. Click 'Start Camera' 
3. Position face in the frame
4. Capture 5-10 images
5. Click 'Register Face'
        """
        
        ctk.CTkLabel(
            instructions_frame,
            text=instructions_text,
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"],
            justify="left"
        ).pack(anchor="w", pady=(5, 0))
    
    def create_camera_section(self, parent):
        """Create camera preview and capture section"""
        # Header
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header,
            text="Camera Preview",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        # Camera status
        self.camera_status_label = ctk.CTkLabel(
            header,
            text="● Camera Off",
            font=("Arial Bold", 12),
            text_color=config.COLORS["error"]
        )
        self.camera_status_label.pack(side="right")
        
        # Camera preview area
        self.camera_frame = ctk.CTkFrame(
            parent,
            fg_color=config.COLORS["background"],
            corner_radius=10,
            width=640,
            height=480
        )
        self.camera_frame.pack(padx=20, pady=(10, 10))
        self.camera_frame.pack_propagate(False)
        
        # Camera label (for video display)
        self.camera_label = ctk.CTkLabel(
            self.camera_frame,
            text="📷\n\nCamera Preview\n\nClick 'Start Camera' to begin",
            font=("Arial", 16),
            text_color=config.COLORS["text_secondary"]
        )
        self.camera_label.pack(expand=True)
        
        # Quality indicator
        self.quality_label = ctk.CTkLabel(
            parent,
            text="",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        )
        self.quality_label.pack(pady=(5, 0))
        
        # Camera controls
        controls_frame = ctk.CTkFrame(parent, fg_color="transparent")
        controls_frame.pack(fill="x", padx=20, pady=(10, 0))
        
        # Start/Stop camera button
        self.camera_btn = ctk.CTkButton(
            controls_frame,
            text="📹 Start Camera",
            command=self.toggle_camera,
            height=45,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"],
            font=("Arial Bold", 14)
        )
        self.camera_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))
        
        # Capture button
        self.capture_btn = ctk.CTkButton(
            controls_frame,
            text="📸 Capture Image",
            command=self.capture_image,
            height=45,
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_dark"],
            font=("Arial Bold", 14),
            state="disabled"
        )
        self.capture_btn.pack(side="left", expand=True, fill="x", padx=5)
        
        # Register button
        self.register_btn = ctk.CTkButton(
            controls_frame,
            text="✅ Register Face",
            command=self.register_face,
            height=45,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"],
            font=("Arial Bold", 14),
            state="disabled"
        )
        self.register_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))
        
        # Captured images section
        images_frame = ctk.CTkFrame(parent, fg_color="transparent")
        images_frame.pack(fill="x", padx=20, pady=(15, 20))
        
        images_header = ctk.CTkFrame(images_frame, fg_color="transparent")
        images_header.pack(fill="x")
        
        ctk.CTkLabel(
            images_header,
            text="Captured Images:",
            font=("Arial Bold", 13),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        self.images_count_label = ctk.CTkLabel(
            images_header,
            text="0 images",
            font=("Arial", 12),
            text_color=config.COLORS["text_secondary"]
        )
        self.images_count_label.pack(side="left", padx=(10, 0))
        
        # Clear button
        self.clear_images_btn = ctk.CTkButton(
            images_header,
            text="🗑️ Clear All",
            command=self.clear_captured_images,
            width=100,
            height=30,
            fg_color=config.COLORS["error"],
            hover_color=config.COLORS["error_dark"]
        )
        self.clear_images_btn.pack(side="right")
        
        # Thumbnails container
        self.thumbnails_frame = ctk.CTkFrame(images_frame, fg_color=config.COLORS["background"], height=100)
        self.thumbnails_frame.pack(fill="x", pady=(10, 0))
    
    def load_users(self):
        """Load users without face registration"""
        try:
            all_users = user_manager.get_all_users()
            
            # Filter users based on current role filter
            role_filter = self.role_filter.get()
            if role_filter == "Students":
                filtered_users = [u for u in all_users if u["role"] == "Student"]
            elif role_filter == "Teachers":
                filtered_users = [u for u in all_users if u["role"] == "Teacher"]
            else:
                filtered_users = [u for u in all_users if u["role"] in ["Student", "Teacher"]]
            
            # TODO: Filter out users who already have face registration
            # For now, show all users
            self.all_users = filtered_users
            self.display_users(self.all_users)
            
        except Exception as e:
            logger.error(f"Error loading users: {e}")
            messagebox.showerror("Error", f"Failed to load users: {str(e)}")
    
    def display_users(self, users):
        """Display users in list"""
        # Clear existing
        for widget in self.users_list_container.winfo_children():
            widget.destroy()
        
        if not users:
            no_users_label = ctk.CTkLabel(
                self.users_list_container,
                text="No users found",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            )
            no_users_label.pack(pady=30)
            return
        
        # Display users
        for user in users:
            self.create_user_card(user)
    
    def create_user_card(self, user):
        """Create user selection card"""
        card = ctk.CTkFrame(
            self.users_list_container,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        card.pack(fill="x", pady=3)
        
        # Make clickable
        card.bind("<Button-1>", lambda e: self.select_user(user))
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=12, pady=10)
        content.bind("<Button-1>", lambda e: self.select_user(user))
        
        # User info
        name_label = ctk.CTkLabel(
            content,
            text=user["name"],
            font=("Arial Bold", 13),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        name_label.pack(anchor="w")
        name_label.bind("<Button-1>", lambda e: self.select_user(user))
        
        details_label = ctk.CTkLabel(
            content,
            text=f"ID: {user['id']} | {user['role']}",
            font=("Arial", 10),
            text_color=config.COLORS["text_secondary"],
            anchor="w"
        )
        details_label.pack(anchor="w")
        details_label.bind("<Button-1>", lambda e: self.select_user(user))
    
    def select_user(self, user):
        """Select user for face registration"""
        self.selected_user = user
        self.selected_user_label.configure(
            text=f"{user['name']} (ID: {user['id']}) - {user['role']}"
        )
        
        # Check if user already has face registration
        # TODO: Implement actual check
        has_registration = False
        
        if has_registration:
            self.registration_status_label.configure(
                text="⚠️ Face already registered",
                text_color=config.COLORS["warning"]
            )
        else:
            self.registration_status_label.configure(
                text="✓ Ready for registration",
                text_color=config.COLORS["success"]
            )
        
        logger.info(f"Selected user for face registration: {user['name']}")
    
    def search_users(self):
        """Search users"""
        search_text = self.search_entry.get().strip().lower()
        
        if not search_text:
            self.display_users(self.all_users)
            return
        
        filtered = [
            user for user in self.all_users
            if search_text in user["name"].lower() or
               search_text in str(user["id"])
        ]
        
        self.display_users(filtered)
    
    def filter_users(self, choice):
        """Filter users by role"""
        self.load_users()
    
    def toggle_camera(self):
        """Start or stop camera"""
        if self.camera_active:
            self.stop_camera()
        else:
            self.start_camera()
    
    def start_camera(self):
        """Start camera preview"""
        if not self.selected_user:
            messagebox.showwarning("No User Selected", "Please select a user first!")
            return
        
        try:
            self.cap = cv2.VideoCapture(0)
            
            if not self.cap.isOpened():
                raise Exception("Could not open camera")
            
            self.camera_active = True
            self.camera_btn.configure(
                text="⏹️ Stop Camera",
                fg_color=config.COLORS["error"]
            )
            self.camera_status_label.configure(
                text="● Camera On",
                text_color=config.COLORS["success"]
            )
            self.capture_btn.configure(state="normal")
            
            # Start camera thread
            self.camera_thread = threading.Thread(target=self.update_camera_feed, daemon=True)
            self.camera_thread.start()
            
            logger.info("Camera started")
            
        except Exception as e:
            logger.error(f"Error starting camera: {e}")
            messagebox.showerror("Camera Error", f"Failed to start camera: {str(e)}")
            self.camera_active = False
    
    def stop_camera(self):
        """Stop camera preview"""
        self.camera_active = False
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        self.camera_btn.configure(
            text="📹 Start Camera",
            fg_color=config.COLORS["success"]
        )
        self.camera_status_label.configure(
            text="● Camera Off",
            text_color=config.COLORS["error"]
        )
        self.capture_btn.configure(state="disabled")
        
        # Reset camera preview
        self.camera_label.configure(
            text="📷\n\nCamera Preview\n\nClick 'Start Camera' to begin"
        )
        
        logger.info("Camera stopped")
    
    def update_camera_feed(self):
        """Update camera feed in real-time"""
        while self.camera_active:
            try:
                ret, frame = self.cap.read()
                
                if not ret:
                    break
                
                # Detect faces in frame
                faces = face_engine.detect_faces(frame)
                
                # Draw rectangles around faces
                for face in faces:
                    top, right, bottom, left = face
                    cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                    
                    # Add quality indicator
                    face_width = right - left
                    face_height = bottom - top
                    
                    if face_width > 150 and face_height > 150:
                        quality_text = "Good Quality"
                        color = (0, 255, 0)
                        self.quality_label.configure(
                            text="✓ Good quality - Ready to capture",
                            text_color=config.COLORS["success"]
                        )
                    else:
                        quality_text = "Move Closer"
                        color = (0, 165, 255)
                        self.quality_label.configure(
                            text="⚠️ Move closer to camera",
                            text_color=config.COLORS["warning"]
                        )
                    
                    cv2.putText(frame, quality_text, (left, top - 10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                
                if len(faces) == 0:
                    self.quality_label.configure(
                        text="❌ No face detected",
                        text_color=config.COLORS["error"]
                    )
                    cv2.putText(frame, "No Face Detected", (50, 50), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                
                # Convert to RGB for display
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Resize to fit display
                frame_resized = cv2.resize(frame_rgb, (640, 480))
                
                # Convert to ImageTk
                img = Image.fromarray(frame_resized)
                imgtk = ImageTk.PhotoImage(image=img)
                
                # Update label
                self.camera_label.configure(image=imgtk, text="")
                self.camera_label.image = imgtk
                
            except Exception as e:
                logger.error(f"Error updating camera feed: {e}")
                break
    
    def capture_image(self):
        """Capture current frame"""
        if not self.camera_active or not self.cap:
            return
        
        try:
            ret, frame = self.cap.read()
            
            if not ret:
                messagebox.showerror("Error", "Failed to capture image!")
                return
            
            # Validate image quality
            faces = face_engine.detect_faces(frame)
            
            if len(faces) == 0:
                messagebox.showwarning("No Face", "No face detected in frame! Please position your face properly.")
                return
            
            if len(faces) > 1:
                messagebox.showwarning("Multiple Faces", "Multiple faces detected! Please ensure only one person is in frame.")
                return
            
            # Check face size
            top, right, bottom, left = faces[0]
            face_width = right - left
            face_height = bottom - top
            
            if face_width < 150 or face_height < 150:
                messagebox.showwarning("Poor Quality", "Face is too small! Please move closer to camera.")
                return
            
            # Add to captured images
            self.captured_images.append(frame.copy())
            self.images_count_label.configure(text=f"{len(self.captured_images)} image{'s' if len(self.captured_images) != 1 else ''}")
            
            # Enable register button if enough images
            if len(self.captured_images) >= 3:
                self.register_btn.configure(state="normal")
            
            # Update thumbnails
            self.display_thumbnails()
            
            logger.info(f"Captured image {len(self.captured_images)}")
            
            # Show success message
            self.quality_label.configure(
                text=f"✓ Image {len(self.captured_images)} captured successfully!",
                text_color=config.COLORS["success"]
            )
            
        except Exception as e:
            logger.error(f"Error capturing image: {e}")
            messagebox.showerror("Error", f"Failed to capture image: {str(e)}")
    
    def display_thumbnails(self):
        """Display captured image thumbnails"""
        # Clear existing
        for widget in self.thumbnails_frame.winfo_children():
            widget.destroy()
        
        if not self.captured_images:
            return
        
        # Display thumbnails
        for i, frame in enumerate(self.captured_images[-5:]):  # Show last 5
            # Resize for thumbnail
            thumbnail = cv2.resize(frame, (80, 60))
            thumbnail_rgb = cv2.cvtColor(thumbnail, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(thumbnail_rgb)
            imgtk = ImageTk.PhotoImage(image=img)
            
            # Create label
            thumb_label = ctk.CTkLabel(
                self.thumbnails_frame,
                image=imgtk,
                text=""
            )
            thumb_label.image = imgtk
            thumb_label.pack(side="left", padx=5, pady=10)
    
    def clear_captured_images(self):
        """Clear all captured images"""
        if not self.captured_images:
            return
        
        result = messagebox.askyesno("Clear Images", "Clear all captured images?")
        if result:
            self.captured_images = []
            self.images_count_label.configure(text="0 images")
            self.register_btn.configure(state="disabled")
            self.display_thumbnails()
            logger.info("Cleared captured images")
    
    def register_face(self):
        """Register face with captured images"""
        if not self.selected_user:
            messagebox.showwarning("No User", "Please select a user!")
            return
        
        if len(self.captured_images) < 3:
            messagebox.showwarning("Insufficient Images", "Please capture at least 3 images!")
            return
        
        try:
            # Show progress
            self.register_btn.configure(text="⏳ Registering...", state="disabled")
            self.update()
            
            # Register face using face_registration module
            success = face_registration.register_face(
                self.selected_user["id"],
                self.captured_images
            )
            
            if success:
                messagebox.showinfo("Success", f"Face registered successfully for {self.selected_user['name']}!")
                logger.info(f"Face registered for user: {self.selected_user['name']}")
                
                # Clear captured images
                self.captured_images = []
                self.images_count_label.configure(text="0 images")
                self.display_thumbnails()
                
                # Stop camera
                self.stop_camera()
                
                # Reload users list
                self.load_users()
                
                # Clear selection
                self.selected_user = None
                self.selected_user_label.configure(text="No user selected")
                self.registration_status_label.configure(text="")
            else:
                messagebox.showerror("Error", "Failed to register face! Please try again.")
            
            self.register_btn.configure(text="✅ Register Face", state="disabled")
            
        except Exception as e:
            logger.error(f"Error registering face: {e}")
            messagebox.showerror("Error", f"Failed to register face: {str(e)}")
            self.register_btn.configure(text="✅ Register Face", state="disabled")
    
    def __del__(self):
        """Cleanup when widget is destroyed"""
        if self.camera_active:
            self.stop_camera()
