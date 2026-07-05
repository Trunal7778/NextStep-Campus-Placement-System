"""
Application Model
Represents student applications to jobs with complete lifecycle tracking
"""
from datetime import datetime
from app.models import db


class Application(db.Model):
    """
    Job application model linking students to jobs
    
    Tracks complete application lifecycle from submission to final outcome
    with timestamped status history for transparency and analytics.
    
    Attributes:
        id: Primary key
        student_id: Foreign key to StudentProfile
        job_id: Foreign key to Job
        current_status: Current application status
        applied_at: Application submission timestamp
        updated_at: Last update timestamp
        
    Relationships:
        student_profile: Many-to-one with StudentProfile
        job: Many-to-one with Job
        status_history: One-to-many with ApplicationStatusHistory
    """
    
    __tablename__ = 'application_info'
    
    # Application status constants
    STATUS_APPLIED = 'Applied'
    STATUS_UNDER_REVIEW = 'Under Review'
    STATUS_SHORTLISTED = 'Shortlisted'
    STATUS_INTERVIEW_SCHEDULED = 'Interview Scheduled'
    STATUS_INTERVIEW_COMPLETED = 'Interview Completed'
    STATUS_SELECTED = 'Selected'
    STATUS_REJECTED = 'Rejected'
    STATUS_WITHDRAWN = 'Withdrawn'
    STATUS_OFFER_EXTENDED = 'Offer Extended'
    STATUS_OFFER_ACCEPTED = 'Offer Accepted'
    STATUS_OFFER_DECLINED = 'Offer Declined'
    STATUS_JOINED = 'Joined'
    
    # Canonical status set used throughout the app
    BASIC_STATUSES = [
        'Applied',
        'Shortlisted',
        'Interview Scheduled',
        'Rejected',
        'Selected'
    ]

    # Columns
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey('student_info.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    job_id = db.Column(
        db.Integer,
        db.ForeignKey('job_info.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    current_status = db.Column(
        db.String(50),
        default=STATUS_APPLIED,
        nullable=False,
        index=True
    )
    applied_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Additional application information (like LinkedIn when applying)
    linkedin_profile = db.Column(db.String(255))  # LinkedIn profile URL
    portfolio_url = db.Column(db.String(255))  # Portfolio or personal website
    cover_letter = db.Column(db.Text)  # Cover letter/motivation
    expected_salary = db.Column(db.String(100))  # Expected salary range
    availability_date = db.Column(db.Date)  # When can start
    additional_notes = db.Column(db.Text)  # Any additional information
    
    # Relationships
    status_history = db.relationship(
        'ApplicationStatusHistory',
        back_populates='application',
        cascade='all, delete-orphan',
        lazy='dynamic',
        order_by='ApplicationStatusHistory.changed_at.desc()'
    )
    
    # Composite unique constraint - student can apply to a job only once
    __table_args__ = (
        db.UniqueConstraint('student_id', 'job_id', name='unique_student_job_application'),
    )
    
    def __repr__(self):
        return f'<Application student_id={self.student_id} job_id={self.job_id} status={self.current_status}>'
    
    # Status check methods
    def is_active(self):
        """Check if application is still in progress"""
        terminal_statuses = [
            self.STATUS_SELECTED,
            self.STATUS_REJECTED,
            self.STATUS_WITHDRAWN,
            self.STATUS_OFFER_DECLINED,
            self.STATUS_JOINED
        ]
        return self.current_status not in terminal_statuses
    
    def is_shortlisted(self):
        """Check if application is shortlisted"""
        return self.current_status == self.STATUS_SHORTLISTED
    
    def is_selected(self):
        """Check if application is selected"""
        return self.current_status == self.STATUS_SELECTED
    
    def is_rejected(self):
        """Check if application is rejected"""
        return self.current_status == self.STATUS_REJECTED
    
    def has_interview(self):
        """Check if interview is scheduled or completed"""
        return self.current_status in [
            self.STATUS_INTERVIEW_SCHEDULED,
            self.STATUS_INTERVIEW_COMPLETED
        ]
    
    # Status transition methods (deprecated - use ApplicationService)
    def shortlist(self):
        """Mark application as shortlisted (deprecated)"""
        self.current_status = self.STATUS_SHORTLISTED
    
    def reject(self):
        """Mark application as rejected (deprecated)"""
        self.current_status = self.STATUS_REJECTED
    
    def select(self):
        """Mark application as selected (deprecated)"""
        self.current_status = self.STATUS_SELECTED
    
    # Helper methods
    def get_latest_status_change(self):
        """Get the most recent status change from history"""
        return self.status_history.first()
    
    def get_timeline(self):
        """Get complete status history timeline"""
        return self.status_history.all()
    
    def get_status_color(self):
        """Get Bootstrap color class for current status"""
        from app.models.application_history import ApplicationStatusHistory
        return ApplicationStatusHistory.get_status_color(self.current_status)
    
    def get_status_icon(self):
        """Get emoji icon for current status"""
        from app.models.application_history import ApplicationStatusHistory
        return ApplicationStatusHistory.get_status_icon(self.current_status)
    
    def get_time_in_current_status(self):
        """Get time since last status change"""
        latest = self.get_latest_status_change()
        if not latest:
            return None
        
        delta = datetime.utcnow() - latest.changed_at
        return delta
    
    def to_dict(self, include_history=False):
        """Convert to dictionary for API responses"""
        data = {
            'id': self.id,
            'student_id': self.student_id,
            'job_id': self.job_id,
            'current_status': self.current_status,
            'applied_at': self.applied_at.isoformat() if self.applied_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active(),
            'status_color': self.get_status_color(),
            'status_icon': self.get_status_icon(),
            'linkedin_profile': self.linkedin_profile,
            'portfolio_url': self.portfolio_url,
            'cover_letter': self.cover_letter,
            'expected_salary': self.expected_salary,
            'availability_date': self.availability_date.isoformat() if self.availability_date else None,
            'additional_notes': self.additional_notes
        }
        
        if include_history:
            data['status_history'] = [
                status.to_dict() for status in self.get_timeline()
            ]
        
        return data
    
    @staticmethod
    def get_valid_status_transitions():
        """
        Get dictionary of valid status transitions
        
        Returns dict where key is current status and value is list of allowed next statuses
        
        Workflow:
        Applied → Shortlisted → Interview Scheduled → Interview Completed → Selected/Rejected
                            ↘ Selected/Rejected (without interview)
        Selected/Offer Accepted → Joined
        """
        return {
            Application.STATUS_APPLIED: [
                Application.STATUS_SHORTLISTED,
                Application.STATUS_REJECTED
            ],
            Application.STATUS_SHORTLISTED: [
                Application.STATUS_INTERVIEW_SCHEDULED,
                Application.STATUS_SELECTED,
                Application.STATUS_REJECTED
            ],
            Application.STATUS_INTERVIEW_SCHEDULED: [
                Application.STATUS_INTERVIEW_COMPLETED,
                Application.STATUS_SELECTED,
                Application.STATUS_REJECTED
            ],
            Application.STATUS_INTERVIEW_COMPLETED: [
                Application.STATUS_SELECTED,
                Application.STATUS_REJECTED
            ],
            Application.STATUS_SELECTED: [
                Application.STATUS_OFFER_EXTENDED,
                Application.STATUS_OFFER_ACCEPTED,
                Application.STATUS_OFFER_DECLINED,
                Application.STATUS_JOINED,
            ],
            Application.STATUS_OFFER_EXTENDED: [
                Application.STATUS_OFFER_ACCEPTED,
                Application.STATUS_OFFER_DECLINED,
            ],
            Application.STATUS_OFFER_ACCEPTED: [
                Application.STATUS_JOINED,
            ],
            Application.STATUS_OFFER_DECLINED: [],
            Application.STATUS_JOINED: [],
            Application.STATUS_REJECTED: []   # Terminal status - no transitions
        }

