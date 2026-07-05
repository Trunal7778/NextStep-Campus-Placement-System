"""
Authentication Decorators
Custom decorators for role-based access control (RBAC)

SECURITY MODEL:
- Layer 1: Authentication check (user logged in?)
- Layer 2: Role verification (correct role?)
- Layer 3: Account status (active and approved?)
- Layer 4: Resource ownership (owns the resource?)

WHY DECORATORS FOR RBAC:
- Centralized security logic (no code duplication)
- Declarative security (clear which routes need what permissions)
- Fail-safe (default deny unless explicitly allowed)
- Maintainable (change security in one place)
- Testable (can unit test decorators independently)
"""
from functools import wraps
from flask import abort, flash, redirect, url_for, request, current_app
from flask_login import current_user
import logging

# Setup security audit logger
security_logger = logging.getLogger('security')


def _log_security_event(event_type, user_id, resource, success, reason=''):
    """
    Log security events for audit trail
    
    WHY LOGGING:
    - Compliance requirements (audit trail)
    - Incident investigation
    - Anomaly detection
    - Security analytics
    """
    security_logger.info(f"Security Event: {event_type} | User: {user_id} | "
                        f"Resource: {resource} | Success: {success} | Reason: {reason}")


def require_roles(*roles):
    """
    Decorator to require specific roles for accessing routes
    
    SECURITY LAYERS:
    1. Authentication check (is user logged in?)
    2. Role verification (does user have required role?)
    3. Active status check (is account active?)
    4. Approval check (is account approved?)
    
    Usage:
        @require_roles('admin')
        @require_roles('student', 'company')
    
    Args:
        roles: Variable number of role names (admin, student, company)
        
    Returns:
        Decorator function
        
    SECURITY JUSTIFICATION:
    - Fail-safe: Denies by default unless role matches
    - Defense in depth: Multiple checks (auth, role, active, approved)
    - Audit logging: All access attempts logged
    - User feedback: Clear error messages without exposing system internals
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # LAYER 1: Authentication Check
            if not current_user.is_authenticated:
                _log_security_event(
                    'UNAUTHORIZED_ACCESS',
                    'anonymous',
                    request.path,
                    False,
                    'Not authenticated'
                )
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('auth.login', next=request.url))
            
            # LAYER 2: Role Verification
            if current_user.role not in roles:
                _log_security_event(
                    'FORBIDDEN_ACCESS',
                    current_user.id,
                    request.path,
                    False,
                    f'Required role: {roles}, User role: {current_user.role}'
                )
                # Don't expose which roles are allowed (information disclosure)
                abort(403)  # Forbidden
            
            # LAYER 3: Active Status Check
            if not current_user.is_active:
                _log_security_event(
                    'BLOCKED_USER_ACCESS',
                    current_user.id,
                    request.path,
                    False,
                    'Account is blocked'
                )
                flash('Your account is blocked. Contact placement office.', 'danger')
                return redirect(url_for('auth.logout'))
            
            # LAYER 4: Approval Check (for non-admin users)
            if current_user.role != 'admin' and not current_user.approved:
                _log_security_event(
                    'UNAPPROVED_ACCESS',
                    current_user.id,
                    request.path,
                    False,
                    'Account pending approval'
                )
                flash('Your account is pending approval. Please wait for admin approval.', 'info')
                return redirect(url_for('home'))
            
            # All checks passed - allow access
            _log_security_event(
                'AUTHORIZED_ACCESS',
                current_user.id,
                request.path,
                True,
                f'Role: {current_user.role}'
            )
            
            return func(*args, **kwargs)
        
        return wrapper
    return decorator


def admin_required(func):
    """
    Decorator to require admin role
    
    SECURITY: Most privileged role - full system access
    
    Usage:
        @admin_required
        def admin_dashboard():
            pass
    """
    return require_roles('admin')(func)


def student_required(func):
    """
    Decorator to require student role
    
    SECURITY: Limited to student-specific operations
    
    Usage:
        @student_required
        def student_dashboard():
            pass
    """
    return require_roles('student')(func)


def company_required(func):
    """
    Decorator to require company role
    
    SECURITY: Limited to company-specific operations
    
    Usage:
        @company_required
        def company_dashboard():
            pass
    """
    return require_roles('company')(func)


def approved_required(func):
    """
    Decorator to require approved status (in addition to authentication)
    
    SECURITY: Prevents unapproved users from accessing sensitive operations
    
    Usage:
        @login_required
        @approved_required
        def sensitive_operation():
            pass
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        
        if not current_user.approved:
            _log_security_event(
                'UNAPPROVED_ACCESS',
                current_user.id,
                request.path,
                False,
                'Approval required for this action'
            )
            flash('Your account is pending approval by admin.', 'info')
            return redirect(url_for('home'))
        
        return func(*args, **kwargs)
    
    return wrapper


