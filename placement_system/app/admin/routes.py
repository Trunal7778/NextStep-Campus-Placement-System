"""
Admin Routes
Administrative functions - user approvals, job management, placements
"""
from datetime import datetime, timedelta
from io import BytesIO

from flask import render_template, request, redirect, url_for, flash, jsonify, current_app, send_file
from flask_login import login_required, current_user
from app.admin import admin_bp
from app.auth.decorators import admin_required
from app.models import db, User, StudentProfile, CompanyProfile, Job, Application, AuditLog, ContactMessage
from app.services.auth_service import AuthService
from app.services.placement_service import PlacementService
from app.services.application_service import ApplicationService
from app.services.notification_service import send_notification
from app.services.export_service import DataExportService


def _log_admin_action(action, resource_type=None, resource_id=None, details=None):
    """Central audit logger for admin actions."""
    try:
        AuditLog.log_action(
            user_id=current_user.id if current_user.is_authenticated else None,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string if request.user_agent else None
        )
    except Exception:
        current_app.logger.exception('Audit log failed: %s %s', action, resource_id)


def _get_student_user(user_id):
    """Fetch a student user by id, enforcing role check."""
    return User.query.filter_by(id=user_id, role='student').first()


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard with overview statistics"""
    # Get statistics
    counts = {
        'students': StudentProfile.query.count(),
        'companies': CompanyProfile.query.count(),
        'jobs': Job.query.filter_by(is_approved=True, is_active=True).count(),
        'applications': Application.query.count()
    }
    
    # Get pending approvals
    pending_students = User.query.filter_by(role='student', approved=False).all()
    pending_companies = User.query.filter_by(role='company', approved=False).all()
    
    # Get recent applications
    recent_applications = Application.query.order_by(
        Application.applied_at.desc()
    ).limit(10).all()
    
    return render_template(
        'admin/dashboard.html',
        counts=counts,
        pending_students=pending_students,
        pending_companies=pending_companies,
        applications=recent_applications
    )


@admin_bp.route('/analytics')
@login_required
@admin_required
def analytics():
    """Render analytics dashboard for admin"""
    stats = {
        'students': StudentProfile.query.count(),
        'companies': CompanyProfile.query.count(),
        'jobs': Job.query.filter_by(is_approved=True, is_active=True).count(),
        'applications': Application.query.count()
    }

    placement_stats = PlacementService.get_placement_statistics()
    pipeline = ApplicationService.get_pipeline_metrics()

    return render_template(
        'admin/analytics.html',
        stats=stats,
        placement_stats=placement_stats,
        pipeline=pipeline
    )


@admin_bp.route('/users/<int:user_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_user(user_id):
    """Approve a user"""
    success, error = AuthService.approve_user(user_id)
    
    if success:
        _log_admin_action('APPROVE_USER', 'user', user_id)
        send_notification(user_id, 'Account Approved', 'Your account has been approved. You can now access placement features.', 'success')
        flash('User approved successfully.', 'success')
    else:
        current_app.logger.warning('Approve user failed for %s: %s', user_id, error)
        flash(f'Failed to approve user: {error}', 'danger')
    
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/students/<int:user_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_student(user_id):
    """Approve a student and activate the account."""
    user = _get_student_user(user_id)
    if not user:
        flash('Student not found.', 'danger')
        return redirect(url_for('admin.dashboard'))

    try:
        user.approved = True
        user.is_active = True
        db.session.commit()
        _log_admin_action('APPROVE_STUDENT', 'user', user_id)
        send_notification(user_id, 'Student Approved', 'Your student account is now approved.', 'success')
        flash('Student approved and activated.', 'success')
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Approve student failed for %s', user_id)
        flash(f'Failed to approve student: {str(e)}', 'danger')

    return redirect(request.referrer or url_for('admin.dashboard'))


@admin_bp.route('/students/<int:user_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_student(user_id):
    """Reject a student (marks unapproved and deactivates account)."""
    user = _get_student_user(user_id)
    if not user:
        flash('Student not found.', 'danger')
        return redirect(url_for('admin.dashboard'))

    try:
        user.approved = False
        user.is_active = False
        db.session.commit()
        _log_admin_action('REJECT_STUDENT', 'user', user_id)
        send_notification(user_id, 'Application Rejected', 'Your student account request was rejected. Contact placement office for details.', 'warning')
        flash('Student rejected and access revoked.', 'info')
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Reject student failed for %s', user_id)
        flash(f'Failed to reject student: {str(e)}', 'danger')

    return redirect(request.referrer or url_for('admin.dashboard'))


@admin_bp.route('/students/<int:user_id>/activate', methods=['POST'])
@login_required
@admin_required
def activate_student(user_id):
    """Activate a student account without changing approval flag."""
    user = _get_student_user(user_id)
    if not user:
        flash('Student not found.', 'danger')
        return redirect(url_for('admin.dashboard'))

    try:
        user.is_active = True
        db.session.commit()
        _log_admin_action('ACTIVATE_STUDENT', 'user', user_id)
        flash('Student account activated.', 'success')
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Activate student failed for %s', user_id)
        flash(f'Failed to activate student: {str(e)}', 'danger')

    return redirect(request.referrer or url_for('admin.dashboard'))


@admin_bp.route('/students/<int:user_id>/deactivate', methods=['POST'])
@login_required
@admin_required
def deactivate_student(user_id):
    """Deactivate a student account without changing approval flag."""
    user = _get_student_user(user_id)
    if not user:
        flash('Student not found.', 'danger')
        return redirect(url_for('admin.dashboard'))

    try:
        user.is_active = False
        db.session.commit()
        _log_admin_action('DEACTIVATE_STUDENT', 'user', user_id)
        flash('Student account deactivated.', 'info')
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Deactivate student failed for %s', user_id)
        flash(f'Failed to deactivate student: {str(e)}', 'danger')

    return redirect(request.referrer or url_for('admin.dashboard'))


@admin_bp.route('/users/<int:user_id>/block', methods=['POST'])
@login_required
@admin_required
def block_user(user_id):
    """Block a user"""
    success, error = AuthService.block_user(user_id)
    
    if success:
        _log_admin_action('BLOCK_USER', 'user', user_id)
        flash('User blocked successfully.', 'info')
    else:
        flash(f'Failed to block user: {error}', 'danger')
    
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/users/<int:user_id>/unblock', methods=['POST'])
@login_required
@admin_required
def unblock_user(user_id):
    """Unblock a user"""
    success, error = AuthService.unblock_user(user_id)
    
    if success:
        _log_admin_action('UNBLOCK_USER', 'user', user_id)
        flash('User unblocked successfully.', 'success')
    else:
        flash(f'Failed to unblock user: {error}', 'danger')
    
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/students')
@login_required
@admin_required
def students():
    """View and manage all students"""
    students = StudentProfile.query.join(User).order_by(User.created_at.desc()).all()
    return render_template('admin/students.html', students=students)


@admin_bp.route('/students/<int:user_id>/view', methods=['GET'])
@login_required
@admin_required
def view_student(user_id):
    """View student details (similar to company detail view)."""
    user = _get_student_user(user_id)
    if not user or not user.student_profile:
        flash('Student not found.', 'danger')
        return redirect(url_for('admin.students'))

    return render_template('admin/view_student.html', student=user.student_profile, user=user)


@admin_bp.route('/companies')
@login_required
@admin_required
def companies():
    """View and manage all companies"""
    companies = User.query.filter_by(role='company').order_by(User.created_at.desc()).all()
    return render_template('admin/companies.html', companies=companies)


@admin_bp.route('/jobs')
@login_required
@admin_required
def jobs():
    """View all job postings"""
    all_jobs = Job.query.order_by(Job.created_at.desc()).all()
    return render_template('admin/jobs.html', jobs=all_jobs)


@admin_bp.route('/jobs/<int:job_id>/view', methods=['GET'])
@login_required
@admin_required
def view_job(job_id):
    """View job details"""
    job = Job.query.get(job_id)
    if not job:
        flash('Job not found.', 'danger')
        return redirect(url_for('admin.jobs'))
    
    return render_template('admin/view_job.html', job=job)


@admin_bp.route('/jobs/<int:job_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_job(job_id):
    """Approve a job posting and activate it."""
    job = Job.query.get(job_id)
    if not job:
        flash('Job not found.', 'danger')
        return redirect(url_for('admin.jobs'))
    try:
        job.is_approved = True
        job.is_active = True
        db.session.commit()
        _log_admin_action('APPROVE_JOB', 'job', job_id)
        if job.company and job.company.user_id:
            send_notification(job.company.user_id, 'Job Approved', f'Your job "{job.title}" has been approved.', 'success')
        flash('Job approved and activated.', 'success')
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Approve job failed for %s', job_id)
        flash(f'Failed to approve job: {str(e)}', 'danger')
    
    # Redirect back to detail page if coming from there, otherwise to list
    if request.referrer and 'view' in request.referrer:
        return redirect(url_for('admin.view_job', job_id=job_id))
    return redirect(request.referrer or url_for('admin.jobs'))


@admin_bp.route('/jobs/<int:job_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_job(job_id):
    """Reject a job posting (mark unapproved and inactive)."""
    job = Job.query.get(job_id)
    if not job:
        flash('Job not found.', 'danger')
        return redirect(url_for('admin.jobs'))
    try:
        job.is_approved = False
        job.is_active = False
        db.session.commit()
        flash('Job rejected and deactivated.', 'info')
    except Exception as e:
        db.session.rollback()
        flash(f'Failed to reject job: {str(e)}', 'danger')
    
    # Redirect back to detail page if coming from there, otherwise to list
    if request.referrer and 'view' in request.referrer:
        return redirect(url_for('admin.view_job', job_id=job_id))
    return redirect(request.referrer or url_for('admin.jobs'))


@admin_bp.route('/applications')
@login_required
@admin_required
def applications():
    """View all applications"""
    all_applications = Application.query.order_by(
        Application.applied_at.desc()
    ).all()
    return render_template(
        'admin/applications.html',
        applications=all_applications,
        status_options=Application.BASIC_STATUSES
    )


@admin_bp.route('/applications/<int:application_id>/status', methods=['POST'])
@login_required
@admin_required
def update_application_status(application_id):
    """Admin can update application status using the core workflow"""
    new_status = request.form.get('status')
    notes = request.form.get('notes', '').strip()

    from app.services.application_service import ApplicationService

    success, error = ApplicationService.update_status(
        application_id=application_id,
        new_status=new_status,
        changed_by_user_id=current_user.id,
        notes=notes or None
    )

    if success:
        flash('Application status updated.', 'success')
    else:
        flash(error or 'Failed to update status.', 'danger')

    return redirect(request.referrer or url_for('admin.applications'))


@admin_bp.route('/placements', methods=['POST'])
@login_required
@admin_required
def mark_placement():
    """Mark a student as placed"""
    try:
        student_id = int(request.form.get('student_id'))
        job_id = int(request.form.get('job_id'))
    except (ValueError, TypeError):
        flash('Invalid student or job ID.', 'danger')
        return redirect(url_for('admin.applications'))
    
    # Get application to find company
    application = Application.query.filter_by(
        student_id=student_id,
        job_id=job_id
    ).first()
    
    if not application:
        flash('Application not found.', 'danger')
        return redirect(url_for('admin.applications'))

    allowed_statuses = {
        Application.STATUS_SELECTED,
        Application.STATUS_OFFER_ACCEPTED,
        Application.STATUS_JOINED,
    }
    if application.current_status not in allowed_statuses:
        flash(
            f"Cannot mark placement from status '{application.current_status}'. "
            "Only Selected/Offer Accepted/Joined can be marked as placed.",
            'warning'
        )
        return redirect(url_for('admin.applications'))
    
    # Record placement
    try:
        success, placement, error = PlacementService.record_placement(
            student_id=student_id,
            company_id=application.job.company_id,
            job_id=job_id
        )
    except Exception:
        current_app.logger.exception('Placement recording failed for student %s job %s', student_id, job_id)
        flash('Failed to record placement. Please try again.', 'danger')
        return redirect(url_for('admin.applications'))
    
    if success:
        _log_admin_action('RECORD_PLACEMENT', 'application', application.id)
        send_notification(student_id, 'Placement Recorded', f'You have been placed for {application.job.title}. Congratulations!', 'success')
        flash('Placement recorded successfully!', 'success')
    else:
        current_app.logger.warning('Placement record failed for student %s job %s: %s', student_id, job_id, error)
        flash(f'Failed to record placement: {error}', 'danger')
    
    return redirect(url_for('admin.applications'))


@admin_bp.route('/analytics-data')
@login_required
@admin_required
def analytics_data():
    """
    API endpoint for analytics data (JSON)
    Used by dashboard charts
    """
    stats = PlacementService.get_placement_statistics()
    pipeline = ApplicationService.get_pipeline_metrics()
    
    # If no data, provide sample data for better visualization
    if stats['overview']['placed'] == 0 and stats['overview']['unplaced'] == 0:
        # Get actual counts for better demo
        from app.models import StudentProfile, CompanyProfile, Job
        total_students = StudentProfile.query.count()
        total_companies = CompanyProfile.query.count()
        
        return jsonify({
            'placed_vs_unplaced': {
                'placed': 0,
                'unplaced': total_students
            },
            'branch': [
                {'label': branch or 'N/A', 'value': 1}
                for branch in db.session.query(StudentProfile.branch).distinct().all()
            ] if total_students > 0 else [],
            'company': [
                {'label': company.company_name or 'N/A', 'value': company.jobs.count()}
                for company in CompanyProfile.query.all()
            ] if total_companies > 0 else [],
            'packages': [
                {'label': job.package_ctc or 'N/A', 'value': 1}
                for job in Job.query.limit(5).all()
            ]
        })
    
    # Format data for frontend charts
    return jsonify({
        'placed_vs_unplaced': {
            'placed': stats['overview']['placed'],
            'unplaced': stats['overview']['unplaced']
        },
        'branch': [
            {'label': item['branch'], 'value': item['count']}
            for item in stats['by_branch']
        ],
        'company': [
            {'label': item['company'], 'value': item['count']}
            for item in stats['by_company']
        ],
        'packages': [
            {'label': item['package'], 'value': item['count']}
            for item in stats['by_package']
        ],
        'pipeline': pipeline
    })


@admin_bp.route('/reports')
@login_required
@admin_required
def reports():
    """Render admin reports page with basic report summaries"""
    # Use existing services to provide report data where available
    from app.services.placement_service import PlacementService
    from app.services.application_service import ApplicationService

    placement_stats = PlacementService.get_placement_statistics()
    pipeline = ApplicationService.get_pipeline_metrics()

    reports_summary = {
        'placements_overview': placement_stats.get('overview', {}),
        'pipeline_metrics': pipeline
    }

    return render_template('admin/reports.html', reports=reports_summary)


def _build_placement_report_pdf():
    """Build a PDF placement report from the current placement statistics."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    stats = PlacementService.get_placement_statistics()
    overview = stats.get('overview', {})

    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='ReportTitle', parent=styles['Title'], fontSize=20, leading=24, textColor=colors.HexColor('#1f2937')))
    styles.add(ParagraphStyle(name='SectionTitle', parent=styles['Heading2'], fontSize=13, leading=16, textColor=colors.HexColor('#111827')))

    story = [
        Paragraph('Placement Statistics Report', styles['ReportTitle']),
        Spacer(1, 0.12 * inch),
        Paragraph(f'Generated At: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', styles['Normal']),
        Spacer(1, 0.2 * inch),
        Paragraph('Overview', styles['SectionTitle']),
    ]

    overview_table = Table([
        ['Metric', 'Value'],
        ['Total Students', str(overview.get('total_students', 0))],
        ['Placed Students', str(overview.get('placed', 0))],
        ['Unplaced Students', str(overview.get('unplaced', 0))],
        ['Placement Percentage', f"{overview.get('placement_percentage', 0):.2f}%"],
    ], colWidths=[3.2 * inch, 2.8 * inch])
    overview_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f2937')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.HexColor('#f9fafb')]),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.extend([overview_table, Spacer(1, 0.2 * inch)])

    story.append(Paragraph('Branch-wise Placement', styles['SectionTitle']))
    branch_rows = [['Branch', 'Placements']]
    branch_rows.extend([[item.get('branch', 'N/A'), str(item.get('count', 0))] for item in stats.get('by_branch', [])])
    if len(branch_rows) == 1:
        branch_rows.append(['No branch data', '0'])
    branch_table = Table(branch_rows, colWidths=[4.5 * inch, 1.5 * inch])
    branch_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4f46e5')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')]),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.extend([branch_table, Spacer(1, 0.2 * inch)])

    story.append(Paragraph('Company-wise Placement', styles['SectionTitle']))
    company_rows = [['Company', 'Placements']]
    company_rows.extend([[item.get('company', 'N/A'), str(item.get('count', 0))] for item in stats.get('by_company', [])])
    if len(company_rows) == 1:
        company_rows.append(['No company data', '0'])
    company_table = Table(company_rows, colWidths=[4.5 * inch, 1.5 * inch])
    company_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')]),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(company_table)

    doc.build(story)
    output.seek(0)
    return output


