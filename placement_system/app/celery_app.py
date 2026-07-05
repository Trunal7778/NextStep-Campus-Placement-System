"""
Celery Configuration and Tasks
Background job processing for emails, reports, and async operations
"""
from celery import Celery
from flask import current_app
from flask_mail import Message
from app import mail


def make_celery(app):
    """
    Create Celery instance and configure it with Flask app
    """
    celery = Celery(
        app.import_name,
        backend=app.config.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0'),
        broker=app.config.get('CELERY_BROKER_URL', 'redis://localhost:6379/0')
    )
    
    celery.conf.update(app.config)
    
    class ContextTask(celery.Task):
        """Make celery tasks work with Flask app context"""
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
    
    celery.Task = ContextTask
    return celery


# Celery instance (initialized in app factory)
celery_app = None


@celery_app.task(name='send_email')
def send_email_async(subject, recipients, body, html=None, sender=None):
    """
    Send email asynchronously
    
    Args:
        subject: Email subject
        recipients: List of recipient emails
        body: Plain text email body
        html: HTML email body (optional)
        sender: Sender email (optional, uses default)
    """
    try:
        msg = Message(
            subject=subject,
            recipients=recipients if isinstance(recipients, list) else [recipients],
            body=body,
            html=html,
            sender=sender or current_app.config.get('MAIL_DEFAULT_SENDER')
        )
        
        mail.send(msg)
        current_app.logger.info(f"Email sent successfully: {subject} to {recipients}")
        return {'status': 'success', 'recipients': recipients}
        
    except Exception as e:
        current_app.logger.error(f"Failed to send email: {str(e)}")
        return {'status': 'failed', 'error': str(e)}


@celery_app.task(name='send_bulk_email')
def send_bulk_email_async(subject, recipients_list, body_template, data_dict):
    """
    Send bulk emails with personalization
    
    Args:
        subject: Email subject
        recipients_list: List of (email, name) tuples
        body_template: Email template string with {placeholders}
        data_dict: Dictionary of data to personalize emails
    """
    results = []
    
    for email, name in recipients_list:
        try:
            personalized_body = body_template.format(
                name=name,
                **data_dict
            )
            
            send_email_async.delay(
                subject=subject,
                recipients=[email],
                body=personalized_body
            )
            
            results.append({'email': email, 'status': 'queued'})
            
        except Exception as e:
            current_app.logger.error(f"Failed to queue email for {email}: {str(e)}")
            results.append({'email': email, 'status': 'failed', 'error': str(e)})
    
    return {'total': len(recipients_list), 'results': results}


@celery_app.task(name='generate_placement_report')
def generate_placement_report_async(year, department=None):
    """
    Generate placement report for given year/department
    
    Args:
        year: Academic year
        department: Department filter (optional)
    """
    from app.services.placement_service import PlacementService
    import pandas as pd
    from datetime import datetime
    
    try:
        # Get placement data
        data = PlacementService.get_placement_statistics(year, department)
        
        # Create DataFrame
        df = pd.DataFrame(data)
        
        # Generate Excel file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'placement_report_{year}_{timestamp}.xlsx'
        filepath = f'instance/reports/{filename}'
        
        df.to_excel(filepath, index=False, engine='openpyxl')
        
        current_app.logger.info(f"Report generated successfully: {filename}")
        return {'status': 'success', 'filepath': filepath, 'filename': filename}
        
    except Exception as e:
        current_app.logger.error(f"Report generation failed: {str(e)}")
        return {'status': 'failed', 'error': str(e)}


@celery_app.task(name='send_application_notification')
def send_application_notification(application_id, status):
    """
    Send notification when application status changes
    
    Args:
        application_id: Application ID
        status: New application status
    """
    from app.models import Application, Student
    
    try:
        application = Application.query.get(application_id)
        if not application:
            return {'status': 'failed', 'error': 'Application not found'}
        
        student = Student.query.get(application.student_id)
        job = application.job
        
        # Prepare email content
        subject = f"Application Status Update: {job.title}"
        
        status_messages = {
            'shortlisted': 'Congratulations! You have been shortlisted.',
            'rejected': 'Unfortunately, your application was not successful this time.',
            'selected': 'Congratulations! You have been selected for the position.',
            'interview_scheduled': 'Your interview has been scheduled.'
        }
        
        body = f"""
Dear {student.name},

Your application status for {job.title} at {job.company.name} has been updated.

Status: {status.upper()}
{status_messages.get(status, '')}

For more details, please visit your dashboard.

Best regards,
Placement Cell Team
        """
        
        send_email_async.delay(
            subject=subject,
            recipients=[student.user.email],
            body=body
        )
        
        return {'status': 'success', 'application_id': application_id}
        
    except Exception as e:
        current_app.logger.error(f"Notification failed: {str(e)}")
        return {'status': 'failed', 'error': str(e)}


@celery_app.task(name='cleanup_old_files')
def cleanup_old_files():
    """
    Periodic task to clean up old uploaded files
    Runs daily to remove files older than 1 year
    """
    import os
    from datetime import datetime, timedelta
    
    try:
        upload_folder = current_app.config['UPLOAD_FOLDER']
        cutoff_date = datetime.now() - timedelta(days=365)
        deleted_count = 0
        
        for filename in os.listdir(upload_folder):
            filepath = os.path.join(upload_folder, filename)
            
            if os.path.isfile(filepath):
                file_modified = datetime.fromtimestamp(os.path.getmtime(filepath))
                
                if file_modified < cutoff_date:
                    os.remove(filepath)
                    deleted_count += 1
        
        current_app.logger.info(f"Cleanup completed: {deleted_count} files removed")
        return {'status': 'success', 'deleted_count': deleted_count}
        
    except Exception as e:
        current_app.logger.error(f"Cleanup failed: {str(e)}")
        return {'status': 'failed', 'error': str(e)}


@celery_app.task(name='database_backup')
def database_backup():
    """
    Create database backup
    Runs daily
    """
    import subprocess
    from datetime import datetime
    
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = f'backups/db_backup_{timestamp}.sql'
        
        # PostgreSQL backup command
        db_url = current_app.config.get('DATABASE_URL')
        if db_url and 'postgresql' in db_url:
            subprocess.run([
                'pg_dump',
                db_url,
                '-f', backup_file
            ], check=True)
            
            current_app.logger.info(f"Database backup created: {backup_file}")
            return {'status': 'success', 'backup_file': backup_file}
        else:
            return {'status': 'skipped', 'reason': 'Not using PostgreSQL'}
            
    except Exception as e:
        current_app.logger.error(f"Backup failed: {str(e)}")
        return {'status': 'failed', 'error': str(e)}


# Celery Beat Schedule (Periodic Tasks)
CELERY_BEAT_SCHEDULE = {
    'cleanup-old-files-daily': {
        'task': 'cleanup_old_files',
        'schedule': 86400.0,  # Daily (24 hours)
    },
    'database-backup-daily': {
        'task': 'database_backup',
        'schedule': 86400.0,  # Daily
    },
}
