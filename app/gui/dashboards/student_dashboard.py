"""
Smart Face Attendance System - Student Dashboard
Student-specific dashboard with attendance overview and leave management
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from tkinter import messagebox

from app import config
from app.backend.user_manager import user_manager
from app.backend.class_subject_manager import class_manager, subject_manager
from app.backend.attendance_manager import attendance_manager
from app.backend.leave_manager import leave_manager
from app.backend.notification_manager import notification_manager
from app.backend.logger import get_logger

# Get logger
logger = get_logger("student_dashboard")

class StudentDashboard(ctk.CTkFrame):
    """Student dashboard with attendance and personal information"""
    
    def __init__(self, parent, user):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        
        self.current_user = user
        
        # Create dashboard UI
        self.create_dashboard()
        
        logger.info(f"Student dashboard loaded for {user['name']}")
    
    def create_dashboard(self):
        """Create complete dashboard layout"""
        
        # Welcome section
        self.create_welcome_section()
        
        # Statistics cards
        self.create_statistics_section()
        
        # Main content area
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, pady=10)
        
        # Left side - Attendance details
        left_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.create_attendance_overview(left_frame)
        self.create_attendance_calendar(left_frame)
        
        # Right side - Notifications and actions
        right_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        right_frame.pack(side="right", fill="both", padx=(10, 0))
        
        self.create_quick_actions(right_frame)
        self.create_notifications_section(right_frame)
        self.create_my_leaves_section(right_frame)
    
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
        
        # Get class info
        try:
            class_id = self.current_user.get("class_id")
            if class_id:
                class_info = class_manager.get_class(class_id)
                class_name = class_info["name"] if class_info else "Not Assigned"
            else:
                class_name = "Not Assigned"
        except:
            class_name = "Not Assigned"
        
        subtitle_label = ctk.CTkLabel(
            content,
            text=f"Class: {class_name} | Track your attendance and manage leaves",
            font=("Arial", 14),
            text_color=config.COLORS["text_secondary"]
        )
        subtitle_label.pack(anchor="w", pady=(5, 0))
    
    def create_statistics_section(self):
        """Create statistics cards"""
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        
        # Get student's statistics
        try:
            student_id = self.current_user["id"]
            
            # Calculate attendance percentage (last 30 days)
            end_date = datetime.now().strftime("%Y-%m-%d")
            start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
            
            attendance_pct = attendance_manager.calculate_attendance_percentage(
                student_id,
                start_date,
                end_date
            )
            
            # Get total days present this month
            month_start = datetime.now().replace(day=1).strftime("%Y-%m-%d")
            month_attendance = attendance_manager.get_student_attendance(
                student_id,
                month_start,
                end_date
            )
            days_present = len([a for a in month_attendance if a.get("status") == "Present"])
            days_absent = len([a for a in month_attendance if a.get("status") == "Absent"])
            
            # Get leave balance
            leave_balance = leave_manager.get_leave_balance(student_id)
            
            # Get pending leaves
            student_leaves = leave_manager.get_student_leaves(student_id)
            pending_leaves = len([l for l in student_leaves if l.get("status") == "Pending"])
            
            # Get today's status
            today = datetime.now().strftime("%Y-%m-%d")
            today_attendance = attendance_manager.get_student_attendance(
                student_id,
                today,
                today
            )
            today_status = "Not Marked"
            if today_attendance:
                today_status = today_attendance[0].get("status", "Not Marked")
            
        except Exception as e:
            logger.error(f"Error loading student statistics: {e}")
            attendance_pct = 0
            days_present = 0
            days_absent = 0
            leave_balance = 0
            pending_leaves = 0
            today_status = "Error"
        
        # Create stat cards
        self.create_stat_card(
            stats_frame,
            "📊 Attendance Rate",
            f"{attendance_pct:.1f}%",
            config.COLORS["primary"] if attendance_pct >= 75 else config.COLORS["error"],
            0
        )
        
        self.create_stat_card(
            stats_frame,
            "✅ Days Present (Month)",
            str(days_present),
            config.COLORS["success"],
            1
        )
        
        self.create_stat_card(
            stats_frame,
            "❌ Days Absent (Month)",
            str(days_absent),
            config.COLORS["error"],
            2
        )
        
        self.create_stat_card(
            stats_frame,
            "📝 Leave Balance",
            str(leave_balance),
            config.COLORS["info"],
            3
        )
        
        self.create_stat_card(
            stats_frame,
            "⏳ Pending Leaves",
            str(pending_leaves),
            config.COLORS["warning"],
            4
        )
        
        # Today's status with color coding
        status_color = config.COLORS["success"] if today_status == "Present" else (
            config.COLORS["error"] if today_status == "Absent" else config.COLORS["text_secondary"]
        )
        
        self.create_stat_card(
            stats_frame,
            "📅 Today's Status",
            today_status,
            status_color,
            5
        )
    
    def create_stat_card(self, parent, title, value, color, column):
        """Create individual stat card"""
        card = ctk.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=10,
            width=220,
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
            font=("Arial Bold", 28),
            text_color=color
        )
        value_label.pack(anchor="w", pady=(10, 0))
    
    def create_attendance_overview(self, parent):
        """Create attendance overview chart"""
        overview_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        overview_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Header
        header = ctk.CTkFrame(overview_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text="📈 Last 7 Days Attendance",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(anchor="w")
        
        # Chart area
        chart_area = ctk.CTkFrame(overview_frame, fg_color=config.COLORS["background"])
        chart_area.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        try:
            student_id = self.current_user["id"]
            dates = []
            statuses = []
            
            for i in range(6, -1, -1):
                date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                attendance = attendance_manager.get_student_attendance(
                    student_id,
                    date,
                    date
                )
                dates.append((datetime.now() - timedelta(days=i)).strftime("%a %d"))
                
                if attendance:
                    status = attendance[0].get("status", "Not Marked")
                else:
                    status = "Not Marked"
                statuses.append(status)
            
            # Display as status indicators
            indicators_frame = ctk.CTkFrame(chart_area, fg_color="transparent")
            indicators_frame.pack(expand=True)
            
            for date, status in zip(dates, statuses):
                day_frame = ctk.CTkFrame(indicators_frame, fg_color="transparent")
                day_frame.pack(side="left", padx=15, pady=20)
                
                # Status indicator
                if status == "Present":
                    indicator_color = config.COLORS["success"]
                    indicator_text = "✓"
                elif status == "Absent":
                    indicator_color = config.COLORS["error"]
                    indicator_text = "✗"
                else:
                    indicator_color = config.COLORS["text_secondary"]
                    indicator_text = "—"
                
                indicator = ctk.CTkLabel(
                    day_frame,
                    text=indicator_text,
                    font=("Arial Bold", 36),
                    text_color=indicator_color,
                    width=60,
                    height=60
                )
                indicator.pack()
                
                # Status text
                status_label = ctk.CTkLabel(
                    day_frame,
                    text=status,
                    font=("Arial Bold", 11),
                    text_color=indicator_color
                )
                status_label.pack(pady=(5, 0))
                
                # Date
                date_label = ctk.CTkLabel(
                    day_frame,
                    text=date,
                    font=("Arial", 10),
                    text_color=config.COLORS["text_secondary"]
                )
                date_label.pack()
        
        except Exception as e:
            logger.error(f"Error creating attendance overview: {e}")
            error_label = ctk.CTkLabel(
                chart_area,
                text="Unable to load attendance data",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            )
            error_label.pack(expand=True)
    
    def create_attendance_calendar(self, parent):
        """Create monthly attendance calendar"""
        calendar_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        calendar_frame.pack(fill="both", expand=True)
        
        # Header
        header = ctk.CTkFrame(calendar_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text=f"📅 {datetime.now().strftime('%B %Y')} Attendance",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(anchor="w")
        
        # Calendar placeholder
        calendar_area = ctk.CTkFrame(calendar_frame, fg_color=config.COLORS["background"])
        calendar_area.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        placeholder_label = ctk.CTkLabel(
            calendar_area,
            text="📅\n\nCalendar View\nComing Soon",
            font=("Arial", 16),
            text_color=config.COLORS["text_secondary"]
        )
        placeholder_label.pack(expand=True, pady=30)
    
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
        
        # Apply for Leave
        self.create_action_button(
            actions_content,
            "📝 Apply for Leave",
            config.COLORS["primary"],
            self.apply_leave
        )
        
        # View Full Report
        self.create_action_button(
            actions_content,
            "📊 View Full Report",
            config.COLORS["info"],
            self.view_report
        )
        
        # Update Profile
        self.create_action_button(
            actions_content,
            "👤 Update Profile",
            config.COLORS["success"],
            self.update_profile
        )
    
    def create_action_button(self, parent, text, color, command):
        """Create quick action button"""
        btn = ctk.CTkButton(
            parent,
            text=text,
            command=command,
            height=45,
            fg_color=color,
            hover_color=config.COLORS["primary_dark"],
            font=("Arial Bold", 13)
        )
        btn.pack(fill="x", pady=5)
    
    def create_notifications_section(self, parent):
        """Create notifications section"""
        notif_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        notif_frame.pack(fill="x", pady=(0, 10))
        
        header = ctk.CTkFrame(notif_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text="🔔 Notifications",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(anchor="w")
        
        list_frame = ctk.CTkScrollableFrame(
            notif_frame,
            fg_color="transparent",
            height=150
        )
        list_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        try:
            notifications = notification_manager.get_user_notifications(
                self.current_user["id"],
                limit=5
            )
            
            if notifications:
                for notif in notifications:
                    self.create_notification_item(list_frame, notif)
            else:
                no_notif_label = ctk.CTkLabel(
                    list_frame,
                    text="No new notifications",
                    font=("Arial", 12),
                    text_color=config.COLORS["text_secondary"]
                )
                no_notif_label.pack(pady=20)
        
        except Exception as e:
            logger.error(f"Error loading notifications: {e}")
            error_label = ctk.CTkLabel(
                list_frame,
                text="Unable to load notifications",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            )
            error_label.pack(pady=20)
    
    def create_notification_item(self, parent, notif):
        """Create notification item"""
        item_frame = ctk.CTkFrame(
            parent,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        item_frame.pack(fill="x", pady=5)
        
        content = ctk.CTkFrame(item_frame, fg_color="transparent")
        content.pack(fill="both", padx=15, pady=10)
        
        # Title
        title_label = ctk.CTkLabel(
            content,
            text=notif.get("title", "Notification"),
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        title_label.pack(anchor="w")
        
        # Message
        if notif.get("message"):
            message_label = ctk.CTkLabel(
                content,
                text=notif["message"],
                font=("Arial", 10),
                text_color=config.COLORS["text_secondary"],
                anchor="w",
                wraplength=250
            )
            message_label.pack(anchor="w", pady=(2, 0))
    
    def create_my_leaves_section(self, parent):
        """Create my leaves section"""
        leaves_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        leaves_frame.pack(fill="both", expand=True)
        
        header = ctk.CTkFrame(leaves_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text="📋 My Recent Leaves",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(anchor="w")
        
        list_frame = ctk.CTkScrollableFrame(
            leaves_frame,
            fg_color="transparent",
            height=200
        )
        list_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        try:
            leaves = leave_manager.get_student_leaves(self.current_user["id"])
            
            if leaves:
                for leave in leaves[:5]:  # Show latest 5
                    self.create_leave_item(list_frame, leave)
            else:
                no_leaves_label = ctk.CTkLabel(
                    list_frame,
                    text="No leave records",
                    font=("Arial", 12),
                    text_color=config.COLORS["text_secondary"]
                )
                no_leaves_label.pack(pady=30)
        
        except Exception as e:
            logger.error(f"Error loading leaves: {e}")
            error_label = ctk.CTkLabel(
                list_frame,
                text="Unable to load leave records",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            )
            error_label.pack(pady=30)
    
    def create_leave_item(self, parent, leave):
        """Create leave item"""
        item_frame = ctk.CTkFrame(
            parent,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        item_frame.pack(fill="x", pady=5)
        
        content = ctk.CTkFrame(item_frame, fg_color="transparent")
        content.pack(fill="both", padx=15, pady=12)
        
        # Date range
        date_label = ctk.CTkLabel(
            content,
            text=f"{leave['start_date']} to {leave['end_date']}",
            font=("Arial Bold", 13),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        date_label.pack(anchor="w")
        
        # Status
        status = leave.get("status", "Pending")
        status_colors = {
            "Pending": config.COLORS["warning"],
            "Approved": config.COLORS["success"],
            "Rejected": config.COLORS["error"]
        }
        
        status_label = ctk.CTkLabel(
            content,
            text=f"Status: {status}",
            font=("Arial", 11),
            text_color=status_colors.get(status, config.COLORS["text_secondary"]),
            anchor="w"
        )
        status_label.pack(anchor="w", pady=(2, 0))
        
        # Reason
        if leave.get("reason"):
            reason_label = ctk.CTkLabel(
                content,
                text=leave["reason"],
                font=("Arial", 10),
                text_color=config.COLORS["text_secondary"],
                anchor="w",
                wraplength=250
            )
            reason_label.pack(anchor="w", pady=(5, 0))
    
    # Action handlers
    def apply_leave(self):
        """Apply for leave"""
        messagebox.showinfo("Apply Leave", "Leave application form will open here.\n\nFeature coming soon!")
    
    def view_report(self):
        """View full attendance report"""
        messagebox.showinfo("Attendance Report", "Full attendance report will be displayed here.\n\nFeature coming soon!")
    
    def update_profile(self):
        """Update profile"""
        messagebox.showinfo("Update Profile", "Profile update form will open here.\n\nFeature coming soon!")

