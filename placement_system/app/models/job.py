"""
Job Model
Represents job postings by companies
"""
from datetime import datetime
from app.models import db


class Job(db.Model):
    """
    Job posting model
    
    Attributes:
        id: Primary key
        company_id: Foreign key to CompanyProfile
        title: Job title/position
        required_skills: Comma-separated required skills
        min_cgpa: Minimum CGPA requirement
        eligible_degrees: Comma-separated eligible degrees (e.g., B.Tech, IMSC(IT), M.Sc)
        eligible_branches: Comma-separated eligible branches/majors (e.g., Information Technology, Computer Science)
        package_ctc: Salary package offered
        description: Detailed job description
        is_active: Whether job posting is active
        created_at: Job posting creation timestamp
        
    Relationships:
        company: Many-to-one with CompanyProfile
        applications: One-to-many with Application
    """
    
    __tablename__ = 'job_info'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(
        db.Integer,
        db.ForeignKey('companies_info.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    title = db.Column(db.String(255), nullable=False, index=True)
    required_skills = db.Column(db.Text, nullable=False)
    min_cgpa = db.Column(db.Float, default=0.0, index=True)
    eligible_degrees = db.Column(db.Text)  # e.g., "B.Tech, IMSC(IT), M.Sc"
    eligible_branches = db.Column(db.Text, nullable=False)  # e.g., "Information Technology, Computer Science"
    
    # Advanced Eligibility Parameters
    min_skill_strength = db.Column(db.Integer, default=0)  # Minimum skill strength score (0-100)
    eligible_years = db.Column(db.String(50))  # e.g., "3,4" for 3rd and 4th year
    max_backlogs = db.Column(db.Integer, default=0)  # Maximum allowed active backlogs
    min_percentage_10th = db.Column(db.Float)  # Minimum 10th percentage
    min_percentage_12th = db.Column(db.Float)  # Minimum 12th percentage
    graduation_year = db.Column(db.Integer)  # Required graduation year
    
    # Eligibility Weights (for scoring algorithm)
    weight_cgpa = db.Column(db.Integer, default=30)  # Weight for CGPA (out of 100)
    weight_skills = db.Column(db.Integer, default=40)  # Weight for skills
    weight_branch = db.Column(db.Integer, default=10)  # Weight for branch match
    weight_year = db.Column(db.Integer, default=10)  # Weight for year match
    weight_academics = db.Column(db.Integer, default=10)  # Weight for 10th/12th scores
    
    package_ctc = db.Column(db.String(100))
    description = db.Column(db.Text)
    job_type = db.Column(db.String(50), default='Full-time')  # Full-time, Internship, Part-time, Contract
    is_active = db.Column(db.Boolean, default=True, index=True)
    is_approved = db.Column(db.Boolean, default=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    applications = db.relationship(
        'Application',
        backref='job',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )
    
    placements = db.relationship(
        'Placement',
        backref='job',
        lazy='dynamic',
        cascade='all, delete-orphan',
        foreign_keys='Placement.job_id'
    )
    
    def __repr__(self):
        return f'<Job {self.title} by company_id={self.company_id}>'
    
    @property
    def posted_at(self):
        """Alias for created_at for backwards compatibility"""
        return self.created_at
    
    def get_required_skills_list(self):
        """
        Parse required skills string into list
        
        Returns:
            List of lowercase skill strings
        """
        if not self.required_skills:
            return []
        return [skill.strip().lower() for skill in self.required_skills.split(',') if skill.strip()]
    
    def get_eligible_branches_list(self):
        """
        Parse eligible branches string into list
        
        Returns:
            List of lowercase branch strings
        """
        if not self.eligible_branches:
            return []
        return [branch.strip().lower() for branch in self.eligible_branches.split(',') if branch.strip()]
    
    def get_eligible_degrees_list(self):
        """
        Parse eligible degrees string into list
        
        Returns:
            List of degree strings (case preserved)
        """
        if not self.eligible_degrees:
            return []
        return [degree.strip() for degree in self.eligible_degrees.split(',') if degree.strip()]
    
    def deactivate(self):
        """Deactivate job posting"""
        self.is_active = False
    
    def activate(self):
        """Activate job posting"""
        self.is_active = True
    
    def get_application_count(self):
        """Get total number of applications for this job"""
        return self.applications.count()
    
    def get_shortlisted_count(self):
        """Get number of shortlisted applications"""
        return self.applications.filter_by(status='shortlisted').count()
    
    def is_student_eligible(self, user):
        """
        Check if a student is eligible for this job based on basic criteria
        
        Args:
            user: User object (must have student_profile relationship)
            
        Returns:
            bool: True if student meets basic eligibility criteria
        """
        if not hasattr(user, 'student_profile') or not user.student_profile:
            return False
        
        profile = user.student_profile
        
        # Check CGPA requirement
        if self.min_cgpa and (not profile.cgpa or profile.cgpa < self.min_cgpa):
            return False
        
        # Check branch eligibility
        eligible_branches = self.get_eligible_branches_list()
        if eligible_branches and profile.branch:
            if profile.branch.lower() not in eligible_branches:
                return False
        
        # Check year eligibility
        if self.eligible_years and profile.year:
            eligible_years_list = [y.strip() for y in self.eligible_years.split(',') if y.strip()]
            if str(profile.year) not in eligible_years_list:
                return False
        
        # Check if already applied
        existing_application = self.applications.filter_by(student_id=profile.id).first()
        if existing_application:
            return False
        
        return True
    
    def to_dict(self):
        """Convert job to dictionary"""
        return {
            'id': self.id,
            'company_id': self.company_id,
            'title': self.title,
            'required_skills': self.required_skills,
            'min_cgpa': self.min_cgpa,
            'eligible_branches': self.eligible_branches,
            'package_ctc': self.package_ctc,
            'description': self.description,
            'is_active': self.is_active,
            'is_approved': getattr(self, 'is_approved', False),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
