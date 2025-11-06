"""
Smart Face Attendance System - Excel Database Layer
Handles all CRUD operations on Excel files
"""

import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from datetime import datetime
import shutil
import os
from pathlib import Path
import threading
import json

from app import config

class ExcelDatabase:
    """Main database class for Excel operations"""
    
    def __init__(self):
        """Initialize Excel Database"""
        self.lock = threading.Lock()
        self.cache = {}
        self.cache_expiry = {}
        
    # ============================================================
    # INITIALIZATION
    # ============================================================
    
    def initialize_database(self):
        """Create all Excel database files with proper structure"""
        print("\nInitializing Excel Database...")
        
        try:
            # Create users.xlsx
            self._create_users_table()
            print("✓ Created users.xlsx")
            
            # Create attendance.xlsx
            self._create_attendance_table()
            print("✓ Created attendance.xlsx")
            
            # Create classes.xlsx
            self._create_classes_table()
            print("✓ Created classes.xlsx")
            
            # Create subjects.xlsx
            self._create_subjects_table()
            print("✓ Created subjects.xlsx")
            
            # Create leaves.xlsx
            self._create_leaves_table()
            print("✓ Created leaves.xlsx")
            
            # Create notifications.xlsx
            self._create_notifications_table()
            print("✓ Created notifications.xlsx")
            
            # Create default admin user
            self._create_default_admin()
            print("✓ Created default admin user")
            
            # Create sessions file
            self._create_sessions_file()
            print("✓ Created sessions file")
            
            return True
            
        except Exception as e:
            print(f"❌ Error initializing database: {e}")
            return False
    
    def _create_users_table(self):
        """Create users Excel file"""
        df = pd.DataFrame(columns=config.USER_COLUMNS)
        self._save_with_formatting(df, config.USERS_FILE, "Users")
        
    def _create_attendance_table(self):
        """Create attendance Excel file"""
        df = pd.DataFrame(columns=config.ATTENDANCE_COLUMNS)
        self._save_with_formatting(df, config.ATTENDANCE_FILE, "Attendance")
        
    def _create_classes_table(self):
        """Create classes Excel file"""
        df = pd.DataFrame(columns=config.CLASS_COLUMNS)
        
        # Add sample data
        sample_classes = [
            {
                "id": 1,
                "class_name": "10th Grade A",
                "section": "A",
                "teacher_id": None,
                "total_students": 0,
                "academic_year": "2025-2026"
            }
        ]
        df = pd.DataFrame(sample_classes)
        self._save_with_formatting(df, config.CLASSES_FILE, "Classes")
        
    def _create_subjects_table(self):
        """Create subjects Excel file"""
        df = pd.DataFrame(columns=config.SUBJECT_COLUMNS)
        
        # Add sample data
        sample_subjects = [
            {"id": 1, "subject_name": "Mathematics", "class_id": 1, "teacher_id": None, "credits": 4},
            {"id": 2, "subject_name": "Physics", "class_id": 1, "teacher_id": None, "credits": 4},
            {"id": 3, "subject_name": "Chemistry", "class_id": 1, "teacher_id": None, "credits": 4},
        ]
        df = pd.DataFrame(sample_subjects)
        self._save_with_formatting(df, config.SUBJECTS_FILE, "Subjects")
        
    def _create_leaves_table(self):
        """Create leaves Excel file"""
        df = pd.DataFrame(columns=config.LEAVE_COLUMNS)
        self._save_with_formatting(df, config.LEAVES_FILE, "Leaves")
        
    def _create_notifications_table(self):
        """Create notifications Excel file"""
        df = pd.DataFrame(columns=config.NOTIFICATION_COLUMNS)
        self._save_with_formatting(df, config.NOTIFICATIONS_FILE, "Notifications")
    
    def _create_default_admin(self):
        """Create default admin user"""
        import bcrypt
        
        # Check if admin already exists
        if self.record_exists(config.USERS_FILE, "email", config.DEFAULT_ADMIN["email"]):
            return
        
        # Hash password
        password_hash = bcrypt.hashpw(
            config.DEFAULT_ADMIN["password"].encode('utf-8'),
            bcrypt.gensalt(config.BCRYPT_ROUNDS)
        ).decode('utf-8')
        
        # Create admin record
        admin_data = {
            "id": 1,
            "name": config.DEFAULT_ADMIN["name"],
            "email": config.DEFAULT_ADMIN["email"],
            "role": "Admin",
            "password_hash": password_hash,
            "class_id": None,
            "phone": "+1234567890",
            "status": "Active",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "face_registered": "No"
        }
        
        self.insert_record(config.USERS_FILE, admin_data)
    
    def _create_sessions_file(self):
        """Create sessions JSON file"""
        if not config.SESSIONS_FILE.exists():
            with open(config.SESSIONS_FILE, 'w') as f:
                json.dump({}, f)
    
    def _save_with_formatting(self, df, file_path, sheet_name="Sheet1"):
        """Save DataFrame with Excel formatting"""
        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            # Get workbook and worksheet
            workbook = writer.book
            worksheet = writer.sheets[sheet_name]
            
            # Header formatting
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=11)
            header_alignment = Alignment(horizontal="center", vertical="center")
            
            for cell in worksheet[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = header_alignment
            
            # Auto-adjust column widths
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
    
    # ============================================================
    # CRUD OPERATIONS
    # ============================================================
    
    def read_data(self, file_path, use_cache=True):
        """Read data from Excel file"""
        with self.lock:
            try:
                # Check cache
                if use_cache and config.ENABLE_CACHING:
                    cache_key = str(file_path)
                    if cache_key in self.cache:
                        if datetime.now().timestamp() - self.cache_expiry.get(cache_key, 0) < config.CACHE_EXPIRY:
                            return self.cache[cache_key].copy()
                
                # Read from file
                if not Path(file_path).exists():
                    return pd.DataFrame()
                
                df = pd.read_excel(file_path, engine=config.EXCEL_ENGINE)
                
                # Update cache
                if config.ENABLE_CACHING:
                    self.cache[str(file_path)] = df.copy()
                    self.cache_expiry[str(file_path)] = datetime.now().timestamp()
                
                return df
                
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
                return pd.DataFrame()
    
    def write_data(self, file_path, df, backup=True):
        """Write data to Excel file"""
        with self.lock:
            try:
                # Backup before writing
                if backup and config.BACKUP_BEFORE_WRITE and Path(file_path).exists():
                    self._create_backup(file_path)
                
                # Write to file
                sheet_name = Path(file_path).stem.capitalize()
                self._save_with_formatting(df, file_path, sheet_name)
                
                # Clear cache
                cache_key = str(file_path)
                if cache_key in self.cache:
                    del self.cache[cache_key]
                
                return True
                
            except Exception as e:
                print(f"Error writing to {file_path}: {e}")
                return False
    
    def insert_record(self, file_path, record_dict):
        """Insert a new record"""
        df = self.read_data(file_path, use_cache=False)
        
        # Generate ID if not provided
        if 'id' not in record_dict or record_dict['id'] is None:
            if len(df) == 0:
                record_dict['id'] = 1
            else:
                record_dict['id'] = int(df['id'].max()) + 1
        
        # Convert dict to DataFrame and append
        new_row = pd.DataFrame([record_dict])
        df = pd.concat([df, new_row], ignore_index=True)
        
        return self.write_data(file_path, df)
    
    def update_record(self, file_path, record_id, updates):
        """Update an existing record"""
        df = self.read_data(file_path, use_cache=False)
        
        # Find and update record
        mask = df['id'] == record_id
        if not mask.any():
            return False
        
        for key, value in updates.items():
            df.loc[mask, key] = value
        
        return self.write_data(file_path, df)
    
    def delete_record(self, file_path, record_id):
        """Delete a record"""
        df = self.read_data(file_path, use_cache=False)
        
        # Filter out the record
        df = df[df['id'] != record_id]
        
        return self.write_data(file_path, df)
    
    def get_record_by_id(self, file_path, record_id):
        """Get a single record by ID"""
        df = self.read_data(file_path)
        result = df[df['id'] == record_id]
        
        if len(result) > 0:
            return result.iloc[0].to_dict()
        return None
    
    def get_records_by_field(self, file_path, field, value):
        """Get records matching a field value"""
        df = self.read_data(file_path)
        result = df[df[field] == value]
        
        if len(result) > 0:
            return result.to_dict('records')
        return []
    
    def record_exists(self, file_path, field, value):
        """Check if a record exists"""
        df = self.read_data(file_path)
        return len(df[df[field] == value]) > 0
    
    def search_records(self, file_path, search_dict):
        """Search records with multiple conditions"""
        df = self.read_data(file_path)
        
        mask = pd.Series([True] * len(df))
        for field, value in search_dict.items():
            if field in df.columns:
                mask &= (df[field] == value)
        
        result = df[mask]
        if len(result) > 0:
            return result.to_dict('records')
        return []
    
    def get_all_records(self, file_path):
        """Get all records from a file"""
        df = self.read_data(file_path)
        if len(df) > 0:
            return df.to_dict('records')
        return []
    
    # ============================================================
    # BACKUP OPERATIONS
    # ============================================================
    
    def _create_backup(self, file_path):
        """Create a backup of a file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{Path(file_path).stem}_backup_{timestamp}.xlsx"
            backup_path = config.BACKUPS_DIR / backup_name
            shutil.copy2(file_path, backup_path)
            return True
        except Exception as e:
            print(f"Backup failed: {e}")
            return False
    
    def create_full_backup(self):
        """Create full backup of all database files"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_folder = config.BACKUPS_DIR / f"full_backup_{timestamp}"
            backup_folder.mkdir(exist_ok=True)
            
            # Backup all Excel files
            excel_files = [
                config.USERS_FILE,
                config.ATTENDANCE_FILE,
                config.CLASSES_FILE,
                config.SUBJECTS_FILE,
                config.LEAVES_FILE,
                config.NOTIFICATIONS_FILE,
            ]
            
            for file_path in excel_files:
                if Path(file_path).exists():
                    shutil.copy2(file_path, backup_folder / Path(file_path).name)
            
            # Backup sessions file
            if config.SESSIONS_FILE.exists():
                shutil.copy2(config.SESSIONS_FILE, backup_folder / config.SESSIONS_FILE.name)
            
            print(f"✓ Full backup created: {backup_folder}")
            return str(backup_folder)
            
        except Exception as e:
            print(f"❌ Full backup failed: {e}")
            return None
    
    def restore_from_backup(self, backup_folder):
        """Restore database from backup folder"""
        try:
            backup_path = Path(backup_folder)
            if not backup_path.exists():
                return False
            
            # Restore all files
            for backup_file in backup_path.glob("*.xlsx"):
                target_file = config.DATA_DIR / backup_file.name
                shutil.copy2(backup_file, target_file)
            
            # Restore sessions
            sessions_backup = backup_path / "sessions.json"
            if sessions_backup.exists():
                shutil.copy2(sessions_backup, config.SESSIONS_FILE)
            
            # Clear cache
            self.cache.clear()
            self.cache_expiry.clear()
            
            print(f"✓ Database restored from: {backup_folder}")
            return True
            
        except Exception as e:
            print(f"❌ Restore failed: {e}")
            return False
    
    # ============================================================
    # UTILITY METHODS
    # ============================================================
    
    def clear_cache(self):
        """Clear the cache"""
        self.cache.clear()
        self.cache_expiry.clear()
    
    def get_next_id(self, file_path):
        """Get the next available ID"""
        df = self.read_data(file_path)
        if len(df) == 0:
            return 1
        return int(df['id'].max()) + 1
    
    def count_records(self, file_path, conditions=None):
        """Count records with optional conditions"""
        df = self.read_data(file_path)
        
        if conditions:
            mask = pd.Series([True] * len(df))
            for field, value in conditions.items():
                if field in df.columns:
                    mask &= (df[field] == value)
            return len(df[mask])
        
        return len(df)
    
    def export_to_excel(self, df, output_path, sheet_name="Data"):
        """Export DataFrame to Excel with formatting"""
        return self._save_with_formatting(df, output_path, sheet_name)

# ============================================================
# GLOBAL DATABASE INSTANCE
# ============================================================
db = ExcelDatabase()

if __name__ == "__main__":
    # Test the database
    print("Testing Excel Database...")
    db.initialize_database()
    print("\n✓ Database test completed!")
