"""
Smart Face Attendance System - Attendance Management Module
Handles attendance marking, editing, and reporting
"""

import pandas as pd
from datetime import datetime, date, timedelta

from app import config
from app.backend.excel_db import db
from app.backend.user_manager import user_manager
from app.backend.class_subject_manager import class_manager, subject_manager
from app.backend.logger import get_logger, log_attendance, log_database_operation

# Get logger
logger = get_logger("attendance_manager")

class AttendanceManager:
    """Manages attendance operations"""
    
    def __init__(self):
        """Initialize attendance manager"""
        self.attendance_file = config.ATTENDANCE_FILE
    
    # ============================================================
    # ATTENDANCE MARKING
    # ============================================================
    
    def mark_attendance(self, student_id, class_id, subject_id, date_str=None, 
                       time_str=None, status="Present", marked_by=None, method="Manual"):
        """
        Mark attendance for a student
        
        Args:
            student_id: Student ID
            class_id: Class ID
            subject_id: Subject ID
            date_str: Date (YYYY-MM-DD) - defaults to today
            time_str: Time (HH:MM:SS) - defaults to now
            status: Attendance status (Present/Absent/Late)
            marked_by: User ID who marked (teacher/admin)
            method: Marking method (Manual/Face Recognition)
            
        Returns:
            dict: Result with success status
        """
        try:
            # Get current date and time if not provided
            if date_str is None:
                date_str = date.today().strftime("%Y-%m-%d")
            
            if time_str is None:
                time_str = datetime.now().strftime("%H:%M:%S")
            
            logger.info(f"Marking attendance for student {student_id} - Date: {date_str}, Status: {status}")
            
            # Validate student
            student = user_manager.get_user(student_id)
            if not student:
                return {
                    "success": False,
                    "message": "Student not found"
                }
            
            if student["role"] != "Student":
                return {
                    "success": False,
                    "message": "User is not a student"
                }
            
            # Validate class
            class_data = class_manager.get_class(class_id)
            if not class_data:
                return {
                    "success": False,
                    "message": "Class not found"
                }
            
            # Validate subject
            subject_data = subject_manager.get_subject(subject_id)
            if not subject_data:
                return {
                    "success": False,
                    "message": "Subject not found"
                }
            
            # Check if attendance already exists for this date
            existing = self.get_attendance(student_id, class_id, subject_id, date_str)
            
            if existing:
                logger.warning(f"Attendance already marked for student {student_id} on {date_str}")
                return {
                    "success": False,
                    "message": "Attendance already marked for this date",
                    "existing_record": existing
                }
            
            # Create attendance record
            attendance_record = {
                "id": db.get_next_id(self.attendance_file),
                "student_id": student_id,
                "class_id": class_id,
                "subject_id": subject_id,
                "date": date_str,
                "time": time_str,
                "status": status,
                "marked_by": marked_by,
                "method": method,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Insert into database
            success = db.insert_record(self.attendance_file, attendance_record)
            
            if success:
                logger.info(f"Attendance marked successfully: ID {attendance_record['id']}")
                log_database_operation("CREATE", "attendance", attendance_record['id'], True)
                log_attendance(student_id, status, method, date_str, True)
                
                return {
                    "success": True,
                    "message": "Attendance marked successfully",
                    "attendance_id": attendance_record["id"],
                    "attendance": attendance_record
                }
            else:
                logger.error("Failed to insert attendance record")
                return {
                    "success": False,
                    "message": "Failed to mark attendance"
                }
                
        except Exception as e:
            logger.error(f"Error marking attendance: {e}")
            return {
                "success": False,
                "message": f"Error marking attendance: {str(e)}"
            }
    
    def mark_bulk_attendance(self, attendance_list):
        """
        Mark attendance for multiple students
        
        Args:
            attendance_list: List of dicts with student_id, class_id, subject_id, status, etc.
            
        Returns:
            dict: Bulk marking result
        """
        try:
            logger.info(f"Bulk marking attendance for {len(attendance_list)} students...")
            
            results = {
                "total": len(attendance_list),
                "success": 0,
                "failed": 0,
                "errors": []
            }
            
            for index, attendance_data in enumerate(attendance_list):
                try:
                    result = self.mark_attendance(
                        student_id=attendance_data["student_id"],
                        class_id=attendance_data["class_id"],
                        subject_id=attendance_data["subject_id"],
                        date_str=attendance_data.get("date"),
                        time_str=attendance_data.get("time"),
                        status=attendance_data.get("status", "Present"),
                        marked_by=attendance_data.get("marked_by"),
                        method=attendance_data.get("method", "Manual")
                    )
                    
                    if result["success"]:
                        results["success"] += 1
                    else:
                        results["failed"] += 1
                        results["errors"].append({
                            "index": index + 1,
                            "student_id": attendance_data["student_id"],
                            "error": result.get("message", "Unknown error")
                        })
                        
                except Exception as e:
                    results["failed"] += 1
                    results["errors"].append({
                        "index": index + 1,
                        "error": str(e)
                    })
            
            logger.info(f"Bulk marking completed: {results['success']} success, {results['failed']} failed")
            
            return {
                "success": True,
                "message": f"Marked attendance: {results['success']} success, {results['failed']} failed",
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Bulk marking error: {e}")
            return {
                "success": False,
                "message": f"Bulk marking failed: {str(e)}"
            }
    
    # ============================================================
    # ATTENDANCE RETRIEVAL
    # ============================================================
    
    def get_attendance(self, student_id, class_id, subject_id, date_str):
        """
        Get attendance record for specific date
        
        Args:
            student_id: Student ID
            class_id: Class ID
            subject_id: Subject ID
            date_str: Date (YYYY-MM-DD)
            
        Returns:
            dict: Attendance record or None
        """
        try:
            conditions = {
                "student_id": student_id,
                "class_id": class_id,
                "subject_id": subject_id,
                "date": date_str
            }
            
            records = db.search_records(self.attendance_file, conditions)
            
            if records:
                return records[0]
            return None
            
        except Exception as e:
            logger.error(f"Error getting attendance: {e}")
            return None
    
    def get_student_attendance(self, student_id, start_date=None, end_date=None, 
                              class_id=None, subject_id=None):
        """
        Get attendance records for a student
        
        Args:
            student_id: Student ID
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            class_id: Filter by class
            subject_id: Filter by subject
            
        Returns:
            list: List of attendance records
        """
        try:
            # Get all attendance for student
            all_records = db.get_records_by_field(self.attendance_file, "student_id", student_id)
            
            if not all_records:
                return []
            
            # Convert to DataFrame for filtering
            df = pd.DataFrame(all_records)
            
            # Apply filters
            if class_id:
                df = df[df["class_id"] == class_id]
            
            if subject_id:
                df = df[df["subject_id"] == subject_id]
            
            if start_date:
                df = df[df["date"] >= start_date]
            
            if end_date:
                df = df[df["date"] <= end_date]
            
            # Sort by date
            df = df.sort_values("date", ascending=False)
            
            return df.to_dict('records')
            
        except Exception as e:
            logger.error(f"Error getting student attendance: {e}")
            return []
    
    def get_class_attendance(self, class_id, subject_id, date_str):
        """
        Get attendance for entire class on a specific date
        
        Args:
            class_id: Class ID
            subject_id: Subject ID
            date_str: Date (YYYY-MM-DD)
            
        Returns:
            list: List of attendance records
        """
        try:
            conditions = {
                "class_id": class_id,
                "subject_id": subject_id,
                "date": date_str
            }
            
            records = db.search_records(self.attendance_file, conditions)
            return records
            
        except Exception as e:
            logger.error(f"Error getting class attendance: {e}")
            return []
    
    def get_date_range_attendance(self, start_date, end_date, class_id=None, 
                                  subject_id=None, student_id=None):
        """
        Get attendance for a date range
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            class_id: Filter by class
            subject_id: Filter by subject
            student_id: Filter by student
            
        Returns:
            list: List of attendance records
        """
        try:
            # Get all records
            all_records = db.get_all_records(self.attendance_file)
            
            if not all_records:
                return []
            
            # Convert to DataFrame
            df = pd.DataFrame(all_records)
            
            # Date range filter
            df = df[(df["date"] >= start_date) & (df["date"] <= end_date)]
            
            # Apply other filters
            if class_id:
                df = df[df["class_id"] == class_id]
            
            if subject_id:
                df = df[df["subject_id"] == subject_id]
            
            if student_id:
                df = df[df["student_id"] == student_id]
            
            # Sort by date
            df = df.sort_values(["date", "time"], ascending=[False, False])
            
            return df.to_dict('records')
            
        except Exception as e:
            logger.error(f"Error getting date range attendance: {e}")
            return []
    
    # ============================================================
    # ATTENDANCE UPDATE & DELETE
    # ============================================================
    
    def update_attendance(self, attendance_id, updates):
        """
        Update attendance record
        
        Args:
            attendance_id: Attendance ID
            updates: Dictionary of fields to update
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Updating attendance {attendance_id}")
            
            # Check if record exists
            existing = db.get_record_by_id(self.attendance_file, attendance_id)
            if not existing:
                return {
                    "success": False,
                    "message": "Attendance record not found"
                }
            
            # Update database
            success = db.update_record(self.attendance_file, attendance_id, updates)
            
            if success:
                logger.info(f"Attendance {attendance_id} updated successfully")
                log_database_operation("UPDATE", "attendance", attendance_id, True)
                
                return {
                    "success": True,
                    "message": "Attendance updated successfully"
                }
            else:
                logger.error(f"Failed to update attendance {attendance_id}")
                return {
                    "success": False,
                    "message": "Failed to update attendance"
                }
                
        except Exception as e:
            logger.error(f"Error updating attendance {attendance_id}: {e}")
            return {
                "success": False,
                "message": f"Error updating attendance: {str(e)}"
            }
    
    def delete_attendance(self, attendance_id):
        """
        Delete attendance record
        
        Args:
            attendance_id: Attendance ID
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Deleting attendance {attendance_id}")
            
            # Delete from database
            success = db.delete_record(self.attendance_file, attendance_id)
            
            if success:
                logger.info(f"Attendance {attendance_id} deleted successfully")
                log_database_operation("DELETE", "attendance", attendance_id, True)
                
                return {
                    "success": True,
                    "message": "Attendance deleted successfully"
                }
            else:
                logger.error(f"Failed to delete attendance {attendance_id}")
                return {
                    "success": False,
                    "message": "Failed to delete attendance"
                }
                
        except Exception as e:
            logger.error(f"Error deleting attendance {attendance_id}: {e}")
            return {
                "success": False,
                "message": f"Error deleting attendance: {str(e)}"
            }
    
    # ============================================================
    # ATTENDANCE STATISTICS
    # ============================================================
    
    def calculate_attendance_percentage(self, student_id, start_date=None, end_date=None, 
                                       class_id=None, subject_id=None):
        """
        Calculate attendance percentage for a student
        
        Args:
            student_id: Student ID
            start_date: Start date
            end_date: End date
            class_id: Filter by class
            subject_id: Filter by subject
            
        Returns:
            dict: Attendance statistics
        """
        try:
            # Get attendance records
            records = self.get_student_attendance(
                student_id, start_date, end_date, class_id, subject_id
            )
            
            if not records:
                return {
                    "student_id": student_id,
                    "total_days": 0,
                    "present_days": 0,
                    "absent_days": 0,
                    "late_days": 0,
                    "percentage": 0.0
                }
            
            # Count by status
            total_days = len(records)
            present_days = len([r for r in records if r["status"] == "Present"])
            absent_days = len([r for r in records if r["status"] == "Absent"])
            late_days = len([r for r in records if r["status"] == "Late"])
            
            # Calculate percentage
            percentage = (present_days / total_days * 100) if total_days > 0 else 0.0
            
            return {
                "student_id": student_id,
                "total_days": total_days,
                "present_days": present_days,
                "absent_days": absent_days,
                "late_days": late_days,
                "percentage": round(percentage, 2)
            }
            
        except Exception as e:
            logger.error(f"Error calculating attendance percentage: {e}")
            return None
    
    def get_class_attendance_summary(self, class_id, subject_id, date_str):
        """
        Get attendance summary for a class
        
        Args:
            class_id: Class ID
            subject_id: Subject ID
            date_str: Date (YYYY-MM-DD)
            
        Returns:
            dict: Attendance summary
        """
        try:
            # Get class students
            students = user_manager.search_users(role="Student", class_id=class_id)
            
            # Get attendance records
            attendance_records = self.get_class_attendance(class_id, subject_id, date_str)
            
            # Create summary
            total_students = len(students)
            marked_count = len(attendance_records)
            present_count = len([r for r in attendance_records if r["status"] == "Present"])
            absent_count = len([r for r in attendance_records if r["status"] == "Absent"])
            late_count = len([r for r in attendance_records if r["status"] == "Late"])
            unmarked_count = total_students - marked_count
            
            # Calculate percentage
            percentage = (present_count / total_students * 100) if total_students > 0 else 0.0
            
            return {
                "class_id": class_id,
                "subject_id": subject_id,
                "date": date_str,
                "total_students": total_students,
                "marked": marked_count,
                "unmarked": unmarked_count,
                "present": present_count,
                "absent": absent_count,
                "late": late_count,
                "percentage": round(percentage, 2)
            }
            
        except Exception as e:
            logger.error(f"Error getting class attendance summary: {e}")
            return None
    
    def get_defaulter_list(self, class_id, threshold_percentage=75, start_date=None, end_date=None):
        """
        Get list of students with attendance below threshold
        
        Args:
            class_id: Class ID
            threshold_percentage: Minimum attendance percentage
            start_date: Start date
            end_date: End date
            
        Returns:
            list: List of defaulter students with statistics
        """
        try:
            # Get all students in class
            students = user_manager.search_users(role="Student", class_id=class_id)
            
            defaulters = []
            
            for student in students:
                # Calculate attendance percentage
                stats = self.calculate_attendance_percentage(
                    student["id"], start_date, end_date, class_id
                )
                
                if stats and stats["percentage"] < threshold_percentage:
                    defaulters.append({
                        "student_id": student["id"],
                        "name": student["name"],
                        "email": student["email"],
                        **stats
                    })
            
            # Sort by percentage (lowest first)
            defaulters.sort(key=lambda x: x["percentage"])
            
            logger.info(f"Found {len(defaulters)} defaulters with <{threshold_percentage}% attendance")
            return defaulters
            
        except Exception as e:
            logger.error(f"Error getting defaulter list: {e}")
            return []
    
    # ============================================================
    # UTILITY METHODS
    # ============================================================
    
    def get_today_attendance_count(self, class_id=None, subject_id=None):
        """Get count of attendance marked today"""
        today = date.today().strftime("%Y-%m-%d")
        
        conditions = {"date": today}
        if class_id:
            conditions["class_id"] = class_id
        if subject_id:
            conditions["subject_id"] = subject_id
        
        return db.count_records(self.attendance_file, conditions)
    
    def export_attendance_report(self, output_path, start_date, end_date, 
                                class_id=None, subject_id=None):
        """Export attendance report to Excel"""
        try:
            # Get records
            records = self.get_date_range_attendance(
                start_date, end_date, class_id, subject_id
            )
            
            if not records:
                return {
                    "success": False,
                    "message": "No attendance records found"
                }
            
            # Enrich with student names
            for record in records:
                student = user_manager.get_user(record["student_id"])
                if student:
                    record["student_name"] = student["name"]
                    record["student_email"] = student["email"]
            
            # Convert to DataFrame
            df = pd.DataFrame(records)
            
            # Export to Excel
            db.export_to_excel(df, output_path, "Attendance Report")
            
            logger.info(f"Exported {len(records)} records to {output_path}")
            
            return {
                "success": True,
                "message": f"Exported {len(records)} records successfully",
                "count": len(records),
                "file_path": output_path
            }
            
        except Exception as e:
            logger.error(f"Export error: {e}")
            return {
                "success": False,
                "message": f"Export failed: {str(e)}"
            }

# ============================================================
# GLOBAL INSTANCE
# ============================================================
attendance_manager = AttendanceManager()

# ============================================================
# CONVENIENCE FUNCTIONS
# ============================================================

def mark_attendance(student_id, class_id, subject_id, status="Present", method="Manual"):
    """Shortcut to mark attendance"""
    return attendance_manager.mark_attendance(student_id, class_id, subject_id, status=status, method=method)

def get_student_attendance(student_id, start_date=None, end_date=None):
    """Shortcut to get student attendance"""
    return attendance_manager.get_student_attendance(student_id, start_date, end_date)

def calculate_attendance_percentage(student_id, start_date=None, end_date=None):
    """Shortcut to calculate attendance percentage"""
    return attendance_manager.calculate_attendance_percentage(student_id, start_date, end_date)

# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Attendance Management System Test")
    print("=" * 60)
    print()
    
    print("Attendance Manager initialized successfully")
    print(f"Attendance File: {attendance_manager.attendance_file}")
    print(f"Today's Attendance Count: {attendance_manager.get_today_attendance_count()}")
    
    print()
    print("=" * 60)
    print("✓ Attendance Management Module ready!")
    print("=" * 60)
