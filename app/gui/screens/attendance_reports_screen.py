"""
Smart Face Attendance System - Attendance Reports Screen
Generate and view attendance reports with filters and exports
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from datetime import datetime, timedelta
import threading

from app import config
from app.backend.user_manager import user_manager
from app.backend.class_subject_manager import class_manager, subject_manager
from app.backend.attendance_manager import attendance_manager
from app.backend.reports_manager import reports_manager
from app.backend.logger import get_logger

# Get logger
logger = get_logger("attendance_reports_screen")

class AttendanceReportsScreen(ctk.CTkFrame):
    """Attendance reports screen with filters and exports"""
    
    def __init__(self, parent, current_user):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        
        self.current_user = current_user
        self.current_report_data = None
        
        # Create UI
        self.create_ui()
        
        # Load initial data
        self.load_filters_data()
        
        logger.info(f"Attendance reports screen opened by {current_user['name']}")
    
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
            text="📊 Attendance Reports",
            font=("Arial Bold", 20),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        # Export buttons
        export_frame = ctk.CTkFrame(content, fg_color="transparent")
        export_frame.pack(side="right")
        
        self.export_excel_btn = ctk.CTkButton(
            export_frame,
            text="📥 Export Excel",
            command=self.export_to_excel,
            width=130,
            height=35,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"],
            state="disabled"
        )
        self.export_excel_btn.pack(side="left", padx=5)
        
        self.export_pdf_btn = ctk.CTkButton(
            export_frame,
            text="📄 Export PDF",
            command=self.export_to_pdf,
            width=130,
            height=35,
            fg_color=config.COLORS["error"],
            hover_color=config.COLORS["error_dark"],
            state="disabled"
        )
        self.export_pdf_btn.pack(side="left")
        
        # Main content
        content_container = ctk.CTkFrame(self, fg_color="transparent")
        content_container.pack(fill="both", expand=True)
        
        # Left side - Filters
        left_frame = ctk.CTkFrame(content_container, fg_color="white", corner_radius=10)
        left_frame.pack(side="left", fill="both", padx=(0, 10))
        
        self.create_filters_section(left_frame)
        
        # Right side - Report display
        right_frame = ctk.CTkFrame(content_container, fg_color="transparent")
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        self.create_report_display_section(right_frame)
    
    def create_filters_section(self, parent):
        """Create filters section"""
        # Header
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header,
            text="🔍 Report Filters",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        ).pack(anchor="w")
        
        # Filters form
        form_container = ctk.CTkFrame(parent, fg_color="transparent", width=350)
        form_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        form_container.pack_propagate(False)
        
        # Report Type
        ctk.CTkLabel(
            form_container,
            text="Report Type:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.report_type = ctk.CTkOptionMenu(
            form_container,
            values=["Daily Report", "Weekly Report", "Monthly Report", "Custom Range", "Student Report", "Class Report", "Defaulter List"],
            height=40,
            command=self.on_report_type_change
        )
        self.report_type.pack(fill="x", pady=(0, 10))
        self.report_type.set("Daily Report")
        
        # Date Range Section
        self.date_range_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        self.date_range_frame.pack(fill="x", pady=(0, 10))
        
        # Start Date
        ctk.CTkLabel(
            self.date_range_frame,
            text="Start Date:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.start_date_entry = ctk.CTkEntry(
            self.date_range_frame,
            placeholder_text="YYYY-MM-DD",
            height=40
        )
        self.start_date_entry.pack(fill="x", pady=(0, 10))
        self.start_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # End Date
        ctk.CTkLabel(
            self.date_range_frame,
            text="End Date:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.end_date_entry = ctk.CTkEntry(
            self.date_range_frame,
            placeholder_text="YYYY-MM-DD",
            height=40
        )
        self.end_date_entry.pack(fill="x", pady=(0, 10))
        self.end_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Class Selection
        self.class_selection_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        
        ctk.CTkLabel(
            self.class_selection_frame,
            text="Select Class:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.class_filter = ctk.CTkOptionMenu(
            self.class_selection_frame,
            values=["All Classes"],
            height=40
        )
        self.class_filter.pack(fill="x", pady=(0, 10))
        
        # Student Selection
        self.student_selection_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        
        ctk.CTkLabel(
            self.student_selection_frame,
            text="Select Student:",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.student_filter = ctk.CTkOptionMenu(
            self.student_selection_frame,
            values=["Select Student"],
            height=40
        )
        self.student_filter.pack(fill="x", pady=(0, 10))
        
        # Attendance Threshold (for defaulters)
        self.threshold_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        
        ctk.CTkLabel(
            self.threshold_frame,
            text="Attendance Threshold (%):",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.threshold_entry = ctk.CTkEntry(
            self.threshold_frame,
            placeholder_text="e.g., 75",
            height=40
        )
        self.threshold_entry.pack(fill="x", pady=(0, 10))
        self.threshold_entry.insert(0, "75")
        
        # Quick Date Buttons
        quick_dates_frame = ctk.CTkFrame(form_container, fg_color=config.COLORS["background"], corner_radius=8)
        quick_dates_frame.pack(fill="x", pady=(10, 0))
        
        quick_content = ctk.CTkFrame(quick_dates_frame, fg_color="transparent")
        quick_content.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(
            quick_content,
            text="Quick Select:",
            font=("Arial Bold", 11),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(0, 5))
        
        quick_btns_frame = ctk.CTkFrame(quick_content, fg_color="transparent")
        quick_btns_frame.pack(fill="x")
        
        ctk.CTkButton(
            quick_btns_frame,
            text="Today",
            command=lambda: self.set_date_range(0),
            width=80,
            height=30,
            fg_color=config.COLORS["secondary"],
            hover_color=config.COLORS["secondary_dark"]
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            quick_btns_frame,
            text="Last 7 Days",
            command=lambda: self.set_date_range(7),
            width=80,
            height=30,
            fg_color=config.COLORS["secondary"],
            hover_color=config.COLORS["secondary_dark"]
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            quick_btns_frame,
            text="Last 30 Days",
            command=lambda: self.set_date_range(30),
            width=80,
            height=30,
            fg_color=config.COLORS["secondary"],
            hover_color=config.COLORS["secondary_dark"]
        ).pack(side="left", padx=2)
        
        # Generate button
        self.generate_btn = ctk.CTkButton(
            form_container,
            text="📊 Generate Report",
            command=self.generate_report,
            height=50,
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_dark"],
            font=("Arial Bold", 15)
        )
        self.generate_btn.pack(fill="x", pady=(20, 0))
        
        # Initial visibility
        self.on_report_type_change("Daily Report")
    
    def create_report_display_section(self, parent):
        """Create report display section"""
        # Summary cards
        summary_frame = ctk.CTkFrame(parent, fg_color="transparent")
        summary_frame.pack(fill="x", pady=(0, 10))
        
        # Statistics cards
        self.total_students_card = self.create_stat_card(summary_frame, "Total Students", "0", config.COLORS["primary"], 0)
        self.present_card = self.create_stat_card(summary_frame, "Present", "0", config.COLORS["success"], 1)
        self.absent_card = self.create_stat_card(summary_frame, "Absent", "0", config.COLORS["error"], 2)
        self.percentage_card = self.create_stat_card(summary_frame, "Attendance %", "0.0%", config.COLORS["info"], 3)
        
        # Report content
        report_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        report_frame.pack(fill="both", expand=True)
        
        # Header
        report_header = ctk.CTkFrame(report_frame, fg_color="transparent")
        report_header.pack(fill="x", padx=20, pady=(20, 10))
        
        self.report_title_label = ctk.CTkLabel(
            report_header,
            text="📋 Report Preview",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        self.report_title_label.pack(anchor="w")
        
        # Report content area
        self.report_container = ctk.CTkScrollableFrame(
            report_frame,
            fg_color="transparent"
        )
        self.report_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # Initial message
        self.show_initial_message()
    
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
    
    def show_initial_message(self):
        """Show initial message"""
        for widget in self.report_container.winfo_children():
            widget.destroy()
        
        message_frame = ctk.CTkFrame(self.report_container, fg_color="transparent")
        message_frame.pack(expand=True)
        
        ctk.CTkLabel(
            message_frame,
            text="📊",
            font=("Arial", 60)
        ).pack(pady=(50, 20))
        
        ctk.CTkLabel(
            message_frame,
            text="Select filters and click 'Generate Report'",
            font=("Arial", 16),
            text_color=config.COLORS["text_secondary"]
        ).pack()
    
    def load_filters_data(self):
        """Load data for filters"""
        try:
            # Load classes
            classes = class_manager.get_all_classes()
            if classes:
                class_names = ["All Classes"] + [cls["name"] for cls in classes]
                self.classes_data = classes
                self.class_filter.configure(values=class_names)
            
            # Load students
            students = user_manager.search_users({"role": "Student"})
            if students:
                student_names = ["All Students"] + [f"{s['name']} (ID: {s['id']})" for s in students]
                self.students_data = students
                self.student_filter.configure(values=student_names)
        
        except Exception as e:
            logger.error(f"Error loading filters data: {e}")
    
    def on_report_type_change(self, choice):
        """Handle report type change"""
        # Hide all optional frames
        self.date_range_frame.pack_forget()
        self.class_selection_frame.pack_forget()
        self.student_selection_frame.pack_forget()
        self.threshold_frame.pack_forget()
        
        # Show relevant frames based on report type
        if choice in ["Daily Report", "Weekly Report", "Monthly Report"]:
            # These use predefined date ranges
            pass
        elif choice == "Custom Range":
            self.date_range_frame.pack(fill="x", pady=(0, 10))
        elif choice == "Student Report":
            self.date_range_frame.pack(fill="x", pady=(0, 10))
            self.student_selection_frame.pack(fill="x", pady=(0, 10))
        elif choice == "Class Report":
            self.date_range_frame.pack(fill="x", pady=(0, 10))
            self.class_selection_frame.pack(fill="x", pady=(0, 10))
        elif choice == "Defaulter List":
            self.date_range_frame.pack(fill="x", pady=(0, 10))
            self.threshold_frame.pack(fill="x", pady=(0, 10))
            self.class_selection_frame.pack(fill="x", pady=(0, 10))
    
    def set_date_range(self, days):
        """Set date range for quick selection"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        self.start_date_entry.delete(0, "end")
        self.start_date_entry.insert(0, start_date.strftime("%Y-%m-%d"))
        
        self.end_date_entry.delete(0, "end")
        self.end_date_entry.insert(0, end_date.strftime("%Y-%m-%d"))
    
    def generate_report(self):
        """Generate report based on filters"""
        report_type = self.report_type.get()
        
        # Show loading
        self.generate_btn.configure(text="⏳ Generating...", state="disabled")
        self.update()
        
        # Generate in thread to avoid freezing UI
        thread = threading.Thread(target=self._generate_report_thread, args=(report_type,), daemon=True)
        thread.start()
    
    def _generate_report_thread(self, report_type):
        """Generate report in background thread"""
        try:
            # Get date range
            if report_type == "Daily Report":
                start_date = end_date = datetime.now().strftime("%Y-%m-%d")
            elif report_type == "Weekly Report":
                end_date = datetime.now()
                start_date = end_date - timedelta(days=7)
                start_date = start_date.strftime("%Y-%m-%d")
                end_date = end_date.strftime("%Y-%m-%d")
            elif report_type == "Monthly Report":
                end_date = datetime.now()
                start_date = end_date.replace(day=1)
                start_date = start_date.strftime("%Y-%m-%d")
                end_date = end_date.strftime("%Y-%m-%d")
            else:
                start_date = self.start_date_entry.get()
                end_date = self.end_date_entry.get()
            
            # Generate report based on type
            if report_type == "Student Report":
                student_selection = self.student_filter.get()
                if student_selection == "All Students":
                    messagebox.showwarning("Selection Required", "Please select a specific student!")
                    self.generate_btn.configure(text="📊 Generate Report", state="normal")
                    return
                
                student_id = int(student_selection.split("ID: ")[1].rstrip(")"))
                report_data = reports_manager.generate_student_report(student_id, start_date, end_date)
            
            elif report_type == "Defaulter List":
                threshold = float(self.threshold_entry.get())
                class_selection = self.class_filter.get()
                class_id = None
                
                if class_selection != "All Classes":
                    class_obj = next((c for c in self.classes_data if c["name"] == class_selection), None)
                    if class_obj:
                        class_id = class_obj["class_id"]
                
                report_data = reports_manager.generate_defaulter_report(start_date, end_date, threshold, class_id)
            
            else:
                # General reports
                stats = reports_manager.get_overall_statistics(start_date, end_date)
                report_data = {
                    "type": report_type,
                    "start_date": start_date,
                    "end_date": end_date,
                    "statistics": stats
                }
            
            # Store report data
            self.current_report_data = report_data
            
            # Display report (back on main thread)
            self.after(0, lambda: self.display_report(report_data, report_type))
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            self.after(0, lambda: messagebox.showerror("Error", f"Failed to generate report: {str(e)}"))
        finally:
            self.after(0, lambda: self.generate_btn.configure(text="📊 Generate Report", state="normal"))
    
    def display_report(self, report_data, report_type):
        """Display generated report"""
        # Clear existing content
        for widget in self.report_container.winfo_children():
            widget.destroy()
        
        # Update title
        self.report_title_label.configure(text=f"📋 {report_type}")
        
        # Update summary cards
        if "statistics" in report_data:
            stats = report_data["statistics"]
            self.total_students_card.configure(text=str(stats.get("total_students", 0)))
            self.present_card.configure(text=str(stats.get("total_present", 0)))
            self.absent_card.configure(text=str(stats.get("total_absent", 0)))
            self.percentage_card.configure(text=f"{stats.get('overall_percentage', 0):.1f}%")
        
        # Display report content based on type
        if report_type == "Student Report":
            self.display_student_report(report_data)
        elif report_type == "Defaulter List":
            self.display_defaulter_report(report_data)
        else:
            self.display_general_report(report_data)
        
        # Enable export buttons
        self.export_excel_btn.configure(state="normal")
        self.export_pdf_btn.configure(state="normal")
        
        logger.info(f"Report displayed: {report_type}")
    
    def display_general_report(self, report_data):
        """Display general report"""
        stats = report_data.get("statistics", {})
        
        # Date range
        info_frame = ctk.CTkFrame(self.report_container, fg_color=config.COLORS["background"], corner_radius=8)
        info_frame.pack(fill="x", pady=(0, 15))
        
        info_content = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_content.pack(fill="x", padx=20, pady=15)
        
        ctk.CTkLabel(
            info_content,
            text=f"Period: {report_data.get('start_date')} to {report_data.get('end_date')}",
            font=("Arial Bold", 13),
            text_color=config.COLORS["text"]
        ).pack(anchor="w")
        
        # Statistics table
        table_frame = ctk.CTkFrame(self.report_container, fg_color="transparent")
        table_frame.pack(fill="x")
        
        stats_to_show = [
            ("Total Students", stats.get("total_students", 0)),
            ("Total Present", stats.get("total_present", 0)),
            ("Total Absent", stats.get("total_absent", 0)),
            ("Overall Percentage", f"{stats.get('overall_percentage', 0):.2f}%"),
        ]
        
        for label, value in stats_to_show:
            row = ctk.CTkFrame(table_frame, fg_color="white", height=45)
            row.pack(fill="x", pady=2)
            
            row_content = ctk.CTkFrame(row, fg_color="transparent")
            row_content.pack(fill="x", padx=20, pady=10)
            
            ctk.CTkLabel(
                row_content,
                text=label,
                font=("Arial", 12),
                text_color=config.COLORS["text"]
            ).pack(side="left")
            
            ctk.CTkLabel(
                row_content,
                text=str(value),
                font=("Arial Bold", 12),
                text_color=config.COLORS["primary"]
            ).pack(side="right")
    
    def display_student_report(self, report_data):
        """Display student-specific report"""
        ctk.CTkLabel(
            self.report_container,
            text=f"Student: {report_data.get('student_name', 'N/A')}",
            font=("Arial Bold", 14),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(0, 10))
        
        # Show attendance records
        records = report_data.get("attendance_records", [])
        
        if records:
            for record in records:
                record_frame = ctk.CTkFrame(self.report_container, fg_color="white")
                record_frame.pack(fill="x", pady=2)
                
                content = ctk.CTkFrame(record_frame, fg_color="transparent")
                content.pack(fill="x", padx=15, pady=10)
                
                ctk.CTkLabel(
                    content,
                    text=record.get("date", ""),
                    font=("Arial", 11),
                    text_color=config.COLORS["text"]
                ).pack(side="left")
                
                status = record.get("status", "")
                status_color = config.COLORS["success"] if status == "Present" else config.COLORS["error"]
                
                ctk.CTkLabel(
                    content,
                    text=status,
                    font=("Arial Bold", 11),
                    text_color=status_color
                ).pack(side="right")
        else:
            ctk.CTkLabel(
                self.report_container,
                text="No attendance records found",
                font=("Arial", 12),
                text_color=config.COLORS["text_secondary"]
            ).pack(pady=30)
    
    def display_defaulter_report(self, report_data):
        """Display defaulter list"""
        defaulters = report_data.get("defaulters", [])
        
        if defaulters:
            for student in defaulters:
                student_frame = ctk.CTkFrame(self.report_container, fg_color="white")
                student_frame.pack(fill="x", pady=3)
                
                content = ctk.CTkFrame(student_frame, fg_color="transparent")
                content.pack(fill="x", padx=15, pady=12)
                
                info_frame = ctk.CTkFrame(content, fg_color="transparent")
                info_frame.pack(side="left", fill="x", expand=True)
                
                ctk.CTkLabel(
                    info_frame,
                    text=student.get("name", ""),
                    font=("Arial Bold", 12),
                    text_color=config.COLORS["text"]
                ).pack(anchor="w")
                
                ctk.CTkLabel(
                    info_frame,
                    text=f"ID: {student.get('id', '')} | Class: {student.get('class_name', '')}",
                    font=("Arial", 10),
                    text_color=config.COLORS["text_secondary"]
                ).pack(anchor="w")
                
                ctk.CTkLabel(
                    content,
                    text=f"{student.get('percentage', 0):.1f}%",
                    font=("Arial Bold", 14),
                    text_color=config.COLORS["error"]
                ).pack(side="right")
        else:
            ctk.CTkLabel(
                self.report_container,
                text="✓ No defaulters found!",
                font=("Arial Bold", 14),
                text_color=config.COLORS["success"]
            ).pack(pady=50)
    
    def export_to_excel(self):
        """Export report to Excel"""
        if not self.current_report_data:
            messagebox.showwarning("No Report", "Please generate a report first!")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Excel Report",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                # Use attendance_manager export functionality
                report_type = self.report_type.get()
                start_date = self.start_date_entry.get()
                end_date = self.end_date_entry.get()
                
                # Export based on report type
                if "Class" in report_type:
                    class_selection = self.class_filter.get()
                    if class_selection != "All Classes":
                        class_obj = next((c for c in self.classes_data if c["name"] == class_selection), None)
                        if class_obj:
                            attendance_manager.export_attendance_report(file_path, class_obj["class_id"], start_date, end_date)
                
                messagebox.showinfo("Success", f"Report exported to:\n{file_path}")
                logger.info(f"Report exported to Excel: {file_path}")
            
            except Exception as e:
                logger.error(f"Error exporting to Excel: {e}")
                messagebox.showerror("Error", f"Failed to export: {str(e)}")
    
    def export_to_pdf(self):
        """Export report to PDF"""
        messagebox.showinfo("Coming Soon", "PDF export feature will be available soon!")
        # TODO: Implement PDF export using reportlab
