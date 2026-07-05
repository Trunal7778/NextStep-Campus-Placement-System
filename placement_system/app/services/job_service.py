"""
Job Service
Handles job posting and eligibility logic with AI-based screening
"""
from typing import List, Optional, Tuple, Dict
from app.models import db, Job, StudentProfile, CompanyProfile
from app.utils.helpers import csv_to_set
from app.utils.validators import validate_cgpa, validate_skills, validate_branches
from app.services.eligibility_engine import EligibilityEngine, EligibilityResult


class JobService:
    """Service class for job-related operations"""
    
    @staticmethod
    def create_job(
        company_id: int,
        title: str,
        required_skills: str,
        min_cgpa: float,
        eligible_branches: str,
        eligible_degrees: str = None,
        package_ctc: str = None,
        description: str = None
    ) -> Tuple[bool, Optional[Job], Optional[str]]:
        """
        Create a new job posting
        
        Args:
            company_id: Company profile ID
            title: Job title
            required_skills: Comma-separated required skills
            min_cgpa: Minimum CGPA requirement
            eligible_branches: Comma-separated eligible branches/majors
            eligible_degrees: Comma-separated eligible degrees (optional)
            package_ctc: Salary package
            description: Job description
            
        Returns:
            Tuple of (success, job_object, error_message)
        """
        # Validate company
        company = CompanyProfile.query.get(company_id)
        if not company:
            return False, None, "Company not found"
        
        if not company.is_approved():
            return False, None, "Company not approved yet"
        
        # Validate inputs
        is_valid, error = validate_cgpa(min_cgpa)
        if not is_valid:
            return False, None, error
        
        is_valid, error = validate_skills(required_skills)
        if not is_valid:
            return False, None, f"Skills validation failed: {error}"
        
        is_valid, error = validate_branches(eligible_branches)
        if not is_valid:
            return False, None, f"Branches validation failed: {error}"
        
        try:
            job = Job(
                company_id=company_id,
                title=title.strip(),
                required_skills=required_skills.strip(),
                min_cgpa=float(min_cgpa),
                eligible_degrees=eligible_degrees.strip() if eligible_degrees else None,
                eligible_branches=eligible_branches.strip(),
                package_ctc=package_ctc.strip() if package_ctc else None,
                description=description.strip() if description else None,
                is_active=True
            )
            
            db.session.add(job)
            db.session.commit()
            
            return True, job, None
            
        except Exception as e:
            db.session.rollback()
            return False, None, f"Failed to create job: {str(e)}"
    
    @staticmethod
    def is_student_eligible(student: StudentProfile, job: Job) -> bool:
        """
        Check if student is eligible for a job (using AI engine)
        
        Uses EligibilityEngine for comprehensive multi-parameter checking
        
        Args:
            student: Student profile
            job: Job posting
            
        Returns:
            True if student meets all hard constraints
        """
        if not student or not job:
            return False
        
        # Safety check for required attributes
        if not hasattr(student, 'cgpa') or not hasattr(job, 'min_cgpa'):
            return False
        
        try:
            result = EligibilityEngine.check_eligibility(student, job)
            return result.is_eligible
        except Exception:
            # Log error but don't crash - return False for safety
            return False
    
    @staticmethod
    def get_eligibility_result(student: StudentProfile, job: Job) -> Optional[EligibilityResult]:
        """
        Get detailed eligibility result with scoring
        
        Args:
            student: Student profile
            job: Job posting
            
        Returns:
            EligibilityResult with score breakdown and recommendations
        """
        if not student or not job:
            return None
        
        return EligibilityEngine.check_eligibility(student, job)
    
    @staticmethod
    def get_eligible_students(job_id: int) -> List[StudentProfile]:
        """
        Get list of eligible students for a job (basic list)
        
        Args:
            job_id: Job ID
            
        Returns:
            List of eligible student profiles
        """
        job = Job.query.get(job_id)
        if not job:
            return []
        
        # Get all approved students
        from app.models import User
        students = StudentProfile.query.join(User).filter(
            User.approved == True,
            User.is_active == True
        ).all()
        
        # Filter by eligibility
        eligible_students = [
            student for student in students
            if JobService.is_student_eligible(student, job)
        ]
        
        return eligible_students
    
    @staticmethod
    def get_eligible_students_ranked(job_id: int) -> List[Tuple[StudentProfile, EligibilityResult]]:
        """
        Get eligible students ranked by eligibility score
        
        Returns students sorted by their eligibility percentage (highest first)
        
        Args:
            job_id: Job ID
            
        Returns:
            List of (student, eligibility_result) tuples, sorted by score descending
        """
        return EligibilityEngine.get_eligible_students_ranked(job_id)
    
    @staticmethod
    def get_eligibility_stats(job_id: int) -> Dict:
        """
        Get eligibility statistics for a job
        
        Provides analytics on:
        - Total eligible students
        - Average eligibility score
        - Distribution by score ranges
        - Top students
        
        Args:
            job_id: Job ID
            
        Returns:
            Dictionary with statistics
        """
        ranked_students = JobService.get_eligible_students_ranked(job_id)
        
        if not ranked_students:
            return {
                'total_eligible': 0,
                'average_score': 0,
                'top_students': [],
                'distribution': {
                    'excellent': 0,  # 90-100%
                    'very_good': 0,  # 80-89%
                    'good': 0,       # 70-79%
                    'fair': 0,       # 60-69%
                    'borderline': 0  # 50-59%
                }
            }
        
        scores = [result.eligibility_score for _, result in ranked_students]
        
        distribution = {
            'excellent': sum(1 for s in scores if s >= 90),
            'very_good': sum(1 for s in scores if 80 <= s < 90),
            'good': sum(1 for s in scores if 70 <= s < 80),
            'fair': sum(1 for s in scores if 60 <= s < 70),
            'borderline': sum(1 for s in scores if 50 <= s < 60)
        }
        
        top_students = [
            {
                'student': student,
                'score': result.eligibility_score,
                'grade': result.get_eligibility_grade()
            }
            for student, result in ranked_students[:10]  # Top 10
        ]
        
        return {
            'total_eligible': len(ranked_students),
            'average_score': sum(scores) / len(scores),
            'top_students': top_students,
            'distribution': distribution
        }
    
    @staticmethod
    def get_eligible_jobs_for_student(student_id: int) -> List[Job]:
        """
        Get list of jobs a student is eligible for
        
        Args:
            student_id: Student profile ID
            
        Returns:
            List of eligible jobs
        """
        student = StudentProfile.query.get(student_id)
        if not student:
            return []
        
        # Get all active and approved jobs
        jobs = Job.query.filter_by(is_active=True, is_approved=True).all()
        
        # Filter by eligibility
        eligible_jobs = [
            job for job in jobs
            if JobService.is_student_eligible(student, job)
        ]
        
        return eligible_jobs
    
    @staticmethod
    def deactivate_job(job_id: int) -> Tuple[bool, Optional[str]]:
        """
        Deactivate a job posting
        
        Args:
            job_id: Job ID
            
        Returns:
            Tuple of (success, error_message)
        """
        job = Job.query.get(job_id)
        if not job:
            return False, "Job not found"
        
        try:
            job.is_active = False
            db.session.commit()
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def activate_job(job_id: int) -> Tuple[bool, Optional[str]]:
        """
        Activate a job posting
        
        Args:
            job_id: Job ID
            
        Returns:
            Tuple of (success, error_message)
        """
        job = Job.query.get(job_id)
        if not job:
            return False, "Job not found"
        
        try:
            job.is_active = True
            db.session.commit()
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
