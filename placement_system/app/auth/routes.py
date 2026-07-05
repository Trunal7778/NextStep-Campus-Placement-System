"""
Authentication Routes
Handles login, logout, and registration
"""
from datetime import datetime
from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.auth import auth_bp
from app.services.auth_service import AuthService
from app.utils.rate_limiter import rate_limiter
from app.utils.password_validator import PasswordValidator
from app.models import db


def _get_dashboard_endpoint(role: str) -> str:
    """Resolve dashboard endpoint by role."""
    if role == 'admin':
        return 'admin.dashboard'
    if role == 'student':
        return 'student.dashboard'
    if role == 'company':
        return 'company.dashboard'
    return 'home'


@auth_bp.route('/login', methods=['GET', 'POST'])
@rate_limiter.limit("5 per minute")  # Production-grade rate limiting
def login():
    """User login route"""
    # Redirect if already logged in
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif current_user.role == 'company':
            return redirect(url_for('company.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'  # Convert checkbox to boolean
        
        # Debug logging
        print(f"[LOGIN ATTEMPT] Email: {email}")
        
        # Authenticate user
        success, user, error = AuthService.authenticate_user(email, password)
        
        print(f"[LOGIN RESULT] Success: {success}, Error: {error}")
        
        if success:
            print(f"[LOGIN SUCCESS] User: {user.email}, Role: {user.role}")
            login_user(user, remember=bool(remember))
            flash(f'Welcome back, {user.name}!', 'success')

            dashboard_endpoint = _get_dashboard_endpoint(user.role)
            dashboard_url = url_for(dashboard_endpoint)

            # One-time onboarding redirect persisted in database
            if not user.tutorial_seen_at:
                return redirect(url_for('tutorial', onboarding='1'))

            return redirect(dashboard_url)
        else:
            print(f"[LOGIN FAILED] Error: {error}")
            flash(error, 'danger')
    
    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """User logout route"""
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/tutorial/skip', methods=['POST'])
@login_required
def skip_tutorial():
    """Mark tutorial as seen for current user and continue to dashboard."""
    if not current_user.tutorial_seen_at:
        current_user.tutorial_seen_at = datetime.utcnow()
        db.session.commit()

    return redirect(url_for(_get_dashboard_endpoint(current_user.role)))


@auth_bp.route('/register/student', methods=['GET', 'POST'])
def register_student():
    """Student registration route"""
    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        # Get form data - Personal
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validate required fields
        if not all([name, email, phone, password]):
            flash('All fields are required', 'danger')
            return render_template('auth/register_student.html')
        
        # Validate password confirmation
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register_student.html')
        
        # Register student
        success, user, error = AuthService.register_student(
            name=name,
            email=email,
            password=password,
            phone=phone
        )
        
        if success:
            flash('Registration successful! Please complete your profile to apply for jobs.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash(error, 'danger')
    
    return render_template('auth/register_student.html')


@auth_bp.route('/register/company', methods=['GET', 'POST'])
def register_company():
    """Company registration route"""
    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        # Get form data - Company
        company_name = request.form.get('company_name', '').strip()
        company_type = request.form.get('company_type', '').strip()
        industry = request.form.get('industry', '').strip()
        website = request.form.get('website', '').strip()
        description = request.form.get('description', '').strip()
        
        # Get form data - Location (Address)
        street_address = request.form.get('street_address', '').strip()
        city = request.form.get('city', '').strip()
        postal_code = request.form.get('postal_code', '').strip()
        country = request.form.get('country', 'India').strip()
        hq_state = request.form.get('hq_state', '').strip()
        default_job_location = request.form.get('default_job_location', '').strip()
        work_model = request.form.get('work_model', '').strip()
        
        # Get form data - Contact
        contact_name = request.form.get('contact_name', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        contact_person_email = request.form.get('contact_person_email', '').strip()
        
        # Get form data - Verification
        registration_id = request.form.get('registration_id', '').strip()
        
        # Get form data - Account
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validate password confirmation
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register_company.html')
        
        # Register company
        success, user, error = AuthService.register_company(
            contact_name=contact_name,
            email=email,
            password=password,
            phone=phone,
            company_name=company_name,
            contact_person_email=contact_person_email,
            company_type=company_type,
            industry=industry,
            street_address=street_address,
            city=city,
            postal_code=postal_code,
            country=country,
            hq_state=hq_state,
            default_job_location=default_job_location,
            work_model=work_model,
            website=website,
            description=description,
            registration_id=registration_id
        )
        
        if success:
            flash('Registration successful! Your company profile is pending admin verification. You can now log in.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash(error, 'danger')
    
    return render_template('auth/register_company.html')


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
@rate_limiter.limit("3 per hour")  # Rate limit password reset requests
def forgot_password():
    """Forgot password - request password reset"""
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        
        if not email:
            flash('Please enter your email address', 'warning')
            return render_template('auth/forgot_password.html')
        
        success, error = AuthService.request_password_reset(email)
        
        if success:
            # Don't reveal if email exists (security)
            flash('If an account exists with that email, a password reset link has been sent.', 'info')
            return redirect(url_for('auth.login'))
        else:
            flash(f'Error: {error}', 'danger')
    
    return render_template('auth/forgot_password.html')


@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    """Reset password using token"""
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        if password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('auth/reset_password.html', token=token)
        
        success, error = AuthService.reset_password(token, password)
        
        if success:
            flash('Password reset successfully! You can now log in.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash(f'Error: {error}', 'danger')
    
    return render_template('auth/reset_password.html', token=token)


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Allow user to change their password (including forced change)"""
    if request.method == 'POST':
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validate current password
        if not current_user.check_password(current_password):
            flash('Current password is incorrect', 'danger')
            return render_template('auth/change_password.html')
        
        # Validate new password match
        if new_password != confirm_password:
            flash('New passwords do not match', 'danger')
            return render_template('auth/change_password.html')
        
        # Validate password strength
        is_valid, error = PasswordValidator.validate_password_strength(new_password)
        if not is_valid:
            flash(error, 'danger')
            return render_template('auth/change_password.html')
        
        # Update password
        from datetime import datetime
        current_user.set_password(new_password)
        current_user.password_changed_at = datetime.utcnow()
        current_user.must_change_password = False
        
        try:
            db.session.commit()
            flash('Password changed successfully!', 'success')
            
            # Redirect based on role
            if current_user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif current_user.role == 'student':
                return redirect(url_for('student.dashboard'))
            elif current_user.role == 'company':
                return redirect(url_for('company.dashboard'))
            else:
                return redirect(url_for('home'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error changing password: {str(e)}', 'danger')
    
    return render_template('auth/change_password.html')
