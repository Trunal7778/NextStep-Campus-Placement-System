"""
Student Routes
Student dashboard, profile management, job applications, application lifecycle tracking

SECURITY MODEL:
- All routes protected by @login_required and @student_required
- Students can ONLY manage their own profile and applications
- No access to other students' data
- Resume uploads properly validated and secured
"""
import os
from flask import render_template, request, redirect, url_for, flash, current_app, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.student import student_bp
from app.auth.decorators import student_required, owns_resource
from app.models import db, StudentProfile, Application
from app.services.job_service import JobService
from app.services.application_service import ApplicationService
from app.services.placement_service import PlacementService
from app.services.skill_service import SkillService
from app.utils.helpers import allowed_file, generate_secure_filename, file_size_within_limit


@student_bp.route('/dashboard')
@login_required
@student_required
def dashboard():
    """Student dashboard showing eligible jobs and applications"""
    profile = current_user.student_profile
    
    if not profile:
        flash('Please complete your profile first.', 'warning')
        return redirect(url_for('student.profile'))
    
    # Safety check - if profile exists but is incomplete
    if not profile.id:
        flash('Profile data is incomplete. Please update your profile.', 'warning')
        return redirect(url_for('student.profile'))
    
    # Get eligible jobs
    eligible_jobs = JobService.get_eligible_jobs_for_student(profile.id)
    
    # Get student applications
    applications = ApplicationService.get_applications_by_student(profile.id)
    
    # Get placement status
    placement = PlacementService.get_student_placement(profile.id)
    
    # Get profile completion with safety check
    try:
        profile_completion = profile.get_profile_completion() if profile else 0
    except (AttributeError, ZeroDivisionError):
        profile_completion = 0
    
    return render_template(
        'student/dashboard.html',
        profile=profile,
        eligible_jobs=eligible_jobs,
        applications=applications,
        placement=placement,
        profile_completion=profile_completion
    )


@student_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@student_required
def profile():
    """
    Student profile management
    
    SECURITY:
    - @student_required: Ensures only student role can access
    - Students can only edit their own profile (implicit via current_user.student_profile)
    - Resume uploads validated for file type (PDF/DOC/DOCX only)
    - Filenames sanitized to prevent path traversal attacks
    """
    profile = current_user.student_profile
    
    if request.method == 'POST':
        # Create profile if doesn't exist
        if not profile:
            profile = StudentProfile(user_id=current_user.id)
            db.session.add(profile)
        
        # Update profile fields
        profile.university = request.form.get('university', '').strip()
        profile.degree = request.form.get('degree', '').strip()
        profile.branch = request.form.get('branch', '').strip()
        
        year_val = request.form.get('year', '')
        profile.year = int(year_val) if year_val else None

        grad_year_val = request.form.get('graduation_year', '')
        profile.graduation_year = int(grad_year_val) if grad_year_val else None
        
        cgpa_val = request.form.get('cgpa', '')
        profile.cgpa = float(cgpa_val) if cgpa_val else 0.0
        
        # Update 10th grade details
        percentage_10th_val = request.form.get('percentage_10th', '')
        profile.percentage_10th = float(percentage_10th_val) if percentage_10th_val else None
        profile.board_10th = request.form.get('board_10th', '').strip()
        year_10th_val = request.form.get('year_10th', '')
        profile.year_10th = int(year_10th_val) if year_10th_val else None
        
        # Update 12th grade details
        percentage_12th_val = request.form.get('percentage_12th', '')
        profile.percentage_12th = float(percentage_12th_val) if percentage_12th_val else None
        profile.board_12th = request.form.get('board_12th', '').strip()
        year_12th_val = request.form.get('year_12th', '')
        profile.year_12th = int(year_12th_val) if year_12th_val else None
        
        # Update work preferences
        profile.work_authorization = request.form.get('work_authorization', '').strip()
        profile.relocation_preference = request.form.get('relocation_preference', '').strip()
        
        # Skills are now read-only in profile and managed via Manage Skills page
        # They are auto-synced from StudentSkill table via sync_skills_from_advanced()
        # DO NOT update skills/soft_skills from profile form anymore
        
        # Update address fields (optional)
        profile.street_address = request.form.get('street_address', '').strip() or None
        profile.city = request.form.get('city', '').strip() or None
        profile.state_province = request.form.get('state_province', '').strip() or None
        profile.postal_code = request.form.get('postal_code', '').strip() or None
        profile.country = request.form.get('country', '').strip() or 'India'
        
        # Handle resume upload
        # SECURITY: File upload validation
        resume = request.files.get('resume')
        if resume and resume.filename:
            allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', {'pdf', 'doc', 'docx'})
            upload_folder = current_app.config.get('UPLOAD_FOLDER')
            if not upload_folder:
                # Fallback to instance/resumes inside the project if misconfigured
                upload_folder = os.path.join(current_app.root_path, '..', 'instance', 'resumes')
                current_app.config['UPLOAD_FOLDER'] = upload_folder
            os.makedirs(upload_folder, exist_ok=True)

            # Empty filename validation
            if not resume.filename.strip():
                flash('Please choose a resume file to upload.', 'warning')
                return redirect(url_for('student.profile'))

            # Check file type (whitelist approach)
            if not allowed_file(resume.filename, allowed_extensions):
                flash('Only PDF, DOC, or DOCX files are allowed for resume upload.', 'danger')
                return redirect(url_for('student.profile'))

            # File size limit (respect MAX_CONTENT_LENGTH)
            max_bytes = current_app.config.get('MAX_CONTENT_LENGTH', 5 * 1024 * 1024)
            if not file_size_within_limit(resume, max_bytes):
                flash('File is too large. Maximum allowed size is 5 MB.', 'danger')
                return redirect(url_for('student.profile'))

            # Generate secure filename (prevents path traversal)
            filename = generate_secure_filename(current_user.id, resume.filename)
            
            try:
                resume.save(os.path.join(upload_folder, filename))
                profile.resume_filename = filename
            except Exception as e:
                current_app.logger.exception('Failed to save resume for user %s', current_user.id)
                flash('Could not save resume. Please try again or contact support.', 'danger')
                return redirect(url_for('student.profile'))
        
        try:
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('student.dashboard'))
        except Exception as e:
            db.session.rollback()
            current_app.logger.exception('Failed to update profile for user %s', current_user.id)
            flash('Failed to update profile. Please try again.', 'danger')
    
    skills = SkillService.get_student_skills(profile.id) if profile else []
    return render_template('student/profile.html', profile=profile, skills=skills)


