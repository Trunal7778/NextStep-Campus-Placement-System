"""
Application Configuration Module
Provides environment-based configuration for Flask application
"""
import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class with common settings"""
    
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Database
    # Use instance folder for SQLite database (or /tmp on Vercel)
    if os.environ.get('VERCEL') == '1':
        _INSTANCE_FOLDER = '/tmp'
        SQLALCHEMY_DATABASE_URI = os.environ.get(
            'DATABASE_URL', 
            'sqlite:////tmp/placement.db'
        )
    else:
        _INSTANCE_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance')
        SQLALCHEMY_DATABASE_URI = os.environ.get(
            'DATABASE_URL', 
            f'sqlite:///{os.path.join(_INSTANCE_FOLDER, "placement.db")}'
        )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }
    
    # File Upload
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', 5 * 1024 * 1024))  # 5MB default
    # Get the root project directory (two levels up from app/config.py: app -> placement_system)
    _PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    if os.environ.get('VERCEL') == '1':
        UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or '/tmp/resumes'
    else:
        UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or os.path.join(_PROJECT_ROOT, 'instance', 'resumes')
    # Allow common resume formats
    ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}
    
    # Session - Production-grade security
    PERMANENT_SESSION_LIFETIME = timedelta(hours=12)  # Reduced from 24 to 12 hours
    SESSION_IDLE_TIMEOUT = timedelta(minutes=30)  # Auto-logout after 30 min inactivity
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = os.environ.get('FLASK_ENV') == 'production'
    SESSION_REFRESH_EACH_REQUEST = False  # Only refresh on activity
    
    # Flask-Login
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = os.environ.get('FLASK_ENV') == 'production'
    
    # Application
    APP_NAME = 'College Placement Management System'
    APP_VERSION = '2.0.0'
    
    # Pagination
    ITEMS_PER_PAGE = int(os.environ.get('ITEMS_PER_PAGE', 20))
    
    # Admin Email (for default admin creation)
    ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@university.edu')
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')
    FORCE_PASSWORD_CHANGE = True  # Force admin to change password on first login
    
    # Password Security Policy
    PASSWORD_MIN_LENGTH = 8
    PASSWORD_REQUIRE_UPPERCASE = True
    PASSWORD_REQUIRE_LOWERCASE = True
    PASSWORD_REQUIRE_DIGIT = True
    PASSWORD_REQUIRE_SPECIAL = True
    PASSWORD_SPECIAL_CHARS = '!@#$%^&*()_+-=[]{}|;:,.<>?'
    
    # Account Lockout Policy
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION = timedelta(minutes=15)  # Lock account for 15 minutes after max attempts
    RESET_ATTEMPTS_AFTER = timedelta(hours=1)  # Reset counter after 1 hour
    
    # Server Configuration
    HOST = os.environ.get('HOST', '127.0.0.1')
    PORT = int(os.environ.get('PORT', 5000))
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() in ('true', '1', 'yes')
    
    # Email Configuration (for password reset)
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ('true', '1', 'yes')
    MAIL_USE_SSL = os.environ.get('MAIL_USE_SSL', 'false').lower() in ('true', '1', 'yes')
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@campusplacements.com')
    
    # Password Reset
    PASSWORD_RESET_EXPIRY = timedelta(hours=1)  # Token expires in 1 hour
    
    # Redis Cache Configuration
    REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    CACHE_TYPE = 'RedisCache' if REDIS_URL else 'SimpleCache'
    CACHE_REDIS_URL = REDIS_URL
    CACHE_DEFAULT_TIMEOUT = 300  # 5 minutes
    
    # Celery Configuration (Background Tasks)
    CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', REDIS_URL)
    CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', REDIS_URL)
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_RESULT_SERIALIZER = 'json'
    CELERY_ACCEPT_CONTENT = ['json']
    CELERY_TIMEZONE = 'UTC'
    CELERY_ENABLE_UTC = True
    
    # Monitoring (Sentry for error tracking)
    SENTRY_DSN = os.environ.get('SENTRY_DSN')
    
    # psutil for system metrics
    ENABLE_METRICS = os.environ.get('ENABLE_METRICS', 'true').lower() in ('true', '1', 'yes')


class DevelopmentConfig(Config):
    """Development environment configuration"""
    DEBUG = True
    TESTING = False
    
    # Development-specific settings
    SEND_FILE_MAX_AGE_DEFAULT = 0


class ProductionConfig(Config):
    """Production environment configuration"""
    DEBUG = False
    TESTING = False
    
    # Production security settings
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True
    
    # Stricter secret key requirement
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        if os.environ.get('VERCEL') == '1':
            # Use a default secret key for Vercel startup if the user has not set it yet
            SECRET_KEY = 'vercel-default-secret-key-please-change-in-settings'
        else:
            raise ValueError("SECRET_KEY environment variable must be set in production")


class TestingConfig(Config):
    """Testing environment configuration"""
    TESTING = True
    DEBUG = True
    
    # Use in-memory database for tests
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    
    # Disable CSRF for testing
    WTF_CSRF_ENABLED = False


# Configuration dictionary
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config():
    """Get configuration based on FLASK_ENV environment variable"""
    env = os.environ.get('FLASK_ENV', 'development')
    return config_by_name.get(env, DevelopmentConfig)
