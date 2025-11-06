"""
Smart Face Attendance System - Logging Module
Centralized logging configuration and utilities
"""

import logging
import logging.handlers
from pathlib import Path
from datetime import datetime
import sys

from app import config

class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for console output"""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
        'RESET': '\033[0m'        # Reset
    }
    
    def format(self, record):
        """Format log record with colors"""
        log_color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset_color = self.COLORS['RESET']
        
        # Add color to level name
        record.levelname = f"{log_color}{record.levelname}{reset_color}"
        
        return super().format(record)

class LoggerManager:
    """Manages application logging"""
    
    def __init__(self):
        """Initialize logger manager"""
        self.loggers = {}
        self._setup_directories()
    
    def _setup_directories(self):
        """Ensure log directories exist"""
        config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    
    def get_logger(self, name="app", log_file=None, console=True):
        """
        Get or create a logger
        
        Args:
            name: Logger name
            log_file: Optional specific log file name
            console: Whether to output to console
            
        Returns:
            logging.Logger: Configured logger
        """
        # Return existing logger if already created
        if name in self.loggers:
            return self.loggers[name]
        
        # Create new logger
        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, config.LOG_LEVEL))
        
        # Remove existing handlers
        logger.handlers.clear()
        
        # File handler
        if log_file is None:
            log_file = f"{name}.log"
        
        log_path = config.LOGS_DIR / log_file
        
        file_handler = logging.handlers.RotatingFileHandler(
            log_path,
            maxBytes=config.MAX_LOG_FILE_SIZE,
            backupCount=config.LOG_BACKUP_COUNT,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            config.LOG_FORMAT,
            datefmt=config.LOG_DATE_FORMAT
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
        
        # Console handler
        if console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.INFO)
            
            # Use colored formatter for console
            console_formatter = ColoredFormatter(
                '%(levelname)s - %(name)s - %(message)s'
            )
            console_handler.setFormatter(console_formatter)
            logger.addHandler(console_handler)
        
        # Store logger
        self.loggers[name] = logger
        
        return logger
    
    def log_user_action(self, user_id, action, details=""):
        """
        Log user actions
        
        Args:
            user_id: User ID
            action: Action performed
            details: Additional details
        """
        logger = self.get_logger("user_actions", "user_actions.log")
        logger.info(f"User {user_id} - {action} - {details}")
    
    def log_attendance(self, student_id, class_id, status, method="face"):
        """
        Log attendance marking
        
        Args:
            student_id: Student ID
            class_id: Class ID
            status: Attendance status
            method: Marking method (face/manual)
        """
        logger = self.get_logger("attendance", "attendance.log")
        logger.info(f"Student {student_id} - Class {class_id} - {status} - Method: {method}")
    
    def log_face_recognition(self, operation, student_id=None, success=True, details=""):
        """
        Log face recognition operations
        
        Args:
            operation: Operation type (registration/recognition)
            student_id: Student ID
            success: Whether operation succeeded
            details: Additional details
        """
        logger = self.get_logger("face_recognition", "face_recognition.log")
        status = "SUCCESS" if success else "FAILED"
        logger.info(f"{operation} - Student {student_id} - {status} - {details}")
    
    def log_database_operation(self, operation, table, record_id=None, success=True):
        """
        Log database operations
        
        Args:
            operation: Operation type (create/read/update/delete)
            table: Table/file name
            record_id: Record ID
            success: Whether operation succeeded
        """
        logger = self.get_logger("database", "database.log")
        status = "SUCCESS" if success else "FAILED"
        logger.debug(f"{operation} - {table} - Record {record_id} - {status}")
    
    def log_error(self, module, error, traceback_str=""):
        """
        Log errors
        
        Args:
            module: Module where error occurred
            error: Error message/exception
            traceback_str: Full traceback
        """
        logger = self.get_logger("errors", "error.log")
        logger.error(f"{module} - {error}")
        if traceback_str:
            logger.error(f"Traceback: {traceback_str}")
    
    def log_security_event(self, event_type, user_id=None, details=""):
        """
        Log security-related events
        
        Args:
            event_type: Type of security event
            user_id: User ID involved
            details: Event details
        """
        logger = self.get_logger("security", "security.log")
        logger.warning(f"{event_type} - User {user_id} - {details}")
    
    def log_backup_operation(self, operation, backup_path="", success=True):
        """
        Log backup operations
        
        Args:
            operation: Operation type (create/restore)
            backup_path: Path to backup
            success: Whether operation succeeded
        """
        logger = self.get_logger("backup", "backup.log")
        status = "SUCCESS" if success else "FAILED"
        logger.info(f"{operation} - {backup_path} - {status}")
    
    def clear_old_logs(self, days=30):
        """
        Clear logs older than specified days
        
        Args:
            days: Number of days to keep
        """
        try:
            from datetime import timedelta
            cutoff_date = datetime.now() - timedelta(days=days)
            
            deleted_count = 0
            for log_file in config.LOGS_DIR.glob("*.log*"):
                if log_file.stat().st_mtime < cutoff_date.timestamp():
                    log_file.unlink()
                    deleted_count += 1
            
            logger = self.get_logger("system")
            logger.info(f"Cleared {deleted_count} old log files")
            
            return deleted_count
        except Exception as e:
            print(f"Error clearing old logs: {e}")
            return 0
    
    def get_recent_logs(self, log_name="app", lines=100):
        """
        Get recent log entries
        
        Args:
            log_name: Name of log file
            lines: Number of lines to retrieve
            
        Returns:
            list: Recent log lines
        """
        try:
            log_path = config.LOGS_DIR / f"{log_name}.log"
            if not log_path.exists():
                return []
            
            with open(log_path, 'r', encoding='utf-8') as f:
                all_lines = f.readlines()
                return all_lines[-lines:]
        except Exception as e:
            print(f"Error reading logs: {e}")
            return []

# ============================================================
# GLOBAL LOGGER INSTANCE
# ============================================================
logger_manager = LoggerManager()

# ============================================================
# CONVENIENCE FUNCTIONS
# ============================================================

def get_logger(name="app", log_file=None, console=True):
    """Get a logger instance"""
    return logger_manager.get_logger(name, log_file, console)

def log_user_action(user_id, action, details=""):
    """Log user action"""
    logger_manager.log_user_action(user_id, action, details)

def log_attendance(student_id, class_id, status, method="face"):
    """Log attendance marking"""
    logger_manager.log_attendance(student_id, class_id, status, method)

def log_face_recognition(operation, student_id=None, success=True, details=""):
    """Log face recognition operation"""
    logger_manager.log_face_recognition(operation, student_id, success, details)

def log_database_operation(operation, table, record_id=None, success=True):
    """Log database operation"""
    logger_manager.log_database_operation(operation, table, record_id, success)

def log_error(module, error, traceback_str=""):
    """Log error"""
    logger_manager.log_error(module, error, traceback_str)

def log_security_event(event_type, user_id=None, details=""):
    """Log security event"""
    logger_manager.log_security_event(event_type, user_id, details)

def log_backup_operation(operation, backup_path="", success=True):
    """Log backup operation"""
    logger_manager.log_backup_operation(operation, backup_path, success)

# ============================================================
# DECORATOR FOR LOGGING FUNCTION CALLS
# ============================================================

def log_function_call(logger_name="app"):
    """
    Decorator to automatically log function calls
    
    Usage:
        @log_function_call("my_module")
        def my_function(arg1, arg2):
            pass
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            logger = get_logger(logger_name)
            logger.debug(f"Calling {func.__name__} with args={args}, kwargs={kwargs}")
            
            try:
                result = func(*args, **kwargs)
                logger.debug(f"{func.__name__} completed successfully")
                return result
            except Exception as e:
                logger.error(f"{func.__name__} failed with error: {e}")
                raise
        
        return wrapper
    return decorator

