"""
Smart Face Attendance System - Main Window
Main application window with navigation and role-based menus
"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

from app import config
from app.backend.auth import auth_manager
from app.backend.logger import get_logger

# Get logger
logger = get_logger("main_window")

class MainWindow(ctk.CTk):
    """Main application window"""
    
    def __init__(self, user):
        super().__init__()
        
        # Store user info
        self.current_user = user
        self.current_role = user["role"]
        
        # Window configuration
        self.title(f"Smart Face Attendance System - {self.current_role} Dashboard")
        self.geometry("1400x800")
        self.state('zoomed')  # Maximize window
        
        # Set theme based on user preference (default: light)
        ctk.set_appearance_mode("light")
        
        # Current displayed screen
        self.current_screen = None
        
        # Create UI
        self.create_widgets()
        
        # Load default dashboard
        self.load_dashboard()
        
        # Handle window close
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        logger.info(f"Main window opened for {user['name']} ({user['role']})")
    
    def create_widgets(self):
        """Create main UI layout"""
        
        # Main container
        main_container = ctk.CTkFrame(self, fg_color=config.COLORS["background"])
        main_container.pack(fill="both", expand=True)
        
        # Sidebar
        self.sidebar = ctk.CTkFrame(
            main_container,
            width=250,
            corner_radius=0,
            fg_color=config.COLORS["sidebar"]
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        
        # Header area in sidebar
        header_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        header_frame.pack(fill="x", padx=15, pady=20)
        
        # App logo/title
        logo_label = ctk.CTkLabel(
            header_frame,
            text="📸 SFAS",
            font=("Arial Bold", 24),
            text_color="white"
        )
        logo_label.pack()
        
        # Divider
        divider1 = ctk.CTkFrame(self.sidebar, height=2, fg_color=config.COLORS["border"])
        divider1.pack(fill="x", padx=10, pady=10)
        
        # Navigation menu
        self.nav_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.nav_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create navigation buttons based on role
        self.create_navigation_menu()
        
        # Divider
        divider2 = ctk.CTkFrame(self.sidebar, height=2, fg_color=config.COLORS["border"])
        divider2.pack(fill="x", padx=10, pady=10)
        
        # User info at bottom
        user_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        user_frame.pack(side="bottom", fill="x", padx=15, pady=15)
        
        # User name
        user_name_label = ctk.CTkLabel(
            user_frame,
            text=self.current_user["name"],
            font=("Arial Bold", 14),
            text_color="white"
        )
        user_name_label.pack(anchor="w")
        
        # User role
        role_label = ctk.CTkLabel(
            user_frame,
            text=self.current_role,
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"]
        )
        role_label.pack(anchor="w")
        
        # Logout button
        logout_btn = ctk.CTkButton(
            user_frame,
            text="Logout",
            command=self.logout,
            width=220,
            height=35,
            fg_color=config.COLORS["error"],
            hover_color=config.COLORS["error_dark"],
            font=("Arial", 12)
        )
        logout_btn.pack(pady=(10, 0))
        
        # Right side - Header and Content area
        right_container = ctk.CTkFrame(main_container, fg_color=config.COLORS["background"])
        right_container.pack(side="right", fill="both", expand=True)
        
        # Top header bar
        self.header_bar = ctk.CTkFrame(
            right_container,
            height=70,
            corner_radius=0,
            fg_color="white"
        )
        self.header_bar.pack(fill="x", padx=0, pady=0)
        self.header_bar.pack_propagate(False)
        
        # Header content
        header_content = ctk.CTkFrame(self.header_bar, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Page title
        self.page_title_label = ctk.CTkLabel(
            header_content,
            text="Dashboard",
            font=("Arial Bold", 24),
            text_color=config.COLORS["text"]
        )
        self.page_title_label.pack(side="left", anchor="w")
        
        # Right side of header
        header_right = ctk.CTkFrame(header_content, fg_color="transparent")
        header_right.pack(side="right")
        
        # Current date/time
        current_datetime = datetime.now().strftime("%B %d, %Y  %I:%M %p")
        datetime_label = ctk.CTkLabel(
            header_right,
            text=current_datetime,
            font=("Arial", 12),
            text_color=config.COLORS["text_secondary"]
        )
        datetime_label.pack(side="left", padx=10)
        
        # Notification bell (placeholder)
        notif_btn = ctk.CTkButton(
            header_right,
            text="🔔",
            width=40,
            height=40,
            fg_color=config.COLORS["secondary"],
            hover_color=config.COLORS["secondary_dark"],
            command=self.show_notifications
        )
        notif_btn.pack(side="left", padx=5)
        
        # Content area (scrollable)
        self.content_area = ctk.CTkScrollableFrame(
            right_container,
            fg_color=config.COLORS["background"]
        )
        self.content_area.pack(fill="both", expand=True, padx=20, pady=20)
    
    def create_navigation_menu(self):
        """Create navigation menu based on user role"""
        
        # Common menu items for all roles
        self.create_nav_button("🏠 Dashboard", self.load_dashboard)
        
        # Role-specific menu items
        if self.current_role == "Admin":
            self.create_nav_section("USER MANAGEMENT")
            self.create_nav_button("👥 Users", self.load_users_screen)
            self.create_nav_button("🏫 Classes & Subjects", self.load_classes_screen)
            
            self.create_nav_section("ATTENDANCE")
            self.create_nav_button("📸 Face Registration", self.load_face_registration_screen)
            self.create_nav_button("✅ Mark Attendance", self.load_attendance_marking_screen)
            self.create_nav_button("📊 Attendance Reports", self.load_attendance_reports_screen)
            
            self.create_nav_section("LEAVE MANAGEMENT")
            self.create_nav_button("📝 Leave Requests", self.load_leave_management_screen)
            
            self.create_nav_section("SYSTEM")
            self.create_nav_button("⚙️ Settings", self.load_settings_screen)
        
        elif self.current_role == "Teacher":
            self.create_nav_section("MY CLASSES")
            self.create_nav_button("🏫 My Classes", self.load_my_classes_screen)
            self.create_nav_button("📚 My Subjects", self.load_my_subjects_screen)
            
            self.create_nav_section("ATTENDANCE")
            self.create_nav_button("📸 Face Registration", self.load_face_registration_screen)
            self.create_nav_button("✅ Mark Attendance", self.load_attendance_marking_screen)
            self.create_nav_button("📊 View Attendance", self.load_attendance_reports_screen)
            
            self.create_nav_section("LEAVE MANAGEMENT")
            self.create_nav_button("📝 Leave Requests", self.load_leave_management_screen)
            
            self.create_nav_section("SYSTEM")
            self.create_nav_button("⚙️ Settings", self.load_settings_screen)
        
        elif self.current_role == "Student":
            self.create_nav_section("MY ATTENDANCE")
            self.create_nav_button("📊 My Attendance", self.load_my_attendance_screen)
            self.create_nav_button("📅 Attendance Calendar", self.load_attendance_calendar_screen)
            
            self.create_nav_section("LEAVE")
            self.create_nav_button("📝 Apply for Leave", self.load_apply_leave_screen)
            self.create_nav_button("📋 My Leave History", self.load_leave_history_screen)
            
            self.create_nav_section("PROFILE")
            self.create_nav_button("👤 My Profile", self.load_profile_screen)
            self.create_nav_button("⚙️ Settings", self.load_settings_screen)
    
    def create_nav_section(self, title):
        """Create section header in navigation"""
        section_label = ctk.CTkLabel(
            self.nav_frame,
            text=title,
            font=("Arial Bold", 11),
            text_color=config.COLORS["text_secondary"],
            anchor="w"
        )
        section_label.pack(fill="x", pady=(15, 5), padx=5)
    
    def create_nav_button(self, text, command):
        """Create navigation button"""
        btn = ctk.CTkButton(
            self.nav_frame,
            text=text,
            command=command,
            width=230,
            height=40,
            fg_color="transparent",
            hover_color=config.COLORS["primary"],
            text_color="white",
            anchor="w",
            font=("Arial", 13)
        )
        btn.pack(fill="x", pady=2)
        return btn
    
    def clear_content_area(self):
        """Clear current content"""
        for widget in self.content_area.winfo_children():
            widget.destroy()
    
    def set_page_title(self, title):
        """Set page title in header"""
        self.page_title_label.configure(text=title)
    
    # ============================================================
    # SCREEN LOADERS
    # ============================================================
    
    def load_dashboard(self):
        """Load dashboard based on role"""
        self.clear_content_area()
        self.set_page_title("Dashboard")
        
        try:
            if self.current_role == "Admin":
                from app.gui.dashboards.admin_dashboard import AdminDashboard
                dashboard = AdminDashboard(self.content_area, self.current_user)
            elif self.current_role == "Teacher":
                from app.gui.dashboards.teacher_dashboard import TeacherDashboard
                dashboard = TeacherDashboard(self.content_area, self.current_user)
            elif self.current_role == "Student":
                from app.gui.dashboards.student_dashboard import StudentDashboard
                dashboard = StudentDashboard(self.content_area, self.current_user)
            else:
                self.show_placeholder("Dashboard")
        except ImportError as e:
            logger.warning(f"Dashboard not yet implemented: {e}")
            self.show_placeholder("Dashboard")
    
    def load_users_screen(self):
        """Load users management screen"""
        self.clear_content_area()
        self.set_page_title("User Management")
        try:
            from app.gui.screens.user_management_screen import UserManagementScreen
            screen = UserManagementScreen(self.content_area, self.current_user)
            logger.info("User management screen loaded successfully")
        except Exception as e:
            logger.error(f"Error loading user management screen: {e}")
            import traceback
            traceback.print_exc()
            self.show_placeholder("User Management")
            logger.warning(f"User management screen not available: {e}")
            self.show_placeholder("User Management")
    
    def load_classes_screen(self):
        """Load classes & subjects screen"""
        self.clear_content_area()
        self.set_page_title("Classes & Subjects")
        try:
            from app.gui.screens.class_subject_screen import ClassSubjectManagementScreen
            screen = ClassSubjectManagementScreen(self.content_area, self.current_user)
        except ImportError as e:
            logger.warning(f"Class/Subject screen not available: {e}")
            self.show_placeholder("Classes & Subjects Management")
    
    def load_face_registration_screen(self):
        """Load face registration screen"""
        self.clear_content_area()
        self.set_page_title("Face Registration")
        try:
            from app.gui.screens.face_registration_screen import FaceRegistrationScreen
            screen = FaceRegistrationScreen(self.content_area, self.current_user)
            logger.info("Face registration screen loaded successfully")
        except Exception as e:
            logger.error(f"Error loading face registration screen: {e}")
            import traceback
            traceback.print_exc()
            self.show_placeholder("Face Registration")
    
    def load_attendance_marking_screen(self):
        """Load attendance marking screen"""
        self.clear_content_area()
        self.set_page_title("Mark Attendance")
        try:
            from app.gui.screens.attendance_marking_screen import AttendanceMarkingScreen
            screen = AttendanceMarkingScreen(self.content_area, self.current_user)
            logger.info("Attendance marking screen loaded successfully")
        except Exception as e:
            logger.error(f"Error loading attendance marking screen: {e}")
            import traceback
            traceback.print_exc()
            self.show_placeholder("Attendance Marking")
    
    def load_attendance_reports_screen(self):
        """Load attendance reports screen"""
        self.clear_content_area()
        self.set_page_title("Attendance Reports")
        try:
            from app.gui.screens.attendance_reports_screen import AttendanceReportsScreen
            reports_screen = AttendanceReportsScreen(self.content_area, self.current_user)
            logger.info("Attendance reports screen loaded successfully")
        except Exception as e:
            logger.error(f"Error loading attendance reports screen: {e}")
            self.show_placeholder("Attendance Reports")
    
    def load_leave_management_screen(self):
        """Load leave management screen"""
        self.clear_content_area()
        self.set_page_title("Leave Management")
        try:
            from app.gui.screens.leave_management_screen import LeaveManagementScreen
            leave_screen = LeaveManagementScreen(self.content_area, self.current_user)
            logger.info("Leave management screen loaded successfully")
        except Exception as e:
            logger.error(f"Error loading leave management screen: {e}")
            self.show_placeholder("Leave Management")
    
    def load_settings_screen(self):
        """Load settings screen"""
        self.clear_content_area()
        self.set_page_title("Settings")
        self.show_placeholder("Settings")
    
    def load_my_classes_screen(self):
        """Load my classes screen (teacher)"""
        self.clear_content_area()
        self.set_page_title("My Classes")
        self.show_placeholder("My Classes")
    
    def load_my_subjects_screen(self):
        """Load my subjects screen (teacher)"""
        self.clear_content_area()
        self.set_page_title("My Subjects")
        self.show_placeholder("My Subjects")
    
    def load_my_attendance_screen(self):
        """Load my attendance screen (student)"""
        self.clear_content_area()
        self.set_page_title("My Attendance")
        self.show_placeholder("My Attendance")
    
    def load_attendance_calendar_screen(self):
        """Load attendance calendar (student)"""
        self.clear_content_area()
        self.set_page_title("Attendance Calendar")
        self.show_placeholder("Attendance Calendar")
    
    def load_apply_leave_screen(self):
        """Load apply for leave screen (student)"""
        self.clear_content_area()
        self.set_page_title("Apply for Leave")
        self.show_placeholder("Apply for Leave")
    
    def load_leave_history_screen(self):
        """Load leave history screen (student)"""
        self.clear_content_area()
        self.set_page_title("My Leave History")
        self.show_placeholder("Leave History")
    
    def load_profile_screen(self):
        """Load profile screen"""
        self.clear_content_area()
        self.set_page_title("My Profile")
        self.show_placeholder("My Profile")
    
    def show_placeholder(self, screen_name):
        """Show placeholder content for screens under development"""
        placeholder_frame = ctk.CTkFrame(self.content_area, fg_color="white")
        placeholder_frame.pack(fill="both", expand=True, padx=50, pady=50)
        
        icon_label = ctk.CTkLabel(
            placeholder_frame,
            text="🚧",
            font=("Arial", 80)
        )
        icon_label.pack(pady=(50, 20))
        
        title_label = ctk.CTkLabel(
            placeholder_frame,
            text=f"{screen_name}",
            font=("Arial Bold", 28),
            text_color=config.COLORS["text"]
        )
        title_label.pack(pady=10)
        
        message_label = ctk.CTkLabel(
            placeholder_frame,
            text="This screen is under development and will be available soon.",
            font=("Arial", 14),
            text_color=config.COLORS["text_secondary"]
        )
        message_label.pack(pady=5)
        
        info_label = ctk.CTkLabel(
            placeholder_frame,
            text=f"Current User: {self.current_user['name']} ({self.current_role})",
            font=("Arial", 12),
            text_color=config.COLORS["text_secondary"]
        )
        info_label.pack(pady=(30, 50))
    
    # ============================================================
    # ACTIONS
    # ============================================================
    
    def show_notifications(self):
        """Show notifications panel"""
        messagebox.showinfo(
            "Notifications",
            "You have no new notifications."
        )
    
    def logout(self):
        """Handle logout"""
        result = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )
        
        if result:
            # Perform logout
            auth_manager.logout()
            logger.info(f"User logged out: {self.current_user['name']}")
            
            # Close main window
            self.destroy()
            
            # Open login screen
            from app.gui.login_screen import LoginScreen
            login_screen = LoginScreen()
            login_screen.mainloop()
    
    def on_closing(self):
        """Handle window close event"""
        result = messagebox.askyesno(
            "Exit",
            "Are you sure you want to exit the application?"
        )
        
        if result:
            # Logout and close
            auth_manager.logout()
            logger.info("Application closed")
            self.destroy()

# ============================================================
# STANDALONE TESTING
# ============================================================

if __name__ == "__main__":
    # Test with mock user
    test_user = {
        "id": 1,
        "name": "Test Admin",
        "email": "admin@test.com",
        "role": "Admin"
    }
    
    app = MainWindow(test_user)
    app.mainloop()
