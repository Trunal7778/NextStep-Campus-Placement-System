"""
Placement Model
Records successful student placements
"""
from datetime import datetime
from app.models import db


class Placement(db.Model):
    """
    Placement record model
    
    Attributes:
        id: Primary key
        student_id: Foreign key to StudentProfile
        company_id: Foreign key to CompanyProfile
        job_id: Foreign key to Job
        package_offered: Salary package offered
        status: Placement status
        created_at: Placement record creation timestamp
        
    Relationships:
        student: Many-to-one with StudentProfile
        company: Many-to-one with CompanyProfile
        job: Many-to-one with Job
    """
    
    __tablename__ = 'placement'
    
    # Placement status constants
    STATUS_PLACED = 'placed'
    STATUS_OFFER_PENDING = 'offer_pending'
    STATUS_OFFER_ACCEPTED = 'offer_accepted'
    STATUS_OFFER_DECLINED = 'offer_declined'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey('student_info.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    company_id = db.Column(
        db.Integer,
        db.ForeignKey('companies_info.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    job_id = db.Column(
        db.Integer,
        db.ForeignKey('job_info.id', ondelete='SET NULL'),
        index=True
    )
    package_offered = db.Column(db.String(100))
    status = db.Column(
        db.String(50),
        default=STATUS_PLACED,
        index=True
    )
    placement_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Placement student_id={self.student_id} company_id={self.company_id}>'
    
    def accept_offer(self):
        """Mark placement offer as accepted"""
        self.status = self.STATUS_OFFER_ACCEPTED
    
    def decline_offer(self):
        """Mark placement offer as declined"""
        self.status = self.STATUS_OFFER_DECLINED
    
    def is_active(self):
        """Check if placement is active (placed or accepted)"""
        return self.status in [self.STATUS_PLACED, self.STATUS_OFFER_ACCEPTED]
    
    def to_dict(self):
        """Convert placement to dictionary"""
        return {
            'id': self.id,
            'student_id': self.student_id,
            'company_id': self.company_id,
            'job_id': self.job_id,
            'package_offered': self.package_offered,
            'status': self.status,
            'placement_date': self.placement_date.isoformat() if self.placement_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
