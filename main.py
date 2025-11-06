"""
Smart Face Attendance System - Main Entry Point
Run this file to start the application
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app import config

def main():
    """Main application entry point"""
    print("=" * 60)
    print(f"  {config.APP_NAME}")
    print(f"  Version: {config.APP_VERSION}")
    print(f"  {config.APP_DESCRIPTION}")
    print("=" * 60)
    print()
    
    # Ensure all directories exist
    print("Initializing application...")
    config.ensure_directories()
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required!")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    
    print(f"✓ Python version: {sys.version.split()[0]}")
    
    # Import and initialize database
    try:
        from app.backend import excel_db
        print("✓ Database module loaded")
    except ImportError as e:
        print(f"❌ Error loading database module: {e}")
        print("   Please ensure all dependencies are installed:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
    
    # Import and start GUI
    try:
        print("\nStarting GUI...")
        print("=" * 60)
        from app.gui.login_screen import LoginScreen
        print("✓ GUI module loaded")
        
        # Start the application
        app = LoginScreen()
        app.mainloop()
        
    except ImportError as e:
        print(f"❌ Error loading GUI module: {e}")
        print("   Please ensure all dependencies are installed:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Application error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

def setup():
    """Setup function to create initial database files"""
    print("=" * 60)
    print("  SETUP MODE - Creating Database Templates")
    print("=" * 60)
    print()
    
    config.ensure_directories()
    
    try:
        from app.backend.excel_db import ExcelDatabase
        db = ExcelDatabase()
        db.initialize_database()
        print("\n✓ Setup completed successfully!")
        print(f"✓ Excel files created in: {config.DATA_DIR}")
        print("\nYou can now run: python main.py")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # Check if setup flag is provided
    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        setup()
    else:
        main()
