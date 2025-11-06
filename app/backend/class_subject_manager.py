"""
Smart Face Attendance System - Class & Subject Management Module
Handles classes, subjects, and teacher-subject assignments
"""

import pandas as pd
from datetime import datetime

from app import config
from app.backend.excel_db import db
from app.backend.logger import get_logger, log_database_operation, log_user_action

# Get logger
logger = get_logger("class_subject_manager")

class ClassManager:
    """Manages class operations"""
    
    def __init__(self):
        """Initialize class manager"""
        self.classes_file = config.CLASSES_FILE
    
    # ============================================================
    # CLASS CRUD OPERATIONS
    # ============================================================
    
    def add_class(self, class_name, section, academic_year, class_teacher_id=None):
        """
        Add a new class
        
        Args:
            class_name: Name of class (e.g., "10th Grade", "BSc CS")
            section: Section (e.g., "A", "B")
            academic_year: Academic year (e.g., "2024-2025")
            class_teacher_id: ID of class teacher
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Adding new class: {class_name} - {section} ({academic_year})")
            
            # Check if class already exists
            existing = self.search_classes(
                class_name=class_name,
                section=section,
                academic_year=academic_year
            )
            
            if existing:
                logger.warning(f"Class already exists: {class_name} {section}")
                return {
                    "success": False,
                    "message": "Class with this name and section already exists"
                }
            
            # Create class record
            class_record = {
                "id": db.get_next_id(self.classes_file),
                "class_name": class_name,
                "section": section,
                "academic_year": academic_year,
                "class_teacher_id": class_teacher_id,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Insert into database
            success = db.insert_record(self.classes_file, class_record)
            
            if success:
                logger.info(f"Class added successfully: ID {class_record['id']}")
                log_database_operation("CREATE", "classes", class_record['id'], True)
                
                return {
                    "success": True,
                    "message": "Class added successfully",
                    "class_id": class_record["id"],
                    "class": class_record
                }
            else:
                logger.error("Failed to insert class record")
                return {
                    "success": False,
                    "message": "Failed to add class to database"
                }
                
        except Exception as e:
            logger.error(f"Error adding class: {e}")
            return {
                "success": False,
                "message": f"Error adding class: {str(e)}"
            }
    
    def get_class(self, class_id):
        """
        Get class by ID
        
        Args:
            class_id: Class ID
            
        Returns:
            dict: Class data or None
        """
        try:
            return db.get_record_by_id(self.classes_file, class_id)
        except Exception as e:
            logger.error(f"Error getting class {class_id}: {e}")
            return None
    
    def update_class(self, class_id, updates):
        """
        Update class information
        
        Args:
            class_id: Class ID
            updates: Dictionary of fields to update
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Updating class {class_id}: {updates.keys()}")
            
            # Check if class exists
            existing_class = db.get_record_by_id(self.classes_file, class_id)
            if not existing_class:
                return {
                    "success": False,
                    "message": "Class not found"
                }
            
            # Update database
            success = db.update_record(self.classes_file, class_id, updates)
            
            if success:
                logger.info(f"Class {class_id} updated successfully")
                log_database_operation("UPDATE", "classes", class_id, True)
                
                return {
                    "success": True,
                    "message": "Class updated successfully"
                }
            else:
                logger.error(f"Failed to update class {class_id}")
                return {
                    "success": False,
                    "message": "Failed to update class"
                }
                
        except Exception as e:
            logger.error(f"Error updating class {class_id}: {e}")
            return {
                "success": False,
                "message": f"Error updating class: {str(e)}"
            }
    
    def delete_class(self, class_id):
        """
        Delete class
        
        Args:
            class_id: Class ID
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Deleting class {class_id}")
            
            # Check if any students are enrolled
            from app.backend.user_manager import user_manager
            students = user_manager.search_users(role="Student", class_id=class_id)
            
            if students:
                return {
                    "success": False,
                    "message": f"Cannot delete class. {len(students)} student(s) are enrolled."
                }
            
            # Delete from database
            success = db.delete_record(self.classes_file, class_id)
            
            if success:
                logger.info(f"Class {class_id} deleted successfully")
                log_database_operation("DELETE", "classes", class_id, True)
                
                return {
                    "success": True,
                    "message": "Class deleted successfully"
                }
            else:
                logger.error(f"Failed to delete class {class_id}")
                return {
                    "success": False,
                    "message": "Failed to delete class"
                }
                
        except Exception as e:
            logger.error(f"Error deleting class {class_id}: {e}")
            return {
                "success": False,
                "message": f"Error deleting class: {str(e)}"
            }
    
    # ============================================================
    # SEARCH & FILTER OPERATIONS
    # ============================================================
    
    def search_classes(self, class_name=None, section=None, academic_year=None, class_teacher_id=None):
        """
        Search classes with filters
        
        Args:
            class_name: Filter by class name
            section: Filter by section
            academic_year: Filter by academic year
            class_teacher_id: Filter by class teacher
            
        Returns:
            list: List of matching classes
        """
        try:
            # Get all classes
            all_classes = db.get_all_records(self.classes_file)
            
            if not all_classes:
                return []
            
            # Convert to DataFrame for easier filtering
            df = pd.DataFrame(all_classes)
            
            # Apply filters
            if class_name:
                df = df[df["class_name"] == class_name]
            
            if section:
                df = df[df["section"] == section]
            
            if academic_year:
                df = df[df["academic_year"] == academic_year]
            
            if class_teacher_id:
                df = df[df["class_teacher_id"] == class_teacher_id]
            
            results = df.to_dict('records')
            logger.info(f"Search returned {len(results)} classes")
            return results
            
        except Exception as e:
            logger.error(f"Error searching classes: {e}")
            return []
    
    def get_all_classes(self, academic_year=None):
        """
        Get all classes
        
        Args:
            academic_year: Filter by academic year
            
        Returns:
            list: List of classes
        """
        return self.search_classes(academic_year=academic_year)
    
    def get_classes_by_teacher(self, teacher_id):
        """Get classes assigned to a teacher"""
        return self.search_classes(class_teacher_id=teacher_id)
    
    # ============================================================
    # UTILITY METHODS
    # ============================================================
    
    def get_class_student_count(self, class_id):
        """Get number of students in class"""
        from app.backend.user_manager import user_manager
        students = user_manager.search_users(role="Student", class_id=class_id)
        return len(students)
    
    def get_class_with_details(self, class_id):
        """Get class with teacher name and student count"""
        class_data = self.get_class(class_id)
        if not class_data:
            return None
        
        # Add teacher name
        if class_data.get("class_teacher_id"):
            from app.backend.user_manager import user_manager
            teacher = user_manager.get_user(class_data["class_teacher_id"])
            class_data["class_teacher_name"] = teacher["name"] if teacher else "Not Assigned"
        else:
            class_data["class_teacher_name"] = "Not Assigned"
        
        # Add student count
        class_data["student_count"] = self.get_class_student_count(class_id)
        
        return class_data


class SubjectManager:
    """Manages subject operations"""
    
    def __init__(self):
        """Initialize subject manager"""
        self.subjects_file = config.SUBJECTS_FILE
    
    # ============================================================
    # SUBJECT CRUD OPERATIONS
    # ============================================================
    
    def add_subject(self, subject_name, subject_code, class_id, teacher_id, academic_year):
        """
        Add a new subject
        
        Args:
            subject_name: Name of subject
            subject_code: Subject code
            class_id: Class ID
            teacher_id: Teacher ID
            academic_year: Academic year
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Adding new subject: {subject_name} ({subject_code})")
            
            # Check if subject code already exists for this class
            existing = self.search_subjects(
                subject_code=subject_code,
                class_id=class_id,
                academic_year=academic_year
            )
            
            if existing:
                logger.warning(f"Subject already exists: {subject_code}")
                return {
                    "success": False,
                    "message": "Subject with this code already exists for this class"
                }
            
            # Create subject record
            subject_record = {
                "id": db.get_next_id(self.subjects_file),
                "subject_name": subject_name,
                "subject_code": subject_code,
                "class_id": class_id,
                "teacher_id": teacher_id,
                "academic_year": academic_year,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Insert into database
            success = db.insert_record(self.subjects_file, subject_record)
            
            if success:
                logger.info(f"Subject added successfully: ID {subject_record['id']}")
                log_database_operation("CREATE", "subjects", subject_record['id'], True)
                
                return {
                    "success": True,
                    "message": "Subject added successfully",
                    "subject_id": subject_record["id"],
                    "subject": subject_record
                }
            else:
                logger.error("Failed to insert subject record")
                return {
                    "success": False,
                    "message": "Failed to add subject to database"
                }
                
        except Exception as e:
            logger.error(f"Error adding subject: {e}")
            return {
                "success": False,
                "message": f"Error adding subject: {str(e)}"
            }
    
    def get_subject(self, subject_id):
        """
        Get subject by ID
        
        Args:
            subject_id: Subject ID
            
        Returns:
            dict: Subject data or None
        """
        try:
            return db.get_record_by_id(self.subjects_file, subject_id)
        except Exception as e:
            logger.error(f"Error getting subject {subject_id}: {e}")
            return None
    
    def update_subject(self, subject_id, updates):
        """
        Update subject information
        
        Args:
            subject_id: Subject ID
            updates: Dictionary of fields to update
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Updating subject {subject_id}: {updates.keys()}")
            
            # Check if subject exists
            existing_subject = db.get_record_by_id(self.subjects_file, subject_id)
            if not existing_subject:
                return {
                    "success": False,
                    "message": "Subject not found"
                }
            
            # Update database
            success = db.update_record(self.subjects_file, subject_id, updates)
            
            if success:
                logger.info(f"Subject {subject_id} updated successfully")
                log_database_operation("UPDATE", "subjects", subject_id, True)
                
                return {
                    "success": True,
                    "message": "Subject updated successfully"
                }
            else:
                logger.error(f"Failed to update subject {subject_id}")
                return {
                    "success": False,
                    "message": "Failed to update subject"
                }
                
        except Exception as e:
            logger.error(f"Error updating subject {subject_id}: {e}")
            return {
                "success": False,
                "message": f"Error updating subject: {str(e)}"
            }
    
    def delete_subject(self, subject_id):
        """
        Delete subject
        
        Args:
            subject_id: Subject ID
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Deleting subject {subject_id}")
            
            # Delete from database
            success = db.delete_record(self.subjects_file, subject_id)
            
            if success:
                logger.info(f"Subject {subject_id} deleted successfully")
                log_database_operation("DELETE", "subjects", subject_id, True)
                
                return {
                    "success": True,
                    "message": "Subject deleted successfully"
                }
            else:
                logger.error(f"Failed to delete subject {subject_id}")
                return {
                    "success": False,
                    "message": "Failed to delete subject"
                }
                
        except Exception as e:
            logger.error(f"Error deleting subject {subject_id}: {e}")
            return {
                "success": False,
                "message": f"Error deleting subject: {str(e)}"
            }
    
    # ============================================================
    # SEARCH & FILTER OPERATIONS
    # ============================================================
    
    def search_subjects(self, subject_name=None, subject_code=None, class_id=None, 
                       teacher_id=None, academic_year=None):
        """
        Search subjects with filters
        
        Args:
            subject_name: Filter by subject name
            subject_code: Filter by subject code
            class_id: Filter by class
            teacher_id: Filter by teacher
            academic_year: Filter by academic year
            
        Returns:
            list: List of matching subjects
        """
        try:
            # Get all subjects
            all_subjects = db.get_all_records(self.subjects_file)
            
            if not all_subjects:
                return []
            
            # Convert to DataFrame for easier filtering
            df = pd.DataFrame(all_subjects)
            
            # Apply filters
            if subject_name:
                df = df[df["subject_name"].str.contains(subject_name, case=False, na=False)]
            
            if subject_code:
                df = df[df["subject_code"] == subject_code]
            
            if class_id:
                df = df[df["class_id"] == class_id]
            
            if teacher_id:
                df = df[df["teacher_id"] == teacher_id]
            
            if academic_year:
                df = df[df["academic_year"] == academic_year]
            
            results = df.to_dict('records')
            logger.info(f"Search returned {len(results)} subjects")
            return results
            
        except Exception as e:
            logger.error(f"Error searching subjects: {e}")
            return []
    
    def get_all_subjects(self, class_id=None, academic_year=None):
        """
        Get all subjects
        
        Args:
            class_id: Filter by class
            academic_year: Filter by academic year
            
        Returns:
            list: List of subjects
        """
        return self.search_subjects(class_id=class_id, academic_year=academic_year)
    
    def get_subjects_by_teacher(self, teacher_id, academic_year=None):
        """Get subjects taught by a teacher"""
        return self.search_subjects(teacher_id=teacher_id, academic_year=academic_year)
    
    def get_subjects_by_class(self, class_id, academic_year=None):
        """Get subjects for a class"""
        return self.search_subjects(class_id=class_id, academic_year=academic_year)
    
    # ============================================================
    # UTILITY METHODS
    # ============================================================
    
    def get_subject_with_details(self, subject_id):
        """Get subject with teacher and class names"""
        subject_data = self.get_subject(subject_id)
        if not subject_data:
            return None
        
        # Add teacher name
        if subject_data.get("teacher_id"):
            from app.backend.user_manager import user_manager
            teacher = user_manager.get_user(subject_data["teacher_id"])
            subject_data["teacher_name"] = teacher["name"] if teacher else "Not Assigned"
        else:
            subject_data["teacher_name"] = "Not Assigned"
        
        # Add class name
        if subject_data.get("class_id"):
            class_data = class_manager.get_class(subject_data["class_id"])
            if class_data:
                subject_data["class_name"] = f"{class_data['class_name']} {class_data['section']}"
            else:
                subject_data["class_name"] = "Unknown"
        else:
            subject_data["class_name"] = "Not Assigned"
        
        return subject_data
    
    def get_teacher_workload(self, teacher_id, academic_year=None):
        """Get workload statistics for a teacher"""
        subjects = self.get_subjects_by_teacher(teacher_id, academic_year)
        
        # Get unique classes
        unique_classes = set()
        for subject in subjects:
            if subject.get("class_id"):
                unique_classes.add(subject["class_id"])
        
        return {
            "teacher_id": teacher_id,
            "total_subjects": len(subjects),
            "total_classes": len(unique_classes),
            "subjects": subjects
        }
    
    def bulk_assign_subjects(self, assignments):
        """
        Bulk assign subjects to teachers
        
        Args:
            assignments: List of dicts with subject_name, subject_code, class_id, teacher_id, academic_year
            
        Returns:
            dict: Assignment results
        """
        try:
            logger.info(f"Bulk assigning {len(assignments)} subjects")
            
            results = {
                "total": len(assignments),
                "success": 0,
                "failed": 0,
                "errors": []
            }
            
            for index, assignment in enumerate(assignments):
                try:
                    result = self.add_subject(
                        subject_name=assignment["subject_name"],
                        subject_code=assignment["subject_code"],
                        class_id=assignment["class_id"],
                        teacher_id=assignment["teacher_id"],
                        academic_year=assignment["academic_year"]
                    )
                    
                    if result["success"]:
                        results["success"] += 1
                    else:
                        results["failed"] += 1
                        results["errors"].append({
                            "index": index + 1,
                            "assignment": assignment,
                            "error": result.get("message", "Unknown error")
                        })
                        
                except Exception as e:
                    results["failed"] += 1
                    results["errors"].append({
                        "index": index + 1,
                        "error": str(e)
                    })
            
            logger.info(f"Bulk assignment completed: {results['success']} success, {results['failed']} failed")
            
            return {
                "success": True,
                "message": f"Assignment completed: {results['success']} subjects assigned, {results['failed']} failed",
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Bulk assignment error: {e}")
            return {
                "success": False,
                "message": f"Assignment failed: {str(e)}"
            }

# ============================================================
# GLOBAL MANAGER INSTANCES
# ============================================================
class_manager = ClassManager()
subject_manager = SubjectManager()

# ============================================================
# CONVENIENCE FUNCTIONS - CLASSES
# ============================================================

def add_class(class_name, section, academic_year, class_teacher_id=None):
    """Shortcut to add class"""
    return class_manager.add_class(class_name, section, academic_year, class_teacher_id)

def get_class(class_id):
    """Shortcut to get class"""
    return class_manager.get_class(class_id)

def update_class(class_id, updates):
    """Shortcut to update class"""
    return class_manager.update_class(class_id, updates)

def delete_class(class_id):
    """Shortcut to delete class"""
    return class_manager.delete_class(class_id)

def get_all_classes(academic_year=None):
    """Shortcut to get all classes"""
    return class_manager.get_all_classes(academic_year)

# ============================================================
# CONVENIENCE FUNCTIONS - SUBJECTS
# ============================================================

def add_subject(subject_name, subject_code, class_id, teacher_id, academic_year):
    """Shortcut to add subject"""
    return subject_manager.add_subject(subject_name, subject_code, class_id, teacher_id, academic_year)

def get_subject(subject_id):
    """Shortcut to get subject"""
    return subject_manager.get_subject(subject_id)

def update_subject(subject_id, updates):
    """Shortcut to update subject"""
    return subject_manager.update_subject(subject_id, updates)

def delete_subject(subject_id):
    """Shortcut to delete subject"""
    return subject_manager.delete_subject(subject_id)

def get_all_subjects(class_id=None, academic_year=None):
    """Shortcut to get all subjects"""
    return subject_manager.get_all_subjects(class_id, academic_year)

# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Testing Class & Subject Management System")
    print("=" * 60)
    print()
    
    # Test add class
    print("1. Testing add class...")
    result = class_manager.add_class(
        class_name="10th Grade",
        section="A",
        academic_year="2024-2025",
        class_teacher_id=1
    )
    print(f"   Add class: {result['success']}")
    print(f"   Message: {result['message']}")
    
    if result['success']:
        class_id = result['class_id']
        print(f"   Class ID: {class_id}")
        print()
        
        # Test add subject
        print("2. Testing add subject...")
        subject_result = subject_manager.add_subject(
            subject_name="Mathematics",
            subject_code="MATH101",
            class_id=class_id,
            teacher_id=1,
            academic_year="2024-2025"
        )
        print(f"   Add subject: {subject_result['success']}")
        print(f"   Message: {subject_result['message']}")
        print()
        
        # Test get classes
        print("3. Testing get classes...")
        classes = class_manager.get_all_classes()
        print(f"   Found {len(classes)} class(es)")
        print()
        
        # Test get subjects
        print("4. Testing get subjects...")
        subjects = subject_manager.get_subjects_by_class(class_id)
        print(f"   Found {len(subjects)} subject(s) for class {class_id}")
        print()
    
    print("=" * 60)
    print("✓ Class & Subject management system test completed!")
    print("=" * 60)
