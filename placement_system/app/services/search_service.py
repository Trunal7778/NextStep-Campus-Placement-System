"""
Search Service
Advanced search and filtering functionality for jobs, students, companies, and applications
"""
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy import or_, and_, func
from app.models import db, Job, StudentProfile, CompanyProfile, Application, User, Skill, StudentSkill


class SearchService:
    """Service for advanced search and filtering"""
    
    @staticmethod
    def search_jobs(
        query: str = None,
        company_id: int = None,
        min_cgpa: float = None,
        max_cgpa: float = None,
        branch: str = None,
        skills: List[str] = None,
        is_active: bool = True,
        min_package: str = None,
        max_package: str = None,
        job_type: str = None,
        posted_after: datetime = None,
        posted_before: datetime = None,
        limit: int = 50
    ) -> List[Job]:
        """
        Advanced job search with multiple filters
        
        Args:
            query: Text search in title and description
            company_id: Filter by company
            min_cgpa: Minimum CGPA requirement
            max_cgpa: Maximum CGPA requirement
            branch: Filter by branch
            skills: List of required skills
            is_active: Filter active/inactive jobs
            min_package: Minimum package (e.g., "5 LPA")
            max_package: Maximum package
            job_type: Job type (Full-time, Internship, etc.)
            posted_after: Posted after date
            posted_before: Posted before date
            limit: Maximum results
            
        Returns:
            List of matching jobs
        """
        jobs_query = Job.query
        
        # Text search
        if query:
            search_term = f'%{query}%'
            jobs_query = jobs_query.filter(
                or_(
                    Job.title.ilike(search_term),
                    Job.description.ilike(search_term),
                    Job.required_skills.ilike(search_term)
                )
            )
        
        # Company filter
        if company_id:
            jobs_query = jobs_query.filter_by(company_id=company_id)
        
        # CGPA filters
        if min_cgpa is not None:
            jobs_query = jobs_query.filter(Job.min_cgpa >= min_cgpa)
        if max_cgpa is not None:
            jobs_query = jobs_query.filter(Job.min_cgpa <= max_cgpa)
        
        # Branch filter
        if branch:
            jobs_query = jobs_query.filter(Job.eligible_branches.ilike(f'%{branch}%'))
        
        # Skills filter
        if skills:
            for skill in skills:
                jobs_query = jobs_query.filter(Job.required_skills.ilike(f'%{skill}%'))
        
        # Active filter
        if is_active is not None:
            jobs_query = jobs_query.filter_by(is_active=is_active)
        
        # Package filters (basic string comparison - can be enhanced)
        if min_package:
            # Extract numeric value for comparison
            jobs_query = jobs_query.filter(Job.package_ctc.isnot(None))
        if max_package:
            jobs_query = jobs_query.filter(Job.package_ctc.isnot(None))
        
        # Job type filter
        if job_type:
            jobs_query = jobs_query.filter_by(job_type=job_type)
        
        # Date filters
        if posted_after:
            jobs_query = jobs_query.filter(Job.posted_at >= posted_after)
        if posted_before:
            jobs_query = jobs_query.filter(Job.posted_at <= posted_before)
        
        # Join with company for efficient access
        jobs_query = jobs_query.join(CompanyProfile)
        
        return jobs_query.order_by(Job.posted_at.desc()).limit(limit).all()
    
    @staticmethod
    def search_students(
        query: str = None,
        branch: str = None,
        min_cgpa: float = None,
        max_cgpa: float = None,
        year: int = None,
        skills: List[str] = None,
        placement_status: str = None,
        max_backlogs: int = None,
        has_resume: bool = None,
        limit: int = 50
    ) -> List[StudentProfile]:
        """
        Advanced student search with multiple filters
        
        Args:
            query: Text search in name, email, skills
            branch: Filter by branch
            min_cgpa: Minimum CGPA
            max_cgpa: Maximum CGPA
            year: Academic year
            skills: List of required skills
            placement_status: Placement status filter
            max_backlogs: Maximum backlogs allowed
            has_resume: Filter by resume availability
            limit: Maximum results
            
        Returns:
            List of matching students
        """
        students_query = StudentProfile.query.join(User)
        
        # Text search
        if query:
            search_term = f'%{query}%'
            students_query = students_query.filter(
                or_(
                    User.name.ilike(search_term),
                    User.email.ilike(search_term),
                    StudentProfile.skills.ilike(search_term),
                    StudentProfile.soft_skills.ilike(search_term)
                )
            )
        
        # Branch filter
        if branch:
            students_query = students_query.filter(StudentProfile.branch.ilike(f'%{branch}%'))
        
        # CGPA filters
        if min_cgpa is not None:
            students_query = students_query.filter(StudentProfile.cgpa >= min_cgpa)
        if max_cgpa is not None:
            students_query = students_query.filter(StudentProfile.cgpa <= max_cgpa)
        
        # Year filter
        if year:
            students_query = students_query.filter_by(year=year)
        
        # Skills filter
        if skills:
            # Join with StudentSkill table for better skill matching
            for skill_name in skills:
                skill_obj = Skill.query.filter(func.lower(Skill.name) == skill_name.lower()).first()
                if skill_obj:
                    students_query = students_query.join(StudentSkill).filter(
                        StudentSkill.skill_id == skill_obj.id
                    )
                else:
                    # Fallback to skills string search
                    students_query = students_query.filter(
                        StudentProfile.skills.ilike(f'%{skill_name}%')
                    )
        
        # Placement status filter
        if placement_status:
            students_query = students_query.filter_by(placement_status=placement_status)
        
        # Backlogs filter
        if max_backlogs is not None:
            students_query = students_query.filter(
                StudentProfile.active_backlogs <= max_backlogs
            )
        
        # Resume filter
        if has_resume is not None:
            if has_resume:
                students_query = students_query.filter(StudentProfile.resume_filename.isnot(None))
            else:
                students_query = students_query.filter(StudentProfile.resume_filename.is_(None))
        
        return students_query.distinct().order_by(StudentProfile.cgpa.desc()).limit(limit).all()
    
    @staticmethod
    def search_companies(
        query: str = None,
        status: str = None,
        has_jobs: bool = None,
        min_jobs: int = None,
        limit: int = 50
    ) -> List[CompanyProfile]:
        """
        Advanced company search with filters
        
        Args:
            query: Text search in company name, description
            status: Company status (pending, approved, blocked)
            has_jobs: Filter companies with/without jobs
            min_jobs: Minimum number of jobs posted
            limit: Maximum results
            
        Returns:
            List of matching companies
        """
        companies_query = CompanyProfile.query.join(User)
        
        # Text search
        if query:
            search_term = f'%{query}%'
            companies_query = companies_query.filter(
                or_(
                    CompanyProfile.company_name.ilike(search_term),
                    CompanyProfile.description.ilike(search_term),
                    User.name.ilike(search_term),
                    User.email.ilike(search_term)
                )
            )
        
        # Status filter
        if status:
            companies_query = companies_query.filter_by(status=status)
        
        # Jobs filter
        if has_jobs is not None or min_jobs:
            companies_query = companies_query.outerjoin(Job).group_by(CompanyProfile.id)
            if has_jobs is not None:
                if has_jobs:
                    companies_query = companies_query.having(func.count(Job.id) > 0)
                else:
                    companies_query = companies_query.having(func.count(Job.id) == 0)
            if min_jobs:
                companies_query = companies_query.having(func.count(Job.id) >= min_jobs)
        
        return companies_query.order_by(CompanyProfile.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def search_applications(
        query: str = None,
        job_id: int = None,
        student_id: int = None,
        company_id: int = None,
        status: str = None,
        statuses: List[str] = None,
        applied_after: datetime = None,
        applied_before: datetime = None,
        min_cgpa: float = None,
        branch: str = None,
        limit: int = 50
    ) -> List[Application]:
        """
        Advanced application search with filters
        
        Args:
            query: Text search in job title, student name
            job_id: Filter by job
            student_id: Filter by student
            company_id: Filter by company
            status: Single status filter
            statuses: Multiple status filter
            applied_after: Applied after date
            applied_before: Applied before date
            min_cgpa: Minimum student CGPA
            branch: Student branch filter
            limit: Maximum results
            
        Returns:
            List of matching applications
        """
        applications_query = Application.query.join(Job).join(StudentProfile).join(User)
        
        # Text search
        if query:
            search_term = f'%{query}%'
            applications_query = applications_query.filter(
                or_(
                    Job.title.ilike(search_term),
                    User.name.ilike(search_term),
                    User.email.ilike(search_term)
                )
            )
        
        # Job filter
        if job_id:
            applications_query = applications_query.filter_by(job_id=job_id)
        
        # Student filter
        if student_id:
            applications_query = applications_query.filter_by(student_id=student_id)
        
        # Company filter
        if company_id:
            applications_query = applications_query.join(CompanyProfile).filter(
                CompanyProfile.id == company_id
            )
        
        # Status filters
        if status:
            applications_query = applications_query.filter_by(current_status=status)
        elif statuses:
            applications_query = applications_query.filter(
                Application.current_status.in_(statuses)
            )
        
        # Date filters
        if applied_after:
            applications_query = applications_query.filter(Application.applied_at >= applied_after)
        if applied_before:
            applications_query = applications_query.filter(Application.applied_at <= applied_before)
        
        # Student profile filters
        if min_cgpa:
            applications_query = applications_query.filter(StudentProfile.cgpa >= min_cgpa)
        if branch:
            applications_query = applications_query.filter(StudentProfile.branch.ilike(f'%{branch}%'))
        
        return applications_query.order_by(Application.applied_at.desc()).limit(limit).all()
    
    @staticmethod
    def get_search_suggestions(query: str, limit: int = 8) -> List[Dict]:
        """
        Get search suggestions for global search
        
        Args:
            query: Search query
            limit: Maximum suggestions
            
        Returns:
            List of suggestion dictionaries with title, subtitle, url
        """
        if not query or len(query) < 2:
            return []
        
        suggestions = []
        search_term = f'%{query}%'
        
        # Job suggestions
        jobs = Job.query.filter(
            Job.title.ilike(search_term),
            Job.is_active == True
        ).limit(3).all()
        
        for job in jobs:
            suggestions.append({
                'title': job.title,
                'subtitle': f"Job at {job.company.company_name if job.company else 'Unknown'}",
                'url': f'/student/jobs',
                'type': 'job'
            })
        
        # Student suggestions (admin only)
        students = StudentProfile.query.join(User).filter(
            User.name.ilike(search_term)
        ).limit(2).all()
        
        for student in students:
            suggestions.append({
                'title': student.user.name,
                'subtitle': f"Student - {student.branch or 'N/A'}",
                'url': f'/admin/students',
                'type': 'student'
            })
        
        # Company suggestions
        companies = CompanyProfile.query.filter(
            CompanyProfile.company_name.ilike(search_term)
        ).limit(2).all()
        
        for company in companies:
            suggestions.append({
                'title': company.company_name,
                'subtitle': 'Company',
                'url': f'/admin/companies',
                'type': 'company'
            })
        
        return suggestions[:limit]
    
    @staticmethod
    def global_search(query: str, user=None, limit: int = 10) -> Dict:
        """
        Global search across jobs, students, and companies
        
        Args:
            query: Search query string
            user: Current user object (for role-based filtering)
            limit: Maximum results per category
            
        Returns:
            Dictionary with 'jobs', 'students', 'companies' keys containing search results
        """
        if not query or len(query) < 2:
            return {'jobs': [], 'students': [], 'companies': []}
        
        results = {
            'jobs': [],
            'students': [],
            'companies': []
        }
        
        search_term = f'%{query}%'
        
        # Search Jobs (visible to all authenticated users)
        try:
            jobs = Job.query.join(CompanyProfile).join(User).filter(
                or_(
                    Job.title.ilike(search_term),
                    Job.description.ilike(search_term),
                    Job.required_skills.ilike(search_term),
                    CompanyProfile.company_name.ilike(search_term)
                ),
                Job.is_active == True
            ).limit(limit).all()
            
            results['jobs'] = [{
                'id': job.id,
                'title': job.title,
                'company': job.company.company_name if job.company else 'N/A',
                'package': job.package_ctc or 'Not disclosed',
                'location': job.location or 'Not specified',
                'job_type': job.job_type or 'Full-time',
                'url': f'/student/jobs/{job.id}'
            } for job in jobs]
        except Exception as e:
            results['jobs'] = []
        
        # Search Students (admin only)
        if user and hasattr(user, 'role') and user.role == 'admin':
            try:
                students = StudentProfile.query.join(User).filter(
                    or_(
                        User.name.ilike(search_term),
                        User.email.ilike(search_term),
                        StudentProfile.roll_number.ilike(search_term),
                        StudentProfile.branch.ilike(search_term),
                        StudentProfile.degree.ilike(search_term)
                    )
                ).limit(limit).all()
                
                results['students'] = [{
                    'id': student.id,
                    'name': student.user.name,
                    'email': student.user.email,
                    'roll_number': student.roll_number,
                    'branch': student.branch or 'N/A',
                    'cgpa': float(student.cgpa) if student.cgpa else 0.0,
                    'url': f'/admin/students/{student.user_id}/view'
                } for student in students]
            except Exception as e:
                results['students'] = []
        
        # Search Companies (admin and company users)
        if user and hasattr(user, 'role') and user.role in ['admin', 'company']:
            try:
                companies = CompanyProfile.query.join(User).filter(
                    or_(
                        CompanyProfile.company_name.ilike(search_term),
                        CompanyProfile.description.ilike(search_term),
                        CompanyProfile.industry.ilike(search_term),
                        User.email.ilike(search_term)
                    )
                ).limit(limit).all()
                
                results['companies'] = [{
                    'id': company.id,
                    'name': company.company_name,
                    'industry': company.industry or 'N/A',
                    'website': company.website or '',
                    'location': f"{company.city}, {company.state}" if company.city else 'N/A',
                    'url': f'/admin/companies/{company.user_id}/view'
                } for company in companies]
            except Exception as e:
                results['companies'] = []
        
        return results