@student_bp.route('/apply/<int:job_id>', methods=['GET', 'POST'])
@login_required
@student_required
def apply_job(job_id):
    """
    Apply for a job - GET shows form, POST submits application
    
    SECURITY:
    - @student_required: Ensures only student role can access
    - Students can only apply with their own profile (implicit via current_user.student_profile)
    - ApplicationService validates eligibility (CGPA, branch, skills)
    - Prevents duplicate applications (checked in service layer)
    """
    from app.models import Job
    
    profile = current_user.student_profile
    
    if not profile:
        flash('Please complete your profile before applying.', 'warning')
        return redirect(url_for('student.profile'))
    
    # Get the job
    job = Job.query.get_or_404(job_id)
    
    # Check if already applied
    existing_application = Application.query.filter_by(
        student_id=profile.id,
        job_id=job_id
    ).first()
    
    if existing_application:
        flash('You have already applied to this job.', 'info')
        return redirect(url_for('student.dashboard'))
    
    if request.method == 'GET':
        # Show application form
        return render_template('student/apply_job.html', job=job, profile=profile)
    
    # POST - Submit application with additional information
    linkedin_profile = request.form.get('linkedin_profile', '').strip()
    portfolio_url = request.form.get('portfolio_url', '').strip()
    cover_letter = request.form.get('cover_letter', '').strip()
    expected_salary = request.form.get('expected_salary', '').strip()
    availability_date_str = request.form.get('availability_date', '').strip()
    additional_notes = request.form.get('additional_notes', '').strip()
    
    # Convert availability_date to date object if provided with validation
    from datetime import datetime as dt
    availability_date_obj = None
    if availability_date_str:
        try:
            availability_date_obj = dt.strptime(availability_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid availability date format. Please use YYYY-MM-DD', 'warning')
    
    # Submit application with additional fields
    success, application, error = ApplicationService.submit_application(
        student_id=profile.id,
        job_id=job_id,
        linkedin_profile=linkedin_profile or None,
        portfolio_url=portfolio_url or None,
        cover_letter=cover_letter or None,
        expected_salary=expected_salary or None,
        availability_date=availability_date_obj,
        additional_notes=additional_notes or None
    )
    
    if success:
        flash('Application submitted successfully!', 'success')
        return redirect(url_for('student.dashboard'))
    else:
        flash(error, 'danger')
        return render_template('student/apply_job.html', job=job, profile=profile)


# ==================== ADVANCED SKILL MANAGEMENT ROUTES ====================

@student_bp.route('/skills')
@login_required
@student_required
def manage_skills():
    """Student skill management dashboard"""
    from app.services.skill_service import SkillService
    
    profile = current_user.student_profile
    if not profile:
        flash('Please complete your profile first.', 'warning')
        return redirect(url_for('student.profile'))
    
    # Get student skills
    student_skills = SkillService.get_student_skills(profile.id)
    skills_by_category = SkillService.get_skills_by_category(profile.id)
    
    # Get all available skills for dropdown
    all_skills = SkillService.get_all_skills()
    
    return render_template(
        'student/skills.html',
        profile=profile,
        student_skills=student_skills,
        skills_by_category=skills_by_category,
        all_skills=all_skills
    )


def _serialize_student_skill(student_skill):
    skill = student_skill.skill
    return {
        'id': student_skill.id,
        'skill_id': student_skill.skill_id,
        'name': skill.name if skill else None,
        'category': skill.category if skill else None,
        'proficiency_level': student_skill.proficiency_level,
        'years_of_experience': student_skill.years_of_experience,
        'certificate_issuer': student_skill.certificate_issuer,
        'certificate_issue_date': student_skill.certificate_issue_date.isoformat() if student_skill.certificate_issue_date else None,
        'notes': student_skill.notes,
        'quiz_verified': student_skill.quiz_verified,
        'quiz_score': student_skill.quiz_score,
        'skill_strength_score': student_skill.skill_strength_score,
        'created_at': student_skill.created_at.isoformat() if student_skill.created_at else None,
        'updated_at': student_skill.updated_at.isoformat() if student_skill.updated_at else None
    }


@student_bp.route('/api/skills', methods=['GET'])
@login_required
@student_required
def api_list_skills():
    """Return current student's skills as JSON"""
    from app.models.skill import StudentSkill, Skill

    profile = current_user.student_profile
    if not profile:
        return jsonify({'success': False, 'message': 'Please complete your profile first.'}), 400

    student_skills = (StudentSkill.query
        .filter_by(student_id=profile.id)
        .join(Skill)
        .order_by(Skill.name.asc())
        .all())

    return jsonify({
        'success': True,
        'skills': [_serialize_student_skill(skill) for skill in student_skills]
    }), 200


@student_bp.route('/api/skills/<int:skill_id>', methods=['PATCH', 'PUT'])
@login_required
@student_required
def api_update_skill(skill_id):
    """Update current student's skill details via JSON"""
    from app.models.skill import StudentSkill
    from datetime import datetime

    profile = current_user.student_profile
    if not profile:
        return jsonify({'success': False, 'message': 'Please complete your profile first.'}), 400

    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({'success': False, 'message': 'JSON payload is required.'}), 400

    student_skill = StudentSkill.query.get(skill_id)
    if not student_skill or student_skill.student_id != profile.id:
        return jsonify({'success': False, 'message': 'Unauthorized access.'}), 403

    cert_date = None
    cert_date_str = data.get('certificate_issue_date')
    if cert_date_str:
        try:
            cert_date = datetime.strptime(cert_date_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'success': False, 'message': 'Invalid certificate_issue_date format (YYYY-MM-DD).'}), 400

    last_used = None
    last_used_str = data.get('last_used')
    if last_used_str:
        try:
            last_used = datetime.strptime(last_used_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'success': False, 'message': 'Invalid last_used format (YYYY-MM-DD).'}), 400

    years_of_experience = data.get('years_of_experience')
    if years_of_experience is None:
        years = data.get('years_of_experience_years')
        months = data.get('years_of_experience_months')
        if years is not None or months is not None:
            try:
                y_val = float(years) if years not in (None, '') else 0.0
                m_val = float(months) if months not in (None, '') else 0.0
            except (ValueError, TypeError):
                return jsonify({'success': False, 'message': 'Invalid years_of_experience values.'}), 400
            years_of_experience = max(0.0, y_val + (m_val / 12.0))

    updated = SkillService.update_student_skill(
        student_skill_id=skill_id,
        proficiency_level=data.get('proficiency_level'),
        years_of_experience=years_of_experience,
        certificate_issuer=data.get('certificate_issuer'),
        certificate_issue_date=cert_date,
        last_used=last_used,
        notes=data.get('notes')
    )

    if not updated:
        return jsonify({'success': False, 'message': 'Failed to update skill.'}), 400

    return jsonify({
        'success': True,
        'skill': _serialize_student_skill(updated)
    }), 200


