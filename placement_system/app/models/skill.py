"""
Skill Management Models
Normalized skill tracking with proficiency levels and certification

WHY NORMALIZED SKILLS:
- Consistent skill naming across all students
- Easy to search/filter students by specific skills
- Better analytics (e.g., "How many students know Python?")
- Skill trends and demand analysis
- Automatic skill-based job matching
"""
from datetime import datetime
from app.models import db


class Skill(db.Model):
    """
    Master skill catalog
    Stores all available skills in the system
    
    Attributes:
        id: Primary key
        name: Skill name (e.g., "Python", "Java", "Machine Learning")
        category: Skill category (Technical, Soft, Domain)
        is_active: Whether skill is currently active
        created_at: When skill was added
        
    Relationships:
        student_skills: Many-to-many with students through StudentSkill
    """
    __tablename__ = 'skill'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    category = db.Column(
        db.String(50), 
        default='Technical',
        index=True
    )  # Technical, Soft, Domain, Language
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student_skills = db.relationship(
        'StudentSkill',
        back_populates='skill',
        cascade='all, delete-orphan'
    )
    
    def __repr__(self):
        return f'<Skill {self.name}>'


class StudentSkill(db.Model):
    """
    Student-Skill association with proficiency level
    Links students to skills with proficiency and certification
    
    WHY THIS TABLE:
    - Track skill proficiency (Beginner/Intermediate/Advanced)
    - Store certification evidence
    - Calculate skill strength scores
    - Track when skills were acquired
    - Enable skill-based job matching
    
    Attributes:
        id: Primary key
        student_id: Foreign key to StudentProfile
        skill_id: Foreign key to Skill
        proficiency_level: Beginner/Intermediate/Advanced
        certificate_filename: Uploaded certificate file
        years_of_experience: How long they've used this skill
        last_used: When they last used this skill
        verified: Whether admin verified this skill
        skill_strength_score: Auto-calculated score (0-100)
        created_at: When skill was added
        updated_at: Last modification time
        
    Relationships:
        student: Many-to-one with StudentProfile
        skill: Many-to-one with Skill
    """
    __tablename__ = 'student_skill'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign Keys
    student_id = db.Column(
        db.Integer,
        db.ForeignKey('student_info.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    skill_id = db.Column(
        db.Integer,
        db.ForeignKey('skill.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Proficiency Information
    proficiency_level = db.Column(
        db.String(20),
        default='Beginner',
        nullable=False
    )  # Beginner, Intermediate, Advanced, Expert
    
    # Certification
    certificate_filename = db.Column(db.String(255))
    certificate_issuer = db.Column(db.String(200))  # e.g., "Coursera", "Udemy"
    certificate_issue_date = db.Column(db.Date)
    
    # Experience
    years_of_experience = db.Column(db.Float, default=0.0)
    last_used = db.Column(db.Date)  # When they last used this skill
    
    # Verification & Scoring
    verified = db.Column(db.Boolean, default=False)
    quiz_verified = db.Column(db.Boolean, default=False)  # Passed skill quiz
    quiz_score = db.Column(db.Integer)  # Quiz score out of 10
    skill_strength_score = db.Column(db.Integer, default=0, nullable=True)  # 0-100, now optional
    
    # Metadata
    notes = db.Column(db.Text)  # Student's notes about their skill level
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    
    # Unique constraint: One student can have only one entry per skill
    __table_args__ = (
        db.UniqueConstraint('student_id', 'skill_id', name='unique_student_skill'),
    )
    
    # Relationships
    student = db.relationship(
        'StudentProfile',
        back_populates='student_skills',
        foreign_keys=[student_id]
    )
    skill = db.relationship(
        'Skill',
        back_populates='student_skills',
        foreign_keys=[skill_id]
    )
    
    def calculate_skill_strength(self):
        """
        Calculate skill strength score (0-100)
        
        SCORING ALGORITHM:
        - Proficiency Level: 40 points max
          * Beginner: 10 points
          * Intermediate: 25 points
          * Advanced: 35 points
          * Expert: 40 points
        
        - Years of Experience: 30 points max
          * 0-1 year: 5 points
          * 1-2 years: 15 points
          * 2-3 years: 25 points
          * 3+ years: 30 points
        
        - Certification: 20 points
          * Has certificate: 20 points
          * Verified by admin: +5 bonus points
        
        - Recency: 10 points max
          * Used in last 3 months: 10 points
          * Used in last 6 months: 7 points
          * Used in last year: 5 points
          * Used over a year ago: 2 points
          * Never specified: 0 points
        
        WHY THIS MATTERS FOR PLACEMENTS:
        - Companies prefer students with proven skills
        - Higher scores = better job matching
        - Verified skills build trust
        - Recent usage indicates current proficiency
        """
        score = 0
        
        # Proficiency Level (40 points)
        proficiency_scores = {
            'Beginner': 10,
            'Intermediate': 25,
            'Advanced': 35,
            'Expert': 40
        }
        score += proficiency_scores.get(self.proficiency_level, 10)
        
        # Years of Experience (30 points)
        if self.years_of_experience:
            if self.years_of_experience >= 3:
                score += 30
            elif self.years_of_experience >= 2:
                score += 25
            elif self.years_of_experience >= 1:
                score += 15
            else:
                score += 5
        
        # Certification (20 points + 5 bonus)
        if self.certificate_filename:
            score += 20
            if self.verified:
                score += 5  # Bonus for admin verification
        
        # Recency (10 points)
        if self.last_used:
            days_since_used = (datetime.utcnow().date() - self.last_used).days
            if days_since_used <= 90:  # 3 months
                score += 10
            elif days_since_used <= 180:  # 6 months
                score += 7
            elif days_since_used <= 365:  # 1 year
                score += 5
            else:
                score += 2
        
        self.skill_strength_score = min(score, 100)  # Cap at 100
        return self.skill_strength_score
    
    def get_strength_level(self):
        """Get human-readable skill strength level"""
        if self.skill_strength_score >= 80:
            return 'Expert'
        elif self.skill_strength_score >= 60:
            return 'Advanced'
        elif self.skill_strength_score >= 40:
            return 'Intermediate'
        else:
            return 'Beginner'
    
    def get_strength_color(self):
        """Get color for skill strength visualization"""
        if self.skill_strength_score >= 80:
            return 'success'  # Green
        elif self.skill_strength_score >= 60:
            return 'info'  # Blue
        elif self.skill_strength_score >= 40:
            return 'warning'  # Yellow
        else:
            return 'secondary'  # Gray
    
    def __repr__(self):
        return f'<StudentSkill student={self.student_id} skill={self.skill_id} level={self.proficiency_level}>'


class SkillEndorsement(db.Model):
    """
    Skill endorsements/recommendations
    Allow peers, faculty, or companies to endorse student skills
    
    WHY ENDORSEMENTS:
    - Social proof of skill competency
    - LinkedIn-style recommendations
    - Increases credibility for placements
    - Companies trust endorsed skills more
    
    Attributes:
        id: Primary key
        student_skill_id: Foreign key to StudentSkill
        endorser_name: Name of person endorsing
        endorser_role: Student/Faculty/Company
        endorser_email: Email for verification
        endorsement_text: Optional recommendation text
        created_at: When endorsement was given
    """
    __tablename__ = 'skill_endorsement'
    
    id = db.Column(db.Integer, primary_key=True)
    student_skill_id = db.Column(
        db.Integer,
        db.ForeignKey('student_skill.id', ondelete='CASCADE'),
        nullable=False
    )
    endorser_name = db.Column(db.String(200), nullable=False)
    endorser_role = db.Column(db.String(50))  # Student, Faculty, Company, Professional
    endorser_email = db.Column(db.String(200))
    endorsement_text = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SkillEndorsement by={self.endorser_name}>'
