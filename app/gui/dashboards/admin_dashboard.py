"""
Smart Face Attendance System - Admin Dashboard
Comprehensive admin dashboard with statistics, charts, and quick actions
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
from app.backend.reports_manager import reports_manager
from app.backend.logger import get_logger

# Get logger
logger = get_logger("admin_dashboard")

class AdminDashboard(ctk.CTkFrame):
    """Admin dashboard with overview and quick actions"""
    
    def __init__(self, parent, user):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        
        self.current_user = user
        
        # Create dashboard UI
        self.create_dashboard()
        
        logger.info(f"Admin dashboard loaded for {user['name']}")
    
    def create_dashboard(self):
        """Create complete dashboard layout"""
        
        # Welcome section
        self.create_welcome_section()
        
        # Statistics cards
        self.create_statistics_section()
        
        # Charts and recent activity
        charts_activity_frame = ctk.CTkFrame(self, fg_color="transparent")
        charts_activity_frame.pack(fill="both", expand=True, pady=10)
        
        # Left side - Charts
        charts_frame = ctk.CTkFrame(charts_activity_frame, fg_color="transparent")
        charts_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.create_attendance_chart(charts_frame)
        self.create_class_performance_chart(charts_frame)
        
        # Right side - Recent activity and quick actions
        right_frame = ctk.CTkFrame(charts_activity_frame, fg_color="transparent")
        right_frame.pack(side="right", fill="both", padx=(10, 0))
        
        self.create_quick_actions(right_frame)
        self.create_recent_activity(right_frame)
    
    def create_welcome_section(self):
        """Create welcome banner"""
        welcome_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=10)
        welcome_frame.pack(fill="x", pady=(0, 20))
        
        content = ctk.CTkFrame(welcome_frame, fg_color="transparent")
        content.pack(fill="x", padx=30, pady=20)
        
        # Greeting based on time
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
            text="Here's what's happening in your system today",
            font=("Arial", 14),
            text_color=config.COLORS["text_secondary"]
        )
        subtitle_label.pack(anchor="w", pady=(5, 0))
    
    def create_statistics_section(self):
        """Create statistics cards"""
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        
        # Get statistics
        try:
            total_students = user_manager.get_statistics()["total_students"]
            total_teachers = user_manager.get_statistics()["total_teachers"]
            total_classes = len(class_manager.get_all_classes())
            total_subjects = len(subject_manager.get_all_subjects())
            
            # Today's attendance
            today = datetime.now().strftime("%Y-%m-%d")
            overall_stats = reports_manager.get_overall_statistics(today, today)
            today_attendance_pct = overall_stats.get("overall_percentage", 0)
            
            # Pending leaves
            pending_leaves = len(leave_manager.get_pending_leaves())
            
        except Exception as e:
            logger.error(f"Error loading statistics: {e}")
            total_students = 0
            total_teachers = 0
            total_classes = 0
            total_subjects = 0
            today_attendance_pct = 0
            pending_leaves = 0
        
        # Create stat cards
        self.create_stat_card(
            stats_frame,
            "👨‍🎓 Total Students",
            str(total_students),
            config.COLORS["primary"],
            0
        )
        
        self.create_stat_card(
            stats_frame,
            "👨‍🏫 Total Teachers",
            str(total_teachers),
            config.COLORS["success"],
            1
        )
        
        self.create_stat_card(
            stats_frame,
            "🏫 Total Classes",
            str(total_classes),
            config.COLORS["warning"],
            2
        )
        
        self.create_stat_card(
            stats_frame,
            "📚 Total Subjects",
            str(total_subjects),
            config.COLORS["info"],
            3
        )
        
        self.create_stat_card(
            stats_frame,
            "📊 Today's Attendance",
            f"{today_attendance_pct:.1f}%",
            config.COLORS["secondary"],
            4
        )
        
        self.create_stat_card(
            stats_frame,
            "📝 Pending Leaves",
            str(pending_leaves),
            config.COLORS["error"] if pending_leaves > 0 else config.COLORS["success"],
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
        
        # Configure grid
        parent.grid_columnconfigure(column, weight=1)
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Title
        title_label = ctk.CTkLabel(
            content,
            text=title,
            font=("Arial", 13),
            text_color=config.COLORS["text_secondary"]
        )
        title_label.pack(anchor="w")
        
        # Value
        value_label = ctk.CTkLabel(
            content,
            text=value,
            font=("Arial Bold", 32),
            text_color=color
        )
        value_label.pack(anchor="w", pady=(10, 0))
    
    def create_attendance_chart(self, parent):
        """Create attendance trend chart placeholder"""
        chart_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        chart_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Header
        header = ctk.CTkFrame(chart_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text="📈 Attendance Trend (Last 7 Days)",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(anchor="w")
        
        # Chart area (placeholder)
        chart_area = ctk.CTkFrame(chart_frame, fg_color=config.COLORS["background"])
        chart_area.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # Get last 7 days data
        try:
            dates = []
            percentages = []
            
            for i in range(6, -1, -1):
                date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                stats = reports_manager.get_overall_statistics(date, date)
                dates.append((datetime.now() - timedelta(days=i)).strftime("%a %d"))
                percentages.append(stats.get("overall_percentage", 0))
            
            # Display data as bars (simplified)
            bars_frame = ctk.CTkFrame(chart_area, fg_color="transparent")
            bars_frame.pack(expand=True)
            
            for date, pct in zip(dates, percentages):
                day_frame = ctk.CTkFrame(bars_frame, fg_color="transparent")
                day_frame.pack(side="left", padx=10, pady=20)
                
                # Bar
                bar_height = max(10, int(pct * 1.5))  # Scale for display
                bar = ctk.CTkFrame(
                    day_frame,
                    width=40,
                    height=bar_height,
                    fg_color=config.COLORS["primary"]
                )
                bar.pack()
                
                # Percentage
                pct_label = ctk.CTkLabel(
                    day_frame,
                    text=f"{pct:.0f}%",
                    font=("Arial Bold", 11),
                    text_color=config.COLORS["text"]
                )
                pct_label.pack(pady=(5, 0))
                
                # Date
                date_label = ctk.CTkLabel(
                    day_frame,
                    text=date,
                    font=("Arial", 10),
                    text_color=config.COLORS["text_secondary"]
                )
                date_label.pack()
        
        except Exception as e:
            logger.error(f"Error creating attendance chart: {e}")
            error_label = ctk.CTkLabel(
                chart_area,
                text="Unable to load attendance data",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            )
            error_label.pack(expand=True)
    
    def create_class_performance_chart(self, parent):
        """Create class performance comparison"""
        chart_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        chart_frame.pack(fill="both", expand=True)
        
        # Header
        header = ctk.CTkFrame(chart_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text="🏆 Top Performing Classes (This Month)",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(anchor="w")
        
        # Class performance list
        list_frame = ctk.CTkFrame(chart_frame, fg_color="transparent")
        list_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        try:
            # Get all classes
            classes = class_manager.get_all_classes()
            
            # Calculate attendance for each class this month
            class_attendance = []
            start_date = datetime.now().replace(day=1).strftime("%Y-%m-%d")
            end_date = datetime.now().strftime("%Y-%m-%d")
            
            for cls in classes[:5]:  # Top 5 classes
                try:
                    summary = attendance_manager.get_class_attendance_summary(
                        cls["class_id"],
                        start_date,
                        end_date
                    )
                    avg_pct = summary.get("average_attendance_percentage", 0)
                    class_attendance.append({
                        "name": cls["name"],
                        "percentage": avg_pct
                    })
                except:
                    pass
            
            # Sort by percentage
            class_attendance.sort(key=lambda x: x["percentage"], reverse=True)
            
            # Display
            if class_attendance:
                for i, cls_data in enumerate(class_attendance, 1):
                    row_frame = ctk.CTkFrame(list_frame, fg_color="transparent")
                    row_frame.pack(fill="x", pady=5)
                    
                    # Rank
                    rank_label = ctk.CTkLabel(
                        row_frame,
                        text=f"{i}.",
                        font=("Arial Bold", 16),
                        text_color=config.COLORS["primary"],
                        width=30
                    )
                    rank_label.pack(side="left")
                    
                    # Class name
                    name_label = ctk.CTkLabel(
                        row_frame,
                        text=cls_data["name"],
                        font=("Arial", 14),
                        text_color=config.COLORS["text"],
                        anchor="w"
                    )
                    name_label.pack(side="left", fill="x", expand=True, padx=10)
                    
                    # Progress bar
                    progress_frame = ctk.CTkFrame(
                        row_frame,
                        width=150,
                        height=20,
                        fg_color=config.COLORS["background"]
                    )
                    progress_frame.pack(side="left", padx=10)
                    progress_frame.pack_propagate(False)
                    
                    progress_fill = ctk.CTkFrame(
                        progress_frame,
                        width=int(150 * cls_data["percentage"] / 100),
                        fg_color=config.COLORS["success"]
                    )
                    progress_fill.pack(side="left", fill="y")
                    
                    # Percentage
                    pct_label = ctk.CTkLabel(
                        row_frame,
                        text=f"{cls_data['percentage']:.1f}%",
                        font=("Arial Bold", 14),
                        text_color=config.COLORS["success"],
                        width=60
                    )
                    pct_label.pack(side="left")
            else:
                no_data_label = ctk.CTkLabel(
                    list_frame,
                    text="No class data available",
                    font=("Arial", 12),
                    text_color=config.COLORS["text_secondary"]
                )
                no_data_label.pack(expand=True)
        
        except Exception as e:
            logger.error(f"Error creating class performance chart: {e}")
            error_label = ctk.CTkLabel(
                list_frame,
                text="Unable to load class performance data",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            )
            error_label.pack(expand=True)
    
    def create_quick_actions(self, parent):
        """Create quick action buttons"""
        actions_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        actions_frame.pack(fill="x", pady=(0, 10))
        
        # Header
        header = ctk.CTkFrame(actions_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text="⚡ Quick Actions",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(anchor="w")
        
        # Actions
        actions_content = ctk.CTkFrame(actions_frame, fg_color="transparent")
        actions_content.pack(fill="x", padx=20, pady=(10, 20))
        
        # Mark Attendance
        self.create_action_button(
            actions_content,
            "📸 Mark Attendance",
            config.COLORS["primary"],
            self.quick_mark_attendance
        )
        
        # Add User
        self.create_action_button(
            actions_content,
            "➕ Add New User",
            config.COLORS["success"],
            self.quick_add_user
        )
        
        # Generate Report
        self.create_action_button(
            actions_content,
            "📊 Generate Report",
            config.COLORS["warning"],
            self.quick_generate_report
        )
        
        # Approve Leaves
        self.create_action_button(
            actions_content,
            "✅ Approve Leaves",
            config.COLORS["info"],
            self.quick_approve_leaves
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
    
    def create_recent_activity(self, parent):
        """Create recent activity feed"""
        activity_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        activity_frame.pack(fill="both", expand=True)
        
        # Header
        header = ctk.CTkFrame(activity_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        title_label = ctk.CTkLabel(
            header,
            text="🕐 Recent Activity",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        title_label.pack(anchor="w")
        
        # Activity list
        activity_list = ctk.CTkScrollableFrame(
            activity_frame,
            fg_color="transparent",
            height=300
        )
        activity_list.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # Get recent notifications
        try:
            recent_notifications = notification_manager.get_user_notifications(
                self.current_user["id"],
                limit=10
            )
            
            if recent_notifications:
                for notif in recent_notifications:
                    self.create_activity_item(
                        activity_list,
                        notif.get("title", ""),
                        notif.get("message", ""),
                        notif.get("created_at", "")
                    )
            else:
                no_activity_label = ctk.CTkLabel(
                    activity_list,
                    text="No recent activity",
                    font=("Arial", 12),
                    text_color=config.COLORS["text_secondary"]
                )
                no_activity_label.pack(pady=30)
        
        except Exception as e:
            logger.error(f"Error loading recent activity: {e}")
            error_label = ctk.CTkLabel(
                activity_list,
                text="Unable to load activity",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            )
            error_label.pack(pady=30)
    
    def create_activity_item(self, parent, title, message, timestamp):
        """Create activity item"""
        item_frame = ctk.CTkFrame(
            parent,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        item_frame.pack(fill="x", pady=5)
        
        content = ctk.CTkFrame(item_frame, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=12)
        
        # Title
        title_label = ctk.CTkLabel(
            content,
            text=title,
            font=("Arial Bold", 13),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        title_label.pack(anchor="w")
        
        # Message
        if message:
            message_label = ctk.CTkLabel(
                content,
                text=message,
                font=("Arial", 11),
                text_color=config.COLORS["text_secondary"],
                anchor="w",
                wraplength=250
            )
            message_label.pack(anchor="w", pady=(2, 0))
        
        # Timestamp
        time_label = ctk.CTkLabel(
            content,
            text=timestamp,
            font=("Arial", 10),
            text_color=config.COLORS["text_secondary"],
            anchor="w"
        )
        time_label.pack(anchor="w", pady=(5, 0))
    
    # ============================================================
    # QUICK ACTION HANDLERS
    # ============================================================
    
    def quick_mark_attendance(self):
        """Handle mark attendance quick action"""
        messagebox.showinfo(
            "Mark Attendance",
            "This will open the attendance marking screen.\n\nFeature coming soon!"
        )
    
    def quick_add_user(self):
        """Handle add user quick action"""
        messagebox.showinfo(
            "Add User",
            "This will open the user registration form.\n\nFeature coming soon!"
        )
    
    def quick_generate_report(self):
        """Handle generate report quick action"""
        messagebox.showinfo(
            "Generate Report",
            "This will open the reports generation screen.\n\nFeature coming soon!"
        )
    
    def quick_approve_leaves(self):
        """Handle approve leaves quick action"""
        messagebox.showinfo(
            "Approve Leaves",
            "This will open the leave management screen.\n\nFeature coming soon!"
        )