@student_bp.route('/api/skills/<int:skill_id>', methods=['DELETE'])
@login_required
@student_required
def api_delete_skill(skill_id):
    """Delete current student's skill via JSON"""
    from app.models.skill import StudentSkill

    profile = current_user.student_profile
    if not profile:
        return jsonify({'success': False, 'message': 'Please complete your profile first.'}), 400

    student_skill = StudentSkill.query.get(skill_id)
    if not student_skill or student_skill.student_id != profile.id:
        return jsonify({'success': False, 'message': 'Unauthorized access.'}), 403

    if SkillService.delete_student_skill(skill_id):
        return jsonify({'success': True, 'message': 'Skill deleted.'}), 200

    return jsonify({'success': False, 'message': 'Failed to delete skill.'}), 400


@student_bp.route('/jobs')
@login_required
@student_required
def jobs():
    """List all active jobs and mark eligibility for current student"""
    profile = current_user.student_profile
    from app.models import Job

    # Get all active and approved jobs
    jobs = Job.query.filter_by(is_active=True, is_approved=True).order_by(Job.created_at.desc()).all()

    # Mark eligibility (JobService provides helper)
    jobs_with_eligibility = []
    for job in jobs:
        eligible = False
        try:
            eligible = JobService.is_student_eligible(profile, job)
        except Exception:
            eligible = False
        jobs_with_eligibility.append({'job': job, 'eligible': eligible})

    return render_template('student/jobs.html', jobs=[jw['job'] for jw in jobs_with_eligibility])


