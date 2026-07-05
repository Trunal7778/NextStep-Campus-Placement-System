"""
Company Profile Model
Stores company/recruiter information
"""
from datetime import datetime
from app.models import db


class CompanyProfile(db.Model):
    """
    Company profile model for recruiters
    
    Attributes:
        id: Primary key
        user_id: Foreign key to User
        company_name: Name of the company
        website: Company website URL
        description: Company description
        status: Approval status (pending, approved, blocked)
        created_at: Profile creation timestamp
        
    Relationships:
        user: One-to-one with User
        jobs: One-to-many with Job
    """
    
    __tablename__ = 'companies_info'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        unique=True,
        index=True
    )
    # Mandatory Fields
    phone = db.Column(db.String(20), nullable=False)
    contact_person_email = db.Column(db.String(255), nullable=False)  # Primary contact email (verified)
    company_type = db.Column(db.String(120), nullable=False)  # e.g., 'Product', 'Services', 'Startup'
    industry = db.Column(db.String(120), nullable=False)  # e.g., 'IT', 'Finance', 'Healthcare'
    
    # Address Fields (Required for headquarters)
    street_address = db.Column(db.String(255), nullable=False)  # HQ street address
    city = db.Column(db.String(100), nullable=False)  # HQ city
    postal_code = db.Column(db.String(20), nullable=False)  # HQ postal code
    country = db.Column(db.String(100), nullable=False, default='India')  # HQ country
    
    hq_country = db.Column(db.String(120), nullable=False)  # Headquarters country
    hq_state = db.Column(db.String(120))  # Headquarters state/region
    domain_verified = db.Column(db.Boolean, default=False)  # Whether domain/registration verified
    registration_id = db.Column(db.String(255))  # GST/VAT/EIN or other registration ID
    default_job_location = db.Column(db.String(255), nullable=False)  # Default job location(s)
    work_model = db.Column(db.String(50), nullable=False)  # 'Onsite', 'Hybrid', 'Remote'
    terms_accepted = db.Column(db.Boolean, default=False)  # Data processing terms acceptance
    
    company_name = db.Column(db.String(255), nullable=False, index=True)
    website = db.Column(db.String(255))
    description = db.Column(db.Text)
    status = db.Column(
        db.String(50),
        default='pending',
        index=True
    )  # pending | approved | blocked
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    jobs = db.relationship(
        'Job',
        backref='company',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )
    
    placements = db.relationship(
        'Placement',
        backref='company',
        lazy='dynamic',
        cascade='all, delete-orphan',
        foreign_keys='Placement.company_id'
    )
    
    def __repr__(self):
        return f'<CompanyProfile {self.company_name}>'
    
    def get_full_address(self):
        """Get complete formatted address"""
        parts = []
        if self.street_address:
            parts.append(self.street_address)
        if self.city:
            parts.append(self.city)
        if self.hq_state:
            parts.append(self.hq_state)
        if self.postal_code:
            parts.append(self.postal_code)
        if self.country:
            parts.append(self.country)
        return ', '.join(parts) if parts else 'Address not provided'
    
    def is_approved(self):
        """Check if company is approved"""
        return self.status == 'approved'
    
    def is_blocked(self):
        """Check if company is blocked"""
        return self.status == 'blocked'
    
    def is_pending(self):
        """Check if company approval is pending"""
        return self.status == 'pending'
    
    def approve(self):
        """Approve company"""
        self.status = 'approved'
        if self.user:
            self.user.approved = True
    
    def block(self):
        """Block company"""
        self.status = 'blocked'
        if self.user:
            self.user.is_active = False
    
    def to_dict(self):
        """Convert company profile to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'company_name': self.company_name,
            'website': self.website,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
