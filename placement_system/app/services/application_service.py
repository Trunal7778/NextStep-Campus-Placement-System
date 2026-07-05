"""
Application Service
Handles job application operations and lifecycle management
"""
from typing import Optional, Tuple, List
from datetime import datetime
from flask import current_app
from app.models import db, Application, Job, StudentProfile, User
from app.models.application_history import ApplicationStatusHistory
from app.services.job_service import JobService


class ApplicationService:
    """
    Service class for application operations and lifecycle management
    
    Handles:
    - Application submission
    - Status transitions with validation
    - Automatic history tracking
    - Application analytics and pipeline metrics
    """
    
    @staticmethod
    def submit_application(
        student_id: int, 
        job_id: int,
        linkedin_profile: Optional[str] = None,
        portfolio_url: Optional[str] = None,
        cover_letter: Optional[str] = None,
        expected_salary: Optional[str] = None,
        availability_date: Optional[datetime] = None,
        additional_notes: Optional[str] = None
    ) -> Tuple[bool, Optional[Application], Optional[str]]:
        """
        Submit a job application with additional information
        
        Args:
            student_id: Student profile ID
            job_id: Job ID
            linkedin_profile: LinkedIn profile URL
            portfolio_url: Portfolio or personal website URL
            cover_letter: Cover letter text
            expected_salary: Expected salary range
            availability_date: Date when student can start
            additional_notes: Any additional information
            
        Returns:
            Tuple of (success, application_object, error_message)
        """
        # Validate student
        student = StudentProfile.query.get(student_id)
        if not student:
            return False, None, "Student profile not found"
        
        # Check if student is approved
        if not student.user.approved:
            return False, None, "Student not approved yet. Await admin approval."
        
        # Validate job
        job = Job.query.get(job_id)
        if not job:
            return False, None, "Job not found"
        
        if not job.is_active:
            return False, None, "Job is no longer active"
        
        # Check eligibility
        if not JobService.is_student_eligible(student, job):
            return False, None, "You are not eligible for this job"
        
        # Check if already applied
        existing = Application.query.filter_by(
            student_id=student_id,
            job_id=job_id
        ).first()
        
        if existing:
            return False, None, "Already applied to this job"
        
        try:
            # Use correct column name current_status to avoid invalid keyword errors
            application = Application(
                student_id=student_id,
                job_id=job_id,
                current_status=Application.STATUS_APPLIED,
                linkedin_profile=linkedin_profile,
                portfolio_url=portfolio_url,
                cover_letter=cover_letter,
                expected_salary=expected_salary,
                availability_date=availability_date,
                additional_notes=additional_notes
            )
            
            db.session.add(application)
            db.session.commit()
            
            return True, application, None
            
        except Exception as e:
            db.session.rollback()
            return False, None, f"Failed to submit application: {str(e)}"

    @staticmethod
    def update_status(
        application_id: int,
        new_status: str,
        changed_by_user_id: int,
        notes: Optional[str] = None,
        interview_date: Optional[datetime] = None,
        interview_location: Optional[str] = None,
        interviewer_name: Optional[str] = None,
        feedback: Optional[str] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Update application status with validation and history tracking
        
        Args:
            application_id: Application ID
            new_status: New status value
            changed_by_user_id: User making the change
            notes: Optional notes explaining the change
            interview_date: Interview date (if scheduling interview)
            interview_location: Interview location/link
            feedback: Interview feedback or rejection reason
            
        Returns:
            Tuple of (success, error_message)
        """
        try:
            # Get application
            application = Application.query.get(application_id)
            if not application:
                return False, "Application not found"
            
            # Validate new status against valid statuses
            if new_status not in ApplicationStatusHistory.get_valid_statuses():
                return False, f"Invalid status: {new_status}"
            
            # Check if transition is allowed
            valid_transitions = Application.get_valid_status_transitions()
            allowed_statuses = valid_transitions.get(application.current_status, [])
            
            if new_status != application.current_status and new_status not in allowed_statuses:
                return False, (
                    f"Invalid status transition from '{application.current_status}' to '{new_status}'. "
                    f"Allowed transitions: {', '.join(allowed_statuses) if allowed_statuses else 'None (terminal status)'}"
                )
            
            # Validate user has permission to make this change
            user = User.query.get(changed_by_user_id)
            if not user:
                return False, "User not found"
            
            # Only companies and admins can update application status
            if user.role not in ['company', 'admin']:
                return False, "Only companies and admins can update application status"
            
            # For company users, ensure they own the job
            if user.role == 'company':
                if application.job.company_id != user.company_profile.id:
                    return False, "You can only update applications for your own jobs"
            
            # Update application status
            old_status = application.current_status
            application.current_status = new_status
            application.updated_at = datetime.utcnow()
            
            # Create history entry
            history = ApplicationStatusHistory(
                application_id=application.id,
                status=new_status,
                changed_by_user_id=changed_by_user_id,
                changed_at=datetime.utcnow(),
                notes=notes or f"Status changed from {old_status} to {new_status}",
                interview_date=interview_date,
                interview_location=interview_location,
                interviewer_name=interviewer_name,
                feedback=feedback
            )
            
            db.session.add(history)
            db.session.commit()
            
            current_app.logger.info(
                f"Application {application_id} status updated: {old_status} → {new_status} "
                f"by user {changed_by_user_id}"
            )
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error updating application status: {str(e)}")
            return False, f"Error updating status: {str(e)}"
    
    @staticmethod
    def bulk_update_status(
        application_ids: List[int],
        new_status: str,
        changed_by_user_id: int,
        notes: Optional[str] = None
    ) -> Tuple[int, List[str]]:
        """
        Update status for multiple applications at once
        
        Args:
            application_ids: List of application IDs
            new_status: New status for all applications
            changed_by_user_id: User making the changes
            notes: Optional notes for all changes
            
        Returns:
            Tuple of (success_count, error_messages)
        """
        success_count = 0
        errors = []
        
        for app_id in application_ids:
            success, error = ApplicationService.update_status(
                app_id, new_status, changed_by_user_id, notes
            )
            if success:
                success_count += 1
            else:
                errors.append(f"Application {app_id}: {error}")
        
        return success_count, errors
    
    @staticmethod
    def schedule_interview(
        application_id: int,
        interview_date: datetime,
        interview_location: str,
        changed_by_user_id: int,
        interviewer_name: Optional[str] = None,
        notes: Optional[str] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Schedule interview for application
        
        Args:
            application_id: Application ID
            interview_date: Interview date and time
            interview_location: Interview location or virtual link
            changed_by_user_id: User scheduling the interview
            notes: Additional notes
            
        Returns:
            Tuple of (success, error_message)
        """
        return ApplicationService.update_status(
            application_id=application_id,
            new_status=Application.STATUS_INTERVIEW_SCHEDULED,
            changed_by_user_id=changed_by_user_id,
            notes=notes or f"Interview scheduled for {interview_date.strftime('%B %d, %Y at %I:%M %p')}",
            interview_date=interview_date,
            interview_location=interview_location,
            interviewer_name=interviewer_name
        )

    @staticmethod
    def get_application_timeline(application_id: int) -> List[dict]:
        """
        Get complete status history for an application
        
        Args:
            application_id: Application ID
            
        Returns:
            List of status history dictionaries
        """
        application = Application.query.get(application_id)
        if not application:
            return []
        
        return [status.to_dict() for status in application.get_timeline()]
    
    @staticmethod
    def get_applications_by_status(
        job_id: Optional[int] = None,
        status: Optional[str] = None,
        student_id: Optional[int] = None
    ) -> List[Application]:
        """
        Get applications filtered by job, status, or student
        
        Args:
            job_id: Filter by job ID
            status: Filter by current status
            student_id: Filter by student ID
            
        Returns:
            List of applications
        """
        query = Application.query
        
        if job_id:
            query = query.filter_by(job_id=job_id)
        
        if status:
            query = query.filter_by(current_status=status)
        
        if student_id:
            query = query.filter_by(student_id=student_id)
        
        return query.order_by(Application.updated_at.desc()).all()
    
    @staticmethod
    def shortlist_application(application_id: int, company_user_id: int) -> Tuple[bool, Optional[str]]:
        """
        Shortlist an application (company action) - Legacy method, use update_status instead
        
        Args:
            application_id: Application ID
            company_user_id: Company user ID (for authorization)
            
        Returns:
            Tuple of (success, error_message)
        """
        return ApplicationService.update_status(
            application_id,
            Application.STATUS_SHORTLISTED,
            company_user_id,
            "Application shortlisted for review"
        )
    
    @staticmethod
    def reject_application(application_id: int, company_user_id: int, reason: Optional[str] = None) -> Tuple[bool, Optional[str]]:
        """
        Reject an application (company action) - Legacy method, use update_status instead
            
        Args:
            application_id: Application ID
            company_user_id: Company user ID (for authorization)
            reason: Rejection reason
            
        Returns:
            Tuple of (success, error_message)
        """
        return ApplicationService.update_status(
            application_id,
            Application.STATUS_REJECTED,
            company_user_id,
            notes=reason or "Application rejected",
            feedback=reason
        )
    
    @staticmethod
    def get_applications_for_job(job_id: int) -> list:
        """
        Get all applications for a job
        
        Args:
            job_id: Job ID
            
        Returns:
            List of applications
        """
        return Application.query.filter_by(job_id=job_id).order_by(
            Application.applied_at.desc()
        ).all()
    
    @staticmethod
    def get_applications_by_student(student_id: int) -> list:
        """
        Get all applications by a student
        
        Args:
            student_id: Student profile ID
            
        Returns:
            List of applications
        """
        return Application.query.filter_by(student_id=student_id).order_by(
            Application.applied_at.desc()
        ).all()
    
    @staticmethod
    def get_application_stats(job_id: int) -> dict:
        """
        Get application statistics for a job with all status counts
        
        Args:
            job_id: Job ID
            
        Returns:
            Dictionary with application counts by status
        """
        query = Application.query.filter_by(job_id=job_id) if job_id else Application.query
        
        total = query.count() or 0
        
        # Count by status
        stats = {
            'total': total,
            'by_status': {}
        }
        
        for status in ApplicationStatusHistory.get_valid_statuses():
            count = query.filter_by(current_status=status).count()
            if count > 0:
                stats['by_status'][status] = {
                    'count': count,
                    'percentage': round((count / total * 100) if total > 0 else 0, 2)
                }
        
        # Active vs terminal
        active_count = query.filter(
            Application.current_status.in_([
                Application.STATUS_APPLIED,
                Application.STATUS_UNDER_REVIEW,
                Application.STATUS_SHORTLISTED,
                Application.STATUS_INTERVIEW_SCHEDULED,
                Application.STATUS_INTERVIEW_COMPLETED,
                Application.STATUS_OFFER_EXTENDED
            ])
        ).count()
        
        stats['active_applications'] = active_count
        stats['closed_applications'] = total - active_count
        
        return stats
    
    @staticmethod
    def get_pipeline_metrics(job_id: Optional[int] = None) -> dict:
        """
        Get placement pipeline conversion metrics
        
        Args:
            job_id: Optional job ID to filter by
            
        Returns:
            Dictionary with conversion rates between stages
        """
        query = Application.query
        
        if job_id:
            query = query.filter_by(job_id=job_id)
        
        total = query.count() or 0
        applied = query.filter_by(current_status=Application.STATUS_APPLIED).count()
        shortlisted = query.filter(
            Application.current_status.in_([
                Application.STATUS_SHORTLISTED,
                Application.STATUS_INTERVIEW_SCHEDULED,
                Application.STATUS_INTERVIEW_COMPLETED,
                Application.STATUS_SELECTED,
                Application.STATUS_OFFER_EXTENDED,
                Application.STATUS_OFFER_ACCEPTED,
                Application.STATUS_JOINED
            ])
        ).count()
        interviewed = query.filter(
            Application.current_status.in_([
                Application.STATUS_INTERVIEW_COMPLETED,
                Application.STATUS_SELECTED,
                Application.STATUS_OFFER_EXTENDED,
                Application.STATUS_OFFER_ACCEPTED,
                Application.STATUS_JOINED
            ])
        ).count()
        selected = query.filter(
            Application.current_status.in_([
                Application.STATUS_SELECTED,
                Application.STATUS_OFFER_EXTENDED,
                Application.STATUS_OFFER_ACCEPTED,
                Application.STATUS_JOINED
            ])
        ).count()
        joined = query.filter_by(current_status=Application.STATUS_JOINED).count()
        
        return {
            'total_applications': total,
            'stages': {
                'applied': applied,
                'shortlisted': shortlisted,
                'interviewed': interviewed,
                'selected': selected,
                'joined': joined
            },
            'conversion_rates': {
                'shortlist_rate': round((shortlisted / total * 100) if total > 0 else 0, 2),
                'interview_rate': round((interviewed / shortlisted * 100) if shortlisted > 0 else 0, 2),
                'selection_rate': round((selected / interviewed * 100) if interviewed > 0 else 0, 2),
                'join_rate': round((joined / selected * 100) if selected > 0 else 0, 2),
                'overall_success_rate': round((joined / total * 100) if total > 0 else 0, 2)
            }
        }