@student_bp.route('/jobs/<int:job_id>')
@login_required
@student_required
def job_details(job_id):
    """View complete details of a specific job"""
    from app.models import Job
    
    job = Job.query.get_or_404(job_id)
    profile = current_user.student_profile
    
    # Check if student is eligible
    eligible = False
    if profile:
        try:
            eligible = JobService.is_student_eligible(profile, job)
        except Exception:
            eligible = False
    
    # Check if already applied
    already_applied = False
    if profile:
        existing_application = Application.query.filter_by(
            student_id=profile.id,
            job_id=job_id
        ).first()
        already_applied = existing_application is not None
    
    return render_template(
        'student/job_details.html',
        job=job,
        eligible=eligible,
        already_applied=already_applied
    )


@student_bp.route('/resume')
@login_required
@student_required
def resume():
    """Resume page"""
    profile = current_user.student_profile
    return render_template('student/resume.html', profile=profile)


@student_bp.route('/upload_resume', methods=['POST'])
@login_required
@student_required
def upload_resume():
    """Handle resume upload (simple handler used by resume UI)"""
    resume = request.files.get('resume')
    if not resume or not resume.filename:
        flash('No file selected.', 'warning')
        return redirect(url_for('student.resume'))

    allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', {'pdf', 'doc', 'docx'})
    max_bytes = current_app.config.get('MAX_CONTENT_LENGTH', 5 * 1024 * 1024)
    if not allowed_file(resume.filename, allowed_extensions):
        flash('Only PDF, DOC, or DOCX files are allowed for resume upload.', 'danger')
        return redirect(url_for('student.resume'))

    if not file_size_within_limit(resume, max_bytes):
        flash('File is too large. Maximum allowed size is 5 MB.', 'danger')
        return redirect(url_for('student.resume'))

    upload_folder = current_app.config.get('UPLOAD_FOLDER')
    if not upload_folder:
        upload_folder = os.path.join(current_app.root_path, '..', 'instance', 'resumes')
        current_app.config['UPLOAD_FOLDER'] = upload_folder
    os.makedirs(upload_folder, exist_ok=True)

    filename = generate_secure_filename(current_user.id, resume.filename)
    save_path = os.path.join(upload_folder, filename)

    try:
        resume.save(save_path)
    except Exception:
        current_app.logger.exception('Failed to save resume for user %s', current_user.id)
        flash('Failed to save file. Please try again or contact support.', 'danger')
        return redirect(url_for('student.resume'))

    # Fetch the latest student profile from DB to ensure persistence
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.session.add(profile)

    profile.resume_filename = filename

    try:
        db.session.commit()
        flash('Resume uploaded successfully.', 'success')
    except Exception:
        db.session.rollback()
        current_app.logger.exception('Failed to persist resume filename for user %s', current_user.id)
        flash('Failed to upload resume. Please try again.', 'danger')

    return redirect(url_for('student.resume'))


