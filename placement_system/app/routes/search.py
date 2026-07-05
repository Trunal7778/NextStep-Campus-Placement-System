"""
Search Routes
API endpoints for search and filtering
"""
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app.services.search_service import SearchService
from datetime import datetime

search_bp = Blueprint('search', __name__, url_prefix='/api/search')


@search_bp.route('/')
def global_search():
    """Global search across jobs, companies, students"""
    query = request.args.get('q', '').strip()
    
    if not query or len(query) < 2:
        return jsonify({'jobs': [], 'companies': [], 'students': []})
    
    try:
        results = SearchService.global_search(query, current_user if current_user.is_authenticated else None)
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@search_bp.route('/suggestions')
def search_suggestions():
    """Get search suggestions for global search"""
    query = request.args.get('q', '').strip()
    
    if not query or len(query) < 2:
        return jsonify({'suggestions': []})
    
    suggestions = SearchService.get_search_suggestions(query)
    return jsonify({'suggestions': suggestions})


@search_bp.route('/jobs')
@login_required
def search_jobs():
    """Search jobs with filters"""
    # Get query parameters
    query = request.args.get('q', '').strip() or None
    company_id = request.args.get('company_id', type=int) or None
    min_cgpa = request.args.get('min_cgpa', type=float) or None
    max_cgpa = request.args.get('max_cgpa', type=float) or None
    branch = request.args.get('branch', '').strip() or None
    skills_str = request.args.get('skills', '')
    skills = [s.strip() for s in skills_str.split(',') if s.strip()] if skills_str else None
    is_active = request.args.get('is_active', 'true').lower() == 'true'
    job_type = request.args.get('job_type', '').strip() or None
    posted_after_str = request.args.get('posted_after', '')
    posted_before_str = request.args.get('posted_before', '')
    
    # Parse dates
    posted_after = None
    posted_before = None
    if posted_after_str:
        try:
            posted_after = datetime.fromisoformat(posted_after_str.replace('Z', '+00:00'))
        except ValueError:
            pass
    if posted_before_str:
        try:
            posted_before = datetime.fromisoformat(posted_before_str.replace('Z', '+00:00'))
        except ValueError:
            pass
    
    # Search
    jobs = SearchService.search_jobs(
        query=query,
        company_id=company_id,
        min_cgpa=min_cgpa,
        max_cgpa=max_cgpa,
        branch=branch,
        skills=skills,
        is_active=is_active,
        job_type=job_type,
        posted_after=posted_after,
        posted_before=posted_before
    )
    
    # Convert to JSON
    results = []
    for job in jobs:
        # Access company through relationship (backref from CompanyProfile)
        company_name = None
        try:
            if hasattr(job, 'company') and job.company:
                company_name = job.company.company_name
        except Exception:
            pass
        
        results.append({
            'id': job.id,
            'title': job.title,
            'company': company_name,
            'min_cgpa': job.min_cgpa,
            'package_ctc': job.package_ctc,
            'required_skills': job.required_skills,
            'eligible_branches': job.eligible_branches,
            'job_type': job.job_type,
            'posted_at': job.posted_at.isoformat() if job.posted_at else None,
            'is_active': job.is_active
        })
    
    return jsonify({
        'results': results,
        'count': len(results)
    })


@search_bp.route('/students')
@login_required
def search_students():
    """Search students with filters (admin only)"""
    if current_user.role != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Get query parameters
    query = request.args.get('q', '').strip() or None
    branch = request.args.get('branch', '').strip() or None
    min_cgpa = request.args.get('min_cgpa', type=float) or None
    max_cgpa = request.args.get('max_cgpa', type=float) or None
    year = request.args.get('year', type=int) or None
    skills_str = request.args.get('skills', '')
    skills = [s.strip() for s in skills_str.split(',') if s.strip()] if skills_str else None
    placement_status = request.args.get('placement_status', '').strip() or None
    max_backlogs = request.args.get('max_backlogs', type=int) or None
    has_resume = request.args.get('has_resume', type=bool) if request.args.get('has_resume') else None
    
    # Search
    students = SearchService.search_students(
        query=query,
        branch=branch,
        min_cgpa=min_cgpa,
        max_cgpa=max_cgpa,
        year=year,
        skills=skills,
        placement_status=placement_status,
        max_backlogs=max_backlogs,
        has_resume=has_resume
    )
    
    # Convert to JSON
    results = []
    for student in students:
        results.append({
            'id': student.id,
            'name': student.user.name,
            'email': student.user.email,
            'branch': student.branch,
            'year': student.year,
            'cgpa': student.cgpa,
            'placement_status': student.placement_status,
            'has_resume': bool(student.resume_filename)
        })
    
    return jsonify({
        'results': results,
        'count': len(results)
    })


@search_bp.route('/companies')
@login_required
def search_companies():
    """Search companies with filters"""
    # Get query parameters
    query = request.args.get('q', '').strip() or None
    status = request.args.get('status', '').strip() or None
    has_jobs = request.args.get('has_jobs', type=bool) if request.args.get('has_jobs') else None
    min_jobs = request.args.get('min_jobs', type=int) or None
    
    # Search
    companies = SearchService.search_companies(
        query=query,
        status=status,
        has_jobs=has_jobs,
        min_jobs=min_jobs
    )
    
    # Convert to JSON
    results = []
    for company in companies:
        results.append({
            'id': company.id,
            'company_name': company.company_name,
            'website': company.website,
            'status': company.status,
            'job_count': len(company.jobs) if hasattr(company, 'jobs') else 0
        })
    
    return jsonify({
        'results': results,
        'count': len(results)
    })


@search_bp.route('/applications')
@login_required
def search_applications():
    """Search applications with filters"""
    # Get query parameters
    query = request.args.get('q', '').strip() or None
    job_id = request.args.get('job_id', type=int) or None
    student_id = request.args.get('student_id', type=int) or None
    company_id = request.args.get('company_id', type=int) or None
    status = request.args.get('status', '').strip() or None
    statuses_str = request.args.get('statuses', '')
    statuses = [s.strip() for s in statuses_str.split(',') if s.strip()] if statuses_str else None
    applied_after_str = request.args.get('applied_after', '')
    applied_before_str = request.args.get('applied_before', '')
    min_cgpa = request.args.get('min_cgpa', type=float) or None
    branch = request.args.get('branch', '').strip() or None
    
    # Parse dates
    applied_after = None
    applied_before = None
    if applied_after_str:
        try:
            applied_after = datetime.fromisoformat(applied_after_str.replace('Z', '+00:00'))
        except ValueError:
            pass
    if applied_before_str:
        try:
            applied_before = datetime.fromisoformat(applied_before_str.replace('Z', '+00:00'))
        except ValueError:
            pass
    
    # Search
    applications = SearchService.search_applications(
        query=query,
        job_id=job_id,
        student_id=student_id,
        company_id=company_id,
        status=status,
        statuses=statuses,
        applied_after=applied_after,
        applied_before=applied_before,
        min_cgpa=min_cgpa,
        branch=branch
    )
    
    # Convert to JSON
    results = []
    for app in applications:
        results.append({
            'id': app.id,
            'job_title': app.job.title if app.job else None,
            'student_name': app.student.user.name if app.student else None,
            'company_name': app.job.company.company_name if app.job and app.job.company else None,
            'status': app.current_status or app.status,
            'applied_at': app.applied_at.isoformat() if app.applied_at else None
        })
    
    return jsonify({
        'results': results,
        'count': len(results)
    })

