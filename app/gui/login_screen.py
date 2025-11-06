"""
Smart Face Attendance System - Login Screen
Modern login interface using CustomTkinter
"""

import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

from app import config
from app.backend.auth import auth_manager
from app.backend.logger import get_logger

# Get logger
logger = get_logger("login_screen")

class LoginScreen(ctk.CTk):
    """Main login window"""
    
    def __init__(self):
        super().__init__()
        
        # Window configuration
        self.title("Smart Face Attendance System - Login")
        self.geometry("1000x600")
        self.resizable(False, False)
        
        # Set theme
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        # Center window on screen
        self.center_window()
        
        # Variables
        self.email_var = ctk.StringVar()
        self.password_var = ctk.StringVar()
        self.remember_var = ctk.BooleanVar(value=False)
        self.show_password_var = ctk.BooleanVar(value=False)
        
        # Create UI
        self.create_widgets()
        
        # Bind Enter key to login
        self.bind('<Return>', lambda e: self.login())
        
        logger.info("Login screen initialized")
    
    def center_window(self):
        """Center window on screen"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Create all UI widgets"""
        
        # Main container
        main_frame = ctk.CTkFrame(self, fg_color=config.COLORS["background"])
        main_frame.pack(fill="both", expand=True)
        
        # Left side - Branding
        left_frame = ctk.CTkFrame(main_frame, fg_color=config.COLORS["primary"], corner_radius=0)
        left_frame.pack(side="left", fill="both", expand=True)
        
        # Logo/Branding
        brand_container = ctk.CTkFrame(left_frame, fg_color="transparent")
        brand_container.place(relx=0.5, rely=0.5, anchor="center")
        
        # App icon (placeholder)
        icon_label = ctk.CTkLabel(
            brand_container,
            text="📸",
            font=("Arial", 100),
            text_color="white"
        )
        icon_label.pack(pady=20)
        
        # App title
        title_label = ctk.CTkLabel(
            brand_container,
            text="Smart Face\nAttendance System",
            font=("Arial Bold", 32),
            text_color="white"
        )
        title_label.pack(pady=10)
        
        # Subtitle
        subtitle_label = ctk.CTkLabel(
            brand_container,
            text="AI-Powered Attendance Management",
            font=("Arial", 16),
            text_color="white"
        )
        subtitle_label.pack(pady=5)
        
        # Version
        version_label = ctk.CTkLabel(
            left_frame,
            text="Version 1.0",
            font=("Arial", 10),
            text_color="white"
        )
        version_label.pack(side="bottom", pady=20)
        
        # Right side - Login Form
        right_frame = ctk.CTkFrame(main_frame, fg_color=config.COLORS["background"], corner_radius=0)
        right_frame.pack(side="right", fill="both", expand=True)
        
        # Login form container
        form_container = ctk.CTkFrame(right_frame, fg_color="transparent")
        form_container.place(relx=0.5, rely=0.5, anchor="center")
        
        # Welcome text
        welcome_label = ctk.CTkLabel(
            form_container,
            text="Welcome Back!",
            font=("Arial Bold", 28),
            text_color=config.COLORS["text"]
        )
        welcome_label.pack(pady=(0, 5))
        
        # Subtitle
        subtitle2_label = ctk.CTkLabel(
            form_container,
            text="Please login to your account",
            font=("Arial", 14),
            text_color=config.COLORS["text_secondary"]
        )
        subtitle2_label.pack(pady=(0, 30))
        
        # Email field
        email_label = ctk.CTkLabel(
            form_container,
            text="Email Address",
            font=("Arial", 12),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        email_label.pack(fill="x", pady=(0, 5))
        
        self.email_entry = ctk.CTkEntry(
            form_container,
            textvariable=self.email_var,
            placeholder_text="Enter your email",
            width=350,
            height=45,
            font=("Arial", 14),
            border_color=config.COLORS["border"],
            fg_color="white"
        )
        self.email_entry.pack(pady=(0, 20))
        
        # Password field
        password_label = ctk.CTkLabel(
            form_container,
            text="Password",
            font=("Arial", 12),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        password_label.pack(fill="x", pady=(0, 5))
        
        # Password entry with show/hide button
        password_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        password_frame.pack(pady=(0, 15))
        
        self.password_entry = ctk.CTkEntry(
            password_frame,
            textvariable=self.password_var,
            placeholder_text="Enter your password",
            show="●",
            width=300,
            height=45,
            font=("Arial", 14),
            border_color=config.COLORS["border"],
            fg_color="white"
        )
        self.password_entry.pack(side="left", padx=(0, 5))
        
        # Show/Hide password button
        self.show_password_btn = ctk.CTkButton(
            password_frame,
            text="👁",
            width=40,
            height=45,
            command=self.toggle_password_visibility,
            fg_color=config.COLORS["secondary"],
            hover_color=config.COLORS["secondary_dark"]
        )
        self.show_password_btn.pack(side="left")
        
        # Remember me checkbox
        remember_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        remember_frame.pack(fill="x", pady=(0, 25))
        
        self.remember_checkbox = ctk.CTkCheckBox(
            remember_frame,
            text="Remember me",
            variable=self.remember_var,
            font=("Arial", 12),
            text_color=config.COLORS["text"]
        )
        self.remember_checkbox.pack(side="left")
        
        # Forgot password link (placeholder)
        forgot_label = ctk.CTkLabel(
            remember_frame,
            text="Forgot Password?",
            font=("Arial", 12),
            text_color=config.COLORS["primary"],
            cursor="hand2"
        )
        forgot_label.pack(side="right")
        forgot_label.bind("<Button-1>", lambda e: self.forgot_password())
        
        # Login button
        self.login_btn = ctk.CTkButton(
            form_container,
            text="LOGIN",
            command=self.login,
            width=350,
            height=50,
            font=("Arial Bold", 16),
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_dark"],
            corner_radius=8
        )
        self.login_btn.pack(pady=(0, 20))
        
        # Status label for messages
        self.status_label = ctk.CTkLabel(
            form_container,
            text="",
            font=("Arial", 11),
            text_color=config.COLORS["error"]
        )
        self.status_label.pack()
        
        # Default admin credentials hint
        hint_label = ctk.CTkLabel(
            form_container,
            text="Default Admin: admin@system.com / admin123",
            font=("Arial", 10),
            text_color=config.COLORS["text_secondary"]
        )
        hint_label.pack(pady=(20, 0))
    
    def toggle_password_visibility(self):
        """Toggle password visibility"""
        if self.show_password_var.get():
            self.password_entry.configure(show="")
            self.show_password_btn.configure(text="🙈")
            self.show_password_var.set(False)
        else:
            self.password_entry.configure(show="●")
            self.show_password_btn.configure(text="👁")
            self.show_password_var.set(True)
    
    def login(self):
        """Handle login button click"""
        # Get credentials
        email = self.email_var.get().strip()
        password = self.password_var.get()
        
        # Validate inputs
        if not email:
            self.show_error("Please enter your email address")
            self.email_entry.focus()
            return
        
        if not password:
            self.show_error("Please enter your password")
            self.password_entry.focus()
            return
        
        # Show loading state
        self.login_btn.configure(state="disabled", text="Logging in...")
        self.status_label.configure(text="Authenticating...", text_color=config.COLORS["text_secondary"])
        self.update()
        
        try:
            # Attempt login
            result = auth_manager.login(email, password)
            
            if result["success"]:
                logger.info(f"User logged in: {email}")
                
                # Show success message
                self.status_label.configure(
                    text="Login successful! Loading dashboard...",
                    text_color=config.COLORS["success"]
                )
                self.update()
                
                # Close login window and open main window
                self.after(500, lambda: self.open_main_window(result["user"]))
                
            else:
                logger.warning(f"Login failed for {email}: {result['message']}")
                self.show_error(result["message"])
                self.login_btn.configure(state="normal", text="LOGIN")
                
        except Exception as e:
            logger.error(f"Login error: {e}")
            self.show_error("An error occurred during login. Please try again.")
            self.login_btn.configure(state="normal", text="LOGIN")
    
    def show_error(self, message):
        """Show error message"""
        self.status_label.configure(text=message, text_color=config.COLORS["error"])
        # Clear error after 5 seconds
        self.after(5000, lambda: self.status_label.configure(text=""))
    
    def forgot_password(self):
        """Handle forgot password click"""
        messagebox.showinfo(
            "Forgot Password",
            "Please contact your system administrator to reset your password.\n\n"
            "Admin Email: admin@system.com"
        )
    
    def open_main_window(self, user):
        """Open main application window"""
        try:
            # Import main window
            from app.gui.main_window import MainWindow
            
            # Close login window
            self.destroy()
            
            # Open main window
            main_window = MainWindow(user)
            main_window.mainloop()
            
        except Exception as e:
            logger.error(f"Error opening main window: {e}")
            messagebox.showerror("Error", f"Failed to open main window: {str(e)}")

# ============================================================
# STANDALONE TESTING
# ============================================================

def run_login_screen():
    """Run login screen"""
    app = LoginScreen()
    app.mainloop()

if __name__ == "__main__":
    run_login_screen()
