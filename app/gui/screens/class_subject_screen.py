"""
Smart Face Attendance System - Class & Subject Management Screen
Manage classes and subjects with teacher assignments
"""

import customtkinter as ctk
from tkinter import messagebox

from app import config
from app.backend.class_subject_manager import class_manager, subject_manager
from app.backend.user_manager import user_manager
from app.backend.logger import get_logger

# Get logger
logger = get_logger("class_subject_screen")

class ClassSubjectManagementScreen(ctk.CTkFrame):
    """Class and subject management screen with tabbed interface"""
    
    def __init__(self, parent, current_user):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True)
        
        self.current_user = current_user
        
        # Create UI
        self.create_ui()
        
        logger.info(f"Class/Subject management screen opened by {current_user['name']}")
    
    def create_ui(self):
        """Create user interface"""
        
        # Title
        title_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=10, height=70)
        title_frame.pack(fill="x", pady=(0, 10))
        title_frame.pack_propagate(False)
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="🏫 Class & Subject Management",
            font=("Arial Bold", 20),
            text_color=config.COLORS["text"]
        )
        title_label.pack(pady=20, padx=20, anchor="w")
        
        # Tab view
        self.tabview = ctk.CTkTabview(self, corner_radius=10)
        self.tabview.pack(fill="both", expand=True)
        
        # Add tabs
        self.tabview.add("Classes")
        self.tabview.add("Subjects")
        
        # Create tab contents
        self.create_classes_tab()
        self.create_subjects_tab()
        
        # Set default tab
        self.tabview.set("Classes")
    
    def create_classes_tab(self):
        """Create classes management tab"""
        classes_frame = self.tabview.tab("Classes")
        
        # Split layout
        content_container = ctk.CTkFrame(classes_frame, fg_color="transparent")
        content_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Left - Classes list
        left_frame = ctk.CTkFrame(content_container, fg_color="white", corner_radius=10)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Header
        header = ctk.CTkFrame(left_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header,
            text="Classes List",
            font=("Arial Bold", 16),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        # Add Class button
        add_class_btn = ctk.CTkButton(
            header,
            text="➕ Add Class",
            command=self.show_add_class_form,
            width=120,
            height=35,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"]
        )
        add_class_btn.pack(side="right")
        
        # Classes list
        self.classes_list_container = ctk.CTkScrollableFrame(
            left_frame,
            fg_color="transparent"
        )
        self.classes_list_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # Right - Class form
        self.class_form_frame = ctk.CTkFrame(content_container, fg_color="white", corner_radius=10)
        self.class_form_frame.pack(side="right", fill="both", padx=(10, 0))
        
        self.create_class_form()
        
        # Load classes
        self.load_classes()
    
    def create_class_form(self):
        """Create class add/edit form"""
        # Clear existing
        for widget in self.class_form_frame.winfo_children():
            widget.destroy()
        
        # Header
        header = ctk.CTkFrame(self.class_form_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        self.class_form_title = ctk.CTkLabel(
            header,
            text="Add New Class",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        self.class_form_title.pack(anchor="w")
        
        # Form - Use scrollable frame to show all fields
        form_container = ctk.CTkScrollableFrame(
            self.class_form_frame, 
            fg_color="transparent"
        )
        form_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # Class ID label (for editing)
        self.class_id_label = ctk.CTkLabel(
            form_container,
            text="",
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"]
        )
        self.class_id_label.pack(anchor="w", pady=(0, 10))
        
        # Class Name
        ctk.CTkLabel(
            form_container,
            text="Class Name *",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.class_name_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="e.g., Class 10-A",
            height=40
        )
        self.class_name_entry.pack(fill="x", pady=(0, 10))
        
        # Section
        ctk.CTkLabel(
            form_container,
            text="Section",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.class_section_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="e.g., A, B, C",
            height=40
        )
        self.class_section_entry.pack(fill="x", pady=(0, 10))
        
        # Grade
        ctk.CTkLabel(
            form_container,
            text="Grade/Year",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.class_grade_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="e.g., 10, 11, 12",
            height=40
        )
        self.class_grade_entry.pack(fill="x", pady=(0, 10))
        
        # Class Teacher
        ctk.CTkLabel(
            form_container,
            text="Class Teacher",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        # Load teachers
        try:
            teachers = user_manager.search_users({"role": "Teacher"})
            teacher_names = ["No Teacher"] + [f"{t['name']} ({t['email']})" for t in teachers]
            self.teachers_data = [None] + teachers
        except:
            teacher_names = ["No Teacher"]
            self.teachers_data = [None]
        
        self.class_teacher_dropdown = ctk.CTkOptionMenu(
            form_container,
            values=teacher_names,
            height=40
        )
        self.class_teacher_dropdown.pack(fill="x", pady=(0, 10))
        
        # Capacity
        ctk.CTkLabel(
            form_container,
            text="Capacity (Max Students)",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.class_capacity_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="e.g., 50",
            height=40
        )
        self.class_capacity_entry.pack(fill="x", pady=(0, 10))
        
        # Buttons
        buttons_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(20, 0))
        
        self.save_class_btn = ctk.CTkButton(
            buttons_frame,
            text="💾 Save Class",
            command=self.save_class,
            height=45,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"],
            font=("Arial Bold", 14)
        )
        self.save_class_btn.pack(fill="x", pady=(0, 10))
        
        self.delete_class_btn = ctk.CTkButton(
            buttons_frame,
            text="🗑️ Delete Class",
            command=self.delete_class,
            height=45,
            fg_color=config.COLORS["error"],
            hover_color=config.COLORS["error_dark"],
            font=("Arial Bold", 14)
        )
        
        self.clear_class_btn = ctk.CTkButton(
            buttons_frame,
            text="🔄 Clear Form",
            command=self.clear_class_form,
            height=45,
            fg_color=config.COLORS["secondary"],
            hover_color=config.COLORS["secondary_dark"],
            font=("Arial Bold", 14)
        )
        self.clear_class_btn.pack(fill="x")
        
        self.selected_class = None
    
    def create_subjects_tab(self):
        """Create subjects management tab"""
        subjects_frame = self.tabview.tab("Subjects")
        
        # Split layout
        content_container = ctk.CTkFrame(subjects_frame, fg_color="transparent")
        content_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Left - Subjects list
        left_frame = ctk.CTkFrame(content_container, fg_color="white", corner_radius=10)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Header
        header = ctk.CTkFrame(left_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            header,
            text="Subjects List",
            font=("Arial Bold", 16),
            text_color=config.COLORS["text"]
        ).pack(side="left")
        
        # Add Subject button
        add_subject_btn = ctk.CTkButton(
            header,
            text="➕ Add Subject",
            command=self.show_add_subject_form,
            width=120,
            height=35,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"]
        )
        add_subject_btn.pack(side="right")
        
        # Subjects list
        self.subjects_list_container = ctk.CTkScrollableFrame(
            left_frame,
            fg_color="transparent"
        )
        self.subjects_list_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # Right - Subject form
        self.subject_form_frame = ctk.CTkFrame(content_container, fg_color="white", corner_radius=10)
        self.subject_form_frame.pack(side="right", fill="both", padx=(10, 0))
        
        self.create_subject_form()
        
        # Load subjects
        self.load_subjects()
    
    def create_subject_form(self):
        """Create subject add/edit form"""
        # Clear existing
        for widget in self.subject_form_frame.winfo_children():
            widget.destroy()
        
        # Header
        header = ctk.CTkFrame(self.subject_form_frame, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(20, 10))
        
        self.subject_form_title = ctk.CTkLabel(
            header,
            text="Add New Subject",
            font=("Arial Bold", 18),
            text_color=config.COLORS["text"]
        )
        self.subject_form_title.pack(anchor="w")
        
        # Form - Use scrollable frame to show all fields
        form_container = ctk.CTkScrollableFrame(
            self.subject_form_frame, 
            fg_color="transparent"
        )
        form_container.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # Subject ID label (for editing)
        self.subject_id_label = ctk.CTkLabel(
            form_container,
            text="",
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"]
        )
        self.subject_id_label.pack(anchor="w", pady=(0, 10))
        
        # Subject Name
        ctk.CTkLabel(
            form_container,
            text="Subject Name *",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.subject_name_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="e.g., Mathematics",
            height=40
        )
        self.subject_name_entry.pack(fill="x", pady=(0, 10))
        
        # Subject Code
        ctk.CTkLabel(
            form_container,
            text="Subject Code *",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.subject_code_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="e.g., MATH101",
            height=40
        )
        self.subject_code_entry.pack(fill="x", pady=(0, 10))
        
        # Credits
        ctk.CTkLabel(
            form_container,
            text="Credits",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.subject_credits_entry = ctk.CTkEntry(
            form_container,
            placeholder_text="e.g., 3",
            height=40
        )
        self.subject_credits_entry.pack(fill="x", pady=(0, 10))
        
        # Teacher
        ctk.CTkLabel(
            form_container,
            text="Teacher",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        # Load teachers
        try:
            teachers = user_manager.search_users({"role": "Teacher"})
            teacher_names = ["No Teacher"] + [f"{t['name']} ({t['email']})" for t in teachers]
            self.subject_teachers_data = [None] + teachers
        except:
            teacher_names = ["No Teacher"]
            self.subject_teachers_data = [None]
        
        self.subject_teacher_dropdown = ctk.CTkOptionMenu(
            form_container,
            values=teacher_names,
            height=40
        )
        self.subject_teacher_dropdown.pack(fill="x", pady=(0, 10))
        
        # Description
        ctk.CTkLabel(
            form_container,
            text="Description",
            font=("Arial Bold", 12),
            text_color=config.COLORS["text"]
        ).pack(anchor="w", pady=(5, 2))
        
        self.subject_description_entry = ctk.CTkTextbox(
            form_container,
            height=80
        )
        self.subject_description_entry.pack(fill="x", pady=(0, 10))
        
        # Buttons
        buttons_frame = ctk.CTkFrame(form_container, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(20, 0))
        
        self.save_subject_btn = ctk.CTkButton(
            buttons_frame,
            text="💾 Save Subject",
            command=self.save_subject,
            height=45,
            fg_color=config.COLORS["success"],
            hover_color=config.COLORS["success_dark"],
            font=("Arial Bold", 14)
        )
        self.save_subject_btn.pack(fill="x", pady=(0, 10))
        
        self.delete_subject_btn = ctk.CTkButton(
            buttons_frame,
            text="🗑️ Delete Subject",
            command=self.delete_subject,
            height=45,
            fg_color=config.COLORS["error"],
            hover_color=config.COLORS["error_dark"],
            font=("Arial Bold", 14)
        )
        
        self.clear_subject_btn = ctk.CTkButton(
            buttons_frame,
            text="🔄 Clear Form",
            command=self.clear_subject_form,
            height=45,
            fg_color=config.COLORS["secondary"],
            hover_color=config.COLORS["secondary_dark"],
            font=("Arial Bold", 14)
        )
        self.clear_subject_btn.pack(fill="x")
        
        self.selected_subject = None
    
    # Class methods
    def load_classes(self):
        """Load all classes"""
        try:
            classes = class_manager.get_all_classes()
            self.display_classes(classes)
        except Exception as e:
            logger.error(f"Error loading classes: {e}")
            messagebox.showerror("Error", f"Failed to load classes: {str(e)}")
    
    def display_classes(self, classes):
        """Display classes in list"""
        for widget in self.classes_list_container.winfo_children():
            widget.destroy()
        
        if not classes:
            ctk.CTkLabel(
                self.classes_list_container,
                text="No classes found",
                font=("Arial", 14),
                text_color=config.COLORS["text_secondary"]
            ).pack(pady=50)
            return
        
        for cls in classes:
            self.create_class_card(cls)
    
    def create_class_card(self, cls):
        """Create class card"""
        card = ctk.CTkFrame(
            self.classes_list_container,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        card.pack(fill="x", pady=5)
        card.bind("<Button-1>", lambda e: self.select_class(cls))
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=12)
        content.bind("<Button-1>", lambda e: self.select_class(cls))
        
        # Class name
        name_label = ctk.CTkLabel(
            content,
            text=cls["name"],
            font=("Arial Bold", 14),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        name_label.pack(anchor="w")
        name_label.bind("<Button-1>", lambda e: self.select_class(cls))
        
        # Details
        details_text = f"Grade: {cls.get('grade', 'N/A')} | Capacity: {cls.get('capacity', 'N/A')}"
        details_label = ctk.CTkLabel(
            content,
            text=details_text,
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"],
            anchor="w"
        )
        details_label.pack(anchor="w")
        details_label.bind("<Button-1>", lambda e: self.select_class(cls))
    
    def select_class(self, cls):
        """Select class for editing"""
        self.selected_class = cls
        self.class_form_title.configure(text="Edit Class")
        self.class_id_label.configure(text=f"Class ID: {cls['class_id']}")
        
        self.class_name_entry.delete(0, "end")
        self.class_name_entry.insert(0, cls["name"])
        
        self.class_section_entry.delete(0, "end")
        self.class_section_entry.insert(0, cls.get("section", ""))
        
        self.class_grade_entry.delete(0, "end")
        self.class_grade_entry.insert(0, cls.get("grade", ""))
        
        self.class_capacity_entry.delete(0, "end")
        self.class_capacity_entry.insert(0, str(cls.get("capacity", "")))
        
        # Set teacher
        if cls.get("class_teacher_id"):
            try:
                teacher = user_manager.get_user(cls["class_teacher_id"])
                if teacher:
                    self.class_teacher_dropdown.set(f"{teacher['name']} ({teacher['email']})")
            except:
                pass
        
        self.delete_class_btn.pack(fill="x", pady=(0, 10))
    
    def show_add_class_form(self):
        """Show form for adding new class"""
        self.clear_class_form()
    
    def clear_class_form(self):
        """Clear class form"""
        self.selected_class = None
        self.class_form_title.configure(text="Add New Class")
        self.class_id_label.configure(text="")
        
        self.class_name_entry.delete(0, "end")
        self.class_section_entry.delete(0, "end")
        self.class_grade_entry.delete(0, "end")
        self.class_capacity_entry.delete(0, "end")
        self.class_teacher_dropdown.set("No Teacher")
        
        self.delete_class_btn.pack_forget()
    
    def save_class(self):
        """Save class"""
        name = self.class_name_entry.get().strip()
        if not name:
            messagebox.showerror("Error", "Class name is required!")
            return
        
        try:
            class_data = {
                "name": name,
                "section": self.class_section_entry.get().strip(),
                "grade": self.class_grade_entry.get().strip(),
                "capacity": int(self.class_capacity_entry.get() or 0)
            }
            
            # Get teacher ID
            teacher_selection = self.class_teacher_dropdown.get()
            if teacher_selection != "No Teacher":
                teacher_index = self.class_teacher_dropdown.cget("values").index(teacher_selection)
                if teacher_index > 0:
                    class_data["class_teacher_id"] = self.teachers_data[teacher_index]["id"]
            
            if self.selected_class:
                success = class_manager.update_class(self.selected_class["class_id"], class_data)
                msg = "Class updated successfully!"
            else:
                class_id = class_manager.add_class(class_data)
                success = class_id is not None
                msg = f"Class added successfully! ID: {class_id}"
            
            if success:
                messagebox.showinfo("Success", msg)
                self.load_classes()
                self.clear_class_form()
            else:
                messagebox.showerror("Error", "Failed to save class!")
        
        except Exception as e:
            logger.error(f"Error saving class: {e}")
            messagebox.showerror("Error", f"Failed to save class: {str(e)}")
    
    def delete_class(self):
        """Delete selected class"""
        if not self.selected_class:
            return
        
        result = messagebox.askyesno("Confirm", f"Delete class '{self.selected_class['name']}'?")
        if result:
            try:
                success = class_manager.delete_class(self.selected_class["class_id"])
                if success:
                    messagebox.showinfo("Success", "Class deleted successfully!")
                    self.load_classes()
                    self.clear_class_form()
                else:
                    messagebox.showerror("Error", "Failed to delete class!")
            except Exception as e:
                logger.error(f"Error deleting class: {e}")
                messagebox.showerror("Error", f"Failed to delete class: {str(e)}")
    
    # Subject methods
    def load_subjects(self):
        """Load all subjects"""
        try:
            subjects = subject_manager.get_all_subjects()
            self.display_subjects(subjects)
        except Exception as e:
            logger.error(f"Error loading subjects: {e}")
            messagebox.showerror("Error", f"Failed to load subjects: {str(e)}")
    
    def display_subjects(self, subjects):
        """Display subjects in list"""
        for widget in self.subjects_list_container.winfo_children():
            widget.destroy()
        
        if not subjects:
            ctk.CTkLabel(
                self.subjects_list_container,
                text="No subjects found",
                font=("Arial", 14),
                text_color=config.COLORS["text_secondary"]
            ).pack(pady=50)
            return
        
        for subject in subjects:
            self.create_subject_card(subject)
    
    def create_subject_card(self, subject):
        """Create subject card"""
        card = ctk.CTkFrame(
            self.subjects_list_container,
            fg_color=config.COLORS["background"],
            corner_radius=8
        )
        card.pack(fill="x", pady=5)
        card.bind("<Button-1>", lambda e: self.select_subject(subject))
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=12)
        content.bind("<Button-1>", lambda e: self.select_subject(subject))
        
        # Subject name
        name_label = ctk.CTkLabel(
            content,
            text=subject["name"],
            font=("Arial Bold", 14),
            text_color=config.COLORS["text"],
            anchor="w"
        )
        name_label.pack(anchor="w")
        name_label.bind("<Button-1>", lambda e: self.select_subject(subject))
        
        # Details
        details_text = f"Code: {subject['code']} | Credits: {subject.get('credits', 'N/A')}"
        details_label = ctk.CTkLabel(
            content,
            text=details_text,
            font=("Arial", 11),
            text_color=config.COLORS["text_secondary"],
            anchor="w"
        )
        details_label.pack(anchor="w")
        details_label.bind("<Button-1>", lambda e: self.select_subject(subject))
    
    def select_subject(self, subject):
        """Select subject for editing"""
        self.selected_subject = subject
        self.subject_form_title.configure(text="Edit Subject")
        self.subject_id_label.configure(text=f"Subject ID: {subject['subject_id']}")
        
        self.subject_name_entry.delete(0, "end")
        self.subject_name_entry.insert(0, subject["name"])
        
        self.subject_code_entry.delete(0, "end")
        self.subject_code_entry.insert(0, subject["code"])
        
        self.subject_credits_entry.delete(0, "end")
        self.subject_credits_entry.insert(0, str(subject.get("credits", "")))
        
        self.subject_description_entry.delete("1.0", "end")
        self.subject_description_entry.insert("1.0", subject.get("description", ""))
        
        # Set teacher
        if subject.get("teacher_id"):
            try:
                teacher = user_manager.get_user(subject["teacher_id"])
                if teacher:
                    self.subject_teacher_dropdown.set(f"{teacher['name']} ({teacher['email']})")
            except:
                pass
        
        self.delete_subject_btn.pack(fill="x", pady=(0, 10))
    
    def show_add_subject_form(self):
        """Show form for adding new subject"""
        self.clear_subject_form()
    
    def clear_subject_form(self):
        """Clear subject form"""
        self.selected_subject = None
        self.subject_form_title.configure(text="Add New Subject")
        self.subject_id_label.configure(text="")
        
        self.subject_name_entry.delete(0, "end")
        self.subject_code_entry.delete(0, "end")
        self.subject_credits_entry.delete(0, "end")
        self.subject_description_entry.delete("1.0", "end")
        self.subject_teacher_dropdown.set("No Teacher")
        
        self.delete_subject_btn.pack_forget()
    
    def save_subject(self):
        """Save subject"""
        name = self.subject_name_entry.get().strip()
        code = self.subject_code_entry.get().strip()
        
        if not name or not code:
            messagebox.showerror("Error", "Subject name and code are required!")
            return
        
        try:
            subject_data = {
                "name": name,
                "code": code,
                "credits": int(self.subject_credits_entry.get() or 0),
                "description": self.subject_description_entry.get("1.0", "end").strip()
            }
            
            # Get teacher ID
            teacher_selection = self.subject_teacher_dropdown.get()
            if teacher_selection != "No Teacher":
                teacher_index = self.subject_teacher_dropdown.cget("values").index(teacher_selection)
                if teacher_index > 0:
                    subject_data["teacher_id"] = self.subject_teachers_data[teacher_index]["id"]
            
            if self.selected_subject:
                success = subject_manager.update_subject(self.selected_subject["subject_id"], subject_data)
                msg = "Subject updated successfully!"
            else:
                subject_id = subject_manager.add_subject(subject_data)
                success = subject_id is not None
                msg = f"Subject added successfully! ID: {subject_id}"
            
            if success:
                messagebox.showinfo("Success", msg)
                self.load_subjects()
                self.clear_subject_form()
            else:
                messagebox.showerror("Error", "Failed to save subject!")
        
        except Exception as e:
            logger.error(f"Error saving subject: {e}")
            messagebox.showerror("Error", f"Failed to save subject: {str(e)}")
    
    def delete_subject(self):
        """Delete selected subject"""
        if not self.selected_subject:
            return
        
        result = messagebox.askyesno("Confirm", f"Delete subject '{self.selected_subject['name']}'?")
        if result:
            try:
                success = subject_manager.delete_subject(self.selected_subject["subject_id"])
                if success:
                    messagebox.showinfo("Success", "Subject deleted successfully!")
                    self.load_subjects()
                    self.clear_subject_form()
                else:
                    messagebox.showerror("Error", "Failed to delete subject!")
            except Exception as e:
                logger.error(f"Error deleting subject: {e}")
                messagebox.showerror("Error", f"Failed to delete subject: {str(e)}")
