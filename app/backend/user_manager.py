"""
Smart Face Attendance System - User Management Module
Handles all user CRUD operations (students, teachers, admins)
"""

import pandas as pd
import re
from datetime import datetime
from pathlib import Path

from app import config
from app.backend.excel_db import db
from app.backend.auth import auth_manager
from app.backend.logger import get_logger, log_user_action, log_database_operation

# Get logger
logger = get_logger("user_manager")

class UserManager:
    """Manages user operations"""
    
    def __init__(self):
        """Initialize user manager"""
        self.users_file = config.USERS_FILE
    
    # ============================================================
    # VALIDATION METHODS
    # ============================================================
    
    def validate_email(self, email):
        """
        Validate email format
        
        Args:
            email: Email address to validate
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if not email:
            return False, "Email is required"
        
        email_regex = config.VALIDATION["email_regex"]
        if not re.match(email_regex, email):
            return False, "Invalid email format"
        
        return True, ""
    
    def validate_phone(self, phone):
        """
        Validate phone number
        
        Args:
            phone: Phone number to validate
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if not phone:
            return True, ""  # Phone is optional
        
        phone_regex = config.VALIDATION["phone_regex"]
        if not re.match(phone_regex, phone):
            return False, "Invalid phone number format"
        
        return True, ""
    
    def validate_name(self, name):
        """
        Validate name
        
        Args:
            name: Name to validate
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if not name:
            return False, "Name is required"
        
        if len(name) < config.VALIDATION["name_min_length"]:
            return False, f"Name must be at least {config.VALIDATION['name_min_length']} characters"
        
        if len(name) > config.VALIDATION["name_max_length"]:
            return False, f"Name must not exceed {config.VALIDATION['name_max_length']} characters"
        
        return True, ""
    
    def validate_user_data(self, user_data, is_update=False):
        """
        Validate user data
        
        Args:
            user_data: Dictionary of user data
            is_update: Whether this is an update operation
            
        Returns:
            tuple: (is_valid, errors_dict)
        """
        errors = {}
        
        # Validate name
        if "name" in user_data:
            is_valid, error = self.validate_name(user_data["name"])
            if not is_valid:
                errors["name"] = error
        elif not is_update:
            errors["name"] = "Name is required"
        
        # Validate email
        if "email" in user_data:
            is_valid, error = self.validate_email(user_data["email"])
            if not is_valid:
                errors["email"] = error
            else:
                # Check for duplicate email
                if not is_update or "id" not in user_data:
                    if self.email_exists(user_data["email"]):
                        errors["email"] = "Email already exists"
                else:
                    # For updates, check if email is taken by another user
                    existing = db.get_records_by_field(self.users_file, "email", user_data["email"])
                    if existing and existing[0]["id"] != user_data["id"]:
                        errors["email"] = "Email already taken by another user"
        elif not is_update:
            errors["email"] = "Email is required"
        
        # Validate phone
        if "phone" in user_data:
            is_valid, error = self.validate_phone(user_data["phone"])
            if not is_valid:
                errors["phone"] = error
        
        # Validate role
        if "role" in user_data:
            if user_data["role"] not in config.ROLES.values():
                errors["role"] = f"Role must be one of: {', '.join(config.ROLES.values())}"
        elif not is_update:
            errors["role"] = "Role is required"
        
        # Validate status
        if "status" in user_data:
            if user_data["status"] not in ["Active", "Inactive"]:
                errors["status"] = "Status must be Active or Inactive"
        
        return len(errors) == 0, errors
    
    # ============================================================
    # USER CRUD OPERATIONS
    # ============================================================
    
    def add_user(self, name, email, role, password, class_id=None, phone="", status="Active"):
        """
        Add a new user
        
        Args:
            name: User's full name
            email: User's email address
            role: User role (Admin/Teacher/Student)
            password: User password
            class_id: Class ID (for students)
            phone: Phone number
            status: Account status (Active/Inactive)
            
        Returns:
            dict: Result with success status and user_id
        """
        try:
            logger.info(f"Adding new user: {name} ({email}) - Role: {role}")
            
            # Prepare user data
            user_data = {
                "name": name,
                "email": email,
                "role": role,
                "class_id": class_id,
                "phone": phone,
                "status": status
            }
            
            # Validate data
            is_valid, errors = self.validate_user_data(user_data)
            if not is_valid:
                logger.warning(f"User validation failed: {errors}")
                return {
                    "success": False,
                    "message": "Validation failed",
                    "errors": errors
                }
            
            # Hash password
            password_hash = auth_manager.hash_password(password)
            
            # Create user record
            user_record = {
                "id": db.get_next_id(self.users_file),
                "name": name,
                "email": email,
                "role": role,
                "password_hash": password_hash,
                "class_id": class_id,
                "phone": phone,
                "status": status,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "face_registered": "No"
            }
            
            # Insert into database
            success = db.insert_record(self.users_file, user_record)
            
            if success:
                logger.info(f"User added successfully: ID {user_record['id']}")
                log_database_operation("CREATE", "users", user_record['id'], True)
                log_user_action(None, "USER_CREATED", f"Created user {name} ({email})")
                
                return {
                    "success": True,
                    "message": config.MESSAGES["user_added"],
                    "user_id": user_record["id"],
                    "user": user_record
                }
            else:
                logger.error("Failed to insert user record")
                return {
                    "success": False,
                    "message": "Failed to add user to database"
                }
                
        except Exception as e:
            logger.error(f"Error adding user: {e}")
            return {
                "success": False,
                "message": f"Error adding user: {str(e)}"
            }
    
    def get_user(self, user_id):
        """
        Get user by ID
        
        Args:
            user_id: User ID
            
        Returns:
            dict: User data or None
        """
        try:
            user = db.get_record_by_id(self.users_file, user_id)
            if user:
                # Remove password hash from response
                user_copy = user.copy()
                user_copy.pop("password_hash", None)
                return user_copy
            return None
        except Exception as e:
            logger.error(f"Error getting user {user_id}: {e}")
            return None
    
    def get_user_by_email(self, email):
        """
        Get user by email
        
        Args:
            email: User email
            
        Returns:
            dict: User data or None
        """
        try:
            users = db.get_records_by_field(self.users_file, "email", email)
            if users:
                user = users[0].copy()
                user.pop("password_hash", None)
                return user
            return None
        except Exception as e:
            logger.error(f"Error getting user by email {email}: {e}")
            return None
    
    def update_user(self, user_id, updates):
        """
        Update user information
        
        Args:
            user_id: User ID
            updates: Dictionary of fields to update
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Updating user {user_id}: {updates.keys()}")
            
            # Get existing user
            existing_user = db.get_record_by_id(self.users_file, user_id)
            if not existing_user:
                return {
                    "success": False,
                    "message": "User not found"
                }
            
            # Add user_id to updates for validation
            updates["id"] = user_id
            
            # Validate updates
            is_valid, errors = self.validate_user_data(updates, is_update=True)
            if not is_valid:
                logger.warning(f"Update validation failed: {errors}")
                return {
                    "success": False,
                    "message": "Validation failed",
                    "errors": errors
                }
            
            # Remove id from updates
            updates.pop("id", None)
            
            # Update database
            success = db.update_record(self.users_file, user_id, updates)
            
            if success:
                logger.info(f"User {user_id} updated successfully")
                log_database_operation("UPDATE", "users", user_id, True)
                log_user_action(None, "USER_UPDATED", f"Updated user {user_id}")
                
                return {
                    "success": True,
                    "message": config.MESSAGES["user_updated"]
                }
            else:
                logger.error(f"Failed to update user {user_id}")
                return {
                    "success": False,
                    "message": "Failed to update user"
                }
                
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {e}")
            return {
                "success": False,
                "message": f"Error updating user: {str(e)}"
            }
    
    def delete_user(self, user_id):
        """
        Delete user (soft delete by setting status to Inactive)
        
        Args:
            user_id: User ID
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.info(f"Deleting user {user_id}")
            
            # Check if user exists
            user = db.get_record_by_id(self.users_file, user_id)
            if not user:
                return {
                    "success": False,
                    "message": "User not found"
                }
            
            # Soft delete by setting status to Inactive
            success = db.update_record(self.users_file, user_id, {"status": "Inactive"})
            
            if success:
                logger.info(f"User {user_id} deleted successfully")
                log_database_operation("DELETE", "users", user_id, True)
                log_user_action(None, "USER_DELETED", f"Deleted user {user_id}")
                
                return {
                    "success": True,
                    "message": config.MESSAGES["user_deleted"]
                }
            else:
                logger.error(f"Failed to delete user {user_id}")
                return {
                    "success": False,
                    "message": "Failed to delete user"
                }
                
        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {e}")
            return {
                "success": False,
                "message": f"Error deleting user: {str(e)}"
            }
    
    def hard_delete_user(self, user_id):
        """
        Permanently delete user from database
        
        Args:
            user_id: User ID
            
        Returns:
            dict: Result with success status
        """
        try:
            logger.warning(f"Hard deleting user {user_id}")
            
            success = db.delete_record(self.users_file, user_id)
            
            if success:
                logger.info(f"User {user_id} permanently deleted")
                log_database_operation("HARD_DELETE", "users", user_id, True)
                
                return {
                    "success": True,
                    "message": "User permanently deleted"
                }
            else:
                return {
                    "success": False,
                    "message": "Failed to delete user"
                }
                
        except Exception as e:
            logger.error(f"Error hard deleting user {user_id}: {e}")
            return {
                "success": False,
                "message": f"Error deleting user: {str(e)}"
            }
    
    # ============================================================
    # SEARCH & FILTER OPERATIONS
    # ============================================================
    
    def search_users(self, search_term="", role=None, class_id=None, status="Active"):
        """
        Search users with filters
        
        Args:
            search_term: Search in name/email
            role: Filter by role
            class_id: Filter by class
            status: Filter by status
            
        Returns:
            list: List of matching users
        """
        try:
            # Get all users
            all_users = db.get_all_records(self.users_file)
            
            if not all_users:
                return []
            
            # Convert to DataFrame for easier filtering
            df = pd.DataFrame(all_users)
            
            # Apply filters
            if status is not None:
                df = df[df["status"] == status]
            
            if role is not None:
                df = df[df["role"] == role]
            
            if class_id is not None:
                # Convert class_id to string for comparison
                df = df[df["class_id"].astype(str) == str(class_id)]
            
            if search_term:
                # Ensure search_term is a string
                if not isinstance(search_term, str):
                    search_term = str(search_term)
                
                # Ensure columns exist and are strings
                mask = (
                    df["name"].fillna("").astype(str).str.contains(search_term, case=False, regex=False) |
                    df["email"].fillna("").astype(str).str.contains(search_term, case=False, regex=False)
                )
                df = df[mask]
            
            # Convert back to list of dicts and remove password hashes
            results = df.to_dict('records')
            for user in results:
                user.pop("password_hash", None)
            
            logger.info(f"Search returned {len(results)} users")
            return results
            
        except Exception as e:
            logger.error(f"Error searching users: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_all_users(self, role=None, status="Active"):
        """
        Get all users with optional filters
        
        Args:
            role: Filter by role
            status: Filter by status
            
        Returns:
            list: List of users
        """
        return self.search_users(search_term="", role=role, status=status)
    
    def get_students(self, class_id=None, status="Active"):
        """
        Get all students
        
        Args:
            class_id: Filter by class
            status: Filter by status
            
        Returns:
            list: List of students
        """
        return self.search_users(role="Student", class_id=class_id, status=status)
    
    def get_teachers(self, status="Active"):
        """
        Get all teachers
        
        Args:
            status: Filter by status
            
        Returns:
            list: List of teachers
        """
        return self.search_users(role="Teacher", status=status)
    
    def get_admins(self, status="Active"):
        """
        Get all admins
        
        Args:
            status: Filter by status
            
        Returns:
            list: List of admins
        """
        return self.search_users(role="Admin", status=status)
    
    # ============================================================
    # BULK OPERATIONS
    # ============================================================
    
    def bulk_import_users(self, file_path, default_password="Welcome@123"):
        """
        Bulk import users from Excel/CSV file
        
        Args:
            file_path: Path to Excel/CSV file
            default_password: Default password for imported users
            
        Returns:
            dict: Import results
        """
        try:
            logger.info(f"Bulk importing users from: {file_path}")
            
            # Read file
            file_ext = Path(file_path).suffix.lower()
            if file_ext == '.csv':
                df = pd.read_csv(file_path)
            elif file_ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            else:
                return {
                    "success": False,
                    "message": "Unsupported file format. Use CSV or Excel."
                }
            
            # Validate required columns
            required_columns = ["name", "email", "role"]
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                return {
                    "success": False,
                    "message": f"Missing required columns: {', '.join(missing_columns)}"
                }
            
            # Process each row
            results = {
                "total": len(df),
                "success": 0,
                "failed": 0,
                "errors": []
            }
            
            for index, row in df.iterrows():
                try:
                    # Prepare user data
                    name = str(row["name"]).strip()
                    email = str(row["email"]).strip().lower()
                    role = str(row["role"]).strip()
                    class_id = row.get("class_id", None)
                    phone = str(row.get("phone", "")).strip()
                    
                    # Skip if email already exists
                    if self.email_exists(email):
                        results["failed"] += 1
                        results["errors"].append({
                            "row": index + 2,  # +2 for header and 0-index
                            "email": email,
                            "error": "Email already exists"
                        })
                        continue
                    
                    # Add user
                    result = self.add_user(
                        name=name,
                        email=email,
                        role=role,
                        password=default_password,
                        class_id=class_id,
                        phone=phone,
                        status="Active"
                    )
                    
                    if result["success"]:
                        results["success"] += 1
                    else:
                        results["failed"] += 1
                        results["errors"].append({
                            "row": index + 2,
                            "email": email,
                            "error": result.get("message", "Unknown error")
                        })
                        
                except Exception as e:
                    results["failed"] += 1
                    results["errors"].append({
                        "row": index + 2,
                        "error": str(e)
                    })
            
            logger.info(f"Bulk import completed: {results['success']} success, {results['failed']} failed")
            
            return {
                "success": True,
                "message": f"Import completed: {results['success']} users added, {results['failed']} failed",
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Bulk import error: {e}")
            return {
                "success": False,
                "message": f"Import failed: {str(e)}"
            }
    
    def export_users(self, output_path, role=None, status="Active"):
        """
        Export users to Excel file
        
        Args:
            output_path: Path for output file
            role: Filter by role
            status: Filter by status
            
        Returns:
            dict: Export result
        """
        try:
            logger.info(f"Exporting users to: {output_path}")
            
            # Get users
            users = self.search_users(role=role, status=status)
            
            if not users:
                return {
                    "success": False,
                    "message": "No users to export"
                }
            
            # Convert to DataFrame
            df = pd.DataFrame(users)
            
            # Remove sensitive data
            if "password_hash" in df.columns:
                df = df.drop("password_hash", axis=1)
            
            # Export to Excel
            db.export_to_excel(df, output_path, "Users")
            
            logger.info(f"Exported {len(users)} users")
            
            return {
                "success": True,
                "message": f"Exported {len(users)} users successfully",
                "count": len(users)
            }
            
        except Exception as e:
            logger.error(f"Export error: {e}")
            return {
                "success": False,
                "message": f"Export failed: {str(e)}"
            }
    
    # ============================================================
    # UTILITY METHODS
    # ============================================================
    
    def email_exists(self, email):
        """Check if email already exists"""
        return db.record_exists(self.users_file, "email", email)
    
    def get_user_count(self, role=None, status="Active"):
        """Get count of users"""
        conditions = {"status": status}
        if role:
            conditions["role"] = role
        return db.count_records(self.users_file, conditions)
    
    def get_statistics(self):
        """Get user statistics"""
        # Provide both legacy and descriptive keys to support GUI expectations
        stats = {
            "total_users": self.get_user_count(status=None),
            "active_users": self.get_user_count(),
            "inactive_users": self.get_user_count(status="Inactive"),
            "students": self.get_user_count(role="Student"),
            "teachers": self.get_user_count(role="Teacher"),
            "admins": self.get_user_count(role="Admin"),
        }

        # Backwards-compatible keys used by some GUI screens
        stats["total_students"] = stats.get("students", 0)
        stats["total_teachers"] = stats.get("teachers", 0)

        return stats
    
    def update_face_registration_status(self, user_id, status="Yes"):
        """Update face registration status"""
        return self.update_user(user_id, {"face_registered": status})

# ============================================================
# GLOBAL USER MANAGER INSTANCE
# ============================================================
user_manager = UserManager()

# ============================================================
# CONVENIENCE FUNCTIONS
# ============================================================

def add_user(name, email, role, password, class_id=None, phone="", status="Active"):
    """Shortcut to add user"""
    return user_manager.add_user(name, email, role, password, class_id, phone, status)

def get_user(user_id):
    """Shortcut to get user"""
    return user_manager.get_user(user_id)

def update_user(user_id, updates):
    """Shortcut to update user"""
    return user_manager.update_user(user_id, updates)

def delete_user(user_id):
    """Shortcut to delete user"""
    return user_manager.delete_user(user_id)

def search_users(search_term="", role=None, class_id=None, status="Active"):
    """Shortcut to search users"""
    return user_manager.search_users(search_term, role, class_id, status)

# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Testing User Management System")
    print("=" * 60)
    print()
    
    # Test add user
    print("1. Testing add user...")
    result = user_manager.add_user(
        name="John Doe",
        email="john.doe@test.com",
        role="Student",
        password="test123",
        class_id=1,
        phone="+1234567890"
    )
    print(f"   Add user: {result['success']}")
    print(f"   Message: {result['message']}")
    if result['success']:
        user_id = result['user_id']
        print(f"   User ID: {user_id}")
        print()
        
        # Test get user
        print("2. Testing get user...")
        user = user_manager.get_user(user_id)
        if user:
            print(f"   Name: {user['name']}")
            print(f"   Email: {user['email']}")
            print(f"   Role: {user['role']}")
        print()
        
        # Test update user
        print("3. Testing update user...")
        update_result = user_manager.update_user(user_id, {"phone": "+0987654321"})
        print(f"   Update: {update_result['success']}")
        print(f"   Message: {update_result['message']}")
        print()
        
        # Test search users
        print("4. Testing search users...")
        students = user_manager.search_users(role="Student")
        print(f"   Found {len(students)} student(s)")
        print()
        
        # Test statistics
        print("5. Testing statistics...")
        stats = user_manager.get_statistics()
        for key, value in stats.items():
            print(f"   {key}: {value}")
        print()
        
        # Test delete user
        print("6. Testing delete user...")
        delete_result = user_manager.delete_user(user_id)
        print(f"   Delete: {delete_result['success']}")
        print(f"   Message: {delete_result['message']}")
    
    print()
    print("=" * 60)
    print("✓ User management system test completed!")
    print("=" * 60)
