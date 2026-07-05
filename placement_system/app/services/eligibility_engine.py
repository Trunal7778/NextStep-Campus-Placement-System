"""
AI-Based Automated Eligibility and Screening Engine
Intelligent job matching with multi-parameter eligibility scoring

ALGORITHM OVERVIEW:
This engine implements a weighted scoring system that evaluates students 
against job requirements across multiple dimensions:

1. HARD CONSTRAINTS (Pass/Fail - Must meet ALL):
   - Minimum CGPA
   - Active backlogs <= maximum allowed
   - Branch eligibility
   - Graduation year match
   - Minimum 10th/12th percentages

2. SOFT SCORING (Weighted 0-100):
   - CGPA Score (normalized)
   - Skills Match Score (with proficiency)
   - Branch Preference Score
   - Year Preference Score
   - Academic Excellence Score

Final Eligibility Score = Weighted Average of all soft scores
Students are ranked by this score for each job posting.

WHY THIS APPROACH:
- Companies can set flexible eligibility criteria per job
- Students see their eligibility percentage (transparency)
- Auto-ranking helps companies prioritize candidates
- Fair assessment across multiple dimensions
- Explainable AI - clear why student is/isn't eligible
"""
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from app.models import db
from app.models.job import Job
from app.models.student import StudentProfile
from app.models.skill import StudentSkill, Skill


@dataclass
class EligibilityResult:
    """
    Result of eligibility check
    
    Attributes:
        is_eligible: Whether student meets hard constraints
        eligibility_score: Percentage score (0-100)
        hard_constraints: Dict of constraint results
        score_breakdown: Dict of scoring components
        recommendations: List of improvement suggestions
    """
    is_eligible: bool
    eligibility_score: float
    hard_constraints: Dict[str, bool]
    score_breakdown: Dict[str, float]
    recommendations: List[str]
    
    def get_eligibility_grade(self) -> str:
        """Get letter grade for eligibility score"""
        if self.eligibility_score >= 90:
            return 'A+ (Excellent Match)'
        elif self.eligibility_score >= 80:
            return 'A (Very Good Match)'
        elif self.eligibility_score >= 70:
            return 'B+ (Good Match)'
        elif self.eligibility_score >= 60:
            return 'B (Fair Match)'
        elif self.eligibility_score >= 50:
            return 'C (Borderline)'
        else:
            return 'D (Weak Match)'


