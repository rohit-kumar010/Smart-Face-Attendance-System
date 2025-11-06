"""
Smart Face Attendance System - Leave Management Module
Handles leave requests, approvals, and tracking
"""

import pandas as pd
from datetime import datetime, date

from app import config
from app.backend.excel_db import db
from app.backend.user_manager import user_manager
from app.backend.logger import get_logger, log_user_action, log_database_operation

# Get logger
logger = get_logger("leave_manager")

class LeaveManager:
    """Manages leave operations"""
    
    def __init__(self):
        """Initialize leave manager"""
        self.leaves_file = config.LEAVES_FILE
    
    # ============================================================
    # LEAVE REQUEST OPERATIONS
    # ============================================================
    
    def submit_leave_request(self, student_id, start_date, end_date, reason, leave_type="Sick"):
        """
        Submit a leave request
        
        Args:
            student_id: Student ID
            start_date: Leave start date (YYYY-MM-DD)
            end_date: Leave end date (YYYY-MM-DD)
            reason: Reason for leave
            leave_type: Type of leave (Sick/Personal/Emergency/Other)
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Submitting leave request for student {student_id}")
            
            # Validate student
            student = user_manager.get_user(student_id)
            if not student:
                return {"success": False, "message": "Student not found"}
            
            if student["role"] != "Student":
                return {"success": False, "message": "Only students can apply for leaves"}
            
            # Validate dates
            try:
                start = datetime.strptime(start_date, "%Y-%m-%d").date()
                end = datetime.strptime(end_date, "%Y-%m-%d").date()
                
                if end < start:
                    return {"success": False, "message": "End date must be after start date"}
                
                if start < date.today():
                    return {"success": False, "message": "Cannot apply for past dates"}
                    
            except ValueError:
                return {"success": False, "message": "Invalid date format"}
            
            # Calculate days
            days = (end - start).days + 1
            
            # Create leave record
            leave_record = {
                "id": db.get_next_id(self.leaves_file),
                "student_id": student_id,
                "start_date": start_date,
                "end_date": end_date,
                "days": days,
                "reason": reason,
                "leave_type": leave_type,
                "status": "Pending",
                "approved_by": None,
                "approval_date": None,
                "comments": "",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            # Insert into database
            success = db.insert_record(self.leaves_file, leave_record)
            
            if success:
                logger.info(f"Leave request submitted: ID {leave_record['id']}")
                log_database_operation("CREATE", "leaves", leave_record['id'], True)
                log_user_action(student_id, "LEAVE_REQUEST_SUBMITTED", 
                              f"Leave from {start_date} to {end_date}")
                
                return {
                    "success": True,
                    "message": "Leave request submitted successfully",
                    "leave_id": leave_record["id"],
                    "leave": leave_record
                }
            else:
                return {"success": False, "message": "Failed to submit leave request"}
                
        except Exception as e:
            logger.error(f"Error submitting leave request: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def approve_leave(self, leave_id, approved_by, comments=""):
        """
        Approve a leave request
        
        Args:
            leave_id: Leave ID
            approved_by: User ID who approved (teacher/admin)
            comments: Optional approval comments
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Approving leave {leave_id}")
            
            # Get leave request
            leave = db.get_record_by_id(self.leaves_file, leave_id)
            if not leave:
                return {"success": False, "message": "Leave request not found"}
            
            if leave["status"] != "Pending":
                return {"success": False, "message": f"Leave is already {leave['status']}"}
            
            # Update leave status
            updates = {
                "status": "Approved",
                "approved_by": approved_by,
                "approval_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "comments": comments
            }
            
            success = db.update_record(self.leaves_file, leave_id, updates)
            
            if success:
                logger.info(f"Leave {leave_id} approved by {approved_by}")
                log_database_operation("UPDATE", "leaves", leave_id, True)
                log_user_action(approved_by, "LEAVE_APPROVED", f"Approved leave {leave_id}")
                
                return {"success": True, "message": "Leave approved successfully"}
            else:
                return {"success": False, "message": "Failed to approve leave"}
                
        except Exception as e:
            logger.error(f"Error approving leave: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def reject_leave(self, leave_id, rejected_by, comments=""):
        """
        Reject a leave request
        
        Args:
            leave_id: Leave ID
            rejected_by: User ID who rejected
            comments: Rejection reason
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Rejecting leave {leave_id}")
            
            # Get leave request
            leave = db.get_record_by_id(self.leaves_file, leave_id)
            if not leave:
                return {"success": False, "message": "Leave request not found"}
            
            if leave["status"] != "Pending":
                return {"success": False, "message": f"Leave is already {leave['status']}"}
            
            # Update leave status
            updates = {
                "status": "Rejected",
                "approved_by": rejected_by,
                "approval_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "comments": comments
            }
            
            success = db.update_record(self.leaves_file, leave_id, updates)
            
            if success:
                logger.info(f"Leave {leave_id} rejected by {rejected_by}")
                log_database_operation("UPDATE", "leaves", leave_id, True)
                log_user_action(rejected_by, "LEAVE_REJECTED", f"Rejected leave {leave_id}")
                
                return {"success": True, "message": "Leave rejected successfully"}
            else:
                return {"success": False, "message": "Failed to reject leave"}
                
        except Exception as e:
            logger.error(f"Error rejecting leave: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    # ============================================================
    # LEAVE RETRIEVAL
    # ============================================================
    
    def get_leave(self, leave_id):
        """Get leave by ID"""
        try:
            return db.get_record_by_id(self.leaves_file, leave_id)
        except Exception as e:
            logger.error(f"Error getting leave {leave_id}: {e}")
            return None
    
    def get_student_leaves(self, student_id, status=None):
        """Get all leaves for a student"""
        try:
            leaves = db.get_records_by_field(self.leaves_file, "student_id", student_id)
            
            if status:
                leaves = [l for l in leaves if l["status"] == status]
            
            # Sort by created_at descending
            leaves.sort(key=lambda x: x.get("created_at", ""), reverse=True)
            
            return leaves
        except Exception as e:
            logger.error(f"Error getting student leaves: {e}")
            return []
    
    def get_pending_leaves(self, class_id=None):
        """Get all pending leave requests"""
        try:
            conditions = {"status": "Pending"}
            leaves = db.search_records(self.leaves_file, conditions)
            
            # Filter by class if specified
            if class_id:
                filtered_leaves = []
                for leave in leaves:
                    student = user_manager.get_user(leave["student_id"])
                    if student and student.get("class_id") == class_id:
                        filtered_leaves.append(leave)
                leaves = filtered_leaves
            
            # Enrich with student names
            for leave in leaves:
                student = user_manager.get_user(leave["student_id"])
                if student:
                    leave["student_name"] = student["name"]
                    leave["student_email"] = student["email"]
                    leave["class_id"] = student.get("class_id")
            
            return leaves
        except Exception as e:
            logger.error(f"Error getting pending leaves: {e}")
            return []
    
    def get_leaves_by_date_range(self, start_date, end_date, status=None):
        """Get leaves within date range"""
        try:
            all_leaves = db.get_all_records(self.leaves_file)
            
            if not all_leaves:
                return []
            
            df = pd.DataFrame(all_leaves)
            
            # Filter by date overlap
            mask = (df["start_date"] <= end_date) & (df["end_date"] >= start_date)
            df = df[mask]
            
            # Filter by status
            if status:
                df = df[df["status"] == status]
            
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error getting leaves by date range: {e}")
            return []
    
    # ============================================================
    # LEAVE STATISTICS
    # ============================================================
    
    def get_leave_balance(self, student_id, academic_year=None):
        """
        Get leave balance for student
        
        Args:
            student_id: Student ID
            academic_year: Academic year (default: current year)
            
        Returns:
            dict: Leave balance information
        """
        try:
            # Get approved leaves
            leaves = self.get_student_leaves(student_id, status="Approved")
            
            # Filter by academic year if specified
            if academic_year:
                leaves = [l for l in leaves if academic_year in l.get("start_date", "")]
            
            # Calculate total days
            total_days = sum([l.get("days", 0) for l in leaves])
            
            # Calculate by type
            sick_days = sum([l.get("days", 0) for l in leaves if l.get("leave_type") == "Sick"])
            personal_days = sum([l.get("days", 0) for l in leaves if l.get("leave_type") == "Personal"])
            
            # Assuming 15 days total leave allowed per year
            total_allowed = 15
            remaining = max(0, total_allowed - total_days)
            
            return {
                "student_id": student_id,
                "total_taken": total_days,
                "sick_leave": sick_days,
                "personal_leave": personal_days,
                "total_allowed": total_allowed,
                "remaining": remaining,
                "percentage_used": round((total_days / total_allowed * 100), 2) if total_allowed > 0 else 0
            }
        except Exception as e:
            logger.error(f"Error calculating leave balance: {e}")
            return None
    
    def get_leave_statistics(self, class_id=None):
        """Get leave statistics"""
        try:
            all_leaves = db.get_all_records(self.leaves_file)
            
            if not all_leaves:
                return {
                    "total": 0,
                    "pending": 0,
                    "approved": 0,
                    "rejected": 0
                }
            
            df = pd.DataFrame(all_leaves)
            
            # Filter by class if specified
            if class_id:
                student_ids = [s["id"] for s in user_manager.search_users(role="Student", class_id=class_id)]
                df = df[df["student_id"].isin(student_ids)]
            
            return {
                "total": len(df),
                "pending": len(df[df["status"] == "Pending"]),
                "approved": len(df[df["status"] == "Approved"]),
                "rejected": len(df[df["status"] == "Rejected"])
            }
        except Exception as e:
            logger.error(f"Error getting leave statistics: {e}")
            return None
    
    # ============================================================
    # LEAVE UPDATE & DELETE
    # ============================================================
    
    def cancel_leave(self, leave_id, student_id):
        """Cancel a leave request (only by student who created it)"""
        try:
            leave = self.get_leave(leave_id)
            
            if not leave:
                return {"success": False, "message": "Leave not found"}
            
            if leave["student_id"] != student_id:
                return {"success": False, "message": "Unauthorized"}
            
            if leave["status"] != "Pending":
                return {"success": False, "message": "Can only cancel pending leaves"}
            
            # Delete the leave
            success = db.delete_record(self.leaves_file, leave_id)
            
            if success:
                logger.info(f"Leave {leave_id} cancelled by student {student_id}")
                return {"success": True, "message": "Leave cancelled successfully"}
            else:
                return {"success": False, "message": "Failed to cancel leave"}
                
        except Exception as e:
            logger.error(f"Error cancelling leave: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def delete_leave(self, leave_id):
        """Delete a leave record (admin only)"""
        try:
            success = db.delete_record(self.leaves_file, leave_id)
            
            if success:
                logger.info(f"Leave {leave_id} deleted")
                log_database_operation("DELETE", "leaves", leave_id, True)
                return {"success": True, "message": "Leave deleted successfully"}
            else:
                return {"success": False, "message": "Failed to delete leave"}
                
        except Exception as e:
            logger.error(f"Error deleting leave: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}

# ============================================================
# GLOBAL INSTANCE
# ============================================================
leave_manager = LeaveManager()

# ============================================================
# CONVENIENCE FUNCTIONS
# ============================================================

def apply_leave(student_id, start_date, end_date, reason, leave_type="Sick"):
    """Shortcut to apply for leave"""
    return leave_manager.submit_leave_request(student_id, start_date, end_date, reason, leave_type)

def approve_leave(leave_id, approved_by, comments=""):
    """Shortcut to approve leave"""
    return leave_manager.approve_leave(leave_id, approved_by, comments)

def get_pending_leaves(class_id=None):
    """Shortcut to get pending leaves"""
    return leave_manager.get_pending_leaves(class_id)

if __name__ == "__main__":
    print("=" * 60)
    print("Leave Management Module Test")
    print("=" * 60)
    print(f"Leaves File: {leave_manager.leaves_file}")
    print("✓ Leave Management Module ready!")
    print("=" * 60)
