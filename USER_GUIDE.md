# 📚 Smart Face Attendance System - Complete User Guide

> **Version:** 1.0.0  
> **AI-Powered Face Recognition Attendance System**

---

## 📑 Table of Contents
1. [Getting Started](#getting-started)
2. [Login](#login)
3. [Admin Workflow](#admin-workflow)
4. [Teacher Workflow](#teacher-workflow)
5. [Student Workflow](#student-workflow)
6. [Troubleshooting](#troubleshooting)

---

## 🚀 Getting Started

### System Requirements
- **OS:** Windows 10/11
- **Python:** 3.8+ (3.12.10 recommended)
- **Webcam:** Required for face recognition
- **RAM:** 4GB minimum, 8GB recommended

### Launch the Application

**Option 1: Using Command Line**
```powershell
cd "c:\Users\Rohit Kumar\Desktop\Smart Face Attendance System"
venv\Scripts\python.exe main.py
```

**Option 2: Create Desktop Shortcut**
1. Right-click `main.py` → Send to → Desktop (create shortcut)
2. Right-click shortcut → Properties
3. In "Target" field, add: `"C:\...\venv\Scripts\python.exe" "C:\...\main.py"`
4. Click OK

---

## 🔐 Login

### Default Admin Credentials
- **Email:** `admin@attendance.local`
- **Password:** `admin123`

⚠️ **IMPORTANT:** Change the default password after first login!

### Login Steps
1. Launch the application
2. Enter email and password
3. Click "Login" button
4. You'll be redirected to your role-specific dashboard

---

## 👨‍💼 Admin Workflow

### 1️⃣ Initial Setup (First Time Only)

#### A. Add Users
1. Click **"Users"** in the left sidebar
2. Click **"Add New User"** button (top right)
3. Fill in the form:
   - **Name:** Full name (e.g., "John Smith")
   - **Email:** Valid email (e.g., "john.smith@school.com")
   - **Password:** Strong password (min 8 characters)
   - **Role:** Select from dropdown:
     - `Admin` - Full system access
     - `Teacher` - Can mark attendance, view reports
     - `Student` - Can view own attendance, apply leave
   - **Status:** Active/Inactive
   - **Phone:** Optional contact number
   - **Class:** Select class (for Students/Teachers only)
4. Click **"Save User"**
5. Success message will appear

**📊 Bulk Import Users:**
- Click **"Import from Excel"**
- Select Excel file with columns: Name, Email, Password, Role, Class, Phone
- System validates and imports all users

**🔍 Search & Filter:**
- Use search box to find users by name/email
- Filter by role using dropdown
- Click on user row to view/edit details

---

#### B. Add Classes
1. Click **"Classes & Subjects"** in sidebar
2. Go to **"Classes"** tab
3. Click **"Add New Class"**
4. Enter:
   - **Name:** Class name (e.g., "Computer Science Year 3")
   - **Code:** Short code (e.g., "CS3")
   - **Description:** Optional details
5. Click **"Save Class"**

---

#### C. Add Subjects
1. Stay in **"Classes & Subjects"** screen
2. Go to **"Subjects"** tab
3. Click **"Add New Subject"**
4. Enter:
   - **Name:** Subject name (e.g., "Data Structures")
   - **Code:** Short code (e.g., "CS301")
   - **Class:** Select from dropdown
   - **Teacher:** Assign a teacher
   - **Credits:** Optional credit hours
5. Click **"Save Subject"**

---

### 2️⃣ Face Registration (CRITICAL!)

> **⚠️ Students MUST register their faces before face recognition attendance works!**

1. Click **"Face Registration"** in sidebar
2. **Select Student** from dropdown (only students with "No" face registration appear)
3. Click **"Start Camera"** button
4. Position student's face in the camera frame:
   - Face should be well-lit
   - Look straight at camera
   - Remove glasses/hats if possible
   - Stay still
5. System automatically:
   - Detects face (green box appears)
   - Shows quality feedback ("Good quality", "Too dark", etc.)
   - Captures 3-5 photos automatically (1 per second)
   - Shows progress: "Captured 1/3"
6. Once 3-5 photos captured, click **"Register Face"**
7. System processes and saves face encoding
8. Success message: "Face registered successfully!"
9. Click **"Clear"** to register next student
10. Repeat for ALL students

**📷 Tips for Good Face Registration:**
- Good lighting (face clearly visible)
- Plain background preferred
- Multiple angles (slight left/right turns)
- Neutral expression
- No sunglasses or masks

---

### 3️⃣ Daily Operations

#### View Dashboard
- Click **"Dashboard"** in sidebar
- Overview shows:
  - Total users (Students/Teachers/Admins)
  - Today's attendance statistics
  - Attendance percentage
  - Recent activity log
  - Quick action buttons

---

#### Manage Leave Requests
1. Click **"Leave Management"** in sidebar
2. View all leave requests in table
3. **Approve/Reject:**
   - Click on request row
   - Review details (student name, dates, reason)
   - Click **"Approve"** or **"Reject"**
   - Add optional comments
4. Approved leave automatically counts as "Leave" in attendance

---

#### Generate Reports
1. Click **"Attendance Reports"** in sidebar
2. **Select Filters:**
   - **Class:** Required
   - **Subject:** Optional (leave blank for all subjects)
   - **Date Range:** Start and end dates
   - **Student:** Optional (for individual report)
3. Click **"Generate Report"**
4. View:
   - Attendance table with dates and statuses
   - Attendance percentage
   - Charts (line graph, bar chart, pie chart)
5. **Export:**
   - Click **"Export to PDF"** for printable report
   - Click **"Export to Excel"** for spreadsheet

---

## 👨‍🏫 Teacher Workflow

### Daily Attendance Marking

#### Method 1: Face Recognition (Recommended)
1. Login with teacher credentials
2. Click **"Mark Attendance"** in sidebar
3. **Select Details:**
   - **Class:** Your assigned class
   - **Subject:** Your teaching subject
   - **Date:** Defaults to today (can change for makeup classes)
4. Click **"Start Camera"** button
5. **Camera Feed Opens:**
   - Students line up one by one
   - System automatically recognizes faces
   - Shows: Student name, confidence score (e.g., "95% confident")
   - Status changes to "Present" in table
6. All recognized students appear in "Recognized Students" list
7. Click **"Stop Camera"** when done
8. Review the list:
   - Green = Present (face recognized)
   - Red = Absent (not recognized)
9. Click **"Submit Attendance"**
10. Success message: "Attendance marked successfully!"

**📌 Tips:**
- Good lighting in classroom
- Students should look at camera for 2-3 seconds
- One student at a time for best accuracy
- If face not recognized, use manual method

---

#### Method 2: Manual Attendance (Fallback)
1. Same screen as above
2. Scroll to **"Manual Attendance"** section
3. List shows all students in class
4. **Mark Status:**
   - ✅ Check box = Present
   - ❌ Uncheck box = Absent
   - Can also mark: Late, Leave
5. Click **"Submit Attendance"**

**Use Case:** When face recognition fails, camera unavailable, or outdoor classes.

---

#### View Own Reports
1. Click **"Attendance Reports"**
2. Filter by your class/subject
3. View attendance trends
4. Export for record-keeping

---

## 👨‍🎓 Student Workflow

### View Attendance
1. Login with student credentials
2. Dashboard shows:
   - Your attendance percentage
   - Total present/absent days
   - Subject-wise breakdown
   - Attendance trend chart
3. Click **"Attendance Reports"**
4. View detailed date-wise attendance

---

### Apply for Leave
1. Click **"Leave Management"**
2. Click **"Apply Leave"** button
3. Fill form:
   - **Leave Type:** Sick Leave, Casual Leave, Emergency
   - **From Date:** Start date
   - **To Date:** End date
   - **Reason:** Explain why (required)
   - **Attachment:** Optional (medical certificate, etc.)
4. Click **"Submit"**
5. Wait for approval (Admin/Teacher will review)
6. Status shows: Pending → Approved/Rejected
7. If approved, those dates count as "Leave" (not absent)

---

### Update Profile
1. Click **"Profile"** (top right corner)
2. Update:
   - Phone number
   - Address
   - Profile picture
3. Cannot change: Email, Role (security reasons)

---

## 🔧 Troubleshooting

### Common Warnings (Can be Ignored)

#### 1. "invalid command name check_dpi_scaling"
```
invalid command name "2070701571840check_dpi_scaling"
invalid command name "2070739187840update"
```
**What:** Internal GUI update warnings  
**Impact:** None - app works perfectly  
**Action:** ✅ Ignore

---

#### 2. "pkg_resources is deprecated"
```
UserWarning: pkg_resources is deprecated as an API...
```
**What:** Old API used by face_recognition_models  
**Impact:** None - face recognition works  
**Action:** ✅ Ignore (will be fixed in future library updates)

---

### Actual Errors

#### "Email already exists"
**Cause:** Trying to add user with duplicate email  
**Fix:** Use unique email or edit existing user

---

#### "Password is required for new users"
**Cause:** Clicked "Save User" without entering password  
**Fix:** Fill all required fields (Name, Email, Role, Password) before saving

---

#### "Face registration failed - No face detected"
**Cause:** Poor lighting or face not visible  
**Fix:**
- Improve lighting
- Position face in center of camera
- Remove glasses/hat
- Try again

---

#### "Camera not found"
**Cause:** No webcam connected or camera in use  
**Fix:**
- Connect webcam
- Close other apps using camera (Zoom, Skype)
- Restart application

---

#### "Attendance already marked for today"
**Cause:** Duplicate attendance for same class/subject/date  
**Fix:** This is intentional to prevent duplicates. To re-mark, delete old record first.

---

### Performance Issues

#### Slow Face Recognition
**Causes:**
- Low-end CPU
- Too many faces in database
- Poor lighting

**Fixes:**
- Use HOG model (faster, already default)
- Reduce camera resolution in config
- Better lighting
- Mark attendance in smaller batches

---

#### Application Crashes
**Common Causes:**
1. Missing dependencies → Run: `pip install -r requirements.txt`
2. Corrupted Excel files → Check `data/` folder
3. Webcam driver issues → Update webcam drivers

---

## 📝 Best Practices

### Security
- ✅ Change default admin password immediately
- ✅ Use strong passwords (min 8 chars, mix of letters/numbers)
- ✅ Regularly backup `data/` folder
- ✅ Don't share admin credentials

### Face Registration
- ✅ Register faces in good lighting
- ✅ Capture 5 photos per student (max quality)
- ✅ Re-register if student changes appearance (haircut, glasses)
- ✅ Keep faces updated every 6 months

### Attendance Marking
- ✅ Mark attendance at start of class
- ✅ Use face recognition for routine classes
- ✅ Use manual for outdoor/lab sessions
- ✅ Review before submitting
- ✅ Export weekly reports for backup

### Data Management
- ✅ Backup `data/` folder daily
- ✅ Export reports regularly
- ✅ Clean old logs monthly
- ✅ Archive old semester data

---

## 🆘 Support

### Need Help?
1. Check this guide first
2. Check `logs/` folder for error details
3. Contact system administrator

### Logs Location
- Application logs: `logs/app.log`
- Face recognition logs: `logs/face_recognition.log`
- Attendance logs: `logs/attendance.log`

---

## 📄 Quick Reference Card

| Task | Navigate To | Key Steps |
|------|------------|-----------|
| Add Student | Users → Add New | Enter Name, Email, Password, Role=Student |
| Add Class | Classes & Subjects → Add Class | Enter Name, Code |
| Register Face | Face Registration | Select student → Start Camera → Register |
| Mark Attendance | Mark Attendance | Select Class/Subject → Start Camera |
| View Reports | Attendance Reports | Select filters → Generate Report |
| Approve Leave | Leave Management | Click request → Approve/Reject |

---

## 🎓 Training Checklist

### For Admins
- [ ] Login with default credentials
- [ ] Change default password
- [ ] Add at least 3 test students
- [ ] Add at least 1 class
- [ ] Add at least 1 subject
- [ ] Register face for 1 student
- [ ] Mark attendance using face recognition
- [ ] Mark attendance manually
- [ ] Generate and export report
- [ ] Approve a leave request

### For Teachers
- [ ] Login with teacher credentials
- [ ] View dashboard
- [ ] Mark attendance (face recognition)
- [ ] Mark attendance (manual)
- [ ] View attendance reports
- [ ] Export report to Excel

### For Students
- [ ] Login with student credentials
- [ ] View attendance percentage
- [ ] Apply for leave
- [ ] Check leave status
- [ ] View attendance reports

---

**🎉 Congratulations! You're now ready to use the Smart Face Attendance System!**

For advanced configuration, see `app/config.py`
