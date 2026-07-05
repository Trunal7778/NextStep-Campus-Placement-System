"""
Notification Service
Lightweight helper to send user notifications with safe error handling and email integration.
"""
from typing import Optional, Dict
from flask import current_app, render_template
from app.models import db, Notification


def send_notification(
    user_id: int,
    title: str,
    message: str,
    type: str = 'info',
    link: Optional[str] = None,
    send_email: bool = False,
    email_template: Optional[str] = None,
    email_data: Optional[Dict] = None
) -> bool:
    """Persist a notification for a user and optionally send email.

    Args:
        user_id: ID of the user to notify
        title: Notification title
        message: Notification message
        type: Notification type (info, success, warning, error)
        link: Optional URL link for the notification
        send_email: Whether to send an email notification
        email_template: Email template name (e.g., 'application_status_update')
        email_data: Dictionary of data for email template rendering
    
    Returns True on success; logs and returns False on failure.
    """
    try:
        # Create in-app notification
        note = Notification(
            user_id=user_id,
            title=title,
            message=message,
            type=type,
            link=link
        )
        db.session.add(note)
        db.session.commit()
        
        # Send email if requested
        if send_email and email_template and email_data:
            from app.models import User
            user = User.query.get(user_id)
            if user and user.email:
                send_email_notification(
                    recipient_email=user.email,
                    recipient_name=user.name,
                    subject=title,
                    template=email_template,
                    data=email_data
                )
        
        return True
    except Exception:
        db.session.rollback()
        current_app.logger.exception('Failed to create notification for user %s', user_id)
        return False


def send_email_notification(
    recipient_email: str,
    recipient_name: str,
    subject: str,
    template: str,
    data: Dict
) -> bool:
    """
    Send HTML email notification using templates
    
    Args:
        recipient_email: Recipient email address
        recipient_name: Recipient name
        subject: Email subject
        template: Template name (without .html extension)
        data: Dictionary of data for template rendering
    
    Returns:
        True if email queued successfully, False otherwise
    """
    try:
        # Render HTML email from template
        html_body = render_template(f'emails/{template}.html', **data)
        
        # Queue email for async sending via Celery
        try:
            from app.celery_app import send_email_async
            send_email_async.delay(
                subject=subject,
                recipients=[recipient_email],
                body=data.get('message', ''),  # Fallback plain text
                html=html_body
            )
            current_app.logger.info(f"Email queued for {recipient_email}: {subject}")
            return True
        except Exception as celery_error:
            # If Celery is not available, try synchronous sending
            current_app.logger.warning(f"Celery not available, sending email synchronously: {celery_error}")
            from flask_mail import Message
            from app import mail
            
            msg = Message(
                subject=subject,
                recipients=[recipient_email],
                body=data.get('message', ''),
                html=html_body,
                sender=current_app.config.get('MAIL_DEFAULT_SENDER')
            )
            mail.send(msg)
            current_app.logger.info(f"Email sent synchronously to {recipient_email}: {subject}")
            return True
            
    except Exception as e:
        current_app.logger.error(f"Failed to send email to {recipient_email}: {str(e)}")
        return False


def send_welcome_email(user_id: int, user_name: str, user_email: str, role: str) -> bool:
    """Send welcome email to newly registered user"""
    return send_email_notification(
        recipient_email=user_email,
        recipient_name=user_name,
        subject="Welcome to UpsidePath Technologies Placement System",
        template='welcome',
        data={
            'user_name': user_name,
            'role': role.capitalize(),
            'dashboard_url': f"{current_app.config.get('BASE_URL', '')}/{role}/dashboard"
        }
    )


def send_approval_email(user_id: int, user_name: str, user_email: str, role: str) -> bool:
    """Send account approval email"""
    return send_email_notification(
        recipient_email=user_email,
        recipient_name=user_name,
        subject="Your Account Has Been Approved",
        template='account_approved',
        data={
            'user_name': user_name,
            'role': role.capitalize(),
            'login_url': f"{current_app.config.get('BASE_URL', '')}/auth/login"
        }
    )


def send_interview_email(
    student_id: int,
    student_name: str,
    student_email: str,
    job_title: str,
    company_name: str,
    interview_date: str,
    interview_time: str,
    interview_mode: str,
    interview_venue: str = None
) -> bool:
    """Send interview scheduled email"""
    return send_email_notification(
        recipient_email=student_email,
        recipient_name=student_name,
        subject=f"Interview Scheduled - {job_title}",
        template='interview_scheduled',
        data={
            'student_name': student_name,
            'job_title': job_title,
            'company_name': company_name,
            'interview_date': interview_date,
            'interview_time': interview_time,
            'interview_mode': interview_mode,
            'interview_venue': interview_venue or 'To be confirmed',
            'application_url': f"{current_app.config.get('BASE_URL', '')}/student/my-applications"
        }
    )


def send_application_status_email(
    student_id: int,
    student_name: str,
    student_email: str,
    job_title: str,
    company_name: str,
    old_status: str,
    new_status: str,
    feedback: str = None
) -> bool:
    """Send application status update email"""
    return send_email_notification(
        recipient_email=student_email,
        recipient_name=student_name,
        subject=f"Application Status Update - {job_title}",
        template='application_status_update',
        data={
            'student_name': student_name,
            'job_title': job_title,
            'company_name': company_name,
            'old_status': old_status,
            'new_status': new_status,
            'feedback': feedback,
            'application_url': f"{current_app.config.get('BASE_URL', '')}/student/my-applications"
        }
    )


def send_new_application_email(
    company_email: str,
    company_name: str,
    job_title: str,
    student_name: str,
    student_cgpa: float,
    student_branch: str,
    application_url: str
) -> bool:
    """Send new application notification to company"""
    return send_email_notification(
        recipient_email=company_email,
        recipient_name=company_name,
        subject=f"New Application for {job_title}",
        template='new_application',
        data={
            'company_name': company_name,
            'job_title': job_title,
            'student_name': student_name,
            'student_cgpa': student_cgpa,
            'student_branch': student_branch,
            'application_url': application_url
        }
    )


def send_password_reset_email(
    user_email: str,
    user_name: str,
    reset_token: str
) -> bool:
    """Send password reset email"""
    return send_email_notification(
        recipient_email=user_email,
        recipient_name=user_name,
        subject="Password Reset Request",
        template='password_reset',
        data={
            'user_name': user_name,
            'reset_url': f"{current_app.config.get('BASE_URL', '')}/auth/reset-password/{reset_token}"
        }
    )
