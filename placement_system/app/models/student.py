"""
Student Profile Model
Stores academic and skill information for student users
"""
from datetime import datetime
from datetime import date
from app.models import db
from app.models.skill import StudentSkill


class StudentProfile(db.Model):
    """
    Student profile model containing academic details
    
    Attributes:
        id: Primary key
        user_id: Foreign key to User
        branch: Academic branch/department
        year: Current year of study
        cgpa: Cumulative GPA
        skills: Comma-separated technical skills
        soft_skills: Comma-separated soft skills
        resume_filename: Uploaded resume file name
        placement_status: Current placement status
        created_at: Profile creation timestamp
        
    Relationships:
        user: One-to-one with User
        applications: One-to-many with Application
    """
    
    __tablename__ = 'student_info'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, 
        db.ForeignKey('user.id', ondelete='CASCADE'), 
        nullable=False,
        unique=True,
        index=True
    )
    branch = db.Column(db.String(120), index=True)
    year = db.Column(db.Integer)
    cgpa = db.Column(db.Float, default=0.0, index=True)
    skills = db.Column(db.Text)  # Comma-separated skill tags
    soft_skills = db.Column(db.Text)
    
    # Address Fields (Optional - for placement office records)
    street_address = db.Column(db.String(255))
    city = db.Column(db.String(100))
    state_province = db.Column(db.String(100))
    postal_code = db.Column(db.String(20))
    country = db.Column(db.String(100), default='India')
    
    # Mandatory Fields
    phone = db.Column(db.String(20))
    university = db.Column(db.String(255))
    degree = db.Column(db.String(120))
    graduation_year = db.Column(db.Integer)
    percentage_10th = db.Column(db.Float)
    board_10th = db.Column(db.String(120))  # Board name for 10th
    year_10th = db.Column(db.Integer)  # Year of 10th exam
    percentage_12th = db.Column(db.Float)
    board_12th = db.Column(db.String(120))  # Board name for 12th
    year_12th = db.Column(db.Integer)  # Year of 12th exam
    work_authorization = db.Column(db.String(50))  # e.g., 'Indian Citizen', 'Work Visa Eligible'
    relocation_preference = db.Column(db.String(50))  # e.g., 'Any', 'Same City', 'Limited'
    
    # Advanced Eligibility Parameters
    active_backlogs = db.Column(db.Integer, default=0, index=True)  # Current active backlogs
    
    resume_filename = db.Column(db.String(255))
    placement_status = db.Column(
        db.String(50), 
        default='Not Placed',
        index=True
    )
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    applications = db.relationship(
        'Application',
        backref='student_profile',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )
    
    placements = db.relationship(
        'Placement',
        backref='student',
        lazy='dynamic',
        cascade='all, delete-orphan',
        foreign_keys='Placement.student_id'
    )
    
    # Advanced skill management relationship
    student_skills = db.relationship(
        'StudentSkill',
        back_populates='student',
        cascade='all, delete-orphan',
        lazy='dynamic'
    )
    
    def __repr__(self):
        return f'<StudentProfile user_id={self.user_id} branch={self.branch}>'

    def get_course_duration_years(self):
        """Get expected course duration in years based on degree or explicit setting."""
        # Check if graduation_year and year are set, calculate from difference
        if self.graduation_year and self.year:
            # Estimate duration: if in year 3, graduating 2028, started ~2026, duration ~3 years
            # But simpler: look at keywords or explicit year count
            pass
        
        # Check degree name for hints
        degree_text = (self.degree or '').lower()
        if any(k in degree_text for k in ['integrated', 'dual', 'imsc', '5-year', '5 year']):
            return 5
        if any(k in degree_text for k in ['honours', 'honor', '4-year', '4 year']):
            return 4
        # Default to 3 years for standard bachelor
        return 3

    def is_integrated_course(self):
        """Detect if the degree is an integrated/dual program (5 years)."""
        return self.get_course_duration_years() == 5

    def get_degree_label(self):
        """Get degree label based on course duration: 3Y=Bachelor's, 4Y=Bachelor's (Honours), 5Y=Integrated (UG+PG)."""
        duration = self.get_course_duration_years()
        if duration == 5:
            return "Integrated Degree (UG + PG)"
        elif duration == 4:
            return "Bachelor's Degree (Honours)"
        else:
            return "Bachelor's Degree"

    def graduation_summary(self):
        """Readable graduation info string with degree label."""
        label = self.get_degree_label()
        deg = self.degree or 'N/A'
        br = self.branch or 'N/A'
        return f"{label}: {deg} ({br})"

    def post_graduation_summary(self):
        """Readable post-graduation info for integrated courses only."""
        if not self.is_integrated_course():
            return 'Not an integrated program'
        deg = self.degree or 'Integrated Program'
        br = self.branch or ''
        return f"{deg} ({br}) - Postgraduate component" if br else f"{deg} - Postgraduate component"

    def has_graduated(self):
        """Whether overall program is completed based on graduation_year."""
        if not self.graduation_year:
            return False
        today = date.today()
        return self.graduation_year < today.year or (self.graduation_year == today.year and today.month >= 6)

    def _integrated_ug_year(self):
        """Estimate UG completion year for integrated programs (1 year before final)."""
        if not self.is_integrated_course() or not self.graduation_year:
            return self.graduation_year
        return max(self.graduation_year - 1, date.today().year)  # avoid past-year weirdness

    def graduation_status_text(self):
        ug_year = self._integrated_ug_year()
        if not ug_year:
            return "Graduation year not set"
        today = date.today()
        if ug_year < today.year or (ug_year == today.year and today.month >= 6):
            return f"Graduated ({ug_year})"
        return f"Expected to graduate in {ug_year}"

    def post_graduation_status_text(self):
        if not self.is_integrated_course():
            return "Not an integrated program"
        pg_year = self.graduation_year
        if not pg_year:
            return "Integrated PG timeline not set"
        today = date.today()
        if pg_year < today.year or (pg_year == today.year and today.month >= 6):
            return f"Integrated PG completed ({pg_year})"
        return f"Integrated PG expected in {pg_year}"

    def semester_hint(self):
        """Semester info + graduation status check."""
        if not self.year:
            return "Semester not available"
        
        start_sem = max(1, (self.year - 1) * 2 + 1)
        end_sem = self.year * 2
        
        # Add graduation check
        if self.has_graduated():
            return f"Completed (Year {self.year}, Sem {start_sem}-{end_sem})"
        else:
            return f"Currently studying in Year {self.year} (Sem {start_sem}-{end_sem})"
    
    def sync_skills_from_advanced(self):
        """
        Sync skills and soft_skills text fields from advanced student_skills relationship
        This keeps the simple text fields in sync with the advanced skill management system
        """
        try:
            # Get all student skills
            all_skills = self.student_skills.all()
            
            # Separate technical and soft skills
            technical_skills = []
            soft_skills_list = []
            
            for student_skill in all_skills:
                skill_name = student_skill.skill.name
                if student_skill.skill.category == 'Soft Skill':
                    soft_skills_list.append(skill_name)
                else:
                    technical_skills.append(skill_name)
            
            # Update text fields
            self.skills = ', '.join(technical_skills) if technical_skills else None
            self.soft_skills = ', '.join(soft_skills_list) if soft_skills_list else None
            
            db.session.commit()
            return True
        except Exception as e:
            print(f"Error syncing skills: {e}")
            db.session.rollback()
            return False
    
    def get_skills_list(self):
        """
        Parse skills string into list
        
        Returns:
            List of lowercase skill strings
        """
        if not self.skills:
            return []
        return [skill.strip().lower() for skill in self.skills.split(',') if skill.strip()]
    
    def get_soft_skills_list(self):
        """
        Parse soft skills string into list
        
        Returns:
            List of lowercase soft skill strings
        """
        if not self.soft_skills:
            return []
        return [skill.strip().lower() for skill in self.soft_skills.split(',') if skill.strip()]
    
    def is_placed(self):
        """Check if student is placed"""
        return self.placement_status.lower() == 'placed'
    
    def get_profile_completion(self):
        """
        Calculate profile completion percentage
        Note: Skills are now managed separately through Manage Skills page
        
        Returns:
            Float: Percentage of profile completion (0-100)
        """
        total_fields = 5  # Reduced from 6 (removed skills requirement)
        filled_fields = 0
        
        # Check required fields
        if self.branch:
            filled_fields += 1
        if self.year:
            filled_fields += 1
        if self.cgpa and self.cgpa > 0:
            filled_fields += 1
        if self.resume_filename:
            filled_fields += 1
        # Check if student has added at least one skill through advanced system
        if self.student_skills.count() > 0:
            filled_fields += 1
        
        return round((filled_fields / total_fields) * 100, 1)
    
    def get_skill_strength_score(self):
        """
        Calculate overall skill strength score
        Average of all student skill scores
        
        Returns:
            Float: Average skill strength (0-100)
        """
        skills = self.student_skills.all()
        if not skills:
            return 0.0
        
        total_score = sum(skill.skill_strength_score for skill in skills)
        return round(total_score / len(skills), 2)
    
    def get_top_skills(self, limit=5):
        """
        Get top skills by strength score
        
        Args:
            limit: Number of skills to return
            
        Returns:
            List of StudentSkill objects sorted by strength
        """
        return self.student_skills.order_by(
            StudentSkill.skill_strength_score.desc()
        ).limit(limit).all()
    
    def get_verified_skills_count(self):
        """Count number of verified skills"""
        return self.student_skills.filter_by(verified=True).count()
    
    def get_certified_skills_count(self):
        """Count number of skills with certificates"""
        return self.student_skills.filter(
            StudentSkill.certificate_filename.isnot(None)
        ).count()
    
    def to_dict(self):
        """Convert student profile to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'branch': self.branch,
            'year': self.year,
            'cgpa': self.cgpa,
            'skills': self.skills,
            'soft_skills': self.soft_skills,
            'resume_filename': self.resume_filename,
            'placement_status': self.placement_status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