# ============================================================
# CONTEXT MANAGER FOR OPERATION LOGGING
# ============================================================

class LogOperation:
    """Context manager for logging operations"""
    
    def __init__(self, operation_name, logger_name="app"):
        """
        Initialize operation logger
        
        Args:
            operation_name: Name of operation
            logger_name: Logger to use
        """
        self.operation_name = operation_name
        self.logger = get_logger(logger_name)
        self.start_time = None
    
    def __enter__(self):
        """Start operation"""
        self.start_time = datetime.now()
        self.logger.info(f"Starting: {self.operation_name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """End operation"""
        duration = (datetime.now() - self.start_time).total_seconds()
        
        if exc_type is None:
            self.logger.info(f"Completed: {self.operation_name} (Duration: {duration:.2f}s)")
        else:
            self.logger.error(f"Failed: {self.operation_name} - {exc_val} (Duration: {duration:.2f}s)")
        
        return False  # Don't suppress exceptions

# ============================================================
# TESTING
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Testing Logging System")
    print("=" * 60)
    print()
    
    # Get different loggers
    app_logger = get_logger("app")
    test_logger = get_logger("test")
    
    # Test different log levels
    print("1. Testing log levels...")
    app_logger.debug("This is a DEBUG message")
    app_logger.info("This is an INFO message")
    app_logger.warning("This is a WARNING message")
    app_logger.error("This is an ERROR message")
    app_logger.critical("This is a CRITICAL message")
    print()
    
    # Test specialized logging
    print("2. Testing specialized logging...")
    log_user_action(1, "LOGIN", "Successful login")
    log_attendance(101, 1, "Present", "face")
    log_face_recognition("registration", 101, True, "5 photos captured")
    log_database_operation("CREATE", "users", 101, True)
    print()
    
    # Test context manager
    print("3. Testing operation logging...")
    with LogOperation("Test Operation", "test"):
        import time
        time.sleep(0.1)
        print("   Operation in progress...")
    print()
    
    # Test decorator
    print("4. Testing function decorator...")
    
    @log_function_call("test")
    def test_function(x, y):
        return x + y
    
    result = test_function(5, 3)
    print(f"   Result: {result}")
    print()
    
    print("=" * 60)
    print(f"✓ Logging system test completed!")
    print(f"✓ Check logs in: {config.LOGS_DIR}")
    print("=" * 60)
