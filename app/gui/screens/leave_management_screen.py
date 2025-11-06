"""
Smart Face Attendance System - Leave Management Screen
Manage leave requests with approval/rejection and tracking
"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta

from app import config
from app.backend.user_manager import user_manager
from app.backend.leave_manager import leave_manager
from app.backend.notification_manager import notification_manager
from app.backend.logger import get_logger

# Get logger
logger = get_logger("leave_management_screen")

class LeaveManagementScreen(ctk.CTkFrame):
    """Leave management screen for all roles"""
    
    def __init__(self, parent, current_user):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        
        self.current_user = current_user
        self.selected_leave = None
        
        # Create UI based on role
        self.create_ui()
        
        # Load data
        self.load_leaves()
        
        logger.info(f"Leave management screen opened by {current_user['name']}")
    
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
            text="📝 Leave Management",
            font=("Arial Bold", 20),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        # Role-based button
        if self.current_user["role"] == "Student":
            apply_btn = ctk.CTkButton(
                content,
                text="➕ Apply for Leave",
                command=self.show_apply_leave_form,
                width=150,
                height=40,
                fg_color=config.COLORS["success"],
                hover_color=config.COLORS["success_dark"],
                font=("Arial Bold", 13)
            )
            apply_btn.pack(side="right")
        
        # Main content
        if self.current_user["role"] in ["Admin", "Teacher"]:
            self.create_admin_teacher_view()
        else:
            self.create_student_view()
    
    def create_admin_teacher_view(self):
        """Create view for Admin/Teacher"""
        content_container = ctk.CTkFrame(self, fg_color="transparent")
        content_container.pack(fill="both", expand=True)
        
        # Left side - Leave requests list
        left_frame = ctk.CTkFrame(content_container, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Statistics cards
        stats_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 10))
        
        self.pending_card = self.create_stat_card(stats_frame, "⏳ Pending", "0", config.COLORS["warning"], 0)
        self.approved_card = self.create_stat_card(stats_frame, "✓ Approved", "0", config.COLORS["success"], 1)
        self.rejected_card = self.create_stat_card(stats_frame, "✗ Rejected", "0", config.COLORS["error"], 2)
        
        # Leave requests list
        list_frame = ctk.CTkFrame(left_frame, fg_color="white", corner_radius=10)
        list_frame.pack(fill="both", expand=True)
        
        # Header with filters
        header = ctk.CTkFrame(list_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header,
            text="Leave Requests",
            font=("Arial Bold", 16),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        # Filter dropdown
        self.status_filter = ctk.CTkOptionMenu(
            header,
            values=["All", "Pending", "Approved", "Rejected"],
            width=120,
            height=35,
            command=self.filter_leaves
        )
        self.status_filter.pack(side="right")
        self.status_filter.set("Pending")
        
        # Search
        search_frame = ctk.CTkFrame(list_frame, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search by student name...",
            height=40
        )
        self.search_entry.pack(fill="x")
        self.search_entry.bind("<KeyRelease>", lambda e: self.search_leaves())
        
        # Leaves list
        self.leaves_list_container = ctk.CTkScrollableFrame(
            list_frame,
            fg_color="transparent"
        )
        self.leaves_list_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # Right side - Leave details
        right_frame = ctk.CTkFrame(content_container, fg_color="white", corner_radius=10)
        right_frame.pack(side="right", fill="both", padx=(10, 0))
        
        self.create_leave_details_section(right_frame)
    
    def create_student_view(self):
        """Create view for Student"""
        content_container = ctk.CTkFrame(self, fg_color="transparent")
        content_container.pack(fill="both", expand=True)
        
        # Top - Statistics
        stats_frame = ctk.CTkFrame(content_container, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 10))
        
        self.balance_card = self.create_stat_card(stats_frame, "📅 Leave Balance", "0", config.COLORS["primary"], 0)
        self.used_card = self.create_stat_card(stats_frame, "✓ Used", "0", config.COLORS["success"], 1)
        self.pending_student_card = self.create_stat_card(stats_frame, "⏳ Pending", "0", config.COLORS["warning"], 2)
        
        # Bottom - My leaves list
        leaves_frame = ctk.CTkFrame(content_container, fg_color="white", corner_radius=10)
        leaves_frame.pack(fill="both", expand=True)
        
        # Header
        header = ctk.CTkFrame(leaves_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header,
            text="My Leave Applications",
            font=("Arial Bold", 16),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        # Filter
        self.student_status_filter = ctk.CTkOptionMenu(
            header,
            values=["All", "Pending", "Approved", "Rejected"],
            width=120,
            height=35,
            command=self.filter_student_leaves
        )
        self.student_status_filter.pack(side="right")
        self.student_status_filter.set("All")
        
        # Leaves list
        self.student_leaves_container = ctk.CTkScrollableFrame(
            leaves_frame,
            fg_color="transparent"
        )
        self.student_leaves_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
    
    def create_stat_card(self, parent, title, value, color, column):
        """Create statistics card"""
        card = ctk.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=10,
            height=100
        )
        card.grid(row=0, column=column, padx=5, pady=5, sticky="ew")
        parent.grid_columnconfigure(column, weight=1)
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=15, pady=12)
        
        title_label = ctk.CTkLabel(
            content,
            text=title,
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"]
        )
        title_label.pack(anchor="w")
        
        value_label = ctk.CTkLabel(
            content,
            text=value,
            font=("Arial Bold", 28),
            text_color=color
        )
        value_label.pack(anchor="w", pady=(5, 0))
        
        return value_label
    
    def create_leave_details_section(self, parent):
        """Create leave details and approval section"""
        # Header
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        self.details_title = ctk.CTkLabel(
            header,
            text="Leave Details",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        self.details_title.pack(anchor="w")
        
        # Details container
        self.details_container = ctk.CTkFrame(parent, fg_color="transparent", width=400)
        self.details_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        self.details_container.pack_propagate(False)
        
        # Initial message
        self.show_details_placeholder()
    
    def show_details_placeholder(self):
        """Show placeholder when no leave is selected"""
        for widget in self.details_container.winfo_children():
            widget.destroy()
        
        message_frame = ctk.CTkFrame(self.details_container, fg_color="transparent")
        message_frame.pack(expand=True)
        
        ctk.CTkLabel(
            message_frame,
            text="📝",
            font=("Arial", 50)
        ).pack()
        
        ctk.CTkLabel(
            message_frame,
            text="Select a leave request\nto view details",
            font=("Arial", 13),
            text_color=config.COLORS["text_secondary"],
            justify="center"
        ).pack(pady=(10, 0))
    
    def load_leaves(self):
        """Load leaves based on role"""
        try:
            if self.current_user["role"] == "Student":
                self.load_student_leaves()
            else:
                self.load_admin_teacher_leaves()
        
        except Exception as e:
            logger.error(f"Error loading leaves: {e}")
            messagebox.showerror("Error", f"Failed to load leaves: {str(e)}")
    
    def load_admin_teacher_leaves(self):
        """Load leaves for admin/teacher"""
        try:
            # Get all pending leaves
            all_leaves = leave_manager.get_pending_leaves()
            
            # Update statistics
            pending_count = len(all_leaves)
            
            # Get approved and rejected counts (last 30 days)
            # TODO: Implement date-based filtering
            approved_count = 0
            rejected_count = 0
            
            self.pending_card.configure(text=str(pending_count))
            self.approved_card.configure(text=str(approved_count))
            self.rejected_card.configure(text=str(rejected_count))
            
            # Store all leaves
            self.all_leaves = all_leaves
            
            # Display leaves
            self.display_admin_leaves(all_leaves)
        
        except Exception as e:
            logger.error(f"Error loading admin/teacher leaves: {e}")
    
    def load_student_leaves(self):
        """Load leaves for student"""
        try:
            leaves = leave_manager.get_student_leaves(self.current_user["id"])
            balance = leave_manager.get_leave_balance(self.current_user["id"])
            
            # Count by status
            pending = len([l for l in leaves if l.get("status") == "Pending"])
            approved = len([l for l in leaves if l.get("status") == "Approved"])
            
            # Update statistics
            self.balance_card.configure(text=str(balance))
            self.used_card.configure(text=str(approved))
            self.pending_student_card.configure(text=str(pending))
            
            # Store leaves
            self.student_leaves = leaves
            
            # Display leaves
            self.display_student_leaves(leaves)
        
        except Exception as e:
            logger.error(f"Error loading student leaves: {e}")
    
    def display_admin_leaves(self, leaves):
        """Display leaves for admin/teacher"""
        for widget in self.leaves_list_container.winfo_children():
            widget.destroy()
        
        if not leaves:
            ctk.CTkLabel(
                self.leaves_list_container,
                text="No leave requests found",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            ).pack(pady=50)
            return
        
        for leave in leaves:
            self.create_leave_card(leave, is_admin=True)
    
    def display_student_leaves(self, leaves):
        """Display leaves for student"""
        for widget in self.student_leaves_container.winfo_children():
            widget.destroy()
        
        if not leaves:
            ctk.CTkLabel(
                self.student_leaves_container,
                text="No leave applications yet",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            ).pack(pady=50)
            return
        
        for leave in leaves:
            self.create_leave_card(leave, is_admin=False)
    
    def create_leave_card(self, leave, is_admin=False):
        """Create leave request card"""
        container = self.leaves_list_container if is_admin else self.student_leaves_container
        
        card = ctk.CTkFrame(
            container,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        card.pack(fill="x", pady=5)
        
        if is_admin:
            card.bind("<Button-1>", lambda e: self.select_leave(leave))
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=12)
        
        if is_admin:
            content.bind("<Button-1>", lambda e: self.select_leave(leave))
        
        # Student name (for admin/teacher)
        if is_admin:
            try:
                student = user_manager.get_user(leave["student_id"])
                student_name = student["name"] if student else f"Student {leave['student_id']}"
            except:
                student_name = f"Student {leave['student_id']}"
            
            name_label = ctk.CTkLabel(
                content,
                text=student_name,
                font=("Arial Bold", 13),
                text_color=config.COLORS["text"],
                anchor="w"
            )
            name_label.pack(anchor="w")
            if is_admin:
                name_label.bind("<Button-1>", lambda e: self.select_leave(leave))
        
        # Date range
        date_text = f"{leave['start_date']} to {leave['end_date']}"
        date_label = ctk.CTkLabel(
            content,
            text=date_text,
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"],
            anchor="w"
        )
        date_label.pack(anchor="w", pady=(2, 0))
        if is_admin:
            date_label.bind("<Button-1>", lambda e: self.select_leave(leave))
        
        # Reason (truncated)
        reason = leave.get("reason", "No reason provided")
        if len(reason) > 50:
            reason = reason[:50] + "..."
        
        reason_label = ctk.CTkLabel(
            content,
            text=reason,
            font=("Arial", 10),
            text_color=config.COLORS["text_secondary"],
            anchor="w"
        )
        reason_label.pack(anchor="w", pady=(5, 0))
        if is_admin:
            reason_label.bind("<Button-1>", lambda e: self.select_leave(leave))
        
        # Status badge
        status = leave.get("status", "Pending")
        status_colors = {
            "Pending": config.COLORS["warning"],
            "Approved": config.COLORS["success"],
            "Rejected": config.COLORS["error"]
        }
        
        status_frame = ctk.CTkFrame(
            content,
            fg_color=status_colors.get(status, config.COLORS["text_secondary"]),
            corner_radius=5
        )
        status_frame.pack(anchor="w", pady=(8, 0))
        
        ctk.CTkLabel(
            status_frame,
            text=status,
            font=("Arial Bold", 10),
            text_color="white"
        ).pack(padx=10, pady=3)
    
    def select_leave(self, leave):
        """Select leave for approval/rejection"""
        self.selected_leave = leave
        self.display_leave_details(leave)
        logger.info(f"Selected leave: {leave['leave_id']}")
    
    def display_leave_details(self, leave):
        """Display detailed leave information"""
        for widget in self.details_container.winfo_children():
            widget.destroy()
        
        # Get student info
        try:
            student = user_manager.get_user(leave["student_id"])
            student_name = student["name"] if student else f"Student {leave['student_id']}"
        except:
            student_name = f"Student {leave['student_id']}"
        
        # Student name
        ctk.CTkLabel(
            self.details_container,
            text=student_name,
            font=("Arial Bold", 16),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(0, 10))
        
        # Details frame
        details_frame = ctk.CTkFrame(self.details_container, fg_color=config.COLORS["background"], corner_radius=8)
        details_frame.pack(fill="x", pady=(0, 15))
        
        details_content = ctk.CTkFrame(details_frame, fg_color="transparent")
        details_content.pack(fill="x", padx=15, pady=15)
        
        # Leave details
        details = [
            ("Leave ID:", leave.get("leave_id", "")),
            ("Start Date:", leave.get("start_date", "")),
            ("End Date:", leave.get("end_date", "")),
            ("Days:", leave.get("days", 0)),
            ("Status:", leave.get("status", "")),
            ("Applied On:", leave.get("created_at", "")),
        ]
        
        for label, value in details:
            row = ctk.CTkFrame(details_content, fg_color="transparent")
            row.pack(fill="x", pady=3)
            
            ctk.CTkLabel(
                row,
                text=label,
                font=("Arial Bold", 11),
                text_color=config.COLORS["text"]
            ).pack(side="left")
            
            ctk.CTkLabel(
                row,
                text=str(value),
                font=("Arial", 11),
                text_color=config.COLORS["text_secondary"]
            ).pack(side="right")
        
        # Reason
        ctk.CTkLabel(
            self.details_container,
            text="Reason:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(10, 5))
        
        reason_frame = ctk.CTkFrame(self.details_container, fg_color=config.COLORS["background"], corner_radius=8)
        reason_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            reason_frame,
            text=leave.get("reason", "No reason provided"),
            font=("Arial", 11),
            text_color=config.COLORS["text"],
            wraplength=350,
            justify="left"
        ).pack(padx=15, pady=15, anchor="w")
        
        # Action buttons (only for pending leaves)
        if leave.get("status") == "Pending":
            buttons_frame = ctk.CTkFrame(self.details_container, fg_color="transparent")
            buttons_frame.pack(fill="x", pady=(10, 0))
            
            approve_btn = ctk.CTkButton(
                buttons_frame,
                text="✓ Approve",
                command=lambda: self.approve_leave(leave["leave_id"]),
                height=45,
                fg_color=config.COLORS["success"],
                hover_color=config.COLORS["success_dark"],
                font=("Arial Bold", 14)
            )
            approve_btn.pack(fill="x", pady=(0, 10))
            
            reject_btn = ctk.CTkButton(
                buttons_frame,
                text="✗ Reject",
                command=lambda: self.reject_leave(leave["leave_id"]),
                height=45,
                fg_color=config.COLORS["error"],
                hover_color=config.COLORS["error_dark"],
                font=("Arial Bold", 14)
            )
            reject_btn.pack(fill="x")
    
    def approve_leave(self, leave_id):
        """Approve leave request"""
        result = messagebox.askyesno("Approve Leave", "Are you sure you want to approve this leave?")
        
        if result:
            try:
                success = leave_manager.approve_leave(
                    leave_id,
                    approved_by=self.current_user["id"]
                )
                
                if success:
                    messagebox.showinfo("Success", "Leave approved successfully!")
                    logger.info(f"Leave approved: {leave_id}")
                    
                    # Reload leaves
                    self.load_leaves()
                    self.show_details_placeholder()
                else:
                    messagebox.showerror("Error", "Failed to approve leave!")
            
            except Exception as e:
                logger.error(f"Error approving leave: {e}")
                messagebox.showerror("Error", f"Failed to approve leave: {str(e)}")
    
    def reject_leave(self, leave_id):
        """Reject leave request"""
        result = messagebox.askyesno("Reject Leave", "Are you sure you want to reject this leave?")
        
        if result:
            try:
                success = leave_manager.reject_leave(
                    leave_id,
                    rejected_by=self.current_user["id"]
                )
                
                if success:
                    messagebox.showinfo("Success", "Leave rejected successfully!")
                    logger.info(f"Leave rejected: {leave_id}")
                    
                    # Reload leaves
                    self.load_leaves()
                    self.show_details_placeholder()
                else:
                    messagebox.showerror("Error", "Failed to reject leave!")
            
            except Exception as e:
                logger.error(f"Error rejecting leave: {e}")
                messagebox.showerror("Error", f"Failed to reject leave: {str(e)}")
    
    def filter_leaves(self, status):
        """Filter leaves by status"""
        if not hasattr(self, 'all_leaves'):
            return
        
        if status == "All":
            filtered = self.all_leaves
        else:
            filtered = [l for l in self.all_leaves if l.get("status") == status]
        
        self.display_admin_leaves(filtered)
    
    def filter_student_leaves(self, status):
        """Filter student leaves by status"""
        if not hasattr(self, 'student_leaves'):
            return
        
        if status == "All":
            filtered = self.student_leaves
        else:
            filtered = [l for l in self.student_leaves if l.get("status") == status]
        
        self.display_student_leaves(filtered)
    
    def search_leaves(self):
        """Search leaves by student name"""
        if not hasattr(self, 'all_leaves'):
            return
        
        search_text = self.search_entry.get().strip().lower()
        
        if not search_text:
            self.display_admin_leaves(self.all_leaves)
            return
        
        filtered = []
        for leave in self.all_leaves:
            try:
                student = user_manager.get_user(leave["student_id"])
                if student and search_text in student["name"].lower():
                    filtered.append(leave)
            except:
                pass
        
        self.display_admin_leaves(filtered)
    
    def show_apply_leave_form(self):
        """Show leave application form for students"""
        # Create popup window
        popup = ctk.CTkToplevel(self)
        popup.title("Apply for Leave")
        popup.geometry("500x600")
        popup.transient(self)
        popup.grab_set()
        
        # Center the popup
        popup.update_idletasks()
        x = (popup.winfo_screenwidth() // 2) - (500 // 2)
        y = (popup.winfo_screenheight() // 2) - (600 // 2)
        popup.geometry(f"500x600+{x}+{y}")
        
        # Form
        form_frame = ctk.CTkFrame(popup, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(
            form_frame,
            text="Leave Application Form",
            font=("Arial Bold", 20),
            text_color=config.COLORS["text"]
        ).pack(pady=(0, 20))
        
        # Start Date
        ctk.CTkLabel(
            form_frame,
            text="Start Date:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(10, 2))
        
        start_date_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="YYYY-MM-DD",
            height=40
        )
        start_date_entry.pack(fill="x", pady=(0, 10))
        
        # End Date
        ctk.CTkLabel(
            form_frame,
            text="End Date:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        end_date_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="YYYY-MM-DD",
            height=40
        )
        end_date_entry.pack(fill="x", pady=(0, 10))
        
        # Reason
        ctk.CTkLabel(
            form_frame,
            text="Reason:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        reason_textbox = ctk.CTkTextbox(
            form_frame,
            height=150
        )
        reason_textbox.pack(fill="x", pady=(0, 20))
        
        # Submit button
        def submit_leave():
            start_date = start_date_entry.get().strip()
            end_date = end_date_entry.get().strip()
            reason = reason_textbox.get("1.0", "end").strip()
            
            if not start_date or not end_date or not reason:
                messagebox.showerror("Validation Error", "All fields are required!")
                return
            
            try:
                leave_id = leave_manager.submit_leave_request(
                    self.current_user["id"],
                    start_date,
                    end_date,
                    reason
                )
                
                if leave_id:
                    messagebox.showinfo("Success", "Leave application submitted successfully!")
                    logger.info(f"Leave application submitted: {leave_id}")
                    popup.destroy()
                    self.load_leaves()
                else:
                    messagebox.showerror("Error", "Failed to submit leave application!")
            
            except Exception as e:
                logger.error(f"Error submitting leave: {e}")
                messagebox.showerror("Error", f"Failed to submit: {str(e)}")
        
        ctk.CTkButton(
            form_frame,
            text="Submit Application",
            command=submit_leave,
            height=50,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"],
            font=("Arial Bold", 15)
        ).pack(fill="x")
