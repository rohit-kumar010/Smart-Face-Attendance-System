"""
Smart Face Attendance System - Authentication Module
Handles user authentication, session management, and authorization
"""

import bcrypt
import json
from datetime import datetime, timedelta
from pathlib import Path
import re

from app import config
from app.backend.excel_db import db

class AuthenticationManager:
    """Manages authentication and authorization"""
    
    def __init__(self):
        """Initialize authentication manager"""
        self.current_session = None
        self.sessions_file = config.SESSIONS_FILE
        self._load_sessions()
    
    # ============================================================
    # SESSION MANAGEMENT
    # ============================================================
    
    def _load_sessions(self):
        """Load sessions from file"""
        try:
            if self.sessions_file.exists():
                with open(self.sessions_file, 'r') as f:
                    self.sessions = json.load(f)
            else:
                self.sessions = {}
        except Exception as e:
            print(f"Error loading sessions: {e}")
            self.sessions = {}
    
    def _save_sessions(self):
        """Save sessions to file"""
        try:
            with open(self.sessions_file, 'w') as f:
                json.dump(self.sessions, f, indent=2)
        except Exception as e:
            print(f"Error saving sessions: {e}")
    
    def _create_session(self, user_data, remember_me=False):
        """Create a new session for user"""
        session = {
            "user_id": user_data["id"],
            "username": user_data["email"],
            "name": user_data["name"],
            "role": user_data["role"],
            "class_id": user_data.get("class_id"),
            "login_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "last_activity": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "remember_me": remember_me,
        }
        
        # Store session
        self.sessions[str(user_data["id"])] = session
        self._save_sessions()
        
        return session
    
    def _update_session_activity(self, user_id):
        """Update last activity timestamp"""
        if str(user_id) in self.sessions:
            self.sessions[str(user_id)]["last_activity"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self._save_sessions()
    
    def _clear_session(self, user_id):
        """Clear user session"""
        if str(user_id) in self.sessions:
            del self.sessions[str(user_id)]
            self._save_sessions()
    
    def _is_session_expired(self, session):
        """Check if session has expired"""
        if session.get("remember_me"):
            return False  # No expiry if remember me is checked
        
        last_activity = datetime.strptime(session["last_activity"], "%Y-%m-%d %H:%M:%S")
        elapsed = (datetime.now() - last_activity).total_seconds()
        
        return elapsed > config.SESSION_TIMEOUT
    
    # ============================================================
    # PASSWORD OPERATIONS
    # ============================================================
    
    @staticmethod
    def hash_password(password):
        """Hash a password using bcrypt"""
        return bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt(config.BCRYPT_ROUNDS)
        ).decode('utf-8')
    
    @staticmethod
    def verify_password(password, hashed_password):
        """Verify a password against its hash"""
        try:
            return bcrypt.checkpw(
                password.encode('utf-8'),
                hashed_password.encode('utf-8')
            )
        except Exception as e:
            print(f"Password verification error: {e}")
            return False
    
    @staticmethod
    def validate_password_strength(password):
        """Validate password meets security requirements"""
        errors = []
        
        if len(password) < config.PASSWORD_MIN_LENGTH:
            errors.append(f"Password must be at least {config.PASSWORD_MIN_LENGTH} characters long")
        
        if not re.search(r"[a-z]", password):
            errors.append("Password must contain at least one lowercase letter")
        
        if not re.search(r"[A-Z]", password):
            errors.append("Password must contain at least one uppercase letter")
        
        if not re.search(r"\d", password):
            errors.append("Password must contain at least one digit")
        
        return len(errors) == 0, errors
    
    # ============================================================
    # LOGIN / LOGOUT
    # ============================================================
    
    def login(self, email, password, role=None, remember_me=False):
        """
        Authenticate user and create session
        
        Args:
            email: User email
            password: User password
            role: Optional role filter
            remember_me: Keep session active
            
        Returns:
            dict: User session data if successful, None if failed
        """
        try:
            # Get user from database
            users = db.get_records_by_field(config.USERS_FILE, "email", email)
            
            if not users:
                return {
                    "success": False,
                    "message": "Invalid email or password",
                    "error_code": "USER_NOT_FOUND"
                }
            
            user = users[0]
            
            # Check if user is active
            if user.get("status", "Active") != "Active":
                return {
                    "success": False,
                    "message": "Account is inactive. Please contact administrator.",
                    "error_code": "ACCOUNT_INACTIVE"
                }
            
            # Verify role if specified
            if role and user["role"] != role:
                return {
                    "success": False,
                    "message": f"You don't have {role} access",
                    "error_code": "ROLE_MISMATCH"
                }
            
            # Verify password
            if not self.verify_password(password, user["password_hash"]):
                return {
                    "success": False,
                    "message": "Invalid email or password",
                    "error_code": "INVALID_PASSWORD"
                }
            
            # Create session
            session = self._create_session(user, remember_me)
            self.current_session = session
            
            return {
                "success": True,
                "message": config.MESSAGES["login_success"],
                "session": session,
                "user": {
                    "id": user["id"],
                    "name": user["name"],
                    "email": user["email"],
                    "role": user["role"],
                    "class_id": user.get("class_id"),
                    "face_registered": user.get("face_registered", "No")
                }
            }
            
        except Exception as e:
            print(f"Login error: {e}")
            return {
                "success": False,
                "message": f"Login failed: {str(e)}",
                "error_code": "SYSTEM_ERROR"
            }
    
    def logout(self, user_id):
        """
        Logout user and clear session
        
        Args:
            user_id: User ID to logout
            
        Returns:
            dict: Logout result
        """
        try:
            self._clear_session(user_id)
            self.current_session = None
            
            return {
                "success": True,
                "message": config.MESSAGES["logout_success"]
            }
        except Exception as e:
            print(f"Logout error: {e}")
            return {
                "success": False,
                "message": f"Logout failed: {str(e)}"
            }
    
    # ============================================================
    # SESSION VALIDATION
    # ============================================================
    
    def check_session(self, user_id):
        """
        Check if user session is valid
        
        Args:
            user_id: User ID to check
            
        Returns:
            dict: Session status
        """
        try:
            if str(user_id) not in self.sessions:
                return {
                    "valid": False,
                    "message": "No active session found"
                }
            
            session = self.sessions[str(user_id)]
            
            # Check if session expired
            if self._is_session_expired(session):
                self._clear_session(user_id)
                return {
                    "valid": False,
                    "message": "Session expired. Please login again."
                }
            
            # Update activity
            self._update_session_activity(user_id)
            
            return {
                "valid": True,
                "session": session
            }
            
        except Exception as e:
            print(f"Session check error: {e}")
            return {
                "valid": False,
                "message": f"Session check failed: {str(e)}"
            }
    
    def get_current_user(self):
        """Get currently logged in user"""
        return self.current_session
    
    def is_authenticated(self):
        """Check if any user is authenticated"""
        return self.current_session is not None
    
    # ============================================================
    # AUTHORIZATION (ROLE-BASED ACCESS CONTROL)
    # ============================================================
    
    def has_role(self, user_id, required_role):
        """
        Check if user has required role
        
        Args:
            user_id: User ID
            required_role: Required role (Admin, Teacher, Student)
            
        Returns:
            bool: True if user has role
        """
        session_check = self.check_session(user_id)
        
        if not session_check["valid"]:
            return False
        
        user_role = session_check["session"]["role"]
        
        # Admin has access to everything
        if user_role == "Admin":
            return True
        
        return user_role == required_role
    
    def require_role(self, user_id, required_role):
        """
        Require specific role (raises exception if not authorized)
        
        Args:
            user_id: User ID
            required_role: Required role
            
        Returns:
            bool: True if authorized
            
        Raises:
            PermissionError: If not authorized
        """
        if not self.has_role(user_id, required_role):
            raise PermissionError(f"Access denied. {required_role} role required.")
        return True
    
    def can_access_resource(self, user_id, resource_type):
        """
        Check if user can access a resource type
        
        Args:
            user_id: User ID
            resource_type: Type of resource (users, classes, attendance, reports, etc.)
            
        Returns:
            dict: Access permissions
        """
        session_check = self.check_session(user_id)
        
        if not session_check["valid"]:
            return {"can_read": False, "can_write": False, "can_delete": False}
        
        role = session_check["session"]["role"]
        
        # Define permissions
        permissions = {
            "Admin": {
                "users": {"can_read": True, "can_write": True, "can_delete": True},
                "classes": {"can_read": True, "can_write": True, "can_delete": True},
                "subjects": {"can_read": True, "can_write": True, "can_delete": True},
                "attendance": {"can_read": True, "can_write": True, "can_delete": True},
                "reports": {"can_read": True, "can_write": True, "can_delete": False},
                "settings": {"can_read": True, "can_write": True, "can_delete": False},
            },
            "Teacher": {
                "users": {"can_read": True, "can_write": False, "can_delete": False},
                "classes": {"can_read": True, "can_write": False, "can_delete": False},
                "subjects": {"can_read": True, "can_write": False, "can_delete": False},
                "attendance": {"can_read": True, "can_write": True, "can_delete": False},
                "reports": {"can_read": True, "can_write": False, "can_delete": False},
                "settings": {"can_read": True, "can_write": False, "can_delete": False},
            },
            "Student": {
                "users": {"can_read": False, "can_write": False, "can_delete": False},
                "classes": {"can_read": True, "can_write": False, "can_delete": False},
                "subjects": {"can_read": True, "can_write": False, "can_delete": False},
                "attendance": {"can_read": True, "can_write": False, "can_delete": False},
                "reports": {"can_read": True, "can_write": False, "can_delete": False},
                "settings": {"can_read": True, "can_write": False, "can_delete": False},
            }
        }
        
        return permissions.get(role, {}).get(resource_type, {
            "can_read": False, "can_write": False, "can_delete": False
        })
    
    # ============================================================
    # PASSWORD MANAGEMENT
    # ============================================================
    
    def change_password(self, user_id, old_password, new_password):
        """
        Change user password
        
        Args:
            user_id: User ID
            old_password: Current password
            new_password: New password
            
        Returns:
            dict: Result of password change
        """
        try:
            # Verify session
            session_check = self.check_session(user_id)
            if not session_check["valid"]:
                return {
                    "success": False,
                    "message": "Invalid session"
                }
            
            # Get user
            user = db.get_record_by_id(config.USERS_FILE, user_id)
            if not user:
                return {
                    "success": False,
                    "message": "User not found"
                }
            
            # Verify old password
            if not self.verify_password(old_password, user["password_hash"]):
                return {
                    "success": False,
                    "message": "Current password is incorrect"
                }
            
            # Validate new password
            is_valid, errors = self.validate_password_strength(new_password)
            if not is_valid:
                return {
                    "success": False,
                    "message": "Password does not meet requirements",
                    "errors": errors
                }
            
            # Hash and update password
            new_hash = self.hash_password(new_password)
            db.update_record(config.USERS_FILE, user_id, {"password_hash": new_hash})
            
            return {
                "success": True,
                "message": "Password changed successfully"
            }
            
        except Exception as e:
            print(f"Password change error: {e}")
            return {
                "success": False,
                "message": f"Failed to change password: {str(e)}"
            }
    
    def reset_password(self, user_id, new_password):
        """
        Reset user password (admin only)
        
        Args:
            user_id: User ID to reset
            new_password: New password
            
        Returns:
            dict: Result of password reset
        """
        try:
            # Validate new password
            is_valid, errors = self.validate_password_strength(new_password)
            if not is_valid:
                return {
                    "success": False,
                    "message": "Password does not meet requirements",
                    "errors": errors
                }
            
            # Hash and update password
            new_hash = self.hash_password(new_password)
            db.update_record(config.USERS_FILE, user_id, {"password_hash": new_hash})
            
            return {
                "success": True,
                "message": "Password reset successfully"
            }
            
        except Exception as e:
            print(f"Password reset error: {e}")
            return {
                "success": False,
                "message": f"Failed to reset password: {str(e)}"
            }
    
    # ============================================================
    # UTILITY METHODS
    # ============================================================
    
    def get_active_sessions(self):
        """Get all active sessions"""
        active = []
        for user_id, session in self.sessions.items():
            if not self._is_session_expired(session):
                active.append(session)
        return active
    
    def logout_all_users(self):
        """Logout all users (admin action)"""
        self.sessions.clear()
        self._save_sessions()
        self.current_session = None
    
    def get_session_info(self, user_id):
        """Get session information for user"""
        if str(user_id) in self.sessions:
            session = self.sessions[str(user_id)]
            return {
                "user_id": session["user_id"],
                "name": session["name"],
                "role": session["role"],
                "login_time": session["login_time"],
                "last_activity": session["last_activity"],
                "is_expired": self._is_session_expired(session)
            }
        return None

