"""
Smart Face Attendance System - Teacher Dashboard
Teacher-specific dashboard with class management and attendance tools
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from tkinter import messagebox

from app import config
from app.backend.user_manager import user_manager
from app.backend.class_subject_manager import class_manager, subject_manager
from app.backend.attendance_manager import attendance_manager
from app.backend.leave_manager import leave_manager
from app.backend.logger import get_logger

# Get logger
logger = get_logger("teacher_dashboard")

class TeacherDashboard(ctk.CTkFrame):
    """Teacher dashboard with class overview and quick actions"""
    
    def __init__(self, parent, user):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        
        self.current_user = user
        
        # Create dashboard UI
        self.create_dashboard()
        
        logger.info(f"Teacher dashboard loaded for {user['name']}")
    
    def create_dashboard(self):
        """Create complete dashboard layout"""
        
        # Welcome section
        self.create_welcome_section()
        
        # Statistics cards
        self.create_statistics_section()
        
        # Main content area
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, pady=10)
        
        # Left side - My classes and subjects
        left_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.create_my_classes_section(left_frame)
        self.create_my_subjects_section(left_frame)
        
        # Right side - Quick actions and pending items
        right_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        right_frame.pack(side="right", fill="both", padx=(10, 0))
        
        self.create_quick_actions(right_frame)
        self.create_pending_leaves_section(right_frame)
    
    def create_welcome_section(self):
        """Create welcome banner"""
        welcome_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=10)
        welcome_frame.pack(fill="x", pady=(0, 20))
        
        content = ctk.CTkFrame(welcome_frame, fg_color="transparent")
        content.pack(fill="x", padx=30, pady=20)
        
        # Greeting
        hour = datetime.now().hour
        if hour < 12:
            greeting = "Good Morning"
        elif hour < 17:
            greeting = "Good Afternoon"
        else:
            greeting = "Good Evening"
        
        greeting_label = ctk.CTkLabel(
            content,
            text=f"{greeting}, {self.current_user['name']}! 👋",
            font=("Arial Bold", 28),
            text_color=config.COLORS["text"]
        )
        greeting_label.pack(anchor="w")
        
        subtitle_label = ctk.CTkLabel(
            content,
            text="Manage your classes and track student attendance",
            font=("Arial", 14),
            text_color=config.COLORS["text_secondary"]
        )
        subtitle_label.pack(anchor="w", pady=(5, 0))
    
    def create_statistics_section(self):
        """Create statistics cards"""
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        
        # Get teacher's statistics
        try:
            # Get classes assigned to this teacher
            teacher_classes = class_manager.search_classes(
                {"class_teacher_id": self.current_user["id"]}
            )
            total_classes = len(teacher_classes)
            
            # Get subjects taught by this teacher
            teacher_subjects = subject_manager.search_subjects(
                {"teacher_id": self.current_user["id"]}
            )
            total_subjects = len(teacher_subjects)
            
            # Calculate total students in teacher's classes
            total_students = 0
            for cls in teacher_classes:
                students = user_manager.search_users({
                    "role": "Student",
                    "class_id": cls["class_id"]
                })
                total_students += len(students)
            
            # Get pending leave requests for teacher's students
            pending_leaves = 0
            all_pending = leave_manager.get_pending_leaves()
            for leave in all_pending:
                student = user_manager.get_user(leave["student_id"])
                if student and student.get("class_id") in [c["class_id"] for c in teacher_classes]:
                    pending_leaves += 1
            
            # Today's attendance for teacher's classes
            today = datetime.now().strftime("%Y-%m-%d")
            today_total = 0
            today_present = 0
            
            for cls in teacher_classes:
                students = user_manager.search_users({
                    "role": "Student",
                    "class_id": cls["class_id"]
                })
                today_total += len(students)
                
                for student in students:
                    attendance = attendance_manager.get_student_attendance(
                        student["id"],
                        today,
                        today
                    )
                    if attendance and attendance[0].get("status") == "Present":
                        today_present += 1
            
            today_attendance_pct = (today_present / today_total * 100) if today_total > 0 else 0
            
        except Exception as e:
            logger.error(f"Error loading teacher statistics: {e}")
            total_classes = 0
            total_subjects = 0
            total_students = 0
            pending_leaves = 0
            today_attendance_pct = 0
        
        # Create stat cards
        self.create_stat_card(
            stats_frame,
            "🏫 My Classes",
            str(total_classes),
            config.COLORS["primary"],
            0
        )
        
        self.create_stat_card(
            stats_frame,
            "📚 My Subjects",
            str(total_subjects),
            config.COLORS["success"],
            1
        )
        
        self.create_stat_card(
            stats_frame,
            "👨‍🎓 Total Students",
            str(total_students),
            config.COLORS["info"],
            2
        )
        
        self.create_stat_card(
            stats_frame,
            "📊 Today's Attendance",
            f"{today_attendance_pct:.1f}%",
            config.COLORS["secondary"],
            3
        )
        
        self.create_stat_card(
            stats_frame,
            "📝 Pending Leaves",
            str(pending_leaves),
            config.COLORS["warning"] if pending_leaves > 0 else config.COLORS["success"],
            4
        )
    
    def create_stat_card(self, parent, title, value, color, column):
        """Create individual stat card"""
        card = ctk.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=10,
            width=260,
            height=120
        )
        card.grid(row=0, column=column, padx=10, pady=5, sticky="ew")
        
        parent.grid_columnconfigure(column, weight=1)
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=15)
        
        title_label = ctk.CTkLabel(
            content,
            text=title,
            font=("Arial", 13),
            text_color=config.COLORS["text_secondary"]
        )
        title_label.pack(anchor="w")
        
        value_label = ctk.CTkLabel(
            content,
            text=value,
            font=("Arial Bold", 32),
            text_color=color
        )
        value_label.pack(anchor="w", pady=(10, 0))
    
    def create_my_classes_section(self, parent):
        """Create my classes list"""
        classes_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        classes_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Header
        header = ctk.CTkFrame(classes_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text="🏫 My Classes",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(side="left")
        
        # Classes list
        list_frame = ctk.CTkScrollableFrame(
            classes_frame,
            fg_color="transparent",
            height=200
        )
        list_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        try:
            teacher_classes = class_manager.search_classes(
                {"class_teacher_id": self.current_user["id"]}
            )
            
            if teacher_classes:
                for cls in teacher_classes:
                    self.create_class_item(list_frame, cls)
            else:
                no_classes_label = ctk.CTkLabel(
                    list_frame,
                    text="No classes assigned yet",
                    font=("Arial", 12),
                    text_color=config.COLORS["text_secondary"]
                )
                no_classes_label.pack(pady=30)
        
        except Exception as e:
            logger.error(f"Error loading classes: {e}")
            error_label = ctk.CTkLabel(
                list_frame,
                text="Unable to load classes",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            )
            error_label.pack(pady=30)
    
    def create_class_item(self, parent, cls):
        """Create class item"""
        item_frame = ctk.CTkFrame(
            parent,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        item_frame.pack(fill="x", pady=5)
        
        content = ctk.CTkFrame(item_frame, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=12)
        
        # Class name
        name_label = ctk.CTkLabel(
            content,
            text=cls["name"],
            font=("Arial Bold", 14),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        name_label.pack(side="left", fill="x", expand=True)
        
        # View button
        view_btn = ctk.CTkButton(
            content,
            text="View",
            width=70,
            height=30,
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_dark"],
            command=lambda: self.view_class(cls)
        )
        view_btn.pack(side="right")
    
    def create_my_subjects_section(self, parent):
        """Create my subjects list"""
        subjects_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        subjects_frame.pack(fill="both", expand=True)
        
        # Header
        header = ctk.CTkFrame(subjects_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text="📚 My Subjects",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(side="left")
        
        # Subjects list
        list_frame = ctk.CTkScrollableFrame(
            subjects_frame,
            fg_color="transparent",
            height=200
        )
        list_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        try:
            teacher_subjects = subject_manager.search_subjects(
                {"teacher_id": self.current_user["id"]}
            )
            
            if teacher_subjects:
                for subject in teacher_subjects:
                    self.create_subject_item(list_frame, subject)
            else:
                no_subjects_label = ctk.CTkLabel(
                    list_frame,
                    text="No subjects assigned yet",
                    font=("Arial", 12),
                    text_color=config.COLORS["text_secondary"]
                )
                no_subjects_label.pack(pady=30)
        
        except Exception as e:
            logger.error(f"Error loading subjects: {e}")
            error_label = ctk.CTkLabel(
                list_frame,
                text="Unable to load subjects",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            )
            error_label.pack(pady=30)
    
    def create_subject_item(self, parent, subject):
        """Create subject item"""
        item_frame = ctk.CTkFrame(
            parent,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        item_frame.pack(fill="x", pady=5)
        
        content = ctk.CTkFrame(item_frame, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=12)
        
        # Subject name and code
        info_frame = ctk.CTkFrame(content, fg_color="transparent")
        info_frame.pack(side="left", fill="x", expand=True)
        
        name_label = ctk.CTkLabel(
            info_frame,
            text=subject["name"],
            font=("Arial Bold", 14),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        name_label.pack(anchor="w")
        
        code_label = ctk.CTkLabel(
            info_frame,
            text=f"Code: {subject['code']}",
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"],
            anchor="w"
        )
        code_label.pack(anchor="w")
        
        # View button
        view_btn = ctk.CTkButton(
            content,
            text="View",
            width=70,
            height=30,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"],
            command=lambda: self.view_subject(subject)
        )
        view_btn.pack(side="right")
    
    def create_quick_actions(self, parent):
        """Create quick action buttons"""
        actions_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        actions_frame.pack(fill="x", pady=(0, 10))
        
        header = ctk.CTkFrame(actions_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text="⚡ Quick Actions",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(anchor="w")
        
        actions_content = ctk.CTkFrame(actions_frame, fg_color="transparent")
        actions_content.pack(fill="x", padx=20, pady=(10, 20))
        
        # Mark Attendance
        self.create_action_button(
            actions_content,
            "📸 Mark Attendance",
            config.COLORS["primary"]
        )
        
        # View Reports
        self.create_action_button(
            actions_content,
            "📊 View Reports",
            config.COLORS["info"]
        )
        
        # Register Faces
        self.create_action_button(
            actions_content,
            "👤 Register Faces",
            config.COLORS["success"]
        )
    
    def create_action_button(self, parent, text, color):
        """Create quick action button"""
        btn = ctk.CTkButton(
            parent,
            text=text,
            height=45,
            fg_color=color,
            hover_color=config.COLORS["primary_dark"],
            font=("Arial Bold", 13)
        )
        btn.pack(fill="x", pady=5)
    
    def create_pending_leaves_section(self, parent):
        """Create pending leave requests section"""
        leaves_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        leaves_frame.pack(fill="both", expand=True)
        
        header = ctk.CTkFrame(leaves_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text="📝 Pending Leave Requests",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(anchor="w")
        
        list_frame = ctk.CTkScrollableFrame(
            leaves_frame,
            fg_color="transparent",
            height=300
        )
        list_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        try:
            # Get teacher's classes
            teacher_classes = class_manager.search_classes(
                {"class_teacher_id": self.current_user["id"]}
            )
            class_ids = [c["class_id"] for c in teacher_classes]
            
            # Get pending leaves for students in teacher's classes
            all_pending = leave_manager.get_pending_leaves()
            teacher_pending = []
            
            for leave in all_pending:
                student = user_manager.get_user(leave["student_id"])
                if student and student.get("class_id") in class_ids:
                    teacher_pending.append({
                        "leave": leave,
                        "student": student
                    })
            
            if teacher_pending:
                for item in teacher_pending[:5]:  # Show latest 5
                    self.create_leave_item(list_frame, item["leave"], item["student"])
            else:
                no_leaves_label = ctk.CTkLabel(
                    list_frame,
                    text="No pending leave requests",
                    font=("Arial", 12),
                    text_color=config.COLORS["text_secondary"]
                )
                no_leaves_label.pack(pady=30)
        
        except Exception as e:
            logger.error(f"Error loading pending leaves: {e}")
            error_label = ctk.CTkLabel(
                list_frame,
                text="Unable to load leave requests",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            )
            error_label.pack(pady=30)
    
    def create_leave_item(self, parent, leave, student):
        """Create leave request item"""
        item_frame = ctk.CTkFrame(
            parent,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        item_frame.pack(fill="x", pady=5)
        
        content = ctk.CTkFrame(item_frame, fg_color="transparent")
        content.pack(fill="both", padx=15, pady=12)
        
        # Student name
        name_label = ctk.CTkLabel(
            content,
            text=student["name"],
            font=("Arial Bold", 13),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        name_label.pack(anchor="w")
        
        # Leave dates
        date_label = ctk.CTkLabel(
            content,
            text=f"{leave['start_date']} to {leave['end_date']}",
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"],
            anchor="w"
        )
        date_label.pack(anchor="w", pady=(2, 0))
        
        # Reason
        reason_label = ctk.CTkLabel(
            content,
            text=leave.get("reason", "No reason provided"),
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"],
            anchor="w",
            wraplength=250
        )
        reason_label.pack(anchor="w", pady=(5, 0))
    
    # Action handlers
    def view_class(self, cls):
        """View class details"""
        messagebox.showinfo("Class Details", f"Class: {cls['name']}\n\nFeature coming soon!")
    
    def view_subject(self, subject):
        """View subject details"""
        messagebox.showinfo("Subject Details", f"Subject: {subject['name']}\nCode: {subject['code']}\n\nFeature coming soon!")

