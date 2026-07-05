"""
Normalized Models
Represents additional normalized entities for the placement system
Part of many-to-many relationships with students, jobs, and companies

Note: Skill model is defined in skill.py to avoid duplication
"""
from datetime import datetime
from app.models import db


# Association Table: Student Skills (Many-to-Many)
student_skills = db.Table(
    'student_skills',
    db.Column(
        'student_id', 
        db.Integer, 
        db.ForeignKey('student_info.id', ondelete='CASCADE'),
        primary_key=True
    ),
    db.Column(
        'skill_id',
        db.Integer,
        db.ForeignKey('skill.id', ondelete='CASCADE'),
        primary_key=True
    ),
    db.Column(
        'proficiency_level',
        db.String(20),
        default='intermediate'
    ),  # beginner | intermediate | advanced | expert
    db.Column(
        'years_of_experience',
        db.Float,
        default=0.0
    ),
    db.Column(
        'added_at',
        db.DateTime,
        default=datetime.utcnow
    )
)

# Association Table: Job Required Skills (Many-to-Many)
job_required_skills = db.Table(
    'job_required_skills',
    db.Column(
        'job_id',
        db.Integer,
        db.ForeignKey('job_info.id', ondelete='CASCADE'),
        primary_key=True
    ),
    db.Column(
        'skill_id',
        db.Integer,
        db.ForeignKey('skill.id', ondelete='CASCADE'),
        primary_key=True
    ),
    db.Column(
        'minimum_proficiency',
        db.String(20),
        default='intermediate'
    ),  # beginner | intermediate | advanced | expert
    db.Column(
        'is_mandatory',
        db.Boolean,
        default=True
    )
)


class Branch(db.Model):
    """
    Academic Branch/Department model
    
    WHY THIS TABLE EXISTS:
    - Normalizes branch data (3NF)
    - Enables branch-level analytics
    - Allows branch-specific configuration
    - Maintains data integrity (consistent branch names)
    - Facilitates branch-based filtering
    
    Attributes:
        id: Primary key
        code: Branch code (e.g., CSE, IT, ECE)
        name: Full branch name
        description: Branch description
        is_active: Whether branch is currently active
        
    Relationships:
        students: One-to-many with StudentProfile
        jobs: Many-to-many with Job via job_eligible_branches
    """
    
    __tablename__ = 'branch'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(10), nullable=False, unique=True, index=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    jobs = db.relationship(
        'Job',
        secondary='job_eligible_branches',
        lazy='dynamic'
    )
    
    def __repr__(self):
        return f'<Branch {self.code} - {self.name}>'
    
    def to_dict(self):
        """Convert branch to dictionary"""
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'description': self.description,
            'is_active': self.is_active
        }


# Association Table: Job Eligible Branches (Many-to-Many)
job_eligible_branches = db.Table(
    'job_eligible_branches',
    db.Column(
        'job_id',
        db.Integer,
        db.ForeignKey('job_info.id', ondelete='CASCADE'),
        primary_key=True
    ),
    db.Column(
        'branch_id',
        db.Integer,
        db.ForeignKey('branch.id', ondelete='CASCADE'),
        primary_key=True
    )
)


class CompanyHR(db.Model):
    """
    Company HR/Recruiter Model
    
    WHY THIS TABLE EXISTS:
    - Separates company entity from individual HR users (3NF)
    - Allows multiple HR managers per company
    - Enables HR-level permissions and tracking
    - Maintains audit trail of who posted/updated jobs
    - Facilitates HR-specific notifications and workflows
    
    Attributes:
        id: Primary key
        user_id: Foreign key to User (one HR = one user account)
        company_id: Foreign key to CompanyProfile
        designation: HR job title
        phone: Contact phone number
        is_primary_contact: Whether this is the primary HR contact
        is_active: Whether HR account is active
        
    Relationships:
        user: One-to-one with User
        company: Many-to-one with CompanyProfile
        jobs_posted: One-to-many with Job (jobs posted by this HR)
    """
    
    __tablename__ = 'company_hr'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        unique=True,
        index=True
    )
    company_id = db.Column(
        db.Integer,
        db.ForeignKey('companies_info.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    designation = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    is_primary_contact = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='hr_profile', uselist=False)
    company = db.relationship('CompanyProfile', backref='hr_members')
    
    def __repr__(self):
        return f'<CompanyHR {self.user.name} at {self.company.company_name}>'
    
    def to_dict(self):
        """Convert HR to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'company_id': self.company_id,
            'designation': self.designation,
            'phone': self.phone,
            'is_primary_contact': self.is_primary_contact,
            'is_active': self.is_active
        }