# ============================================================
# GLOBAL AUTHENTICATION INSTANCE
# ============================================================
auth_manager = AuthenticationManager()

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def login(email, password, role=None, remember_me=False):
    """Shortcut function for login"""
    return auth_manager.login(email, password, role, remember_me)

def logout(user_id):
    """Shortcut function for logout"""
    return auth_manager.logout(user_id)

def check_session(user_id):
    """Shortcut function for session check"""
    return auth_manager.check_session(user_id)

def get_current_user():
    """Shortcut function to get current user"""
    return auth_manager.get_current_user()

def is_authenticated():
    """Shortcut function to check authentication"""
    return auth_manager.is_authenticated()

def change_password(user_id, old_password, new_password):
    """Shortcut function for password change"""
    return auth_manager.change_password(user_id, old_password, new_password)

# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Testing Authentication System")
    print("=" * 60)
    print()
    
    # Test login with default admin
    print("1. Testing login...")
    result = login("admin@attendance.local", "admin123", "Admin")
    print(f"   Login result: {result['success']}")
    print(f"   Message: {result['message']}")
    
    if result['success']:
        session = result['session']
        print(f"   User: {session['name']}")
        print(f"   Role: {session['role']}")
        print()
        
        # Test session check
        print("2. Testing session validation...")
        check = check_session(session['user_id'])
        print(f"   Session valid: {check['valid']}")
        print()
        
        # Test role check
        print("3. Testing role-based access...")
        print(f"   Has Admin role: {auth_manager.has_role(session['user_id'], 'Admin')}")
        print(f"   Has Teacher role: {auth_manager.has_role(session['user_id'], 'Teacher')}")
        print()
        
        # Test resource access
        print("4. Testing resource access...")
        access = auth_manager.can_access_resource(session['user_id'], 'users')
        print(f"   Users access: {access}")
        print()
        
        # Test logout
        print("5. Testing logout...")
        logout_result = logout(session['user_id'])
        print(f"   Logout: {logout_result['success']}")
        print(f"   Message: {logout_result['message']}")
    
    print()
    print("=" * 60)
    print("✓ Authentication system test completed!")
    print("=" * 60)