@student_bp.route('/skills/add', methods=['POST'])
@login_required
@student_required
def add_skill():
    """Add new skill - redirects to quiz instructions for technical skills"""
    from app.services.skill_service import SkillService
    from datetime import datetime
    from app.models.skill import Skill, StudentSkill
    from app.models.skill_quiz import SkillQuizQuestion
    from sqlalchemy import func
    
    wants_json = request.is_json or request.accept_mimetypes['application/json'] >= request.accept_mimetypes['text/html']
    profile = current_user.student_profile
    if not profile:
        message = 'Please complete your profile first.'
        if wants_json:
            return jsonify({'success': False, 'message': message}), 400
        flash(message, 'warning')
        return redirect(url_for('student.profile'))
    
    # Get skill name and category
    skill_name = request.form.get('skill_name', '').strip()
    if not skill_name:
        flash('Skill name is required.', 'danger')
        return redirect(url_for('student.manage_skills'))
    
    skill_category = request.form.get('skill_category', 'Technical').strip()
    certificate_file = request.files.get('certificate')
    cert_date = None
    cert_date_str = request.form.get('certificate_issue_date', '').strip()
    if cert_date_str:
        try:
            cert_date = datetime.strptime(cert_date_str, '%Y-%m-%d').date()
        except ValueError:
            cert_date = None

    # Normalize skill name by matching existing catalog case-insensitively
    existing_skill = Skill.query.filter(func.lower(Skill.name) == skill_name.lower()).first()
    if existing_skill:
        skill_name = existing_skill.name

        # Prevent duplicate skill add
        existing_student_skill = StudentSkill.query.filter_by(
            student_id=profile.id,
            skill_id=existing_skill.id
        ).first()
        if existing_student_skill:
            flash(f'You already have "{existing_skill.name}" in your skills.', 'warning')
            return redirect(url_for('student.manage_skills'))
    
    # Store form data in session for after quiz
    from flask import session
    session['pending_skill_data'] = {
        'skill_name': skill_name,
        'proficiency_level': request.form.get('proficiency_level', 'Beginner'),
        'years_of_experience': request.form.get('years_of_experience_years', '0'),
        'months_of_experience': request.form.get('years_of_experience_months', '0'),
        'certificate_issuer': request.form.get('certificate_issuer', '').strip(),
        'certificate_issue_date': request.form.get('certificate_issue_date', ''),
        'notes': request.form.get('notes', '').strip(),
        'skill_category': skill_category
    }
    
    # Check if this skill has a quiz available (case-insensitive)
    quiz_available = False
    if existing_skill:
        quiz_count = SkillQuizQuestion.query.filter_by(
            skill_id=existing_skill.id,
            is_active=True
        ).count()
        quiz_available = quiz_count >= 10

    # Check if this is a technical skill that requires quiz
    if skill_category.lower() == 'technical' and quiz_available:
        # Redirect to quiz instructions page
        flash(f'Please complete a skill verification quiz for "{skill_name}" to add this skill.', 'info')
        return redirect(url_for('student.skill_quiz_instructions', skill_name=skill_name))
    else:
        # For soft skills or technical skills without quizzes, add directly
        try:
            years = session['pending_skill_data'].get('years_of_experience', '0')
            months = session['pending_skill_data'].get('months_of_experience', '0')
            try:
                y_val = float(years) if years not in (None, '') else 0.0
                m_val = float(months) if months not in (None, '') else 0.0
            except ValueError:
                y_val = 0.0
                m_val = 0.0
            years_of_experience = max(0.0, y_val + (m_val / 12.0))

            student_skill = SkillService.add_student_skill(
                student_id=profile.id,
                skill_name=skill_name,
                proficiency_level=session['pending_skill_data']['proficiency_level'],
                years_of_experience=years_of_experience,
                certificate_file=certificate_file,
                certificate_issuer=session['pending_skill_data']['certificate_issuer'],
                certificate_issue_date=cert_date,
                notes=session['pending_skill_data']['notes'],
                category=skill_category
            )
            
            # Clear session data
            session.pop('pending_skill_data', None)
            
            if student_skill:
                if skill_category.lower() == 'technical' and not quiz_available:
                    flash(f'"{skill_name}" added without quiz verification (no quiz available).', 'info')
                else:
                    flash(f'"{skill_name}" added successfully.', 'success')
            else:
                existing_skill = Skill.query.filter(func.lower(Skill.name) == skill_name.lower()).first()
                if existing_skill:
                    existing_student_skill = StudentSkill.query.filter_by(
                        student_id=profile.id,
                        skill_id=existing_skill.id
                    ).first()
                else:
                    existing_student_skill = None

                if existing_student_skill:
                    flash(f'You already have "{existing_skill.name}" in your skills.', 'warning')
                else:
                    current_app.logger.error(
                        'Failed to add skill "%s" for student_id=%s',
                        skill_name,
                        profile.id
                    )
                    flash('Skill could not be added. Please try again.', 'warning')
        except Exception as e:
            flash(f'Error adding skill: {str(e)}', 'danger')
        
        return redirect(url_for('student.manage_skills'))


@student_bp.route('/skills/edit/<int:skill_id>', methods=['GET'])
@login_required
@student_required
def edit_skill(skill_id):
    """Show edit skill page"""
    from app.models.skill import StudentSkill
    from datetime import date
    
    profile = current_user.student_profile
    if not profile:
        flash('Please complete your profile first.', 'warning')
        return redirect(url_for('student.profile'))
    
    # Verify ownership
    student_skill = StudentSkill.query.get_or_404(skill_id)
    if student_skill.student_id != profile.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('student.manage_skills'))
    
    return render_template('student/edit_skill.html', 
                         student_skill=student_skill,
                         profile=profile,
                         today=date.today().strftime('%Y-%m-%d'))


