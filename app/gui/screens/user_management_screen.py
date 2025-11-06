"""
Smart Face Attendance System - User Management Screen
Comprehensive user management interface for Admin
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from datetime import datetime

from app import config
from app.backend.user_manager import user_manager
from app.backend.class_subject_manager import class_manager
from app.backend.logger import get_logger

# Get logger
logger = get_logger("user_management_screen")

class UserManagementScreen(ctk.CTkFrame):
    """User management screen with full CRUD operations"""
    
    def __init__(self, parent, current_user):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        
        self.current_user = current_user
        self.selected_user = None
        self.users_list = []
        
        # Create UI
        self.create_ui()
        
        # Load initial data
        self.load_users()
        
        logger.info(f"User management screen opened by {current_user['name']}")
    
    def create_ui(self):
        """Create user interface"""
        
        # Top toolbar
        self.create_toolbar()
        
        # Main content area (split: users list + details)
        content_container = ctk.CTkFrame(self, fg_color="transparent")
        content_container.pack(fill="both", expand=True, pady=(10, 0))
        
        # Left side - Users list
        left_frame = ctk.CTkFrame(content_container, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.create_users_list_section(left_frame)
        
        # Right side - User details form
        right_frame = ctk.CTkFrame(content_container, fg_color="white", corner_radius=10)
        right_frame.pack(side="right", fill="both", padx=(10, 0))
        
        self.create_user_form_section(right_frame)
    
    def create_toolbar(self):
        """Create top toolbar with actions"""
        toolbar = ctk.CTkFrame(self, fg_color="white", corner_radius=10, height=80)
        toolbar.pack(fill="x", pady=(0, 10))
        toolbar.pack_propagate(False)
        
        content = ctk.CTkFrame(toolbar, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Left side - Title and search
        left_section = ctk.CTkFrame(content, fg_color="transparent")
        left_section.pack(side="left", fill="y")
        
        title_label = ctk.CTkLabel(
            left_section,
            text="👥 User Management",
            font=("Arial Bold", 20),
            text_color=config.COLORS["text"]
        )
        title_label.pack(side="left", padx=(0, 20))
        
        # Search bar
        self.search_entry = ctk.CTkEntry(
            left_section,
            placeholder_text="🔍 Search by name, email, or ID...",
            width=300,
            height=40
        )
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self.search_users())
        
        # Role filter
        self.role_filter = ctk.CTkOptionMenu(
            left_section,
            values=["All Roles", "Admin", "Teacher", "Student"],
            width=150,
            height=40,
            command=self.filter_by_role
        )
        self.role_filter.pack(side="left")
        self.role_filter.set("All Roles")
        
        # Right side - Action buttons
        right_section = ctk.CTkFrame(content, fg_color="transparent")
        right_section.pack(side="right", fill="y")
        
        # Add User button
        add_btn = ctk.CTkButton(
            right_section,
            text="➕ Add User",
            command=self.add_user,
            width=120,
            height=40,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"],
            font=("Arial Bold", 13)
        )
        add_btn.pack(side="left", padx=5)
        
        # Import button
        import_btn = ctk.CTkButton(
            right_section,
            text="📥 Import",
            command=self.import_users,
            width=100,
            height=40,
            fg_color=config.COLORS["info"],
            hover_color=config.COLORS["info_dark"],
            font=("Arial Bold", 13)
        )
        import_btn.pack(side="left", padx=5)
        
        # Export button
        export_btn = ctk.CTkButton(
            right_section,
            text="📤 Export",
            command=self.export_users,
            width=100,
            height=40,
            fg_color=config.COLORS["secondary"],
            hover_color=config.COLORS["secondary_dark"],
            font=("Arial Bold", 13)
        )
        export_btn.pack(side="left", padx=5)
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            right_section,
            text="🔄",
            command=self.load_users,
            width=40,
            height=40,
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_dark"]
        )
        refresh_btn.pack(side="left", padx=5)
    
    def create_users_list_section(self, parent):
        """Create users list with cards"""
        list_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        list_frame.pack(fill="both", expand=True)
        
        # Header
        header = ctk.CTkFrame(list_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        header_label = ctk.CTkLabel(
            header,
            text="Users List",
            font=("Arial Bold", 16),
            text_color=config.COLORS["text"]
        )
        header_label.pack(side="left")
        
        self.count_label = ctk.CTkLabel(
            header,
            text="0 users",
            font=("Arial", 12),
            text_color=config.COLORS["text_secondary"]
        )
        self.count_label.pack(side="right")
        
        # Scrollable list
        self.users_list_container = ctk.CTkScrollableFrame(
            list_frame,
            fg_color="transparent"
        )
        self.users_list_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
    
    def create_user_form_section(self, parent):
        """Create user details form"""
        # Header
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        self.form_title = ctk.CTkLabel(
            header,
            text="User Details",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        self.form_title.pack(anchor="w")
        
        # Form container
        form_container = ctk.CTkScrollableFrame(
            parent,
            fg_color="transparent",
            width=400
        )
        form_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # User ID (read-only, shown when editing)
        self.user_id_label = ctk.CTkLabel(
            form_container,
            text="",
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"]
        )
        self.user_id_label.pack(anchor="w", pady=(0, 10))
        
        # Name
        ctk.CTkLabel(
            form_container,
            text="Full Name *",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.name_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="Enter full name",
            height=40
        )
        self.name_entry.pack(fill="x", pady=(0, 10))
        
        # Email
        ctk.CTkLabel(
            form_container,
            text="Email *",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.email_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="example@email.com",
            height=40
        )
        self.email_entry.pack(fill="x", pady=(0, 10))
        
        # Phone
        ctk.CTkLabel(
            form_container,
            text="Phone Number",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.phone_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="+1234567890",
            height=40
        )
        self.phone_entry.pack(fill="x", pady=(0, 10))
        
        # Role
        ctk.CTkLabel(
            form_container,
            text="Role *",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.role_dropdown = ctk.CTkOptionMenu(
            form_container,
            values=["Student", "Teacher", "Admin"],
            height=40,
            command=self.on_role_change
        )
        self.role_dropdown.pack(fill="x", pady=(0, 10))
        
        # Class (for students and teachers)
        self.class_label = ctk.CTkLabel(
            form_container,
            text="Class",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        )
        
        self.class_dropdown = ctk.CTkOptionMenu(
            form_container,
            values=["No Class"],
            height=40
        )
        
        # Password (only for new users)
        self.password_label = ctk.CTkLabel(
            form_container,
            text="Password *",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        )
        
        self.password_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="Enter password",
            show="*",
            height=40
        )
        
        # Status
        ctk.CTkLabel(
            form_container,
            text="Status",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.status_dropdown = ctk.CTkOptionMenu(
            form_container,
            values=["Active", "Inactive"],
            height=40
        )
        self.status_dropdown.pack(fill="x", pady=(0, 10))
        self.status_dropdown.set("Active")
        
        # Action buttons
        buttons_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(20, 0))
        
        self.save_btn = ctk.CTkButton(
            buttons_frame,
            text="💾 Save",
            command=self.save_user,
            height=45,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"],
            font=("Arial Bold", 14)
        )
        self.save_btn.pack(fill="x", pady=(0, 10))
        
        self.delete_btn = ctk.CTkButton(
            buttons_frame,
            text="🗑️ Delete",
            command=self.delete_user,
            height=45,
            fg_color=config.COLORS["error"],
            hover_color=config.COLORS["error_dark"],
            font=("Arial Bold", 14)
        )
        
        self.clear_btn = ctk.CTkButton(
            buttons_frame,
            text="🔄 Clear Form",
            command=self.clear_form,
            height=45,
            fg_color=config.COLORS["secondary"],
            hover_color=config.COLORS["secondary_dark"],
            font=("Arial Bold", 14)
        )
        self.clear_btn.pack(fill="x")
    
    def load_users(self):
        """Load all users"""
        try:
            self.users_list = user_manager.get_all_users()
            self.display_users(self.users_list)
            self.update_count_label()
            logger.info(f"Loaded {len(self.users_list)} users")
        except Exception as e:
            logger.error(f"Error loading users: {e}")
            messagebox.showerror("Error", f"Failed to load users: {str(e)}")
    
    def display_users(self, users):
        """Display users in list"""
        # Clear existing
        for widget in self.users_list_container.winfo_children():
            widget.destroy()
        
        if not users:
            no_data_label = ctk.CTkLabel(
                self.users_list_container,
                text="No users found",
                font=("Arial", 14),
                text_color=config.COLORS["text_secondary"]
            )
            no_data_label.pack(pady=50)
            return
        
        # Display users
        for user in users:
            self.create_user_card(self.users_list_container, user)
    
    def create_user_card(self, parent, user):
        """Create user card"""
        card = ctk.CTkFrame(
            parent,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        card.pack(fill="x", pady=5)
        
        # Make card clickable
        card.bind("<Button-1>", lambda e: self.select_user(user))
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=12)
        content.bind("<Button-1>", lambda e: self.select_user(user))
        
        # User info
        info_frame = ctk.CTkFrame(content, fg_color="transparent")
        info_frame.pack(side="left", fill="x", expand=True)
        info_frame.bind("<Button-1>", lambda e: self.select_user(user))
        
        # Name
        name_label = ctk.CTkLabel(
            info_frame,
            text=user["name"],
            font=("Arial Bold", 14),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        name_label.pack(anchor="w")
        name_label.bind("<Button-1>", lambda e: self.select_user(user))
        
        # Email and role
        details_label = ctk.CTkLabel(
            info_frame,
            text=f"{user['email']} • {user['role']}",
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"],
            anchor="w"
        )
        details_label.pack(anchor="w")
        details_label.bind("<Button-1>", lambda e: self.select_user(user))
        
        # Status badge
        status_color = config.COLORS["success"] if user.get("status") == "Active" else config.COLORS["text_secondary"]
        status_badge = ctk.CTkLabel(
            content,
            text=user.get("status", "Active"),
            font=("Arial Bold", 11),
            text_color=status_color,
            width=60
        )
        status_badge.pack(side="right")
        status_badge.bind("<Button-1>", lambda e: self.select_user(user))
    
    def select_user(self, user):
        """Select user and populate form"""
        self.selected_user = user
        self.populate_form(user)
        logger.info(f"Selected user: {user['name']}")
    
    def populate_form(self, user):
        """Populate form with user data"""
        self.form_title.configure(text="Edit User")
        self.user_id_label.configure(text=f"User ID: {user['id']}")
        
        # Populate fields
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, user["name"])
        
        self.email_entry.delete(0, "end")
        self.email_entry.insert(0, user["email"])
        
        self.phone_entry.delete(0, "end")
        self.phone_entry.insert(0, user.get("phone", ""))
        
        self.role_dropdown.set(user["role"])
        self.status_dropdown.set(user.get("status", "Active"))
        
        # Update class dropdown based on role
        self.on_role_change(user["role"])
        
        if user.get("class_id"):
            try:
                class_info = class_manager.get_class(user["class_id"])
                if class_info:
                    self.class_dropdown.set(class_info["name"])
            except:
                pass
        
        # Hide password field for existing users
        self.password_label.pack_forget()
        self.password_entry.pack_forget()
        
        # Show delete button
        self.delete_btn.pack(fill="x", pady=(0, 10))
    
    def clear_form(self):
        """Clear form fields"""
        self.selected_user = None
        self.form_title.configure(text="Add New User")
        self.user_id_label.configure(text="")
        
        self.name_entry.delete(0, "end")
        self.email_entry.delete(0, "end")
        self.phone_entry.delete(0, "end")
        self.password_entry.delete(0, "end")
        
        self.role_dropdown.set("Student")
        self.status_dropdown.set("Active")
        
        # Show password field
        self.password_label.pack(anchor="w", pady=(5, 2))
        self.password_entry.pack(fill="x", pady=(0, 10))
        
        # Hide delete button
        self.delete_btn.pack_forget()
        
        logger.info("Form cleared")
    
    def on_role_change(self, role):
        """Handle role change"""
        # Show/hide class field based on role
        if role in ["Student", "Teacher"]:
            self.class_label.pack(anchor="w", pady=(5, 2))
            self.class_dropdown.pack(fill="x", pady=(0, 10))
            
            # Load classes
            try:
                classes = class_manager.get_all_classes()
                class_names = [cls["name"] for cls in classes]
                if class_names:
                    self.class_dropdown.configure(values=class_names)
                    if not self.selected_user:
                        self.class_dropdown.set(class_names[0])
                else:
                    self.class_dropdown.configure(values=["No Class"])
                    self.class_dropdown.set("No Class")
            except:
                self.class_dropdown.configure(values=["No Class"])
                self.class_dropdown.set("No Class")
        else:
            self.class_label.pack_forget()
            self.class_dropdown.pack_forget()
    
    def add_user(self):
        """Add new user"""
        self.clear_form()
        self.form_title.configure(text="Add New User")
    
    def save_user(self):
        """Save user (add or update)"""
        # Validate inputs
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()
        role = self.role_dropdown.get()
        status = self.status_dropdown.get()
        
        if not name or not email:
            messagebox.showerror("Validation Error", "Name and Email are required!")
            return
        
        try:
            # Prepare user data
            user_data = {
                "name": name,
                "email": email,
                "phone": phone,
                "role": role,
                "status": status
            }
            
            # Add class_id if applicable
            if role in ["Student", "Teacher"]:
                class_name = self.class_dropdown.get()
                if class_name != "No Class":
                    classes = class_manager.search_classes({"name": class_name})
                    if classes:
                        user_data["class_id"] = classes[0]["class_id"]
            
            if self.selected_user:
                # Update existing user
                success = user_manager.update_user(self.selected_user["id"], user_data)
                if success:
                    messagebox.showinfo("Success", "User updated successfully!")
                    logger.info(f"Updated user: {name}")
                else:
                    messagebox.showerror("Error", "Failed to update user!")
            else:
                # Add new user
                password = self.password_entry.get().strip()
                if not password:
                    messagebox.showerror("Validation Error", "Password is required for new users!")
                    return
                
                if not role or role == "Select Role":
                    messagebox.showerror("Validation Error", "Please select a role!")
                    return
                
                # Call add_user with individual parameters
                result = user_manager.add_user(
                    name=name,
                    email=email,
                    role=role,
                    password=password,
                    class_id=user_data.get("class_id"),
                    phone=phone,
                    status=status
                )
                
                if result.get("success"):
                    messagebox.showinfo("Success", f"User added successfully! ID: {result['user_id']}")
                    logger.info(f"Added new user: {name}")
                else:
                    error_msg = result.get("message", "Failed to add user!")
                    if "errors" in result:
                        error_details = "\n".join([f"{k}: {v}" for k, v in result["errors"].items()])
                        error_msg += f"\n\n{error_details}"
                    messagebox.showerror("Error", error_msg)
            
            # Reload users and clear form
            self.load_users()
            self.clear_form()
        
        except Exception as e:
            logger.error(f"Error saving user: {e}")
            messagebox.showerror("Error", f"Failed to save user: {str(e)}")
    
    def delete_user(self):
        """Delete selected user"""
        if not self.selected_user:
            messagebox.showwarning("No Selection", "Please select a user to delete!")
            return
        
        # Confirm deletion
        result = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete user '{self.selected_user['name']}'?\n\nThis action cannot be undone!"
        )
        
        if result:
            try:
                success = user_manager.delete_user(self.selected_user["id"])
                if success:
                    messagebox.showinfo("Success", "User deleted successfully!")
                    logger.info(f"Deleted user: {self.selected_user['name']}")
                    self.load_users()
                    self.clear_form()
                else:
                    messagebox.showerror("Error", "Failed to delete user!")
            except Exception as e:
                logger.error(f"Error deleting user: {e}")
                messagebox.showerror("Error", f"Failed to delete user: {str(e)}")
    
    def search_users(self):
        """Search users by name, email, or ID"""
        search_text = self.search_entry.get().strip().lower()
        
        if not search_text:
            self.display_users(self.users_list)
            return
        
        filtered = [
            user for user in self.users_list
            if search_text in user["name"].lower() or
               search_text in user["email"].lower() or
               search_text in str(user["id"])
        ]
        
        self.display_users(filtered)
        self.update_count_label(len(filtered))
    
    def filter_by_role(self, role):
        """Filter users by role"""
        if role == "All Roles":
            self.display_users(self.users_list)
        else:
            filtered = [user for user in self.users_list if user["role"] == role]
            self.display_users(filtered)
            self.update_count_label(len(filtered))
    
    def update_count_label(self, count=None):
        """Update count label"""
        if count is None:
            count = len(self.users_list)
        
        self.count_label.configure(text=f"{count} user{'s' if count != 1 else ''}")
    
    def import_users(self):
        """Import users from Excel"""
        file_path = filedialog.askopenfilename(
            title="Select Excel file",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                count = user_manager.bulk_import_users(file_path)
                messagebox.showinfo("Success", f"Imported {count} users successfully!")
                logger.info(f"Imported {count} users from {file_path}")
                self.load_users()
            except Exception as e:
                logger.error(f"Error importing users: {e}")
                messagebox.showerror("Error", f"Failed to import users: {str(e)}")
    
    def export_users(self):
        """Export users to Excel"""
        file_path = filedialog.asksaveasfilename(
            title="Save Excel file",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                user_manager.export_users(file_path)
                messagebox.showinfo("Success", f"Exported users to {file_path}")
                logger.info(f"Exported users to {file_path}")
            except Exception as e:
                logger.error(f"Error exporting users: {e}")
                messagebox.showerror("Error", f"Failed to export users: {str(e)}")
