"""
Smart Face Attendance System - Notification Management Module
Handles system notifications for users
"""

import pandas as pd
from datetime import datetime

from app import config
from app.backend.excel_db import db
from app.backend.user_manager import user_manager
from app.backend.logger import get_logger, log_database_operation

# Get logger
logger = get_logger("notification_manager")

class NotificationManager:
    """Manages notifications"""
    
    def __init__(self):
        """Initialize notification manager"""
        self.notifications_file = config.NOTIFICATIONS_FILE
    
    # ============================================================
    # NOTIFICATION CREATION
    # ============================================================
    
    def create_notification(self, user_id, title, message, notification_type="Info", priority="Normal"):
        """
        Create a notification for a user
        
        Args:
            user_id: User ID (or "all" for all users, or role name)
            title: Notification title
            message: Notification message
            notification_type: Type (Info/Warning/Success/Error)
            priority: Priority (Low/Normal/High)
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Creating notification for user/role: {user_id}")
            
            notification_record = {
                "id": db.get_next_id(self.notifications_file),
                "user_id": user_id,
                "title": title,
                "message": message,
                "type": notification_type,
                "priority": priority,
                "is_read": "No",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            success = db.insert_record(self.notifications_file, notification_record)
            
            if success:
                logger.info(f"Notification created: ID {notification_record['id']}")
                log_database_operation("CREATE", "notifications", notification_record['id'], True)
                
                return {
                    "success": True,
                    "message": "Notification created successfully",
                    "notification_id": notification_record["id"]
                }
            else:
                return {"success": False, "message": "Failed to create notification"}
                
        except Exception as e:
            logger.error(f"Error creating notification: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def create_bulk_notifications(self, user_ids, title, message, notification_type="Info"):
        """Create notifications for multiple users"""
        try:
            created_count = 0
            
            for user_id in user_ids:
                result = self.create_notification(user_id, title, message, notification_type)
                if result["success"]:
                    created_count += 1
            
            logger.info(f"Created {created_count} notifications for {len(user_ids)} users")
            
            return {
                "success": True,
                "message": f"Created {created_count} notifications",
                "count": created_count
            }
        except Exception as e:
            logger.error(f"Error creating bulk notifications: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    # ============================================================
    # NOTIFICATION RETRIEVAL
    # ============================================================
    
    def get_user_notifications(self, user_id, unread_only=False, limit=None):
        """
        Get notifications for a user
        
        Args:
            user_id: User ID
            unread_only: Only return unread notifications
            
        Returns:
            list: List of notifications
        """
        try:
            # Get user's role
            user = user_manager.get_user(user_id)
            if not user:
                return []
            
            user_role = user["role"]
            
            # Get all notifications
            all_notifications = db.get_all_records(self.notifications_file)
            
            if not all_notifications:
                return []
            
            # Filter notifications for this user
            user_notifications = []
            for notif in all_notifications:
                target = notif["user_id"]
                
                # Check if notification is for this user
                if (target == user_id or  # Direct notification
                    target == "all" or  # For all users
                    target == user_role):  # For this role
                    
                    # Apply unread filter
                    if unread_only and notif["is_read"] == "Yes":
                        continue
                    
                    user_notifications.append(notif)
            
            # Sort by created_at descending
            user_notifications.sort(key=lambda x: x.get("created_at", ""), reverse=True)

            # Apply optional limit for callers that only want N items
            if limit is not None:
                try:
                    limit = int(limit)
                    if limit > 0:
                        return user_notifications[:limit]
                except Exception:
                    # If invalid limit provided, fall back to full list
                    pass

            return user_notifications
            
        except Exception as e:
            logger.error(f"Error getting user notifications: {e}")
            return []
    
    def get_unread_count(self, user_id):
        """Get count of unread notifications"""
        unread = self.get_user_notifications(user_id, unread_only=True)
        return len(unread)
    
    def get_notification(self, notification_id):
        """Get notification by ID"""
        try:
            return db.get_record_by_id(self.notifications_file, notification_id)
        except Exception as e:
            logger.error(f"Error getting notification: {e}")
            return None
    
    # ============================================================
    # NOTIFICATION ACTIONS
    # ============================================================
    
    def mark_as_read(self, notification_id):
        """Mark notification as read"""
        try:
            success = db.update_record(self.notifications_file, notification_id, {"is_read": "Yes"})
            
            if success:
                logger.debug(f"Notification {notification_id} marked as read")
                return {"success": True, "message": "Marked as read"}
            else:
                return {"success": False, "message": "Failed to mark as read"}
                
        except Exception as e:
            logger.error(f"Error marking notification as read: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def mark_all_as_read(self, user_id):
        """Mark all notifications as read for a user"""
        try:
            notifications = self.get_user_notifications(user_id, unread_only=True)
            marked_count = 0
            
            for notif in notifications:
                result = self.mark_as_read(notif["id"])
                if result["success"]:
                    marked_count += 1
            
            logger.info(f"Marked {marked_count} notifications as read for user {user_id}")
            
            return {
                "success": True,
                "message": f"Marked {marked_count} notifications as read",
                "count": marked_count
            }
        except Exception as e:
            logger.error(f"Error marking all as read: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def delete_notification(self, notification_id):
        """Delete a notification"""
        try:
            success = db.delete_record(self.notifications_file, notification_id)
            
            if success:
                logger.info(f"Notification {notification_id} deleted")
                log_database_operation("DELETE", "notifications", notification_id, True)
                return {"success": True, "message": "Notification deleted"}
            else:
                return {"success": False, "message": "Failed to delete notification"}
                
        except Exception as e:
            logger.error(f"Error deleting notification: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def clear_old_notifications(self, days=30):
        """Delete notifications older than specified days"""
        try:
            from datetime import timedelta
            
            cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
            
            all_notifications = db.get_all_records(self.notifications_file)
            deleted_count = 0
            
            for notif in all_notifications:
                if notif.get("created_at", "") < cutoff_date:
                    result = self.delete_notification(notif["id"])
                    if result["success"]:
                        deleted_count += 1
            
            logger.info(f"Deleted {deleted_count} old notifications")
            
            return {
                "success": True,
                "message": f"Deleted {deleted_count} old notifications",
                "count": deleted_count
            }
        except Exception as e:
            logger.error(f"Error clearing old notifications: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    # ============================================================
    # SYSTEM NOTIFICATIONS
    # ============================================================
    
    def notify_low_attendance(self, student_id, attendance_percentage):
        """Send low attendance notification"""
        return self.create_notification(
            user_id=student_id,
            title="Low Attendance Alert",
            message=f"Your attendance is {attendance_percentage}%. Please improve your attendance.",
            notification_type="Warning",
            priority="High"
        )
    
    def notify_leave_approved(self, student_id, leave_id):
        """Send leave approval notification"""
        return self.create_notification(
            user_id=student_id,
            title="Leave Approved",
            message=f"Your leave request #{leave_id} has been approved.",
            notification_type="Success",
            priority="Normal"
        )
    
    def notify_leave_rejected(self, student_id, leave_id, reason=""):
        """Send leave rejection notification"""
        message = f"Your leave request #{leave_id} has been rejected."
        if reason:
            message += f" Reason: {reason}"
        
        return self.create_notification(
            user_id=student_id,
            title="Leave Rejected",
            message=message,
            notification_type="Error",
            priority="Normal"
        )
    
    def notify_new_announcement(self, title, message, target="all"):
        """Send announcement notification"""
        return self.create_notification(
            user_id=target,
            title=title,
            message=message,
            notification_type="Info",
            priority="Normal"
        )
    
    def notify_attendance_marked(self, student_id, date_str):
        """Send attendance marked notification"""
        return self.create_notification(
            user_id=student_id,
            title="Attendance Marked",
            message=f"Your attendance has been marked for {date_str}.",
            notification_type="Success",
            priority="Low"
        )

# ============================================================
# GLOBAL INSTANCE
# ============================================================
notification_manager = NotificationManager()

# ============================================================
# CONVENIENCE FUNCTIONS
# ============================================================

def notify(user_id, title, message, notification_type="Info"):
    """Shortcut to create notification"""
    return notification_manager.create_notification(user_id, title, message, notification_type)

def get_notifications(user_id, unread_only=False):
    """Shortcut to get user notifications"""
    return notification_manager.get_user_notifications(user_id, unread_only)

def get_unread_count(user_id):
    """Shortcut to get unread count"""
    return notification_manager.get_unread_count(user_id)

if __name__ == "__main__":
    print("=" * 60)
    print("Notification Management Module Test")
    print("=" * 60)
    print(f"Notifications File: {notification_manager.notifications_file}")
    print("✓ Notification Management Module ready!")
    print("=" * 60)