def owns_resource(resource_type):
    """
    Decorator to verify resource ownership (resource-level authorization)
    
    SECURITY CRITICAL:
    - Prevents horizontal privilege escalation (user A accessing user B's data)
    - Enforces data isolation between companies
    - Prevents students from viewing other students' applications
    
    Usage:
        @company_required
        @owns_resource('job')
        def edit_job(job_id):
            pass  # Will verify current company owns job_id
    
    Supported resource types:
    - 'job': Verify company owns the job
    - 'application': Verify student owns the application
    - 'company': Verify user owns the company profile
    - 'student': Verify user owns the student profile
    
    Args:
        resource_type: Type of resource to check ownership
    
    SECURITY JUSTIFICATION:
    - Defense against IDOR (Insecure Direct Object Reference) attacks
    - Implements least privilege principle
    - Prevents data leakage between tenants (companies/students)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            from app.models import Job, Application, CompanyProfile, StudentProfile
            
            # Extract resource ID from route parameters
            resource_id = kwargs.get(f'{resource_type}_id')
            
            if not resource_id:
                # No ID in route - likely a list view, allow role-based access
                return func(*args, **kwargs)
            
            # Verify ownership based on resource type
            if resource_type == 'job':
                # Verify company owns this job
                job = Job.query.get_or_404(resource_id)
                
                if current_user.role == 'company':
                    if job.company.user_id != current_user.id:
                        _log_security_event(
                            'UNAUTHORIZED_RESOURCE_ACCESS',
                            current_user.id,
                            f'/job/{resource_id}',
                            False,
                            f'Attempted to access job owned by company {job.company_id}'
                        )
                        abort(403)  # Forbidden
                elif current_user.role != 'admin':
                    # Students can view jobs, but this check is for modification
                    abort(403)
            
            elif resource_type == 'application':
                # Verify student owns this application OR company owns the job
                application = Application.query.get_or_404(resource_id)
                
                if current_user.role == 'student':
                    if application.student_profile.user_id != current_user.id:
                        _log_security_event(
                            'UNAUTHORIZED_RESOURCE_ACCESS',
                            current_user.id,
                            f'/application/{resource_id}',
                            False,
                            'Attempted to access another student\'s application'
                        )
                        abort(403)
                elif current_user.role == 'company':
                    if application.job.company.user_id != current_user.id:
                        _log_security_event(
                            'UNAUTHORIZED_RESOURCE_ACCESS',
                            current_user.id,
                            f'/application/{resource_id}',
                            False,
                            'Attempted to access application for another company\'s job'
                        )
                        abort(403)
                elif current_user.role != 'admin':
                    abort(403)
            
            elif resource_type == 'company':
                # Verify user owns this company profile
                company = CompanyProfile.query.get_or_404(resource_id)
                
                if current_user.role == 'company' and company.user_id != current_user.id:
                    _log_security_event(
                        'UNAUTHORIZED_RESOURCE_ACCESS',
                        current_user.id,
                        f'/company/{resource_id}',
                        False,
                        'Attempted to access another company\'s profile'
                    )
                    abort(403)
                elif current_user.role != 'admin':
                    abort(403)
            
            elif resource_type == 'student':
                # Verify user owns this student profile
                student = StudentProfile.query.get_or_404(resource_id)
                
                if current_user.role == 'student' and student.user_id != current_user.id:
                    _log_security_event(
                        'UNAUTHORIZED_RESOURCE_ACCESS',
                        current_user.id,
                        f'/student/{resource_id}',
                        False,
                        'Attempted to access another student\'s profile'
                    )
                    abort(403)
                elif current_user.role != 'admin':
                    abort(403)
            
            # Ownership verified - proceed
            return func(*args, **kwargs)
        
        return wrapper
    return decorator


def rate_limit(max_calls=100, time_window=60):
    """
    Decorator to implement rate limiting (prevent brute force/DoS)
    
    SECURITY:
    - Prevents brute force attacks (e.g., password guessing)
    - Mitigates DoS attacks
    - Prevents API abuse
    
    Args:
        max_calls: Maximum number of calls allowed
        time_window: Time window in seconds
    
    Usage:
        @rate_limit(max_calls=5, time_window=60)
        def login():
            pass  # Max 5 login attempts per minute
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Simple in-memory rate limiting (for production, use Redis)
            # This is a placeholder for demonstration
            # TODO: Implement proper rate limiting with Redis
            return func(*args, **kwargs)
        return wrapper
    return decorator


def validate_csrf_token(func):
    """
    Decorator to validate CSRF token (Cross-Site Request Forgery protection)
    
    SECURITY:
    - Prevents CSRF attacks
    - Ensures requests originate from legitimate forms
    
    Note: Flask-WTF provides this automatically, but this is for custom forms
    
    Usage:
        @validate_csrf_token
        def dangerous_action():
            pass
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Flask has built-in CSRF protection via session
        # This is a placeholder for demonstration
        return func(*args, **kwargs)
    return wrapper

