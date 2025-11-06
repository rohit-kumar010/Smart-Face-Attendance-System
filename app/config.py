"""
Smart Face Attendance System - Configuration Module
Contains all application settings and constants
"""

import os
from pathlib import Path

# ============================================================
# BASE PATHS
# ============================================================
BASE_DIR = Path(__file__).parent.parent
APP_DIR = BASE_DIR / "app"
DATA_DIR = BASE_DIR / "data"
FACE_DB_DIR = BASE_DIR / "face-database"
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
IMAGES_DIR = ASSETS_DIR / "images"
LOGS_DIR = BASE_DIR / "logs"
BACKUPS_DIR = BASE_DIR / "backups"
REPORTS_DIR = BASE_DIR / "reports"

# ============================================================
# EXCEL DATABASE FILES
# ============================================================
USERS_FILE = DATA_DIR / "users.xlsx"
ATTENDANCE_FILE = DATA_DIR / "attendance.xlsx"
CLASSES_FILE = DATA_DIR / "classes.xlsx"
SUBJECTS_FILE = DATA_DIR / "subjects.xlsx"
LEAVES_FILE = DATA_DIR / "leaves.xlsx"
NOTIFICATIONS_FILE = DATA_DIR / "notifications.xlsx"
SESSIONS_FILE = DATA_DIR / "sessions.json"

# ============================================================
# APPLICATION SETTINGS
# ============================================================
APP_NAME = "Smart Face Attendance System"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Your Name"
APP_DESCRIPTION = "AI-Powered Face Recognition Attendance System"

# ============================================================
# GUI SETTINGS
# ============================================================
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
MIN_WINDOW_WIDTH = 1024
MIN_WINDOW_HEIGHT = 600

# Color Themes
COLORS = {
    "light": {
        "primary": "#3B82F6",      # Blue
        "primary_dark": "#2563EB", # Darker Blue
        "secondary": "#10B981",    # Green
        "secondary_dark": "#059669", # Darker Green
        "background": "#F9FAFB",   # Light Gray
        "surface": "#FFFFFF",      # White
        "sidebar": "#1F2937",      # Dark sidebar for contrast
        "text": "#1F2937",         # Dark Gray
        "text_secondary": "#6B7280",
        "accent": "#F59E0B",       # Orange
        "error": "#EF4444",        # Red
        "error_dark": "#DC2626",   # Darker Red
        "success": "#10B981",      # Green
        "success_dark": "#059669", # Darker Green
        "warning": "#F59E0B",      # Orange
        "warning_dark": "#D97706", # Darker Orange
        "border": "#E5E7EB",
        "info": "#3B82F6",         # Blue
        "info_dark": "#2563EB",    # Darker Blue
    },
    "dark": {
        "primary": "#60A5FA",      # Light Blue
        "primary_dark": "#3B82F6", # Blue
        "secondary": "#34D399",    # Light Green
        "secondary_dark": "#10B981", # Green
        "background": "#1F2937",   # Dark Gray
        "surface": "#374151",      # Medium Dark Gray
        "sidebar": "#111827",      # Darker sidebar
        "text": "#F9FAFB",         # Light Gray
        "text_secondary": "#9CA3AF",
        "accent": "#FBBF24",       # Light Orange
        "error": "#F87171",        # Light Red
        "error_dark": "#EF4444",   # Red
        "success": "#34D399",      # Light Green
        "success_dark": "#10B981", # Green
        "warning": "#FBBF24",      # Light Orange
        "warning_dark": "#F59E0B", # Orange
        "border": "#4B5563",
        "info": "#60A5FA",         # Light Blue
        "info_dark": "#3B82F6",    # Blue
    }
}

# Default theme
CURRENT_THEME = "light"

# Get active colors (for backward compatibility)
def get_colors():
    """Get colors for current theme"""
    return COLORS[CURRENT_THEME]

# Direct access to current theme colors
COLORS = COLORS[CURRENT_THEME]

# Fonts
FONT_FAMILY = "Segoe UI"
FONT_SIZES = {
    "heading": 24,
    "subheading": 18,
    "title": 16,
    "body": 14,
    "small": 12,
    "tiny": 10,
}

# ============================================================
# AUTHENTICATION SETTINGS
# ============================================================
SESSION_TIMEOUT = 1800  # 30 minutes in seconds
MAX_LOGIN_ATTEMPTS = 5
PASSWORD_MIN_LENGTH = 6
BCRYPT_ROUNDS = 12

# User Roles
ROLES = {
    "ADMIN": "Admin",
    "TEACHER": "Teacher",
    "STUDENT": "Student",
}

# ============================================================
# FACE RECOGNITION SETTINGS
# ============================================================
FACE_DETECTION_MODEL = "hog"  # Options: 'hog' (faster), 'cnn' (accurate)
FACE_RECOGNITION_MODEL = "large"  # Options: 'small' (5-point), 'large' (68-point landmarks)
FACE_RECOGNITION_TOLERANCE = 0.6  # Lower = more strict (0.0 to 1.0)
FACE_MATCH_THRESHOLD = 0.6
NUM_JITTERS = 1  # Number of times to re-sample face when encoding
MIN_FACE_SIZE = 100  # Minimum face size in pixels

# Face Registration
MIN_PHOTOS_REQUIRED = 3
MAX_PHOTOS_ALLOWED = 5
PHOTO_CAPTURE_DELAY = 1.0  # Seconds between captures

# Image Settings
FACE_IMAGE_WIDTH = 640
FACE_IMAGE_HEIGHT = 480
SAVE_IMAGE_QUALITY = 85
IMAGE_FORMAT = "JPEG"

