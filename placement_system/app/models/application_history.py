"""
Application Status History Model
Tracks complete lifecycle of student applications with timestamped transitions
"""
from datetime import datetime
from app.models import db


class ApplicationStatusHistory(db.Model):
    """
    Records every status change in the application lifecycle
    
    Provides complete audit trail of application progression from
    Applied → Shortlisted → Interview → Selected/Rejected
    
    Why separate history table?
    - Complete audit trail (who changed what when)
    - Analytics on application pipeline
    - Student transparency (see full journey)
    - Compliance and reporting
    """
    __tablename__ = 'application_status_history'
    
    # Primary Key
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign Keys
    application_id = db.Column(
        db.Integer, 
        db.ForeignKey('application_info.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Status Information
    status = db.Column(
        db.String(50), 
        nullable=False,
        index=True
    )
    """
    Valid statuses:
    - 'Applied': Initial application submitted
    - 'Shortlisted': Company reviewed and shortlisted
    - 'Interview Scheduled': Interview date/time set
    - 'Interview Completed': Interview done, awaiting decision
    - 'Selected': Student selected for the job
    - 'Rejected': Application rejected
    - 'Withdrawn': Student withdrew application
    - 'Offer Accepted': Student accepted the offer
    - 'Offer Declined': Student declined the offer
    """
    
    # Change Metadata
    changed_by_user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id', ondelete='SET NULL'),
        nullable=True  # NULL if system-generated
    )
    
    changed_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True
    )
    
    # Additional Information
    notes = db.Column(db.Text, nullable=True)
    """
    Optional notes explaining the status change:
    - Shortlisted: "Strong technical background"
    - Interview Scheduled: "Interview on 2025-12-25 at 10:00 AM"
    - Rejected: "Insufficient project experience"
    - Selected: "Excellent performance in all rounds"
    """
    
    interview_date = db.Column(db.DateTime, nullable=True)
    """Interview date/time if status is 'Interview Scheduled'"""
    
    interview_location = db.Column(db.String(255), nullable=True)
    """Interview location/link (e.g., "Room 301" or "Zoom link")"""

    interviewer_name = db.Column(db.String(255), nullable=True)
    """Name of the interviewer or panel lead"""
    
    feedback = db.Column(db.Text, nullable=True)
    """Interview feedback (visible to admin, optionally to student)"""
    
    # Relationships
    application = db.relationship(
        'Application',
        back_populates='status_history'
    )
    
    changed_by = db.relationship(
        'User',
        foreign_keys=[changed_by_user_id],
        backref='status_changes_made'
    )
    
    # Indexes for common queries
    __table_args__ = (
        db.Index('idx_app_status_time', 'application_id', 'changed_at'),
        db.Index('idx_status_time', 'status', 'changed_at'),
    )
    
    def __repr__(self):
        return f'<ApplicationStatusHistory {self.application_id}: {self.status} at {self.changed_at}>'
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'application_id': self.application_id,
            'status': self.status,
            'changed_at': self.changed_at.isoformat() if self.changed_at else None,
            'changed_by': self.changed_by.name if self.changed_by else 'System',
            'notes': self.notes,
            'interview_date': self.interview_date.isoformat() if self.interview_date else None,
            'interview_location': self.interview_location,
            'interviewer_name': self.interviewer_name,
            'feedback': self.feedback
        }
    
    @staticmethod
    def get_valid_statuses():
        """Get list of all valid status values (normalized to core workflow)"""
        return [
            'Applied',
            'Shortlisted',
            'Interview Scheduled',
            'Rejected',
            'Selected'
        ]
    
    @staticmethod
    def get_status_color(status):
        """Get Bootstrap color class for status"""
        status_colors = {
            'Applied': 'primary',
            'Shortlisted': 'info',
            'Selected': 'success',
            'Rejected': 'danger'
        }
        return status_colors.get(status, 'secondary')
    
    @staticmethod
    def get_status_icon(status):
        """Get emoji icon for status"""
        status_icons = {
            'Applied': '📝',
            'Shortlisted': '✨',
            'Selected': '🎉',
            'Rejected': '❌'
        }
        return status_icons.get(status, '📌')
    
    def get_time_ago(self):
        """Get human-readable time since status change"""
        if not self.changed_at:
            return 'Unknown'
        
        delta = datetime.utcnow() - self.changed_at
        
        if delta.days > 365:
            return f'{delta.days // 365} year{"s" if delta.days // 365 > 1 else ""} ago'
        elif delta.days > 30:
            return f'{delta.days // 30} month{"s" if delta.days // 30 > 1 else ""} ago'
        elif delta.days > 0:
            return f'{delta.days} day{"s" if delta.days > 1 else ""} ago'
        elif delta.seconds > 3600:
            return f'{delta.seconds // 3600} hour{"s" if delta.seconds // 3600 > 1 else ""} ago'
        elif delta.seconds > 60:
            return f'{delta.seconds // 60} minute{"s" if delta.seconds // 60 > 1 else ""} ago'
        else:
            return 'Just now'