@student_bp.route('/skills/update/<int:skill_id>', methods=['POST'])
@login_required
@student_required
def update_skill(skill_id):
    """Update existing skill"""
    from app.services.skill_service import SkillService
    from app.models.skill import StudentSkill
    from datetime import datetime
    
    wants_json = request.is_json or request.accept_mimetypes['application/json'] >= request.accept_mimetypes['text/html']
    profile = current_user.student_profile
    if not profile:
        message = 'Please complete your profile first.'
        if wants_json:
            return jsonify({'success': False, 'message': message}), 400
        flash(message, 'warning')
        return redirect(url_for('student.profile'))
    
    # Verify ownership
    student_skill = StudentSkill.query.get(skill_id)
    if not student_skill or student_skill.student_id != profile.id:
        message = 'Unauthorized access.'
        if wants_json:
            return jsonify({'success': False, 'message': message}), 403
        flash(message, 'danger')
        return redirect(url_for('student.manage_skills'))
    
    # Get form data
    proficiency_level = request.form.get('proficiency_level')
    years = request.form.get('years_of_experience_years')
    months = request.form.get('years_of_experience_months')
    certificate_issuer = request.form.get('certificate_issuer', '').strip()
    notes = request.form.get('notes', '').strip()
    
    cert_date_str = request.form.get('certificate_issue_date', '')
    cert_date = None
    if cert_date_str:
        try:
            cert_date = datetime.strptime(cert_date_str, '%Y-%m-%d').date()
        except ValueError:
            pass
    
    # Get certificate file
    certificate_file = request.files.get('certificate')
    
    # Update skill
    updated = SkillService.update_student_skill(
        student_skill_id=skill_id,
        proficiency_level=proficiency_level,
        years_of_experience=(float(years or 0) + float(months or 0)/12) if (years or months) else None,
        certificate_file=certificate_file,
        certificate_issuer=certificate_issuer if certificate_issuer else None,
        certificate_issue_date=cert_date,
        notes=notes
    )
    
    if updated:
        message = 'Skill updated successfully.'
        if wants_json:
            return jsonify({
                'success': True,
                'message': message,
                'skill': {
                    'id': updated.id,
                    'name': updated.skill.name,
                    'proficiency_level': updated.proficiency_level,
                    'strength': updated.skill_strength_score
                }
            }), 200
        flash(message, 'success')
    else:
        message = 'Failed to update skill.'
        if wants_json:
            return jsonify({'success': False, 'message': message}), 400
        flash(message, 'danger')
    
    return redirect(url_for('student.manage_skills'))


@student_bp.route('/skills/delete/<int:skill_id>', methods=['POST'])
@login_required
@student_required
def delete_skill(skill_id):
    """Delete skill from profile"""
    from app.services.skill_service import SkillService
    from app.models.skill import StudentSkill
    
    wants_json = request.is_json or request.accept_mimetypes['application/json'] >= request.accept_mimetypes['text/html']
    profile = current_user.student_profile
    if not profile:
        message = 'Please complete your profile first.'
        if wants_json:
            return jsonify({'success': False, 'message': message}), 400
        flash(message, 'warning')
        return redirect(url_for('student.profile'))
    
    # Verify ownership
    student_skill = StudentSkill.query.get(skill_id)
    if not student_skill or student_skill.student_id != profile.id:
        message = 'Unauthorized access.'
        if wants_json:
            return jsonify({'success': False, 'message': message}), 403
        flash(message, 'danger')
        return redirect(url_for('student.manage_skills'))
    
    skill_name = student_skill.skill.name
    
    # Delete skill
    if SkillService.delete_student_skill(skill_id):
        message = f'Skill "{skill_name}" removed from profile.'
        if wants_json:
            return jsonify({'success': True, 'message': message}), 200
        flash(message, 'success')
    else:
        message = 'Failed to delete skill.'
        if wants_json:
            return jsonify({'success': False, 'message': message}), 400
        flash(message, 'danger')
    
    return redirect(url_for('student.manage_skills'))


@student_bp.route('/download-certificate/<filename>')
@login_required
@student_required
def download_certificate(filename):
    """Download certificate file"""
    from flask import send_from_directory
    import os
    
    upload_folder = current_app.config.get('UPLOAD_FOLDER', 'instance/resumes')
    cert_folder = os.path.join(os.path.dirname(upload_folder), 'certificates')
    
    return send_from_directory(cert_folder, filename, as_attachment=True)


