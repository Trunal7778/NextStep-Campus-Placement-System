"""
Data Export Service
Handles exporting data to CSV and Excel formats with pagination for large datasets
"""
import csv
from io import StringIO, BytesIO
from datetime import datetime
from flask import Response, current_app
from app.models import StudentProfile, CompanyProfile, Job, Application, Placement, User


class DataExportService:
    """Service for exporting data in various formats"""
    
    # Chunk size for pagination to prevent memory overflow
    CHUNK_SIZE = 1000
    
    @staticmethod
    def export_students_to_csv():
        """Export all students data to CSV with pagination"""
        try:
            from app.models import User
            
            output = StringIO()
            writer = csv.writer(output)
            
            # Write headers
            writer.writerow([
                'ID', 'Name', 'Email', 'Phone', 'University', 'Degree', 'Branch',
                'Year', 'CGPA', 'Graduation Year', 'Skills', 'Active', 'Approved',
                'Placement Status', 'Created At'
            ])
            
            # Process in chunks to avoid memory issues with large datasets
            offset = 0
            while True:
                students = StudentProfile.query.join(User).limit(
                    DataExportService.CHUNK_SIZE
                ).offset(offset).all()
                
                if not students:
                    break
                
                # Write data
                for student in students:
                    writer.writerow([
                        student.id,
                        student.user.name,
                        student.user.email,
                        student.phone or 'N/A',
                        student.university or 'N/A',
                        student.degree or 'N/A',
                        student.branch or 'N/A',
                        student.year or 'N/A',
                        student.cgpa or 0.0,
                        student.graduation_year or 'N/A',
                        student.skills or 'N/A',
                        'Yes' if student.user.is_active else 'No',
                        'Yes' if student.user.approved else 'No',
                        student.placement_status,
                        student.created_at.strftime('%Y-%m-%d %H:%M') if student.created_at else 'N/A'
                    ])
                
                offset += DataExportService.CHUNK_SIZE
                current_app.logger.info(f"Exported {offset} student records...")
            
            filename = f'students_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': f'attachment; filename={filename}'}
            )
            
        except Exception as e:
            current_app.logger.error(f"Student export failed: {str(e)}")
            raise
    
    @staticmethod
    def export_companies_to_csv():
        """Export all companies data to CSV with pagination"""
        try:
            output = StringIO()
            writer = csv.writer(output)
            
            # Write headers
            writer.writerow([
                'ID', 'Company Name', 'Contact Name', 'Email', 'Phone',
                'Company Type', 'Industry', 'City', 'Country', 'Website',
                'Status', 'Active', 'Approved', 'Created At'
            ])
            
            # Process in chunks
            offset = 0
            while True:
                companies = CompanyProfile.query.join(User).limit(
                    DataExportService.CHUNK_SIZE
                ).offset(offset).all()
                
                if not companies:
                    break
                
                # Write data
                for company in companies:
                    writer.writerow([
                        company.id,
                        company.company_name,
                        company.user.name,
                        company.user.email,
                        company.phone or 'N/A',
                        company.company_type or 'N/A',
                        company.industry or 'N/A',
                        company.city or 'N/A',
                        company.country or 'N/A',
                        company.website or 'N/A',
                        company.status,
                        'Yes' if company.user.is_active else 'No',
                        'Yes' if company.user.approved else 'No',
                        company.created_at.strftime('%Y-%m-%d %H:%M') if company.created_at else 'N/A'
                    ])
                
                offset += DataExportService.CHUNK_SIZE
                current_app.logger.info(f"Exported {offset} company records...")
            
            filename = f'companies_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': f'attachment; filename={filename}'}
            )
            
        except Exception as e:
            current_app.logger.error(f"Companies export failed: {str(e)}")
            raise
    
    @staticmethod
    def export_applications_to_csv(job_id=None, student_id=None, status=None):
        """Export applications data to CSV with pagination"""
        try:
            query = Application.query
            
            if job_id:
                query = query.filter_by(job_id=job_id)
            if student_id:
                query = query.filter_by(student_id=student_id)
            if status:
                query = query.filter_by(current_status=status)
            
            output = StringIO()
            writer = csv.writer(output)
            
            # Write headers
            writer.writerow([
                'Application ID', 'Student Name', 'Student Email', 'Job Title',
                'Company', 'Status', 'Applied Date', 'Last Updated',
                'LinkedIn', 'Portfolio', 'Expected Salary'
            ])
            
            # Process in chunks
            offset = 0
            while True:
                applications = query.limit(
                    DataExportService.CHUNK_SIZE
                ).offset(offset).all()
                
                if not applications:
                    break
                
                # Write data
                for app in applications:
                    writer.writerow([
                        app.id,
                        app.student_profile.user.name,
                        app.student_profile.user.email,
                        app.job.title,
                        app.job.company.company_name,
                        app.current_status,
                        app.applied_at.strftime('%Y-%m-%d') if app.applied_at else 'N/A',
                        app.updated_at.strftime('%Y-%m-%d %H:%M') if app.updated_at else 'N/A',
                        app.linkedin_profile or 'N/A',
                        app.portfolio_url or 'N/A',
                        app.expected_salary or 'N/A'
                    ])
                
                offset += DataExportService.CHUNK_SIZE
                current_app.logger.info(f"Exported {offset} application records...")

            
            filename = f'applications_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': f'attachment; filename={filename}'}
            )
            
        except Exception as e:
            current_app.logger.error(f"Applications export failed: {str(e)}")
            raise
    
    @staticmethod
    def export_jobs_to_csv(company_id=None, is_active=None):
        """Export jobs data to CSV with pagination"""
        try:
            query = Job.query
            
            if company_id:
                query = query.filter_by(company_id=company_id)
            if is_active is not None:
                query = query.filter_by(is_active=is_active)
            
            output = StringIO()
            writer = csv.writer(output)
            
            # Write headers
            writer.writerow([
                'Job ID', 'Title', 'Company', 'Min CGPA', 'Eligible Branches',
                'Required Skills', 'Package CTC', 'Job Type', 'Active', 'Approved',
                'Posted Date', 'Application Count'
            ])
            
            # Process in chunks
            offset = 0
            while True:
                jobs = query.limit(
                    DataExportService.CHUNK_SIZE
                ).offset(offset).all()
                
                if not jobs:
                    break
                
                # Write data
                for job in jobs:
                    app_count = Application.query.filter_by(job_id=job.id).count()
                    writer.writerow([
                        job.id,
                        job.title,
                        job.company.company_name,
                        job.min_cgpa,
                        job.eligible_branches or 'N/A',
                        job.required_skills or 'N/A',
                        job.package_ctc or 'N/A',
                        job.job_type or 'Full-time',
                        'Yes' if job.is_active else 'No',
                        'Yes' if job.is_approved else 'No',
                        job.created_at.strftime('%Y-%m-%d') if job.created_at else 'N/A',
                        app_count
                    ])
                
                offset += DataExportService.CHUNK_SIZE
                current_app.logger.info(f"Exported {offset} job records...")
            
            filename = f'jobs_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': f'attachment; filename={filename}'}
            )
            
        except Exception as e:
            current_app.logger.error(f"Jobs export failed: {str(e)}")
            raise
    
    @staticmethod
    def export_placements_to_csv():
        """Export placement data to CSV"""
        try:
            placements = Placement.query.all()
            
            output = StringIO()
            writer = csv.writer(output)
            
            # Write headers
            writer.writerow([
                'Placement ID', 'Student Name', 'Student Email', 'Branch', 'CGPA',
                'Company', 'Job Title', 'Package Offered', 'Status',
                'Placement Date'
            ])
            
            # Write data
            for placement in placements:
                writer.writerow([
                    placement.id,
                    placement.student.user.name,
                    placement.student.user.email,
                    placement.student.branch or 'N/A',
                    placement.student.cgpa or 0.0,
                    placement.company.company_name,
                    placement.job.title,
                    placement.package_offered or 'N/A',
                    placement.status,
                    placement.placement_date.strftime('%Y-%m-%d') if placement.placement_date else 'N/A'
                ])
            
            filename = f'placements_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': f'attachment; filename={filename}'}
            )
            
        except Exception as e:
            current_app.logger.error(f"Placements export failed: {str(e)}")
            raise
    
    @staticmethod
    def export_placement_report():
        """Generate comprehensive placement report with statistics"""
        try:
            from app.services.placement_service import PlacementService
            
            stats = PlacementService.get_placement_statistics()
            placements = Placement.query.all()
            
            output = StringIO()
            writer = csv.writer(output)
            
            # Write summary section
            writer.writerow(['PLACEMENT STATISTICS REPORT'])
            writer.writerow(['Generated on:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow([])
            
            # Write overview
            writer.writerow(['OVERVIEW'])
            overview = stats.get('overview', {})
            writer.writerow(['Total Students:', overview.get('total_students', 0)])
            writer.writerow(['Placed Students:', overview.get('placed', 0)])
            writer.writerow(['Unplaced Students:', overview.get('unplaced', 0)])
            writer.writerow(['Placement Percentage:', f"{overview.get('placement_percentage', 0):.2f}%"])
            writer.writerow([])
            
            # Write branch-wise statistics
            writer.writerow(['BRANCH-WISE PLACEMENT'])
            writer.writerow(['Branch', 'Placements'])
            for item in stats.get('by_branch', []):
                writer.writerow([item.get('branch', 'N/A'), item.get('count', 0)])
            writer.writerow([])
            
            # Write company-wise statistics
            writer.writerow(['COMPANY-WISE PLACEMENT'])
            writer.writerow(['Company', 'Placements'])
            for item in stats.get('by_company', []):
                writer.writerow([item.get('company', 'N/A'), item.get('count', 0)])
            writer.writerow([])
            
            # Write detailed placements
            writer.writerow(['DETAILED PLACEMENT DATA'])
            writer.writerow([
                'Student Name', 'Branch', 'CGPA', 'Company', 'Job Title',
                'Package', 'Date'
            ])
            
            for placement in placements:
                writer.writerow([
                    placement.student.user.name,
                    placement.student.branch or 'N/A',
                    placement.student.cgpa or 0.0,
                    placement.company.company_name,
                    placement.job.title,
                    placement.package_offered or 'N/A',
                    placement.placement_date.strftime('%Y-%m-%d') if placement.placement_date else 'N/A'
                ])
            
            filename = f'placement_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': f'attachment; filename={filename}'}
            )
            
        except Exception as e:
            current_app.logger.error(f"Placement report failed: {str(e)}")
            raise