def _get_company_user(user_id):
    """Fetch a company user by id, enforcing role check."""
    return User.query.filter_by(id=user_id, role='company').first()


@admin_bp.route('/companies/<int:user_id>/view', methods=['GET'])
@login_required
@admin_required
def view_company(user_id):
    """View company details"""
    user = _get_company_user(user_id)
    if not user or not user.company_profile:
        flash('Company not found.', 'danger')
        return redirect(url_for('admin.companies'))
    
    return render_template('admin/view_company.html', company=user.company_profile, user=user)


@admin_bp.route('/companies/<int:user_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_company(user_id):
    """Approve a company"""
    user = _get_company_user(user_id)
    if not user:
        flash('Company not found.', 'danger')
        return redirect(url_for('admin.companies'))

    try:
        user.approved = True
        user.is_active = True
        if user.company_profile:
            user.company_profile.status = 'approved'
        db.session.commit()
        _log_admin_action('APPROVE_COMPANY', 'user', user_id)
        send_notification(user_id, 'Company Approved', 'Your company account has been approved. You can now post jobs.', 'success')
        flash('Company approved and activated.', 'success')
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Approve company failed for %s', user_id)
        flash(f'Failed to approve company: {str(e)}', 'danger')

    return redirect(request.referrer or url_for('admin.companies'))


@admin_bp.route('/companies/<int:user_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_company(user_id):
    """Reject a company"""
    user = _get_company_user(user_id)
    if not user:
        flash('Company not found.', 'danger')
        return redirect(url_for('admin.companies'))

    try:
        user.approved = False
        user.is_active = False
        if user.company_profile:
            user.company_profile.status = 'rejected'
        db.session.commit()
        _log_admin_action('REJECT_COMPANY', 'user', user_id)
        send_notification(user_id, 'Company Rejected', 'Your company registration was rejected. Contact admin for details.', 'warning')
        flash('Company rejected and access revoked.', 'info')
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Reject company failed for %s', user_id)
        flash(f'Failed to reject company: {str(e)}', 'danger')

    return redirect(request.referrer or url_for('admin.companies'))


@admin_bp.route('/companies/<int:user_id>/verify-domain', methods=['POST'])
@login_required
@admin_required
def verify_company_domain(user_id):
    """Verify company domain/registration"""
    user = _get_company_user(user_id)
    if not user or not user.company_profile:
        flash('Company not found.', 'danger')
        return redirect(url_for('admin.companies'))

    try:
        user.company_profile.domain_verified = True
        db.session.commit()
        _log_admin_action('VERIFY_COMPANY_DOMAIN', 'user', user_id)
        send_notification(user_id, 'Domain Verified', 'Your company registration/domain has been verified by admin.', 'success')
        flash('Company domain verified successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Verify domain failed for %s', user_id)
        flash(f'Failed to verify domain: {str(e)}', 'danger')

    return redirect(request.referrer or url_for('admin.view_company', user_id=user_id))


@admin_bp.route('/companies/<int:user_id>/unverify-domain', methods=['POST'])
@login_required
@admin_required
def unverify_company_domain(user_id):
    """Unverify company domain/registration"""
    user = _get_company_user(user_id)
    if not user or not user.company_profile:
        flash('Company not found.', 'danger')
        return redirect(url_for('admin.companies'))

    try:
        user.company_profile.domain_verified = False
        db.session.commit()
        _log_admin_action('UNVERIFY_COMPANY_DOMAIN', 'user', user_id)
        flash('Company domain verification removed.', 'info')
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Unverify domain failed for %s', user_id)
        flash(f'Failed to unverify domain: {str(e)}', 'danger')

    return redirect(request.referrer or url_for('admin.view_company', user_id=user_id))


@admin_bp.route('/export/students/csv')
@login_required
@admin_required
def export_students_csv():
    """Export students data to CSV"""
    from app.services.export_service import DataExportService
    try:
        return DataExportService.export_students_to_excel()
    except Exception as e:
        current_app.logger.exception('Student export failed')
        flash(f'Export failed: {str(e)}', 'danger')
        return redirect(url_for('admin.students'))


@admin_bp.route('/export/companies/csv')
@login_required
@admin_required
def export_companies_csv():
    """Export companies data to CSV"""
    try:
        import pandas as pd 
        from io import BytesIO
        from datetime import datetime
        from flask import send_file
        
        companies = CompanyProfile.query.all()
        data = []
        for c in companies:
            data.append({
                'Company Name': c.company_name,
                'Email': c.user.email if c.user else '',
                'Industry': c.industry or '',
                'Location': c.location or '',
                'Website': c.website or '',
                'Status': c.status or 'pending',
                'Registered': c.created_at.strftime('%d %b %Y') if c.created_at else ''
            })
        
        df = pd.DataFrame(data)
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Companies', index=False)
        
        output.seek(0)
        filename = f'companies_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        current_app.logger.exception('Company export failed')
        flash(f'Export failed: {str(e)}', 'danger')
        return redirect(url_for('admin.companies'))


@admin_bp.route('/contact-messages')
@login_required
@admin_required
def contact_messages():
    """View all contact messages from the Contact Us page"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all', type=str)

    # Auto-purge expired recycle-bin items (older than 30 days)
    try:
        ContactMessage.purge_expired(days=30)
    except Exception:
        current_app.logger.exception('Purge expired recycle bin messages failed')
    
    # Build query based on status filter
    if status_filter == 'all':
        query = ContactMessage.query.filter(ContactMessage.status != 'deleted')
    elif status_filter in {'unread', 'read', 'replied', 'archived'}:
        query = ContactMessage.query.filter_by(status=status_filter)
    elif status_filter in {'recycle', 'deleted'}:
        query = ContactMessage.query.filter_by(status='deleted')
    else:
        query = ContactMessage.query.filter(ContactMessage.status != 'deleted')
    
    # Paginate results
    messages = query.order_by(ContactMessage.created_at.desc()).paginate(
        page=page,
        per_page=20
    )
    
    # Get status counts
    status_counts = {
        'all': ContactMessage.query.filter(ContactMessage.status != 'deleted').count(),
        'unread': ContactMessage.query.filter_by(status='unread').count(),
        'read': ContactMessage.query.filter_by(status='read').count(),
        'replied': ContactMessage.query.filter_by(status='replied').count(),
        'archived': ContactMessage.query.filter_by(status='archived').count(),
        'recycle': ContactMessage.query.filter_by(status='deleted').count()
    }
    
    return render_template('admin/contact_messages.html', 
                         messages=messages, 
                         status_filter=status_filter,
                         status_counts=status_counts)


@admin_bp.route('/contact-messages/<int:message_id>/view')
@login_required
@admin_required
def view_contact_message(message_id):
    """View a specific contact message and mark as read"""
    message = ContactMessage.query.get_or_404(message_id)
    
    # Mark as read if it's unread
    if message.status == 'unread':
        message.mark_as_read()
        _log_admin_action('contact_message_read', 'ContactMessage', message_id)
    
    return render_template('admin/view_contact_message.html', message=message)


@admin_bp.route('/contact-messages/<int:message_id>/reply', methods=['POST'])
@login_required
@admin_required
def reply_contact_message(message_id):
    """Mark contact message as replied with admin notes"""
    message = ContactMessage.query.get_or_404(message_id)
    notes = request.form.get('admin_notes', '').strip()
    
    if notes:
        message.mark_as_replied(notes)
        flash('Message marked as replied.', 'success')
        _log_admin_action('contact_message_replied', 'ContactMessage', message_id, {'notes': notes[:100]})
    else:
        flash('Please add notes before marking as replied.', 'warning')
    
    return redirect(url_for('admin.view_contact_message', message_id=message_id))


@admin_bp.route('/contact-messages/<int:message_id>/archive', methods=['POST'])
@login_required
@admin_required
def archive_contact_message(message_id):
    """Archive a contact message"""
    message = ContactMessage.query.get_or_404(message_id)
    message.mark_as_archived()
    flash('Message archived.', 'success')
    _log_admin_action('contact_message_archived', 'ContactMessage', message_id)
    
    return redirect(url_for('admin.contact_messages'))


@admin_bp.route('/contact-messages/<int:message_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_contact_message(message_id):
    """Delete a contact message"""
    message = ContactMessage.query.get_or_404(message_id)
    message.mark_as_deleted()
    _log_admin_action('contact_message_deleted', 'ContactMessage', message_id)
    flash('Message moved to Recycle Bin for 30 days.', 'success')
    # Clean up any already-expired items opportunistically
    try:
        ContactMessage.purge_expired(days=30)
    except Exception:
        current_app.logger.exception('Purge expired recycle bin messages failed (on delete)')

    return redirect(url_for('admin.contact_messages'))


@admin_bp.route('/contact-messages/<int:message_id>/unarchive', methods=['POST'])
@login_required
@admin_required
def unarchive_contact_message(message_id):
    """Unarchive a contact message (back to read state)"""
    message = ContactMessage.query.get_or_404(message_id)
    message.unarchive()
    flash('Message moved back to inbox.', 'success')
    _log_admin_action('contact_message_unarchived', 'ContactMessage', message_id)

    return redirect(url_for('admin.view_contact_message', message_id=message_id))


@admin_bp.route('/contact-messages/<int:message_id>/restore', methods=['POST'])
@login_required
@admin_required
def restore_contact_message(message_id):
    """Restore a message from recycle bin"""
    message = ContactMessage.query.get_or_404(message_id)
    message.restore_from_recycle()
    flash('Message restored from Recycle Bin.', 'success')
    _log_admin_action('contact_message_restored', 'ContactMessage', message_id)

    return redirect(url_for('admin.view_contact_message', message_id=message_id))


@admin_bp.route('/contact-messages/<int:message_id>/hard-delete', methods=['POST'])
@login_required
@admin_required
def hard_delete_contact_message(message_id):
    """Permanently delete a message (only for recycle bin items)"""
    message = ContactMessage.query.get_or_404(message_id)
    db.session.delete(message)
    db.session.commit()
    flash('Message permanently deleted.', 'success')
    _log_admin_action('contact_message_hard_deleted', 'ContactMessage', message_id)

    return redirect(url_for('admin.contact_messages', status='recycle'))


# ==================== DATA EXPORT ROUTES ====================

@admin_bp.route('/export/students')
@login_required
@admin_required
def export_students():
    """Export students data to CSV"""
    try:
        _log_admin_action('EXPORT_STUDENTS_DATA')
        return DataExportService.export_students_to_csv()
    except Exception as e:
        current_app.logger.exception('Students export failed')
        flash('Failed to export students data', 'danger')
        return redirect(url_for('admin.students'))


@admin_bp.route('/export/companies')
@login_required
@admin_required
def export_companies():
    """Export companies data to CSV"""
    try:
        _log_admin_action('EXPORT_COMPANIES_DATA')
        return DataExportService.export_companies_to_csv()
    except Exception as e:
        current_app.logger.exception('Companies export failed')
        flash('Failed to export companies data', 'danger')
        return redirect(url_for('admin.companies'))


@admin_bp.route('/export/applications')
@login_required
@admin_required
def export_applications():
    """Export applications data to CSV"""
    try:
        job_id = request.args.get('job_id', type=int)
        student_id = request.args.get('student_id', type=int)
        status = request.args.get('status')
        
        _log_admin_action('EXPORT_APPLICATIONS_DATA', details=f"Job:{job_id}, Student:{student_id}, Status:{status}")
        return DataExportService.export_applications_to_csv(job_id=job_id, student_id=student_id, status=status)
    except Exception as e:
        current_app.logger.exception('Applications export failed')
        flash('Failed to export applications data', 'danger')
        return redirect(url_for('admin.applications'))


@admin_bp.route('/export/jobs')
@login_required
@admin_required
def export_jobs():
    """Export jobs data to CSV"""
    try:
        company_id = request.args.get('company_id', type=int)
        is_active = request.args.get('is_active')
        
        if is_active is not None:
            is_active = is_active.lower() == 'true'
        
        _log_admin_action('EXPORT_JOBS_DATA', details=f"Company:{company_id}, Active:{is_active}")
        return DataExportService.export_jobs_to_csv(company_id=company_id, is_active=is_active)
    except Exception as e:
        current_app.logger.exception('Jobs export failed')
        flash('Failed to export jobs data', 'danger')
        return redirect(url_for('admin.jobs'))


@admin_bp.route('/export/placements')
@login_required
@admin_required
def export_placements():
    """Export placements data to CSV"""
    try:
        _log_admin_action('EXPORT_PLACEMENTS_DATA')
        return DataExportService.export_placements_to_csv()
    except Exception as e:
        current_app.logger.exception('Placements export failed')
        flash('Failed to export placements data', 'danger')
        return redirect(url_for('admin.dashboard'))


@admin_bp.route('/export/placement-report')
@login_required
@admin_required
def export_placement_report():
    """Export comprehensive placement report with statistics"""
    try:
        _log_admin_action('EXPORT_PLACEMENT_REPORT')
        return DataExportService.export_placement_report()
    except Exception as e:
        current_app.logger.exception('Placement report export failed')
        flash('Failed to generate placement report', 'danger')
        return redirect(url_for('admin.analytics'))


@admin_bp.route('/export/placement-report/pdf')
@login_required
@admin_required
def export_placement_report_pdf():
    """Export comprehensive placement report as PDF."""
    try:
        _log_admin_action('EXPORT_PLACEMENT_REPORT_PDF')
        pdf_buffer = _build_placement_report_pdf()
        filename = f'placement_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        current_app.logger.exception('Placement report PDF export failed')
        flash('Failed to generate placement report PDF', 'danger')
        return redirect(url_for('admin.reports'))


@admin_bp.route('/bulk/students/approve', methods=['POST'])
@login_required
@admin_required
def bulk_approve_students():
    """Bulk approve multiple students"""
    try:
        data = request.get_json()
        user_ids = data.get('user_ids', [])
        
        if not user_ids:
            return jsonify({'success': False, 'message': 'No students selected'}), 400
        
        approved_count = 0
        for user_id in user_ids:
            user = User.query.filter_by(id=int(user_id), role='student').first()
            if user and not user.approved:
                user.approved = True
                user.is_active = True
                approved_count += 1
                
                # Send notification
                try:
                    send_notification(
                        user_id=user.id,
                        title='Account Approved',
                        message='Your student account has been approved. You can now apply for jobs.'
                    )
                except Exception:
                    current_app.logger.exception('Failed to send notification to user %s', user.id)
        
        db.session.commit()
        
        _log_admin_action(
            'BULK_APPROVE_STUDENTS',
            details=f'Approved {approved_count} students: {user_ids}'
        )
        
        return jsonify({
            'success': True,
            'message': f'{approved_count} student(s) approved successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Bulk approve students failed')
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/bulk/students/reject', methods=['POST'])
@login_required
@admin_required
def bulk_reject_students():
    """Bulk reject multiple students"""
    try:
        data = request.get_json()
        user_ids = data.get('user_ids', [])
        
        if not user_ids:
            return jsonify({'success': False, 'message': 'No students selected'}), 400
        
        rejected_count = 0
        for user_id in user_ids:
            user = User.query.filter_by(id=int(user_id), role='student').first()
            if user:
                user.approved = False
                user.is_active = False
                rejected_count += 1
                
                # Send notification
                try:
                    send_notification(
                        user_id=user.id,
                        title='Account Rejected',
                        message='Your student account application has been rejected. Please contact admin for more details.'
                    )
                except Exception:
                    current_app.logger.exception('Failed to send notification to user %s', user.id)
        
        db.session.commit()
        
        _log_admin_action(
            'BULK_REJECT_STUDENTS',
            details=f'Rejected {rejected_count} students: {user_ids}'
        )
        
        return jsonify({
            'success': True,
            'message': f'{rejected_count} student(s) rejected successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Bulk reject students failed')
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/bulk/companies/approve', methods=['POST'])
@login_required
@admin_required
def bulk_approve_companies():
    """Bulk approve multiple companies"""
    try:
        data = request.get_json()
        user_ids = data.get('user_ids', [])
        
        if not user_ids:
            return jsonify({'success': False, 'message': 'No companies selected'}), 400
        
        approved_count = 0
        for user_id in user_ids:
            user = User.query.filter_by(id=int(user_id), role='company').first()
            if user and user.company_profile:
                if user.company_profile.status != 'approved':
                    user.company_profile.status = 'approved'
                    user.approved = True
                    user.is_active = True
                    approved_count += 1
                    
                    # Send notification
                    try:
                        send_notification(
                            user_id=user.id,
                            title='Company Account Approved',
                            message='Your company account has been approved. You can now post jobs.'
                        )
                    except Exception:
                        current_app.logger.exception('Failed to send notification to user %s', user.id)
        
        db.session.commit()
        
        _log_admin_action(
            'BULK_APPROVE_COMPANIES',
            details=f'Approved {approved_count} companies: {user_ids}'
        )
        
        return jsonify({
            'success': True,
            'message': f'{approved_count} company(ies) approved successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Bulk approve companies failed')
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/bulk/companies/reject', methods=['POST'])
@login_required
@admin_required
def bulk_reject_companies():
    """Bulk reject multiple companies"""
    try:
        data = request.get_json()
        user_ids = data.get('user_ids', [])
        
        if not user_ids:
            return jsonify({'success': False, 'message': 'No companies selected'}), 400
        
        rejected_count = 0
        for user_id in user_ids:
            user = User.query.filter_by(id=int(user_id), role='company').first()
            if user and user.company_profile:
                user.company_profile.status = 'rejected'
                user.approved = False
                user.is_active = False
                rejected_count += 1
                
                # Send notification
                try:
                    send_notification(
                        user_id=user.id,
                        title='Company Account Rejected',
                        message='Your company account application has been rejected. Please contact admin for more details.'
                    )
                except Exception:
                    current_app.logger.exception('Failed to send notification to user %s', user.id)
        
        db.session.commit()
        
        _log_admin_action(
            'BULK_REJECT_COMPANIES',
            details=f'Rejected {rejected_count} companies: {user_ids}'
        )
        
        return jsonify({
            'success': True,
            'message': f'{rejected_count} company(ies) rejected successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.exception('Bulk reject companies failed')
        return jsonify({'success': False, 'message': str(e)}), 500
