"""
Quick test script to check Face Registration and Attendance Marking screens
"""

import customtkinter as ctk
from app.backend.user_manager import user_manager

# Get admin user
users = user_manager.get_all_users()
admin = users[0] if users else None

if not admin:
    print("ERROR: No admin user found!")
    exit(1)

print(f"Testing with user: {admin['name']} ({admin['email']})")

# Create main window
app = ctk.CTk()
app.title("Screen Test")
app.geometry("1200x800")

# Create container
container = ctk.CTkFrame(app)
container.pack(fill="both", expand=True)

def test_face_registration():
    """Test face registration screen"""
    print("\n" + "="*60)
    print("TESTING FACE REGISTRATION SCREEN...")
    print("="*60)
    try:
        print("Step 1: Clearing container...")
        for widget in container.winfo_children():
            widget.destroy()
        
        print("Step 2: Importing screen...")
        from app.gui.screens.face_registration_screen import FaceRegistrationScreen
        
        print("Step 3: Creating screen instance...")
        screen = FaceRegistrationScreen(container, admin)
        
        print("Step 4: Packing screen...")
        screen.pack(fill="both", expand=True)
        
        print("✓✓✓ Face Registration screen loaded SUCCESSFULLY! ✓✓✓")
        print("You should see the screen in the window now!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n✗✗✗ Face Registration FAILED at some step!")
        print(f"ERROR: {e}")
        print(f"ERROR TYPE: {type(e).__name__}")
        import traceback
        print("\nFULL TRACEBACK:")
        traceback.print_exc()
        print("="*60 + "\n")

def test_attendance_marking():
    """Test attendance marking screen"""
    print("\n" + "="*60)
    print("TESTING ATTENDANCE MARKING SCREEN...")
    print("="*60)
    try:
        print("Step 1: Clearing container...")
        for widget in container.winfo_children():
            widget.destroy()
        
        print("Step 2: Importing screen...")
        from app.gui.screens.attendance_marking_screen import AttendanceMarkingScreen
        
        print("Step 3: Creating screen instance...")
        screen = AttendanceMarkingScreen(container, admin)
        
        print("Step 4: Packing screen...")
        screen.pack(fill="both", expand=True)
        
        print("✓✓✓ Attendance Marking screen loaded SUCCESSFULLY! ✓✓✓")
        print("You should see the screen in the window now!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n✗✗✗ Attendance Marking FAILED at some step!")
        print(f"ERROR: {e}")
        print(f"ERROR TYPE: {type(e).__name__}")
        import traceback
        print("\nFULL TRACEBACK:")
        traceback.print_exc()
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"✗ Attendance Marking ERROR: {e}")
        import traceback
        traceback.print_exc()

# Create test buttons
button_frame = ctk.CTkFrame(app)
button_frame.pack(side="top", fill="x", padx=20, pady=20)

btn1 = ctk.CTkButton(
    button_frame,
    text="Test Face Registration",
    command=test_face_registration,
    width=200,
    height=40
)
btn1.pack(side="left", padx=10)

btn2 = ctk.CTkButton(
    button_frame,
    text="Test Attendance Marking",
    command=test_attendance_marking,
    width=200,
    height=40
)
btn2.pack(side="left", padx=10)

print("\nClick the buttons to test each screen...")
print("Watch the terminal for errors!")
print("Close the window manually when done.\n")

try:
    app.mainloop()
except KeyboardInterrupt:
    print("\n\nTest stopped by user.")
except Exception as e:
    print(f"\n\nApplication crashed: {e}")
    import traceback
    traceback.print_exc()
finally:
    print("\nTest complete. Press Ctrl+C if stuck.")
    try:
        input("Press Enter to exit...")
    except:
        pass
