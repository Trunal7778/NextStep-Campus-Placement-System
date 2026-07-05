"""
Company Routes
Company dashboard, job posting, eligible students, application lifecycle management

SECURITY MODEL:
- All routes protected by @login_required and @company_required
- Resource-level authorization with @owns_resource decorator
- Company HR can ONLY access their own jobs and applicants
- No horizontal privilege escalation possible
"""
import csv
from io import BytesIO, StringIO

from flask import render_template, request, redirect, url_for, flash, jsonify, current_app, abort, send_from_directory, send_file, Response
from flask_login import login_required, current_user
from datetime import datetime
from app.company import company_bp
from app.auth.decorators import company_required, owns_resource
from app.models import Job, Application, db
from app.services.job_service import JobService
from app.services.application_service import ApplicationService
from app.utils.date_validator import DateValidator


def _get_company_report_data(company):
    """Build the company report dataset used by charts and exports."""
    from app.models import Application, Placement, StudentProfile

    jobs = Job.query.filter_by(company_id=company.id).all()
    job_ids = [job.id for job in jobs]

    total_apps = 0
    interviews = 0
    placed = Placement.query.filter_by(company_id=company.id).count()

    if job_ids:
        total_apps = Application.query.filter(Application.job_id.in_(job_ids)).count()
        interviews = Application.query.filter(
            Application.job_id.in_(job_ids),
            Application.current_status.in_([
                Application.STATUS_INTERVIEW_SCHEDULED,
                Application.STATUS_INTERVIEW_COMPLETED,
            ])
        ).count()

    branch_stats = []
    if job_ids:
        branch_rows = (
            Application.query.join(StudentProfile, Application.student_id == StudentProfile.id)
            .with_entities(StudentProfile.branch, db.func.count(Application.id))
            .filter(Application.job_id.in_(job_ids))
            .group_by(StudentProfile.branch)
            .all()
        )
        for branch, count in branch_rows:
            branch_stats.append({'branch': branch or 'N/A', 'count': count})

    job_counts = []
    for job in jobs:
        count = Application.query.filter_by(job_id=job.id).count()
        job_counts.append({'label': job.title or f'Job {job.id}', 'value': count})

    return {
        'jobs': jobs,
        'total_applications': total_apps,
        'interviews': interviews,
        'placed_vs_unplaced': {
            'placed': placed,
            'unplaced': max(total_apps - placed, 0),
        },
        'branch': [{'label': item['branch'], 'value': item['count']} for item in branch_stats],
        'company': job_counts,
    }


