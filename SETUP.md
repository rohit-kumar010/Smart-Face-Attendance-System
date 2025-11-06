# 🚀 Quick Setup Guide

## Step 1: Setup Virtual Environment

```powershell
# Navigate to project directory
cd "C:\Users\Rohit Kumar\Desktop\Smart Face Attendance System"

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip
```

## Step 2: Install Dependencies

```powershell
# Install all required packages
pip install -r requirements.txt
```

**Note:** If you encounter issues with `dlib`, try:
```powershell
# Option 1: Install Visual C++ Build Tools
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Option 2: Use pre-built wheel (Windows)
pip install https://github.com/jloh02/dlib/releases/download/v19.22/dlib-19.22.99-cp39-cp39-win_amd64.whl
```

## Step 3: Initialize Database

```powershell
# Create Excel database files with default admin
python main.py setup
```

This will create:
- ✅ All Excel files in `/data/` folder
- ✅ Default admin account (admin@attendance.local / admin123)
- ✅ Sample classes and subjects
- ✅ Required folder structure

## Step 4: Test the Setup

```powershell
# Test database layer
python app/backend/excel_db.py

# Test authentication system
python app/backend/auth.py

# Test logging system
python app/backend/logger.py
```

## Step 5: Run the Application (When GUI is ready)

```powershell
# Start the application
python main.py
```

## 📊 Current Progress

### ✅ Completed (6/40 tasks)
1. ✅ Project Architecture & Tech Stack Design
2. ✅ Setup Development Environment & Project Structure
3. ✅ Excel Database Structure Design
4. ✅ Excel Data Access Layer (DAL)
5. ✅ Backend - Authentication System
6. ✅ Backend - Logging & Error Handling
7. ✅ Documentation - README

### 🔄 In Progress
- User Management Module

### 📝 Next Steps
- Class & Subject Management
- Face Recognition Engine
- Desktop GUI with CustomTkinter

## 🔧 Troubleshooting

### Issue: Virtual environment activation fails
**Solution:**
```powershell
# Enable script execution
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: Import errors for pandas, openpyxl, etc.
**Solution:**
```powershell
# Ensure virtual environment is activated
# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

### Issue: dlib installation fails
**Solution:**
```powershell
# Install CMake first
pip install cmake

# Then install dlib
pip install dlib
```

## 📁 File Structure Check

After setup, you should have:
```
✓ app/
  ✓ backend/
    ✓ excel_db.py (400+ lines)
    ✓ auth.py (500+ lines)
    ✓ logger.py (400+ lines)
  ✓ config.py (500+ lines)
✓ data/ (will contain .xlsx files after setup)
✓ face-database/
✓ logs/ (will contain .log files during runtime)
✓ backups/
✓ reports/
✓ requirements.txt
✓ main.py
✓ README.md
✓ PROJECT_PLAN.md
```

## 🎯 Default Admin Login

After running `python main.py setup`:

```
Email: admin@attendance.local
Password: admin123
Role: Admin
```

⚠️ **Change this password immediately in production!**

## 📚 Testing

To test individual modules:

```powershell
# Test Excel Database
python -c "from app.backend.excel_db import db; db.initialize_database(); print('✓ Database OK')"

# Test Authentication
python -c "from app.backend.auth import login; result = login('admin@attendance.local', 'admin123'); print('✓ Auth OK' if result['success'] else '✗ Auth Failed')"

# Test Logger
python -c "from app.backend.logger import get_logger; logger = get_logger('test'); logger.info('Test log'); print('✓ Logger OK')"
```

## 🚀 What's Next?

The foundation is complete! Next, we'll build:
1. User Management Module
2. Face Recognition Engine
3. Desktop GUI with CustomTkinter

---

**Need help?** Check:
- 📖 README.md for full documentation
- 📋 PROJECT_PLAN.md for detailed roadmap
- 📁 logs/ folder for error logs
