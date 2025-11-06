"""
Smart Face Attendance System - Reports & Analytics Module
Generate attendance reports, analytics, and visualizations
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, date, timedelta
from pathlib import Path
import io

from app import config
from app.backend.attendance_manager import attendance_manager
from app.backend.user_manager import user_manager
from app.backend.class_subject_manager import class_manager, subject_manager
from app.backend.logger import get_logger

# Get logger
logger = get_logger("reports_manager")

# Set matplotlib backend for non-GUI environment
plt.switch_backend('Agg')

# Set seaborn style
sns.set_style("whitegrid")

class ReportsManager:
    """Manages reports and analytics"""
    
    def __init__(self):
        """Initialize reports manager"""
        self.reports_dir = config.REPORTS_DIR
        self.reports_dir.mkdir(exist_ok=True)
    
    # ============================================================
    # ATTENDANCE REPORTS
    # ============================================================
    
    def generate_daily_report(self, date_str, class_id=None, output_format="excel"):
        """
        Generate daily attendance report
        
        Args:
            date_str: Date (YYYY-MM-DD)
            class_id: Filter by class
            output_format: "excel" or "pdf"
            
        Returns:
            dict: Report result with file path
        """
        try:
            logger.info(f"Generating daily report for {date_str}")
            
            # Get attendance records
            records = attendance_manager.get_date_range_attendance(
                date_str, date_str, class_id=class_id
            )
            
            if not records:
                return {"success": False, "message": "No attendance records found"}
            
            # Enrich with student and subject names
            for record in records:
                student = user_manager.get_user(record["student_id"])
                if student:
                    record["student_name"] = student["name"]
                    record["student_email"] = student["email"]
                
                subject = subject_manager.get_subject(record["subject_id"])
                if subject:
                    record["subject_name"] = subject["subject_name"]
            
            # Create DataFrame
            df = pd.DataFrame(records)
            
            # Generate filename
            filename = f"daily_report_{date_str}.xlsx"
            if class_id:
                filename = f"daily_report_class{class_id}_{date_str}.xlsx"
            
            file_path = self.reports_dir / filename
            
            # Export to Excel
            from app.backend.excel_db import db
            db.export_to_excel(df, str(file_path), f"Daily Report - {date_str}")
            
            logger.info(f"Daily report generated: {file_path}")
            
            return {
                "success": True,
                "message": "Report generated successfully",
                "file_path": str(file_path),
                "record_count": len(records)
            }
            
        except Exception as e:
            logger.error(f"Error generating daily report: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def generate_weekly_report(self, start_date, class_id=None):
        """Generate weekly attendance report"""
        try:
            logger.info(f"Generating weekly report from {start_date}")
            
            # Calculate end date (6 days after start)
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = start + timedelta(days=6)
            end_date = end.strftime("%Y-%m-%d")
            
            # Get attendance records
            records = attendance_manager.get_date_range_attendance(
                start_date, end_date, class_id=class_id
            )
            
            if not records:
                return {"success": False, "message": "No attendance records found"}
            
            # Enrich records
            for record in records:
                student = user_manager.get_user(record["student_id"])
                if student:
                    record["student_name"] = student["name"]
            
            # Create DataFrame
            df = pd.DataFrame(records)
            
            # Generate summary
            summary = {
                "total_records": len(df),
                "present": len(df[df["status"] == "Present"]),
                "absent": len(df[df["status"] == "Absent"]),
                "late": len(df[df["status"] == "Late"])
            }
            
            # Generate filename
            filename = f"weekly_report_{start_date}_to_{end_date}.xlsx"
            file_path = self.reports_dir / filename
            
            # Export to Excel with summary
            from app.backend.excel_db import db
            db.export_to_excel(df, str(file_path), f"Weekly Report {start_date} to {end_date}")
            
            logger.info(f"Weekly report generated: {file_path}")
            
            return {
                "success": True,
                "message": "Report generated successfully",
                "file_path": str(file_path),
                "summary": summary
            }
            
        except Exception as e:
            logger.error(f"Error generating weekly report: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def generate_monthly_report(self, year, month, class_id=None):
        """Generate monthly attendance report"""
        try:
            logger.info(f"Generating monthly report for {year}-{month:02d}")
            
            # Calculate start and end dates
            start_date = f"{year}-{month:02d}-01"
            
            # Get last day of month
            if month == 12:
                end_date = f"{year}-12-31"
            else:
                next_month = datetime(year, month + 1, 1)
                last_day = next_month - timedelta(days=1)
                end_date = last_day.strftime("%Y-%m-%d")
            
            # Get attendance records
            records = attendance_manager.get_date_range_attendance(
                start_date, end_date, class_id=class_id
            )
            
            if not records:
                return {"success": False, "message": "No attendance records found"}
            
            # Enrich records
            for record in records:
                student = user_manager.get_user(record["student_id"])
                if student:
                    record["student_name"] = student["name"]
                    record["class_id"] = student.get("class_id")
            
            # Create DataFrame
            df = pd.DataFrame(records)
            
            # Generate statistics
            stats = {
                "total_records": len(df),
                "unique_students": df["student_id"].nunique(),
                "present": len(df[df["status"] == "Present"]),
                "absent": len(df[df["status"] == "Absent"]),
                "late": len(df[df["status"] == "Late"]),
                "attendance_percentage": round(len(df[df["status"] == "Present"]) / len(df) * 100, 2) if len(df) > 0 else 0
            }
            
            # Generate filename
            filename = f"monthly_report_{year}_{month:02d}.xlsx"
            file_path = self.reports_dir / filename
            
            # Export to Excel
            from app.backend.excel_db import db
            db.export_to_excel(df, str(file_path), f"Monthly Report {year}-{month:02d}")
            
            logger.info(f"Monthly report generated: {file_path}")
            
            return {
                "success": True,
                "message": "Report generated successfully",
                "file_path": str(file_path),
                "statistics": stats
            }
            
        except Exception as e:
            logger.error(f"Error generating monthly report: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    # ============================================================
    # STUDENT REPORTS
    # ============================================================
    
    def generate_student_report(self, student_id, start_date=None, end_date=None):
        """Generate individual student attendance report"""
        try:
            logger.info(f"Generating student report for {student_id}")
            
            # Get student info
            student = user_manager.get_user(student_id)
            if not student:
                return {"success": False, "message": "Student not found"}
            
            # Get attendance records
            records = attendance_manager.get_student_attendance(
                student_id, start_date, end_date
            )
            
            # Calculate statistics
            stats = attendance_manager.calculate_attendance_percentage(
                student_id, start_date, end_date
            )
            
            # Create DataFrame
            df = pd.DataFrame(records) if records else pd.DataFrame()
            
            # Generate filename
            filename = f"student_report_{student_id}_{student['name'].replace(' ', '_')}.xlsx"
            file_path = self.reports_dir / filename
            
            # Export to Excel
            from app.backend.excel_db import db
            db.export_to_excel(df, str(file_path), f"Student Report - {student['name']}")
            
            logger.info(f"Student report generated: {file_path}")
            
            return {
                "success": True,
                "message": "Report generated successfully",
                "file_path": str(file_path),
                "student": student,
                "statistics": stats
            }
            
        except Exception as e:
            logger.error(f"Error generating student report: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    def generate_defaulter_report(self, class_id, threshold=75, start_date=None, end_date=None):
        """Generate report of students with low attendance"""
        try:
            logger.info(f"Generating defaulter report for class {class_id}")
            
            # Get defaulter list
            defaulters = attendance_manager.get_defaulter_list(
                class_id, threshold, start_date, end_date
            )
            
            if not defaulters:
                return {
                    "success": True,
                    "message": "No defaulters found",
                    "defaulters": []
                }
            
            # Create DataFrame
            df = pd.DataFrame(defaulters)
            
            # Generate filename
            filename = f"defaulters_class{class_id}_threshold{threshold}.xlsx"
            file_path = self.reports_dir / filename
            
            # Export to Excel
            from app.backend.excel_db import db
            db.export_to_excel(df, str(file_path), f"Defaulters - Class {class_id}")
            
            logger.info(f"Defaulter report generated: {file_path}")
            
            return {
                "success": True,
                "message": f"Found {len(defaulters)} defaulter(s)",
                "file_path": str(file_path),
                "defaulters": defaulters,
                "count": len(defaulters)
            }
            
        except Exception as e:
            logger.error(f"Error generating defaulter report: {e}")
            return {"success": False, "message": f"Error: {str(e)}"}
    
    # ============================================================
    # ANALYTICS & CHARTS
    # ============================================================
    
    def generate_attendance_trend_chart(self, class_id, start_date, end_date, save_path=None):
        """
        Generate attendance trend chart
        
        Returns:
            str: Path to saved chart image
        """
        try:
            logger.info("Generating attendance trend chart")
            
            # Get attendance records
            records = attendance_manager.get_date_range_attendance(
                start_date, end_date, class_id=class_id
            )
            
            if not records:
                return None
            
            # Create DataFrame
            df = pd.DataFrame(records)
            
            # Group by date and status
            daily_counts = df.groupby(['date', 'status']).size().unstack(fill_value=0)
            
            # Create figure
            plt.figure(figsize=(12, 6))
            
            # Plot lines
            if 'Present' in daily_counts.columns:
                plt.plot(daily_counts.index, daily_counts['Present'], 
                        marker='o', label='Present', color='green', linewidth=2)
            
            if 'Absent' in daily_counts.columns:
                plt.plot(daily_counts.index, daily_counts['Absent'], 
                        marker='o', label='Absent', color='red', linewidth=2)
            
            if 'Late' in daily_counts.columns:
                plt.plot(daily_counts.index, daily_counts['Late'], 
                        marker='o', label='Late', color='orange', linewidth=2)
            
            plt.xlabel('Date', fontsize=12)
            plt.ylabel('Number of Students', fontsize=12)
            plt.title(f'Attendance Trend - Class {class_id}', fontsize=14, fontweight='bold')
            plt.legend()
            plt.xticks(rotation=45)
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            # Save chart
            if save_path is None:
                save_path = self.reports_dir / f"trend_chart_class{class_id}_{start_date}_to_{end_date}.png"
            
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Trend chart saved: {save_path}")
            return str(save_path)
            
        except Exception as e:
            logger.error(f"Error generating trend chart: {e}")
            plt.close()
            return None
    
    def generate_class_comparison_chart(self, start_date, end_date, save_path=None):
        """Generate chart comparing attendance across classes"""
        try:
            logger.info("Generating class comparison chart")
            
            # Get all classes
            all_classes = class_manager.get_all_classes()
            
            if not all_classes:
                return None
            
            class_stats = []
            
            for class_data in all_classes:
                class_id = class_data["id"]
                
                # Get attendance for this class
                records = attendance_manager.get_date_range_attendance(
                    start_date, end_date, class_id=class_id
                )
                
                if records:
                    df = pd.DataFrame(records)
                    present_count = len(df[df["status"] == "Present"])
                    total_count = len(df)
                    percentage = (present_count / total_count * 100) if total_count > 0 else 0
                    
                    class_stats.append({
                        "class_name": f"{class_data['class_name']} {class_data['section']}",
                        "percentage": percentage
                    })
            
            if not class_stats:
                return None
            
            # Create bar chart
            df_stats = pd.DataFrame(class_stats)
            
            plt.figure(figsize=(10, 6))
            bars = plt.bar(df_stats["class_name"], df_stats["percentage"], 
                          color='skyblue', edgecolor='navy')
            
            # Color bars based on percentage
            for i, bar in enumerate(bars):
                if df_stats["percentage"].iloc[i] >= 90:
                    bar.set_color('green')
                elif df_stats["percentage"].iloc[i] >= 75:
                    bar.set_color('orange')
                else:
                    bar.set_color('red')
            
            plt.xlabel('Class', fontsize=12)
            plt.ylabel('Attendance Percentage (%)', fontsize=12)
            plt.title('Class-wise Attendance Comparison', fontsize=14, fontweight='bold')
            plt.xticks(rotation=45)
            plt.ylim(0, 100)
            plt.grid(axis='y', alpha=0.3)
            plt.tight_layout()
            
            # Save chart
            if save_path is None:
                save_path = self.reports_dir / f"class_comparison_{start_date}_to_{end_date}.png"
            
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Class comparison chart saved: {save_path}")
            return str(save_path)
            
        except Exception as e:
            logger.error(f"Error generating class comparison chart: {e}")
            plt.close()
            return None
    
    def generate_status_pie_chart(self, class_id, start_date, end_date, save_path=None):
        """Generate pie chart of attendance status distribution"""
        try:
            logger.info("Generating status pie chart")
            
            # Get attendance records
            records = attendance_manager.get_date_range_attendance(
                start_date, end_date, class_id=class_id
            )
            
            if not records:
                return None
            
            # Create DataFrame
            df = pd.DataFrame(records)
            
            # Count by status
            status_counts = df['status'].value_counts()
            
            # Create pie chart
            plt.figure(figsize=(8, 8))
            colors = {'Present': 'green', 'Absent': 'red', 'Late': 'orange'}
            pie_colors = [colors.get(status, 'gray') for status in status_counts.index]
            
            plt.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%',
                   colors=pie_colors, startangle=90, textprops={'fontsize': 12})
            
            plt.title(f'Attendance Status Distribution - Class {class_id}', 
                     fontsize=14, fontweight='bold')
            plt.axis('equal')
            
            # Save chart
            if save_path is None:
                save_path = self.reports_dir / f"status_pie_chart_class{class_id}_{start_date}_to_{end_date}.png"
            
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Status pie chart saved: {save_path}")
            return str(save_path)
            
        except Exception as e:
            logger.error(f"Error generating status pie chart: {e}")
            plt.close()
            return None
    
    # ============================================================
    # SUMMARY STATISTICS
    # ============================================================
    
    def get_overall_statistics(self, start_date=None, end_date=None):
        """Get overall system statistics"""
        try:
            # Default to last 30 days if no dates provided
            if end_date is None:
                end_date = date.today().strftime("%Y-%m-%d")
            if start_date is None:
                start = date.today() - timedelta(days=30)
                start_date = start.strftime("%Y-%m-%d")
            
            # Get all attendance records
            records = attendance_manager.get_date_range_attendance(start_date, end_date)
            
            if not records:
                return {
                    "total_records": 0,
                    "unique_students": 0,
                    "present": 0,
                    "absent": 0,
                    "late": 0,
                    "percentage": 0.0
                }
            
            df = pd.DataFrame(records)
            
            stats = {
                "total_records": len(df),
                "unique_students": df["student_id"].nunique(),
                "unique_classes": df["class_id"].nunique(),
                "unique_subjects": df["subject_id"].nunique(),
                "present": len(df[df["status"] == "Present"]),
                "absent": len(df[df["status"] == "Absent"]),
                "late": len(df[df["status"] == "Late"]),
                "percentage": round(len(df[df["status"] == "Present"]) / len(df) * 100, 2),
                "face_recognition_marks": len(df[df["method"] == "Face Recognition"]),
                "manual_marks": len(df[df["method"] == "Manual"])
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting overall statistics: {e}")
            return None
    
    def get_class_statistics(self, class_id, start_date=None, end_date=None):
        """Get statistics for a specific class"""
        try:
            # Get attendance records
            records = attendance_manager.get_date_range_attendance(
                start_date, end_date, class_id=class_id
            )
            
            if not records:
                return None
            
            df = pd.DataFrame(records)
            
            stats = {
                "class_id": class_id,
                "total_records": len(df),
                "unique_students": df["student_id"].nunique(),
                "present": len(df[df["status"] == "Present"]),
                "absent": len(df[df["status"] == "Absent"]),
                "late": len(df[df["status"] == "Late"]),
                "percentage": round(len(df[df["status"] == "Present"]) / len(df) * 100, 2),
                "average_daily_attendance": len(df) / df["date"].nunique() if df["date"].nunique() > 0 else 0
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting class statistics: {e}")
            return None

# ============================================================
# GLOBAL INSTANCE
# ============================================================
reports_manager = ReportsManager()

# ============================================================
# CONVENIENCE FUNCTIONS
# ============================================================

def generate_daily_report(date_str, class_id=None):
    """Shortcut to generate daily report"""
    return reports_manager.generate_daily_report(date_str, class_id)

def generate_monthly_report(year, month, class_id=None):
    """Shortcut to generate monthly report"""
    return reports_manager.generate_monthly_report(year, month, class_id)

def get_overall_stats():
    """Shortcut to get overall statistics"""
    return reports_manager.get_overall_statistics()

if __name__ == "__main__":
    print("=" * 60)
    print("Reports & Analytics Module Test")
    print("=" * 60)
    print(f"Reports Directory: {reports_manager.reports_dir}")
    
    # Test getting statistics
    print("\nGetting overall statistics...")
    stats = reports_manager.get_overall_statistics()
    if stats:
        print(f"  Total Records: {stats['total_records']}")
        print(f"  Attendance %: {stats['percentage']}%")
    
    print()
    print("=" * 60)
    print("✓ Reports & Analytics Module ready!")
    print("=" * 60)