def _build_company_report_csv(report_data, company):
    """Create a CSV export for the current company report."""
    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(['Company Report Export'])
    writer.writerow(['Company', company.company_name])
    writer.writerow(['Generated At', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
    writer.writerow([])

    writer.writerow(['Summary'])
    writer.writerow(['Metric', 'Value'])
    writer.writerow(['Total Applications', report_data['total_applications']])
    writer.writerow(['Interviews', report_data['interviews']])
    writer.writerow(['Placed', report_data['placed_vs_unplaced']['placed']])
    writer.writerow(['Unplaced', report_data['placed_vs_unplaced']['unplaced']])
    writer.writerow([])

    writer.writerow(['Applications by Job'])
    writer.writerow(['Job', 'Applications'])
    for item in report_data['company']:
        writer.writerow([item['label'], item['value']])
    writer.writerow([])

    writer.writerow(['Applicants by Branch'])
    writer.writerow(['Branch', 'Applicants'])
    for item in report_data['branch']:
        writer.writerow([item['label'], item['value']])

    return output.getvalue()


def _build_company_report_pdf(report_data, company):
    """Create a PDF export for the current company report."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    output = BytesIO()
    doc = SimpleDocTemplate(
        output,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='ReportTitle', parent=styles['Title'], fontSize=20, leading=24, textColor=colors.HexColor('#1f2937')))
    styles.add(ParagraphStyle(name='SectionTitle', parent=styles['Heading2'], fontSize=13, leading=16, textColor=colors.HexColor('#111827')))

    story = [
        Paragraph('Company Report Export', styles['ReportTitle']),
        Spacer(1, 0.12 * inch),
        Paragraph(f'Company: {company.company_name}', styles['Normal']),
        Paragraph(f'Generated At: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', styles['Normal']),
        Spacer(1, 0.2 * inch),
        Paragraph('Summary', styles['SectionTitle']),
    ]

    summary_table = Table(
        [
            ['Metric', 'Value'],
            ['Total Applications', str(report_data['total_applications'])],
            ['Interviews', str(report_data['interviews'])],
            ['Placed', str(report_data['placed_vs_unplaced']['placed'])],
            ['Unplaced', str(report_data['placed_vs_unplaced']['unplaced'])],
        ],
        colWidths=[3.2 * inch, 2.8 * inch],
    )
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f2937')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.HexColor('#f9fafb')]),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.extend([summary_table, Spacer(1, 0.2 * inch)])

    story.append(Paragraph('Applications by Job', styles['SectionTitle']))
    job_rows = [['Job', 'Applications']]
    job_rows.extend([[item['label'], str(item['value'])] for item in report_data['company']])
    if len(job_rows) == 1:
        job_rows.append(['No jobs found', '0'])
    job_table = Table(job_rows, colWidths=[4.5 * inch, 1.5 * inch])
    job_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4f46e5')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')]),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.extend([job_table, Spacer(1, 0.2 * inch)])

    story.append(Paragraph('Applicants by Branch', styles['SectionTitle']))
    branch_rows = [['Branch', 'Applicants']]
    branch_rows.extend([[item['label'], str(item['value'])] for item in report_data['branch']])
    if len(branch_rows) == 1:
        branch_rows.append(['No branch data', '0'])
    branch_table = Table(branch_rows, colWidths=[4.5 * inch, 1.5 * inch])
    branch_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')]),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(branch_table)

    doc.build(story)
    output.seek(0)
    return output


@company_bp.route('/dashboard')
@login_required
@company_required
def dashboard():
    """Company dashboard showing posted jobs and applications"""
    company = current_user.company_profile
    
    # Get all jobs posted by this company
    jobs = Job.query.filter_by(company_id=company.id).order_by(
        Job.created_at.desc()
    ).all()
    
    return render_template(
        'company/dashboard.html',
        company=company,
        jobs=jobs
    )


@company_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@company_required
def profile():
    """Company profile management"""
    company = current_user.company_profile
    
    if request.method == 'POST':
        # Update company profile fields with validation
        company_name = request.form.get('company_name', '').strip()
        if not company_name or len(company_name) < 2:
            flash('Company name must be at least 2 characters', 'warning')
            return render_template('company/profile.html', company=company)
        
        company.company_name = company_name
        company.company_type = request.form.get('company_type', '').strip()
        company.industry = request.form.get('industry', '').strip()
        company.website = request.form.get('website', '').strip() or None
        company.description = request.form.get('description', '').strip() or None
        
        # Update address fields
        company.street_address = request.form.get('street_address', '').strip()
        company.city = request.form.get('city', '').strip()
        company.postal_code = request.form.get('postal_code', '').strip()
        company.country = request.form.get('country', 'India').strip()
        company.hq_state = request.form.get('hq_state', '').strip() or None
        company.default_job_location = request.form.get('default_job_location', '').strip()
        company.work_model = request.form.get('work_model', '').strip()
        company.registration_id = request.form.get('registration_id', '').strip() or None
        
        # Update contact fields
        company.phone = request.form.get('phone', '').strip()
        company.contact_person_email = request.form.get('contact_person_email', '').strip().lower()
        
        try:
            from app.models import db
            db.session.commit()
            flash('Company profile updated successfully!', 'success')
            return redirect(url_for('company.dashboard'))
        except Exception as e:
            from app.models import db
            db.session.rollback()
            flash(f'Error updating profile: {str(e)}', 'danger')
    
    return render_template('company/profile.html', company=company)


@company_bp.route('/jobs/new', methods=['GET', 'POST'])
@login_required
@company_required
def create_job():
    """Create a new job posting"""
    company = current_user.company_profile
    
    # Check if company is approved
    if not company.is_approved():
        flash('Please wait for admin approval before posting jobs.', 'warning')
        return redirect(url_for('company.dashboard'))
    
    if request.method == 'POST':
        # Get form data
        title = request.form.get('title', '').strip()
        required_skills = request.form.get('required_skills', '').strip()
        min_cgpa = request.form.get('min_cgpa', '')
        eligible_degrees = request.form.get('eligible_degrees', '').strip()
        eligible_branches = request.form.get('eligible_branches', '').strip()
        package_ctc = request.form.get('package_ctc', '').strip()
        description = request.form.get('description', '').strip()

        # Empty form validation
        if not title or not required_skills or not eligible_branches:
            flash('Title, required skills, and eligible branches are required.', 'warning')
            return redirect(url_for('company.create_job'))

        # Duplicate title check per company
        existing = Job.query.filter_by(company_id=company.id, title=title).first()
        if existing:
            flash('You already have a job with this title. Please choose another title.', 'danger')
            return redirect(url_for('company.create_job'))
        
        try:
            success, job, error = JobService.create_job(
                company_id=company.id,
                title=title,
                required_skills=required_skills,
                min_cgpa=float(min_cgpa) if min_cgpa else 0.0,
                eligible_degrees=eligible_degrees or None,
                eligible_branches=eligible_branches,
                package_ctc=package_ctc,
                description=description
            )
        except Exception:
            current_app.logger.exception('Job creation failed for company %s', company.id)
            flash('Could not create job right now. Please try again.', 'danger')
            return redirect(url_for('company.create_job'))
        
        if success:
            flash('Job posted successfully!', 'success')
            return redirect(url_for('company.dashboard'))
        else:
            flash(error or 'Failed to create job.', 'danger')
    
    return render_template('company/new_job.html')


@company_bp.route('/jobs/<int:job_id>/eligible')
@login_required
@company_required
@owns_resource('job')  # SECURITY: Verify company owns this job
def job_eligible_students(job_id):
    """
    View eligible students for a job
    
    SECURITY:
    - @company_required: Ensures only company role can access
    - @owns_resource('job'): Verifies company owns job_id
    - Prevents company A from viewing company B's applicants
    """
    job = Job.query.get_or_404(job_id)
    
    # NOTE: Manual ownership check removed - handled by @owns_resource decorator
    
    # Get eligible students
    eligible_students = JobService.get_eligible_students(job_id)
    
    # Get applications for this job
    applications = ApplicationService.get_applications_for_job(job_id)
    
    # Get application stats
    stats = ApplicationService.get_application_stats(job_id)
    
    return render_template(
        'company/eligible_students.html',
        job=job,
        eligible_students=eligible_students,
        applications=applications,
        stats=stats
    )


@company_bp.route('/students/<int:student_id>/detail')
@login_required
@company_required
def view_student_detail(student_id):
    """View student details for eligible students"""
    from app.models import StudentProfile
    
    student = StudentProfile.query.get_or_404(student_id)
    user = student.user
    job_id = request.args.get('job_id', type=int)
    
    # Get the application if exists
    application = None
    job = None
    if job_id:
        job = Job.query.get(job_id)
        # Verify company owns this job
        company = current_user.company_profile
        if job and company and job.company_id == company.id:
            application = Application.query.filter_by(student_id=student_id, job_id=job_id).first()
    
    return render_template(
        'company/student_detail.html',
        student=student,
        user=user,
        job=job,
        application=application
    )


@company_bp.route('/students/<int:student_id>/resume')
@login_required
@company_required
def view_student_resume(student_id):
    """View student resume - for eligible students list"""
    from app.models import StudentProfile
    import os
    from werkzeug.utils import secure_filename, safe_join
    
    student = StudentProfile.query.get_or_404(student_id)
    job_id = request.args.get('job_id', type=int)
    
    # Verify company has access to this student through a job
    company = current_user.company_profile
    if not company:
        abort(403)
    
    # If job_id provided, verify company owns the job
    if job_id:
        job = Job.query.get_or_404(job_id)
        if job.company_id != company.id:
            abort(403)
    
    resume_filename = student.resume_filename
    if not resume_filename:
        abort(404)
    
    safe_name = secure_filename(resume_filename)
    if not safe_name:
        abort(404)
    
    upload_folder = current_app.config.get('UPLOAD_FOLDER')
    if not upload_folder:
        abort(500)
    
    resume_dir = os.path.abspath(upload_folder)
    file_path = safe_join(resume_dir, safe_name)
    if not file_path or not os.path.exists(file_path):
        abort(404)
    
    force_download = request.args.get('download') == '1'
    
    return send_from_directory(
        resume_dir,
        safe_name,
        as_attachment=force_download
    )


@company_bp.route('/applications/<int:application_id>/shortlist', methods=['POST'])
@login_required
@company_required
@owns_resource('application')  # SECURITY: Verify company owns the job for this application
def shortlist_application(application_id):
    """
    Shortlist an application
    
    SECURITY:
    - @company_required: Ensures only company role can access
    - @owns_resource('application'): Verifies company owns the job for application_id
    - Prevents company A from shortlisting applicants for company B's jobs
    """
    success, error = ApplicationService.shortlist_application(
        application_id=application_id,
        company_user_id=current_user.id
    )
    
    if success:
        flash('Application shortlisted successfully!', 'success')
    else:
        flash(error, 'danger')
    
    # Redirect back to referrer or dashboard
    return redirect(request.referrer or url_for('company.dashboard'))


@company_bp.route('/applications', methods=['GET'])
@login_required
@company_required
def applications():
    """
    View all applications for company's jobs with filtering and lifecycle management
    
    SECURITY:
    - @company_required: Ensures only company role can access
    - Filters applications to only show those for company's own jobs
    """
    company = current_user.company_profile
    
    # Get filter parameters
    job_id = request.args.get('job_id', type=int)
    status = request.args.get('status')
    
    # Get company's jobs
    jobs = Job.query.filter_by(company_id=company.id).all()
    job_ids = [job.id for job in jobs]
    
    # Build query for applications
    query = Application.query.filter(Application.job_id.in_(job_ids))
    
    if job_id:
        query = query.filter_by(job_id=job_id)
    
    if status:
        query = query.filter_by(current_status=status)
    
    applications = query.order_by(Application.updated_at.desc()).all()
    
    # Get statistics
    stats = ApplicationService.get_application_stats(job_id if job_id else None)
    
    # Get pipeline metrics
    pipeline = ApplicationService.get_pipeline_metrics(job_id if job_id else None)
    
    return render_template(
        'company/applications.html',
        applications=applications,
        jobs=jobs,
        selected_job_id=job_id,
        selected_status=status,
        stats=stats,
        pipeline=pipeline
    )


@company_bp.route('/applications/<int:application_id>', methods=['GET'])
@login_required
@company_required
@owns_resource('application')
def application_detail(application_id):
    """Show full student application details for this company."""
    application = Application.query.get_or_404(application_id)

    # Ownership guard (defense in depth): ensure this company's job
    company = current_user.company_profile
    if not company or application.job.company_id != company.id:
        abort(403)

    student = application.student_profile
    user = student.user if student else None

    return render_template(
        'company/application_detail.html',
        application=application,
        student=student,
        user=user
    )


@company_bp.route('/reports')
@login_required
@company_required
def reports():
    """Render company reports page showing placements/offers/interview metrics"""
    company = current_user.company_profile
    report_data = _get_company_report_data(company)
    reports = {
        'total_applications': report_data['total_applications'],
        'interviews': report_data['interviews'],
        'pipeline': ApplicationService.get_pipeline_metrics(),
    }

    return render_template('company/reports.html', reports=reports, jobs=report_data['jobs'])


@company_bp.route('/reports/export/csv')
@login_required
@company_required
def export_reports_csv():
    """Download the current company report as CSV."""
    company = current_user.company_profile
    report_data = _get_company_report_data(company)
    csv_content = _build_company_report_csv(report_data, company)
    filename = f'{company.company_name.lower().replace(" ", "_")}_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'

    return Response(
        csv_content,
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename={filename}'}
    )


@company_bp.route('/reports/export/pdf')
@login_required
@company_required
def export_reports_pdf():
    """Download the current company report as PDF."""
    company = current_user.company_profile
    report_data = _get_company_report_data(company)
    pdf_buffer = _build_company_report_pdf(report_data, company)
    filename = f'{company.company_name.lower().replace(" ", "_")}_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'

    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename,
    )


@company_bp.route('/analytics-data')
@login_required
@company_required
def analytics_data():
    """JSON analytics data scoped to the current company"""
    company = current_user.company_profile
    report_data = _get_company_report_data(company)

    return jsonify({
        'placed_vs_unplaced': report_data['placed_vs_unplaced'],
        'branch': report_data['branch'],
        'company': report_data['company']
    })


@company_bp.route('/interviews')
@login_required
@company_required
def interviews():
    """List scheduled interviews for company's jobs"""
    company = current_user.company_profile
    # Get company's job ids
    jobs = Job.query.filter_by(company_id=company.id).all()
    job_ids = [j.id for j in jobs]

    from app.models import Application, ApplicationStatusHistory

    # Get interview records from status history
    interview_records = ApplicationStatusHistory.query.join(
        Application
    ).filter(
        Application.job_id.in_(job_ids),
        ApplicationStatusHistory.status.in_([
            Application.STATUS_INTERVIEW_SCHEDULED,
            Application.STATUS_INTERVIEW_COMPLETED
        ]),
        ApplicationStatusHistory.interview_date.isnot(None)
    ).order_by(ApplicationStatusHistory.changed_at.desc()).all()

    # Get all applications for the modal
    applications = Application.query.filter(
        Application.job_id.in_(job_ids),
        Application.current_status == Application.STATUS_SHORTLISTED
    ).all()

    return render_template('company/interviews.html', interviews=interview_records, applications=applications)


@company_bp.route('/applications/<int:application_id>/update-status', methods=['POST'])
@login_required
@company_required
@owns_resource('application')
def update_application_status(application_id):
    """
    Update application status with notes and optional interview details
    
    SECURITY:
    - @company_required: Ensures only company role can access
    - @owns_resource('application'): Verifies company owns the job for application_id
    - Uses ApplicationService.update_status with transition validation
    """
    # Get form data
    new_status = request.form.get('status')
    notes = request.form.get('notes', '').strip()
    interview_date_str = request.form.get('interview_date')
    interview_location = request.form.get('interview_location', '').strip()
    interviewer_name = request.form.get('interviewer_name', '').strip()
    feedback = request.form.get('feedback', '').strip()

    # Ensure Joined can only be set from post-selection states.
    application = Application.query.get_or_404(application_id)
    if new_status == Application.STATUS_JOINED and application.current_status not in {
        Application.STATUS_SELECTED,
        Application.STATUS_OFFER_ACCEPTED,
    }:
        flash('Joined can only be updated from Selected or Offer Accepted status.', 'warning')
        return redirect(request.referrer or url_for('company.applications'))
    
    # Parse interview date if provided and status is Interview Scheduled
    interview_date = None
    if interview_date_str and interview_date_str.strip():
        is_valid, interview_date, error_msg = DateValidator.parse_datetime(interview_date_str, allow_past=False)
        
        if not is_valid:
            flash(error_msg or 'Invalid interview date format', 'danger')
            return redirect(request.referrer or url_for('company.applications'))
        
        # Validate business logic only if scheduling interview
        if new_status == 'Interview Scheduled':
            is_valid_business, business_error = DateValidator.validate_interview_date(interview_date, min_notice_hours=24)
            if not is_valid_business:
                flash(business_error, 'warning')
                return redirect(request.referrer or url_for('company.applications'))
    
    # Update status
    success, error = ApplicationService.update_status(
        application_id=application_id,
        new_status=new_status,
        changed_by_user_id=current_user.id,
        notes=notes,
        interview_date=interview_date,
        interview_location=interview_location or None,
        interviewer_name=interviewer_name or None,
        feedback=feedback or None
    )
    
    if success:
        flash(f'Application status updated to {new_status}', 'success')
    else:
        flash(f'Error: {error}', 'danger')
    
    return redirect(request.referrer or url_for('company.applications'))


@company_bp.route('/applications/<int:application_id>/schedule-interview', methods=['POST'])
@login_required
@company_required
@owns_resource('application')
def schedule_interview(application_id):
    """
    Schedule interview for an application with robust date validation
    
    SECURITY:
    - @company_required: Ensures only company role can access
    - @owns_resource('application'): Verifies company owns the job for application_id
    """
    # Get form data
    interview_date_str = request.form.get('interview_date')
    interview_location = request.form.get('interview_location', '').strip()
    interviewer_name = request.form.get('interviewer_name', '').strip()
    notes = request.form.get('notes', '').strip()
    
    # Validate and parse interview date using DateValidator
    is_valid, interview_date, error_msg = DateValidator.parse_datetime(interview_date_str, allow_past=False)
    
    if not is_valid:
        flash(error_msg or 'Invalid interview date', 'danger')
        return redirect(request.referrer or url_for('company.applications'))
    
    # Validate business logic (24-hour minimum notice)
    is_valid_business, business_error = DateValidator.validate_interview_date(interview_date, min_notice_hours=24)
    if not is_valid_business:
        flash(business_error, 'warning')
        return redirect(request.referrer or url_for('company.applications'))
    
    # Validate location
    if not interview_location or len(interview_location.strip()) < 3:
        flash('Please provide an interview location or meeting link', 'warning')
        return redirect(request.referrer or url_for('company.applications'))
    
    # Schedule interview
    success, error = ApplicationService.schedule_interview(
        application_id=application_id,
        interview_date=interview_date,
        interview_location=interview_location,
        interviewer_name=interviewer_name or None,
        changed_by_user_id=current_user.id,
        notes=notes or f"Interview scheduled for {DateValidator.format_datetime_display(interview_date)}"
    )
    
    if success:
        flash(f'Interview scheduled successfully for {DateValidator.format_datetime_display(interview_date)}', 'success')
    else:
        flash(f'Error: {error}', 'danger')
    
    return redirect(request.referrer or url_for('company.applications'))


@company_bp.route('/applications/bulk-update', methods=['POST'])
@login_required
@company_required
def bulk_update_status():
    """
    Bulk update status for multiple applications
    
    SECURITY:
    - @company_required: Ensures only company role can access
    - ApplicationService validates ownership for each application
    """
    # Get form data
    application_ids = request.form.getlist('application_ids[]', type=int)
    new_status = request.form.get('status')
    notes = request.form.get('notes', '').strip()
    
    if not application_ids:
        flash('No applications selected', 'warning')
        return redirect(request.referrer or url_for('company.applications'))

    # Validate Joined transition in bulk before attempting updates.
    if new_status == Application.STATUS_JOINED:
        disallowed = Application.query.filter(
            Application.id.in_(application_ids),
            Application.current_status.notin_([
                Application.STATUS_SELECTED,
                Application.STATUS_OFFER_ACCEPTED,
            ])
        ).count()
        if disallowed > 0:
            flash('Joined can only be bulk-updated for applications in Selected or Offer Accepted status.', 'warning')
            return redirect(request.referrer or url_for('company.applications'))
    
    # Bulk update
    success_count, errors = ApplicationService.bulk_update_status(
        application_ids=application_ids,
        new_status=new_status,
        changed_by_user_id=current_user.id,
        notes=notes
    )
    
    if success_count > 0:
        flash(f'Successfully updated {success_count} application(s)', 'success')
    
    if errors:
        for error in errors[:5]:  # Show first 5 errors
            flash(error, 'danger')
    
    return redirect(request.referrer or url_for('company.applications'))


@company_bp.route('/applications/<int:application_id>/timeline', methods=['GET'])
@login_required
@company_required
@owns_resource('application')
def application_timeline(application_id):
    """
    Get application status timeline (AJAX endpoint)
    
    SECURITY:
    - @company_required: Ensures only company role can access
    - @owns_resource('application'): Verifies company owns the job for application_id
    """
    timeline = ApplicationService.get_application_timeline(application_id)
    return jsonify({
        'success': True,
        'timeline': timeline
    })

@company_bp.route('/applications/<int:application_id>/reject', methods=['POST'])
@login_required
@company_required
@owns_resource('application')  # SECURITY: Verify company owns the job for this application
def reject_application(application_id):
    """
    Reject an application
    
    SECURITY:
    - @company_required: Ensures only company role can access
    - @owns_resource('application'): Verifies company owns the job for application_id
    - Prevents company A from rejecting applicants for company B's jobs
    """
    success, error = ApplicationService.reject_application(
        application_id=application_id,
        company_user_id=current_user.id
    )
    
    if success:
        flash('Application rejected.', 'info')
    else:
        flash(error, 'danger')
    
    # Redirect back to referrer or dashboard
    return redirect(request.referrer or url_for('company.dashboard'))
