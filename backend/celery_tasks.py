from extensions import celery, db
from models import PlacementDrive, Application
from datetime import datetime, timedelta
import csv
import os

@celery.task
def send_daily_reminders():
    # Find active drives ending in the next 24 hours
    now = datetime.utcnow()
    tomorrow = now + timedelta(days=1)
    
    # Needs app context directly depending on execution
    print(f"Daily Reminder Triggered: Checking drives between {now} and {tomorrow}")
    
    # Example logic (would iterate users connected via webhook etc.)
    return "Reminders dispatched"

@celery.task
def generate_monthly_report():
    print("Generating monthly activity HTML report for the Admin...")
    # Render jinja2 HTML string and dispatch via email/smtp
    return "Monthly report generated"

@celery.task
def export_student_applications_csv(student_id):
    print(f"Exporting applications for student_id: {student_id}")
    apps = Application.query.filter_by(student_id=student_id).all()
    
    filename = f"export_{student_id}_{int(datetime.utcnow().timestamp())}.csv"
    path = os.path.join(os.path.dirname(__file__), 'static', 'exports', filename)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    with open(path, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Company Name', 'Drive Title', 'Application Status', 'Applied On'])
        for app in apps:
            writer.writerow([
                app.drive.company.company_name,
                app.drive.job_title,
                app.status,
                app.applied_on.isoformat()
            ])
            
    print(f"Export CSV saved to {path}")
    return filename