class EligibilityEngine:
    """
    AI-based eligibility screening engine
    
    CORE ALGORITHM:
    
    1. Hard Constraint Check (Binary Pass/Fail)
       - All constraints must pass for student to be eligible
       - Examples: CGPA >= min_cgpa, backlogs <= max_backlogs
    
    2. Soft Score Calculation (0-100 scale)
       Each component scored individually, then weighted average:
       
       Final Score = (W1*S1 + W2*S2 + W3*S3 + W4*S4 + W5*S5) / (W1+W2+W3+W4+W5)
       
       Where:
       - W1 = weight_cgpa (default 30%)
       - W2 = weight_skills (default 40%)
       - W3 = weight_branch (default 10%)
       - W4 = weight_year (default 10%)
       - W5 = weight_academics (default 10%)
    
    3. Ranking
       - Students sorted by eligibility_score descending
       - Ties broken by CGPA
    """
    
    @staticmethod
    def check_eligibility(student: StudentProfile, job: Job) -> EligibilityResult:
        """
        Comprehensive eligibility check with scoring
        
        Args:
            student: Student profile to evaluate
            job: Job posting with requirements
            
        Returns:
            EligibilityResult with detailed breakdown
        """
        # Step 1: Check hard constraints
        hard_constraints = EligibilityEngine._check_hard_constraints(student, job)
        is_eligible = all(hard_constraints.values())
        
        # Step 2: Calculate soft scores (even if not eligible, for feedback)
        score_breakdown = EligibilityEngine._calculate_soft_scores(student, job)
        
        # Step 3: Calculate weighted final score
        eligibility_score = EligibilityEngine._calculate_weighted_score(
            score_breakdown, job
        )
        
        # Step 4: Generate recommendations
        recommendations = EligibilityEngine._generate_recommendations(
            student, job, hard_constraints, score_breakdown
        )
        
        return EligibilityResult(
            is_eligible=is_eligible,
            eligibility_score=round(eligibility_score, 2),
            hard_constraints=hard_constraints,
            score_breakdown=score_breakdown,
            recommendations=recommendations
        )
    
    @staticmethod
    def _check_hard_constraints(student: StudentProfile, job: Job) -> Dict[str, bool]:
        """
        Check all hard constraints (binary pass/fail)
        
        Hard Constraints:
        1. CGPA >= minimum required
        2. Backlogs <= maximum allowed
        3. Degree in eligible list (if specified) - NEW
        4. Branch in eligible list (if specified)
        5. Year in eligible list (if specified)
        6. 10th percentage >= minimum (if specified)
        7. 12th percentage >= minimum (if specified)
        8. Graduation year matches (if specified)
        
        Returns:
            Dict with constraint name and pass/fail result
        """
        constraints = {}
        
        # Constraint 1: CGPA Check
        constraints['cgpa'] = (student.cgpa or 0) >= (job.min_cgpa or 0)
        
        # Constraint 2: Backlogs Check
        max_backlogs = job.max_backlogs if job.max_backlogs is not None else float('inf')
        constraints['backlogs'] = (student.active_backlogs or 0) <= max_backlogs
        
        # Constraint 3: Degree Eligibility (NEW)
        if job.eligible_degrees:
            eligible_degrees = [d.strip() for d in job.eligible_degrees.split(',')]
            student_degree = (student.degree or '').strip()
            # Case-insensitive comparison
            constraints['degree'] = any(student_degree.lower() == deg.lower() for deg in eligible_degrees)
        else:
            constraints['degree'] = True  # No degree restriction
        
        # Constraint 4: Branch Eligibility
        if job.eligible_branches:
            eligible_branches = [b.strip().lower() for b in job.eligible_branches.split(',')]
            student_branch = (student.branch or '').strip().lower()
            constraints['branch'] = student_branch in eligible_branches
        else:
            constraints['branch'] = True  # No branch restriction
        
        # Constraint 5: Year Eligibility
        if job.eligible_years:
            eligible_years = [int(y.strip()) for y in job.eligible_years.split(',') if y.strip().isdigit()]
            constraints['year'] = (student.year or 0) in eligible_years
        else:
            constraints['year'] = True  # No year restriction
        
        # Constraint 6: 10th Percentage
        if job.min_percentage_10th:
            constraints['10th_percentage'] = (student.percentage_10th or 0) >= job.min_percentage_10th
        else:
            constraints['10th_percentage'] = True
        
        # Constraint 7: 12th Percentage
        if job.min_percentage_12th:
            constraints['12th_percentage'] = (student.percentage_12th or 0) >= job.min_percentage_12th
        else:
            constraints['12th_percentage'] = True
        
        # Constraint 7: Graduation Year
        if job.graduation_year:
            constraints['graduation_year'] = student.graduation_year == job.graduation_year
        else:
            constraints['graduation_year'] = True
        
        return constraints
    
    @staticmethod
    def _calculate_soft_scores(student: StudentProfile, job: Job) -> Dict[str, float]:
        """
        Calculate individual component scores (0-100)
        
        Components:
        1. CGPA Score: Normalized against maximum possible
        2. Skills Score: Match percentage with proficiency weighting
        3. Branch Score: Perfect match or partial
        4. Year Score: Current year preference
        5. Academics Score: 10th/12th performance
        
        Returns:
            Dict with component scores (0-100 scale)
        """
        scores = {}
        
        # Score 1: CGPA Score (0-100)
        # Formula: (student_cgpa / 10.0) * 100
        # Example: 8.5 CGPA = 85 points
        student_cgpa = student.cgpa or 0
        scores['cgpa'] = min((student_cgpa / 10.0) * 100, 100)
        
        # Score 2: Skills Score (0-100)
        scores['skills'] = EligibilityEngine._calculate_skills_score(student, job)
        
        # Score 3: Branch Score (0-100)
        if job.eligible_branches:
            eligible_branches = [b.strip().lower() for b in job.eligible_branches.split(',')]
            student_branch = (student.branch or '').strip().lower()
            scores['branch'] = 100 if student_branch in eligible_branches else 0
        else:
            scores['branch'] = 100  # All branches eligible = perfect score
        
        # Score 4: Year Score (0-100)
        if job.eligible_years:
            eligible_years = [int(y.strip()) for y in job.eligible_years.split(',') if y.strip().isdigit()]
            scores['year'] = 100 if (student.year or 0) in eligible_years else 0
        else:
            scores['year'] = 100  # All years eligible = perfect score
        
        # Score 5: Academics Score (0-100)
        # Average of 10th and 12th percentages
        tenth = student.percentage_10th or 0
        twelfth = student.percentage_12th or 0
        if tenth > 0 or twelfth > 0:
            scores['academics'] = (tenth + twelfth) / 2
        else:
            scores['academics'] = 70  # Default if not provided
        
        return scores
    
    @staticmethod
    def _calculate_skills_score(student: StudentProfile, job: Job) -> float:
        """
        Advanced skills matching with proficiency weighting
        
        ALGORITHM:
        1. Extract required skills from job
        2. For each required skill:
           a. Check if student has it in StudentSkill table
           b. If yes, use skill_strength_score (0-100)
           c. If no, check legacy skills field (50 points if found, 0 if not)
        3. Calculate average across all required skills
        
        Example:
        Job requires: [Python, Java, SQL]
        Student has:
        - Python (StudentSkill): strength 90
        - Java (legacy): 50 (found in skills string)
        - SQL: Not found = 0
        
        Score = (90 + 50 + 0) / 3 = 46.67
        
        Returns:
            Float score (0-100)
        """
        if not job.required_skills:
            return 100  # No skills required = perfect score
        
        required_skills = [s.strip().lower() for s in job.required_skills.split(',') if s.strip()]
        if not required_skills:
            return 100
        
        total_score = 0
        
        for required_skill in required_skills:
            # First, check StudentSkill table for proficiency
            skill_obj = Skill.query.filter(
                db.func.lower(Skill.name) == required_skill
            ).first()
            
            if skill_obj:
                student_skill = StudentSkill.query.filter_by(
                    student_id=student.id,
                    skill_id=skill_obj.id
                ).first()
                
                if student_skill:
                    # Use skill strength score (0-100)
                    total_score += student_skill.skill_strength_score
                    continue
            
            # Fallback: Check legacy skills string
            student_skills = student.get_skills_list()
            if required_skill in student_skills:
                total_score += 50  # Basic match without proficiency
            else:
                total_score += 0  # Skill not found
        
        # Average score across all required skills
        return total_score / len(required_skills)
    
    @staticmethod
    def _calculate_weighted_score(scores: Dict[str, float], job: Job) -> float:
        """
        Calculate weighted average of all component scores
        
        Formula:
        Final Score = Σ(weight_i * score_i) / Σ(weight_i)
        
        Default weights:
        - CGPA: 30%
        - Skills: 40%
        - Branch: 10%
        - Year: 10%
        - Academics: 10%
        
        Example:
        scores = {cgpa: 85, skills: 70, branch: 100, year: 100, academics: 80}
        weights = {cgpa: 30, skills: 40, branch: 10, year: 10, academics: 10}
        
        Final = (30*85 + 40*70 + 10*100 + 10*100 + 10*80) / 100
              = (2550 + 2800 + 1000 + 1000 + 800) / 100
              = 8150 / 100
              = 81.5
        
        Returns:
            Weighted score (0-100)
        """
        weights = {
            'cgpa': job.weight_cgpa or 30,
            'skills': job.weight_skills or 40,
            'branch': job.weight_branch or 10,
            'year': job.weight_year or 10,
            'academics': job.weight_academics or 10
        }
        
        weighted_sum = sum(weights[key] * scores[key] for key in scores)
        total_weight = sum(weights.values())
        
        return weighted_sum / total_weight if total_weight > 0 else 0
    
    @staticmethod
    def _generate_recommendations(
        student: StudentProfile,
        job: Job,
        hard_constraints: Dict[str, bool],
        score_breakdown: Dict[str, float]
    ) -> List[str]:
        """
        Generate personalized recommendations for improvement
        
        Analyzes where student fell short and suggests actions
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Check failed hard constraints
        if not hard_constraints.get('cgpa', True):
            recommendations.append(
                f"❌ CGPA Requirement: You need {job.min_cgpa} CGPA but have {student.cgpa}. "
                "Focus on improving grades."
            )
        
        if not hard_constraints.get('backlogs', True):
            recommendations.append(
                f"❌ Backlog Requirement: Maximum {job.max_backlogs} allowed, you have {student.active_backlogs}. "
                "Clear backlogs first."
            )
        
        if not hard_constraints.get('branch', True):
            recommendations.append(
                f"❌ Branch Mismatch: This job is for {job.eligible_branches} only. "
                "Look for jobs open to your branch."
            )
        
        # Analyze soft scores for improvement areas
        if score_breakdown.get('skills', 0) < 60:
            recommendations.append(
                f"⚠️ Skills Gap: Your skill match is {score_breakdown['skills']:.1f}%. "
                f"Consider learning: {job.required_skills}"
            )
        
        if score_breakdown.get('cgpa', 0) < 70:
            recommendations.append(
                "💡 Improve CGPA: Work on academic performance to boost eligibility."
            )
        
        if score_breakdown.get('academics', 0) < 70:
            recommendations.append(
                "💡 Academic History: Some companies prefer stronger 10th/12th scores."
            )
        
        # If student is eligible with good score
        if all(hard_constraints.values()) and score_breakdown.get('skills', 0) >= 80:
            recommendations.append(
                "✅ Excellent Match! You meet all requirements. Apply with confidence!"
            )
        
        return recommendations
    
    @staticmethod
    def get_eligible_students_ranked(job_id: int) -> List[Tuple[StudentProfile, EligibilityResult]]:
        """
        Get all eligible students for a job, ranked by eligibility score
        
        Args:
            job_id: Job posting ID
            
        Returns:
            List of (student, eligibility_result) tuples, sorted by score
        """
        job = Job.query.get(job_id)
        if not job:
            return []
        
        # Get all students
        students = StudentProfile.query.filter_by().all()
        
        # Calculate eligibility for each
        eligible_students = []
        for student in students:
            result = EligibilityEngine.check_eligibility(student, job)
            if result.is_eligible:
                eligible_students.append((student, result))
        
        # Sort by eligibility score (descending), then by CGPA
        eligible_students.sort(
            key=lambda x: (x[1].eligibility_score, x[0].cgpa or 0),
            reverse=True
        )
        
        return eligible_students
    
    @staticmethod
    def filter_students_by_criteria(
        min_score: float = 0,
        min_cgpa: float = 0,
        required_skills: List[str] = None,
        branches: List[str] = None,
        max_backlogs: int = None
    ) -> List[StudentProfile]:
        """
        Advanced student filtering with multiple criteria
        
        Args:
            min_score: Minimum eligibility score
            min_cgpa: Minimum CGPA
            required_skills: List of required skill names
            branches: List of eligible branches
            max_backlogs: Maximum backlogs allowed
            
        Returns:
            List of matching students
        """
        query = StudentProfile.query
        
        # Filter by CGPA
        if min_cgpa > 0:
            query = query.filter(StudentProfile.cgpa >= min_cgpa)
        
        # Filter by backlogs
        if max_backlogs is not None:
            query = query.filter(StudentProfile.active_backlogs <= max_backlogs)
        
        # Filter by branches
        if branches:
            query = query.filter(StudentProfile.branch.in_(branches))
        
        students = query.all()
        
        # Filter by skills if specified
        if required_skills:
            filtered = []
            for student in students:
                student_skills = student.get_skills_list()
                has_all_skills = all(
                    skill.lower() in student_skills
                    for skill in required_skills
                )
                if has_all_skills:
                    filtered.append(student)
            students = filtered
        
        return students