@student_bp.route('/my-applications')
@login_required
@student_required
def my_applications():
    """
    View all applications with complete status timeline
    
    SECURITY:
    - @student_required: Ensures only student role can access
    - Filters to show only current student's applications
    """
    profile = current_user.student_profile
    
    if not profile:
        flash('Please complete your profile first.', 'warning')
        return redirect(url_for('student.profile'))
    
    # Get filter parameter
    status = request.args.get('status')
    
    # Get student's applications
    applications = ApplicationService.get_applications_by_status(
        student_id=profile.id,
        status=status
    )
    
    return render_template(
        'student/my_applications.html',
        applications=applications,
        selected_status=status
    )


@student_bp.route('/applications/<int:application_id>/timeline')
@login_required
@student_required
def application_timeline(application_id):
    """
    Get application status timeline (AJAX endpoint)
    
    SECURITY:
    - @student_required: Ensures only student role can access
    - Verifies student owns this application
    """
    profile = current_user.student_profile
    
    # Get application and verify ownership
    application = Application.query.get_or_404(application_id)
    
    if application.student_id != profile.id:
        return jsonify({
            'success': False,
            'error': 'Unauthorized access'
        }), 403
    
    # Get timeline
    timeline = ApplicationService.get_application_timeline(application_id)
    
    return jsonify({
        'success': True,
        'timeline': timeline
    })


@student_bp.route('/applications/<int:application_id>/withdraw', methods=['POST'])
@login_required
@student_required
def withdraw_application(application_id):
    """
    Withdraw an application
    
    SECURITY:
    - @student_required: Ensures only student role can access
    - Verifies student owns this application
    """
    profile = current_user.student_profile
    
    # Get application and verify ownership
    application = Application.query.get_or_404(application_id)
    
    if application.student_id != profile.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('student.my_applications'))
    
    # Check if application can be withdrawn (must be active)
    if not application.is_active():
        flash('This application cannot be withdrawn as it is already closed', 'warning')
        return redirect(url_for('student.my_applications'))
    
    # Update status to withdrawn
    success, error = ApplicationService.update_status(
        application_id=application_id,
        new_status=Application.STATUS_WITHDRAWN,
        changed_by_user_id=current_user.id,
        notes='Application withdrawn by student'
    )
    
    if success:
        flash('Application withdrawn successfully', 'success')
    else:
        flash(f'Error: {error}', 'danger')
    
    return redirect(url_for('student.my_applications'))


@student_bp.route('/skills/quiz/instructions/<skill_name>')
@login_required
@student_required
def skill_quiz_instructions(skill_name):
    """Display quiz instructions and rules before starting quiz"""
    from flask import session
    from app.services.skill_service import SkillService
    
    profile = current_user.student_profile
    if not profile:
        flash('Please complete your profile first.', 'warning')
        return redirect(url_for('student.profile'))
    
    # Check if user came from add_skill flow
    pending_data = session.get('pending_skill_data')
    if not pending_data or pending_data.get('skill_name', '').lower() != skill_name.lower():
        flash('Please add the skill through the "Add Technical Skill" form to start the quiz.', 'warning')
        return redirect(url_for('student.manage_skills'))
    
    # Get or create skill safely to avoid duplicate name conflicts
    skill = SkillService.get_or_create_skill(skill_name, category='Technical')
    db.session.commit()
    
    return render_template('student/skill_quiz_instructions.html', skill=skill)


@student_bp.route('/skills/quiz/start/<skill_name>')
@login_required
@student_required
def start_skill_quiz(skill_name):
    """Start the quiz - redirect to quiz page"""
    from flask import session
    
    # Verify session data exists
    pending_data = session.get('pending_skill_data')
    if not pending_data or pending_data.get('skill_name', '').lower() != skill_name.lower():
        flash('Quiz session expired. Please start again by adding the skill.', 'warning')
        return redirect(url_for('student.manage_skills'))
    
    return redirect(url_for('student.skill_quiz', skill_name=skill_name))


@student_bp.route('/skills/quiz/cancel', methods=['POST'])
@login_required
@student_required
def cancel_skill_quiz():
    """Cancel quiz - clear session data and return to skills page"""
    from flask import session
    
    # Clear pending skill data from session
    session.pop('pending_skill_data', None)
    
    flash('Skill quiz cancelled. The skill was not added.', 'info')
    return redirect(url_for('student.manage_skills'))