# ============================================================
# ATTENDANCE SETTINGS
# ============================================================
ATTENDANCE_THRESHOLD = 75.0  # Percentage for defaulter alert
MARK_PRESENT = "Present"
MARK_ABSENT = "Absent"
MARK_LEAVE = "Leave"
MARK_LATE = "Late"

# Attendance Marking Rules
ALLOW_DUPLICATE_SAME_DAY = False
ALLOW_MULTIPLE_SUBJECTS_PER_DAY = True
AUTO_MARK_ABSENT_END_OF_DAY = False

# ============================================================
# BACKUP SETTINGS
# ============================================================
AUTO_BACKUP_ENABLED = True
AUTO_BACKUP_FREQUENCY = "daily"  # Options: 'daily', 'weekly', 'manual'
BACKUP_RETENTION_DAYS = 30
MAX_BACKUPS_TO_KEEP = 10

# ============================================================
# LOGGING SETTINGS
# ============================================================
LOG_LEVEL = "INFO"  # Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
MAX_LOG_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
LOG_BACKUP_COUNT = 5

# ============================================================
# REPORT SETTINGS
# ============================================================
REPORT_FORMATS = ["PDF", "Excel"]
CHART_DPI = 100
CHART_FIGSIZE = (10, 6)
REPORT_LOGO_PATH = IMAGES_DIR / "logo.png"

# ============================================================
# NOTIFICATION SETTINGS
# ============================================================
ENABLE_DESKTOP_NOTIFICATIONS = True
NOTIFICATION_TIMEOUT = 5  # Seconds
LOW_ATTENDANCE_ALERT_THRESHOLD = 75.0

# ============================================================
# DATABASE SETTINGS
# ============================================================
EXCEL_ENGINE = "openpyxl"
USE_FILE_LOCKING = True
BACKUP_BEFORE_WRITE = True

# ============================================================
# CAMERA SETTINGS
# ============================================================
CAMERA_INDEX = 0  # Default camera (0 = first camera)
CAMERA_FPS = 30
CAMERA_RESOLUTION = (640, 480)

# ============================================================
# PERFORMANCE SETTINGS
# ============================================================
ENABLE_CACHING = True
CACHE_EXPIRY = 300  # Seconds
MAX_FACE_ENCODINGS_IN_MEMORY = 1000
LAZY_LOAD_THRESHOLD = 100  # Records

# ============================================================
# SECURITY SETTINGS
# ============================================================
ENABLE_ENCRYPTION = False
HASH_ALGORITHM = "sha256"
PREVENT_EXCEL_INJECTION = True
VALIDATE_ALL_INPUTS = True

# ============================================================
# DEFAULT ADMIN CREDENTIALS (Change on first login!)
# ============================================================
DEFAULT_ADMIN = {
    "username": "admin",
    "password": "admin123",  # Will be hashed on first run
    "email": "admin@attendance.local",
    "name": "System Administrator",
}

# ============================================================
# EXCEL COLUMN DEFINITIONS
# ============================================================
USER_COLUMNS = [
    "id", "name", "email", "role", "password_hash", 
    "class_id", "phone", "status", "created_at", "face_registered"
]

ATTENDANCE_COLUMNS = [
    "id", "date", "student_id", "class_id", "subject_id", 
    "status", "marked_by", "timestamp", "confidence"
]

CLASS_COLUMNS = [
    "id", "class_name", "section", "teacher_id", 
    "total_students", "academic_year"
]

SUBJECT_COLUMNS = [
    "id", "subject_name", "class_id", "teacher_id", "credits"
]

LEAVE_COLUMNS = [
    "id", "student_id", "from_date", "to_date", 
    "reason", "status", "approved_by", "created_at"
]

NOTIFICATION_COLUMNS = [
    "id", "user_id", "message", "type", "read", "created_at"
]

# ============================================================
# VALIDATION RULES
# ============================================================
VALIDATION = {
    "email_regex": r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
    "phone_regex": r'^\+?1?\d{9,15}$',
    "name_min_length": 2,
    "name_max_length": 100,
}

# ============================================================
# UI MESSAGES
# ============================================================
MESSAGES = {
    "login_success": "Login successful! Welcome back.",
    "login_failed": "Invalid credentials. Please try again.",
    "logout_success": "Logged out successfully.",
    "face_registered": "Face registered successfully!",
    "attendance_marked": "Attendance marked successfully.",
    "already_marked": "Attendance already marked for today.",
    "user_added": "User added successfully.",
    "user_updated": "User updated successfully.",
    "user_deleted": "User deleted successfully.",
    "backup_created": "Backup created successfully.",
    "backup_restored": "Backup restored successfully.",
    "low_attendance": "Warning: Attendance below threshold!",
}

# ============================================================
# HELPER FUNCTIONS
# ============================================================
def ensure_directories():
    """Create all required directories if they don't exist"""
    directories = [
        DATA_DIR, FACE_DB_DIR, ASSETS_DIR, ICONS_DIR, 
        IMAGES_DIR, LOGS_DIR, BACKUPS_DIR, REPORTS_DIR
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
    print("✓ All directories ensured.")

def get_theme_colors(theme="light"):
    """Get color scheme for specified theme"""
    return COLORS.get(theme, COLORS["light"])

def get_font(size_key="body", weight="normal"):
    """Get font tuple for tkinter"""
    size = FONT_SIZES.get(size_key, 14)
    return (FONT_FAMILY, size, weight)

# ============================================================
# INITIALIZE ON IMPORT
# ============================================================
if __name__ == "__main__":
    ensure_directories()
    print(f"✓ Configuration loaded for {APP_NAME} v{APP_VERSION}")
