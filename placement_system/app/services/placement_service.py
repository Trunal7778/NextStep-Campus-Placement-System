"""
Placement Service
Handles placement recording and analytics
"""
from typing import Optional, Tuple, Dict, List
from app.models import db, Placement, Application, StudentProfile, CompanyProfile, Job


class PlacementService:
    """Service class for placement operations"""
    
    @staticmethod
    def record_placement(
        student_id: int,
        company_id: int,
        job_id: int,
        package_offered: str = None
    ) -> Tuple[bool, Optional[Placement], Optional[str]]:
        """
        Record a placement (admin action)
        
        Args:
            student_id: Student profile ID
            company_id: Company profile ID
            job_id: Job ID
            package_offered: Package offered
            
        Returns:
            Tuple of (success, placement_object, error_message)
        """
        # Validate student
        student = StudentProfile.query.get(student_id)
        if not student:
            return False, None, "Student not found"
        
        # Validate company
        company = CompanyProfile.query.get(company_id)
        if not company:
            return False, None, "Company not found"
        
        # Validate job
        job = Job.query.get(job_id)
        if not job:
            return False, None, "Job not found"
        
        # Check if application exists
        application = Application.query.filter_by(
            student_id=student_id,
            job_id=job_id
        ).first()
        
        if not application:
            return False, None, "No application found for this student and job"
        
        try:
            # Create placement record
            placement = Placement(
                student_id=student_id,
                company_id=company_id,
                job_id=job_id,
                package_offered=package_offered or job.package_ctc,
                status=Placement.STATUS_PLACED
            )
            
            # Update application status
            application.status = Application.STATUS_SELECTED
            
            # Update student placement status
            student.placement_status = 'Placed'
            
            db.session.add(placement)
            db.session.commit()
            
            return True, placement, None
            
        except Exception as e:
            db.session.rollback()
            return False, None, f"Failed to record placement: {str(e)}"
    
    @staticmethod
    def get_placement_statistics() -> Dict:
        """
        Get overall placement statistics
        
        Returns:
            Dictionary with placement statistics
        """
        total_students = StudentProfile.query.count()
        placed_students = Placement.query.count()
        unplaced_students = max(total_students - placed_students, 0)
        
        # Placement by branch
        branch_stats = db.session.query(
            StudentProfile.branch,
            db.func.count(Placement.id)
        ).join(
            Placement, Placement.student_id == StudentProfile.id
        ).group_by(StudentProfile.branch).all()
        
        # Placement by company
        company_stats = db.session.query(
            CompanyProfile.company_name,
            db.func.count(Placement.id)
        ).join(
            Placement, Placement.company_id == CompanyProfile.id
        ).group_by(CompanyProfile.company_name).all()
        
        # Package statistics
        package_stats = db.session.query(
            Job.package_ctc,
            db.func.count(Placement.id)
        ).join(
            Placement, Placement.job_id == Job.id
        ).group_by(Job.package_ctc).all()
        
        return {
            'overview': {
                'total_students': total_students,
                'placed': placed_students,
                'unplaced': unplaced_students,
                'placement_percentage': round((placed_students / total_students * 100), 2) if total_students > 0 else 0
            },
            'by_branch': [
                {'branch': branch or 'N/A', 'count': count}
                for branch, count in branch_stats
            ],
            'by_company': [
                {'company': company or 'N/A', 'count': count}
                for company, count in company_stats
            ],
            'by_package': [
                {'package': package or 'N/A', 'count': count}
                for package, count in package_stats
            ]
        }
    
    @staticmethod
    def get_student_placement(student_id: int) -> Optional[Placement]:
        """
        Get placement record for a student
        
        Args:
            student_id: Student profile ID
            
        Returns:
            Placement object or None
        """
        return Placement.query.filter_by(student_id=student_id).first()
    
    @staticmethod
    def get_company_placements(company_id: int) -> List[Placement]:
        """
        Get all placements for a company
        
        Args:
            company_id: Company profile ID
            
        Returns:
            List of placement objects
        """
        return Placement.query.filter_by(company_id=company_id).order_by(
            Placement.placement_date.desc()
        ).all()
    
    @staticmethod
    def get_recent_placements(limit: int = 10) -> List[Placement]:
        """
        Get recent placements
        
        Args:
            limit: Number of placements to retrieve
            
        Returns:
            List of recent placement objects
        """
        return Placement.query.order_by(
            Placement.placement_date.desc()
        ).limit(limit).all()