@student_bp.route('/skills/quiz/<skill_name>')
@login_required
@student_required
def skill_quiz(skill_name):
    """Display skill verification quiz"""
    from app.models.skill import Skill
    from app.models.skill_quiz import SkillQuizQuestion
    from flask import session
    import random
    from sqlalchemy import func
    
    profile = current_user.student_profile
    if not profile:
        flash('Please complete your profile first.', 'warning')
        return redirect(url_for('student.profile'))
    
    # Verify session data exists
    pending_data = session.get('pending_skill_data')
    if not pending_data or pending_data.get('skill_name', '').lower() != skill_name.lower():
        flash('Quiz session not found. Please add the skill through "Add Technical Skill" to start the quiz.', 'warning')
        return redirect(url_for('student.manage_skills'))
    
    # Get skill
    skill = Skill.query.filter(func.lower(Skill.name) == skill_name.lower()).first()
    if not skill:
        flash(f'Skill ""{skill_name}"" not found.', 'danger')
        return redirect(url_for('student.manage_skills'))
    
    # Get 10 random questions for this skill
    all_questions = SkillQuizQuestion.query.filter_by(skill_id=skill.id, is_active=True).all()
    
    if len(all_questions) < 10:
        flash(f'Not enough quiz questions available for ""{skill_name}"". Please contact admin.', 'warning')
        return redirect(url_for('student.manage_skills'))
    
    # Randomly select 10 questions
    selected_questions = random.sample(all_questions, 10)
    
    return render_template('student/skill_quiz.html', skill=skill, questions=selected_questions)


@student_bp.route('/skills/quiz/submit', methods=['POST'])
@login_required
@student_required
def submit_skill_quiz():
    """Submit and grade skill quiz"""
    from app.models.skill import Skill
    from app.models.skill_quiz import SkillQuizQuestion, SkillQuizAttempt
    from app.services.skill_service import SkillService
    from datetime import datetime
    from flask import session
    
    profile = current_user.student_profile
    if not profile:
        flash('Please complete your profile first.', 'warning')
        return redirect(url_for('student.profile'))
    
    # Get skill_id from form
    skill_id = request.form.get('skill_id')
    if not skill_id:
        flash('Invalid quiz submission.', 'danger')
        return redirect(url_for('student.manage_skills'))
    
    skill = Skill.query.get(skill_id)
    if not skill:
        flash('Skill not found.', 'danger')
        return redirect(url_for('student.manage_skills'))
    
    # Collect answers
    answers = {}
    score = 0
    
    for key in request.form:
        if key.startswith('question_'):
            question_id = int(key.split('_')[1])
            selected_answer = request.form.get(key)
            answers[question_id] = selected_answer
            
            # Check if correct
            question = SkillQuizQuestion.query.get(question_id)
            if question and question.correct_answer == selected_answer:
                score += 1
    
    # Determine if passed (need 5/10 to pass)
    passed = score >= 5
    
    # Create quiz attempt record
    attempt = SkillQuizAttempt(
        student_id=profile.id,
        skill_id=skill.id,
        score=score,
        passed=passed
    )
    attempt.set_answers_dict(answers)
    db.session.add(attempt)
    
    # If passed, add the skill
    if passed:
        # Get pending skill data from session
        pending_data = session.get('pending_skill_data', {})
        
        # Parse years of experience
        years = pending_data.get('years_of_experience', '0')
        months = pending_data.get('months_of_experience', '0')
        try:
            y_val = float(years) if years not in (None, '') else 0.0
            m_val = float(months) if months not in (None, '') else 0.0
        except ValueError:
            y_val = 0.0
            m_val = 0.0
        years_of_experience = max(0.0, y_val + (m_val / 12.0))
        
        cert_date = None
        if pending_data.get('certificate_issue_date'):
            try:
                cert_date = datetime.strptime(pending_data['certificate_issue_date'], '%Y-%m-%d').date()
            except ValueError:
                pass
        
        # Add skill
        student_skill = SkillService.add_student_skill(
            student_id=profile.id,
            skill_name=skill.name,
            proficiency_level=pending_data.get('proficiency_level', 'Beginner'),
            years_of_experience=years_of_experience,
            certificate_file=None,
            certificate_issuer=pending_data.get('certificate_issuer'),
            certificate_issue_date=cert_date,
            notes=pending_data.get('notes'),
            category=pending_data.get('skill_category', 'Technical')
        )
        
        if student_skill:
            # Mark as quiz verified
            student_skill.quiz_verified = True
            student_skill.quiz_score = score
            attempt.student_skill_id = student_skill.id
            db.session.commit()
            
            flash(f' Congratulations! You scored {score}/10 and passed the quiz! Skill ""{skill.name}"" has been added to your profile with verification.', 'success')
        else:
            db.session.commit()
            flash(f'You passed the quiz ({score}/10) but failed to add the skill. You may already have it.', 'warning')
        
        # Clear pending data
        session.pop('pending_skill_data', None)
    else:
        db.session.commit()
        flash(f'You scored {score}/10. You need at least 5/10 to pass. Please try again after studying more about {skill.name}.', 'danger')
    
    return redirect(url_for('student.manage_skills'))
