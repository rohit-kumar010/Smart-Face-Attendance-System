"""
Database Initialization Script
Creates Excel database files and default admin user
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app import config
from app.backend.excel_db import ExcelDatabase
from app.backend.auth import auth_manager
import pandas as pd
from datetime import datetime

def initialize_database():
    """Initialize all Excel database files"""
    print("=" * 60)
    print("  Database Initialization")
    print("=" * 60)
    print()
    
    # Ensure directories exist
    config.ensure_directories()
    print("✓ Directories created")
    
    db = ExcelDatabase()
    
    # Initialize Users Excel
    print("\nInitializing Users database...")
    users_df = pd.DataFrame(columns=config.USER_COLUMNS)
    db.write_data(config.USERS_FILE, users_df)
    print(f"✓ Created: {config.USERS_FILE}")
    
    # Initialize Classes Excel
    print("\nInitializing Classes database...")
    classes_df = pd.DataFrame(columns=config.CLASS_COLUMNS)
    db.write_data(config.CLASSES_FILE, classes_df)
    print(f"✓ Created: {config.CLASSES_FILE}")
    
    # Initialize Subjects Excel
    print("\nInitializing Subjects database...")
    subjects_df = pd.DataFrame(columns=config.SUBJECT_COLUMNS)
    db.write_data(config.SUBJECTS_FILE, subjects_df)
    print(f"✓ Created: {config.SUBJECTS_FILE}")
    
    # Initialize Attendance Excel
    print("\nInitializing Attendance database...")
    attendance_df = pd.DataFrame(columns=config.ATTENDANCE_COLUMNS)
    db.write_data(config.ATTENDANCE_FILE, attendance_df)
    print(f"✓ Created: {config.ATTENDANCE_FILE}")
    
    # Initialize Leaves Excel
    print("\nInitializing Leaves database...")
    leaves_df = pd.DataFrame(columns=config.LEAVE_COLUMNS)
    db.write_data(config.LEAVES_FILE, leaves_df)
    print(f"✓ Created: {config.LEAVES_FILE}")
    
    # Initialize Notifications Excel
    print("\nInitializing Notifications database...")
    notifications_df = pd.DataFrame(columns=config.NOTIFICATION_COLUMNS)
    db.write_data(config.NOTIFICATIONS_FILE, notifications_df)
    print(f"✓ Created: {config.NOTIFICATIONS_FILE}")
    
    print("\n✓ All database files created successfully!")

def create_default_admin():
    """Create default admin user"""
    print("\n" + "=" * 60)
    print("  Creating Default Admin User")
    print("=" * 60)
    print()
    
    try:
        from app.backend.user_manager import user_manager
        
        # Check if admin already exists
        all_users = user_manager.get_all_users()
        existing_admin = [u for u in all_users if u.get("email") == config.DEFAULT_ADMIN["email"]]
        
        if existing_admin:
            print("⚠ Admin user already exists!")
            print(f"   Email: {config.DEFAULT_ADMIN['email']}")
            return
        
        # Create admin user
        admin_id = user_manager.add_user(
            name=config.DEFAULT_ADMIN["name"],
            email=config.DEFAULT_ADMIN["email"],
            role="Admin",
            password=config.DEFAULT_ADMIN["password"],
            phone="0000000000",
            class_id=None,
            status="Active"
        )
        
        if admin_id:
            print("✓ Default admin user created successfully!")
            print()
            print("=" * 60)
            print("  DEFAULT ADMIN CREDENTIALS")
            print("=" * 60)
            print(f"  Email:    {config.DEFAULT_ADMIN['email']}")
            print(f"  Password: {config.DEFAULT_ADMIN['password']}")
            print("=" * 60)
            print()
            print("⚠ IMPORTANT: Please change the default password after first login!")
        else:
            print("❌ Failed to create admin user!")
    
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Main setup function"""
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 10 + "Smart Face Attendance System" + " " * 20 + "║")
    print("║" + " " * 15 + "Database Setup Wizard" + " " * 22 + "║")
    print("╚" + "═" * 58 + "╝")
    print()
    
    # Initialize database files
    initialize_database()
    
    # Create default admin
    create_default_admin()
    
    print("\n" + "=" * 60)
    print("  Setup Complete!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("  1. Run the application: python main.py")
    print(f"  2. Login with: {config.DEFAULT_ADMIN['email']}")
    print(f"  3. Password: {config.DEFAULT_ADMIN['password']}")
    print()
    print("Happy attendance tracking! 🎉")
    print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ Setup cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Setup failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
