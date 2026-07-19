"""
Flask Application Factory
Creates and configures the Flask application

SECURITY ARCHITECTURE:
- Session-based authentication with Flask-Login
- PBKDF2+SHA256 password hashing with Werkzeug
- Role-Based Access Control (RBAC) with decorators
- Resource ownership verification for data isolation
- Security audit logging for compliance
"""
import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, render_template, redirect, url_for, send_from_directory, abort, current_app, request
from flask_login import LoginManager, current_user, login_required
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_mail import Mail
from flask_migrate import Migrate
from flask_caching import Cache
from werkzeug.utils import safe_join, secure_filename
from app.config import get_config
from app.models import db, User


# Initialize Flask-Login
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

# Initialize CSRF Protection
csrf = CSRFProtect()

# Initialize Rate Limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# Initialize Flask-Mail
mail = Mail()

# Initialize Flask-Migrate for database migrations
migrate = Migrate()

# Initialize Flask-Caching
cache = Cache()

# Export for use in routes
__all__ = ['create_app', 'login_manager', 'csrf', 'limiter', 'mail', 'migrate', 'cache']


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login"""
    return User.query.get(int(user_id))


def setup_logging(app):
    """
    Configure security audit logging
    
    WHY LOGGING:
    - Compliance requirements (audit trail)
    - Incident investigation and forensics
    - Anomaly detection and monitoring
    - Security analytics and reporting
    
    WHAT WE LOG:
    - Authentication events (login/logout)
    - Authorization failures (403 Forbidden)
    - Resource access attempts
    - Security decorator decisions
    """
    if os.environ.get('VERCEL') == '1':
        # Log to stdout on Vercel
        logging.basicConfig(level=logging.WARNING)
        security_logger = logging.getLogger('security')
        security_logger.setLevel(logging.INFO)
        if not security_logger.handlers:
            stream_handler = logging.StreamHandler()
            stream_handler.setFormatter(logging.Formatter('[SECURITY] %(levelname)s | %(message)s'))
            security_logger.addHandler(stream_handler)
        return

    # Create logs directory
    log_dir = os.path.join(os.path.dirname(app.instance_path), 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    # Security audit log (separate from application logs)
    security_log_file = os.path.join(log_dir, 'security_audit.log')
    security_handler = RotatingFileHandler(
        security_log_file,
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    security_handler.setLevel(logging.INFO)
    security_formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    security_handler.setFormatter(security_formatter)
    
    # Create security logger
    security_logger = logging.getLogger('security')
    security_logger.setLevel(logging.INFO)
    security_logger.addHandler(security_handler)
    
    # Application log (general errors and info)
    if not app.debug:
        app_log_file = os.path.join(log_dir, 'app.log')
        app_handler = RotatingFileHandler(
            app_log_file,
            maxBytes=10485760,
            backupCount=10
        )
        app_handler.setLevel(logging.WARNING)
        app_formatter = logging.Formatter(
            '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
        )
        app_handler.setFormatter(app_formatter)
        app.logger.addHandler(app_handler)
        app.logger.setLevel(logging.WARNING)


def create_app(config_name=None):
    """
    Application factory function
    
    Args:
        config_name: Configuration name (development, production, testing)
        
    Returns:
        Configured Flask application instance
    """
    # Create Flask app
    extra_kwargs = {}
    if os.environ.get('VERCEL') == '1':
        extra_kwargs['instance_path'] = os.path.abspath('/tmp')
        
    app = Flask(
        __name__,
        template_folder='../templates',
        static_folder='../static',
        **extra_kwargs
    )
    
    # Load configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    config_class = get_config()
    app.config.from_object(config_class)
    
    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Setup security logging
    setup_logging(app)
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    
    # Initialize production-grade rate limiter
    from app.utils.rate_limiter import rate_limiter
    rate_limiter.init_app(app)
    
    # Initialize security headers
    from app.utils.security import init_security_headers
    init_security_headers(app)
    
    # Initialize Sentry (error tracking) if configured
    if app.config.get('SENTRY_DSN'):
        import sentry_sdk
        from sentry_sdk.integrations.flask import FlaskIntegration
        
        sentry_sdk.init(
            dsn=app.config['SENTRY_DSN'],
            integrations=[FlaskIntegration()],
            traces_sample_rate=1.0,
            environment=app.config.get('FLASK_ENV', 'development')
        )
    
    # Create database tables
    with app.app_context():
        db.create_all()
        seed_data(app)
    
    # Register blueprints
    register_blueprints(app)
    
    # Register before_request handlers (session timeout, CSRF, etc.)
    register_before_request_handlers(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register context processors
    register_context_processors(app)
    
    # Register main routes
    register_main_routes(app)
    
    return app


def register_blueprints(app):
    """Register Flask blueprints"""
    from app.auth import auth_bp
    from app.admin import admin_bp
    from app.student import student_bp
    from app.company import company_bp
    from app.routes.search import search_bp
    from app.routes.monitoring import monitoring_bp
    from app.routes.notifications import notification_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(company_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(monitoring_bp)
    app.register_blueprint(notification_bp)


def register_before_request_handlers(app):
    """Register before_request handlers for session timeout and security"""
    
    @app.before_request
    def check_session_timeout():
        """Check for idle session timeout"""
        from flask_login import current_user
        from flask import session, redirect, url_for, flash
        from app.utils.session_manager import SessionManager
        
        # Skip for public endpoints
        if request.endpoint in ['auth.login', 'auth.register_student', 'auth.register_company', 'static']:
            return None
        
        if current_user.is_authenticated:
            # Check idle timeout
            if not SessionManager.check_idle_timeout(current_user):
                from flask_login import logout_user
                logout_user()
                flash('Your session has expired due to inactivity. Please login again.', 'warning')
                return redirect(url_for('auth.login'))
            
            # Check if password change is required
            if hasattr(current_user, 'must_change_password') and current_user.must_change_password:
                if request.endpoint not in ['auth.change_password', 'auth.logout']:
                    flash('You must change your password before continuing.', 'warning')
                    return redirect(url_for('auth.change_password'))
        
        return None


def register_error_handlers(app):
    """Register error handlers"""
    
    @app.errorhandler(403)
    def forbidden(error):
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500


def register_context_processors(app):
    """Register context processors for templates"""
    
    @app.context_processor
    def inject_globals():
        from flask_wtf.csrf import generate_csrf
        return {
            'app_name': app.config.get('APP_NAME', 'Placement System'),
            'app_version': app.config.get('APP_VERSION', '2.0.0'),
            'csrf_token': generate_csrf
        }


def register_main_routes(app):
    """Register main application routes"""
    
    @app.route('/')
    def home():
        """Home/landing page"""
        if current_user.is_authenticated:
            # Redirect to appropriate dashboard
            if current_user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif current_user.role == 'student':
                return redirect(url_for('student.dashboard'))
            elif current_user.role == 'company':
                return redirect(url_for('company.dashboard'))
        
        # Show landing page with statistics
        from app.models import StudentProfile, CompanyProfile, Job
        
        stats = {
            'students': StudentProfile.query.count(),
            'companies': CompanyProfile.query.count(),
            'jobs': Job.query.count()
        }
        
        return render_template('landing.html', stats=stats)

    @app.route('/about')
    def about():
        """Public About page"""
        return render_template('about.html')

    @app.route('/tutorial')
    def tutorial():
        """Public tutorial page for first-time students and recruiters"""
        is_onboarding = request.args.get('onboarding') == '1'
        show_skip = bool(
            current_user.is_authenticated and
            (is_onboarding or not getattr(current_user, 'tutorial_seen_at', None))
        )
        return render_template('tutorial.html', show_skip=show_skip)

    @app.route('/contact', methods=['GET', 'POST'])
    def contact():
        """Public Contact page - saves messages to database"""
        from flask import request, flash
        from app.models import ContactMessage, db
        
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            message = request.form.get('message', '').strip()
            
            if not name or not email or not message:
                flash('Please fill in all fields.', 'warning')
                return render_template('contact.html')
            
            try:
                # Create and save the contact message
                contact_msg = ContactMessage(
                    name=name,
                    email=email,
                    message=message,
                    status='unread'
                )
                db.session.add(contact_msg)
                db.session.commit()
                flash('Thanks! Your message has been received. We will get back to you soon.', 'success')
            except Exception as e:
                db.session.rollback()
                flash('Error saving your message. Please try again.', 'danger')
        
        return render_template('contact.html')
    
    @app.route('/applications/<int:application_id>/resume')
    @login_required
    def download_resume(application_id):
        """Serve a student's resume for a specific application with strict access control"""
        from app.models import Application

        application = Application.query.get_or_404(application_id)

        # Enforce role and ownership checks: only admin or approved company owning the job
        if current_user.role == 'admin':
            pass
        elif current_user.role == 'company':
            company_profile = getattr(current_user, 'company_profile', None)
            if not company_profile or not company_profile.is_approved():
                abort(403)
            if application.job.company_id != company_profile.id:
                abort(403)
        else:
            abort(403)

        resume_filename = getattr(application.student_profile, 'resume_filename', None)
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
            as_attachment=force_download  # inline by default; download when explicitly requested
        )

    @app.route('/my-resume/<filename>')
    @login_required
    def download_my_resume(filename):
        """Allow student to download their own resume"""
        from app.models import StudentProfile
        
        # Only students can download their own resume
        if current_user.role != 'student':
            abort(403)
        
        student_profile = StudentProfile.query.filter_by(user_id=current_user.id).first_or_404()
        
        # Ensure user is downloading their own resume
        if student_profile.resume_filename != filename:
            abort(403)
        
        safe_name = secure_filename(filename)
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


def seed_data(app):
    """
    Seed initial data (admin user and sample data)
    Idempotent - safe to run multiple times
    """
    from app.models import User
    
    # Create admin if doesn't exist
    admin_email = app.config.get('ADMIN_EMAIL', 'admin@university.edu')
    if not User.query.filter_by(email=admin_email).first():
        from datetime import datetime
        admin = User(
            name='Placement Officer',
            email=admin_email,
            role='admin',
            approved=True,
            is_active=True,
            must_change_password=app.config.get('FORCE_PASSWORD_CHANGE', True),
            last_activity_at=datetime.utcnow()
        )
        admin.set_password(app.config.get('ADMIN_PASSWORD', 'admin123'))
        db.session.add(admin)
        db.session.commit()
        
        print(f"[SEED] Created admin user: {admin_email}")
        if admin.must_change_password:
            print(f"[SEED] Admin must change password on first login")
