"""
Security Middleware and Helpers
Implements password validation, account lockout, security headers
"""
import re
from datetime import datetime, timedelta
from functools import wraps
from flask import request, abort, current_app
from flask_talisman import Talisman


class PasswordPolicy:
    """
    Password strength validation policy
    Industry-standard password requirements
    """
    
    # Password requirements
    MIN_LENGTH = 8
    MAX_LENGTH = 128
    REQUIRE_UPPERCASE = True
    REQUIRE_LOWERCASE = True
    REQUIRE_DIGIT = True
    REQUIRE_SPECIAL = True
    SPECIAL_CHARS = r"[!@#$%^&*(),.?\":{}|<>]"
    
    @classmethod
    def validate(cls, password):
        """
        Validate password against security policy
        
        Returns:
            tuple: (is_valid, error_message)
        """
        if not password:
            return False, "Password is required"
        
        if len(password) < cls.MIN_LENGTH:
            return False, f"Password must be at least {cls.MIN_LENGTH} characters long"
        
        if len(password) > cls.MAX_LENGTH:
            return False, f"Password must not exceed {cls.MAX_LENGTH} characters"
        
        if cls.REQUIRE_UPPERCASE and not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        
        if cls.REQUIRE_LOWERCASE and not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        
        if cls.REQUIRE_DIGIT and not re.search(r'\d', password):
            return False, "Password must contain at least one digit"
        
        if cls.REQUIRE_SPECIAL and not re.search(cls.SPECIAL_CHARS, password):
            return False, "Password must contain at least one special character (!@#$%^&*...)"
        
        # Check for common weak passwords
        common_passwords = [
            'password', 'password123', '12345678', 'qwerty', 
            'abc123', 'letmein', 'welcome', 'admin123'
        ]
        if password.lower() in common_passwords:
            return False, "Password is too common and easily guessable"
        
        return True, None


class AccountLockout:
    """
    Account lockout protection against brute force attacks
    """
    
    # Lockout settings
    MAX_FAILED_ATTEMPTS = 5
    LOCKOUT_DURATION = timedelta(minutes=15)
    ATTEMPT_WINDOW = timedelta(minutes=5)
    
    # In-memory storage (use Redis in production)
    _failed_attempts = {}
    _lockouts = {}
    
    @classmethod
    def record_failed_attempt(cls, identifier):
        """
        Record a failed login attempt
        
        Args:
            identifier: User email or IP address
        """
        now = datetime.utcnow()
        
        # Initialize or get existing attempts
        if identifier not in cls._failed_attempts:
            cls._failed_attempts[identifier] = []
        
        # Remove old attempts outside the window
        cls._failed_attempts[identifier] = [
            attempt for attempt in cls._failed_attempts[identifier]
            if now - attempt < cls.ATTEMPT_WINDOW
        ]
        
        # Add new attempt
        cls._failed_attempts[identifier].append(now)
        
        # Check if should lock
        if len(cls._failed_attempts[identifier]) >= cls.MAX_FAILED_ATTEMPTS:
            cls._lockouts[identifier] = now
            current_app.logger.warning(
                f"Account locked due to {cls.MAX_FAILED_ATTEMPTS} failed attempts: {identifier}"
            )
    
    @classmethod
    def is_locked(cls, identifier):
        """
        Check if account/IP is currently locked
        
        Returns:
            tuple: (is_locked, remaining_time_seconds)
        """
        if identifier not in cls._lockouts:
            return False, 0
        
        lockout_time = cls._lockouts[identifier]
        elapsed = datetime.utcnow() - lockout_time
        
        if elapsed >= cls.LOCKOUT_DURATION:
            # Lockout expired
            del cls._lockouts[identifier]
            if identifier in cls._failed_attempts:
                del cls._failed_attempts[identifier]
            return False, 0
        
        remaining = (cls.LOCKOUT_DURATION - elapsed).total_seconds()
        return True, int(remaining)
    
    @classmethod
    def reset(cls, identifier):
        """Reset failed attempts and lockout for identifier"""
        if identifier in cls._failed_attempts:
            del cls._failed_attempts[identifier]
        if identifier in cls._lockouts:
            del cls._lockouts[identifier]


def init_security_headers(app):
    """
    Initialize security headers middleware using Flask-Talisman
    Implements OWASP security best practices
    """
    
    # Content Security Policy
    csp = {
        'default-src': ["'self'"],
        'script-src': ["'self'", "'unsafe-inline'", "cdn.jsdelivr.net", "cdnjs.cloudflare.com"],
        'style-src': ["'self'", "'unsafe-inline'", "cdn.jsdelivr.net", "cdnjs.cloudflare.com", "fonts.googleapis.com"],
        'font-src': ["'self'", "fonts.gstatic.com", "cdnjs.cloudflare.com", "data:"],
        'img-src': ["'self'", "data:", "https:", "ui-avatars.com"],
        'connect-src': ["'self'", "cdn.jsdelivr.net", "cdnjs.cloudflare.com", "fonts.googleapis.com", "fonts.gstatic.com"],
    }
    
    # Initialize Talisman
    if app.config.get('FLASK_ENV') == 'production':
        Talisman(
            app,
            force_https=True,
            strict_transport_security=True,
            strict_transport_security_max_age=31536000,  # 1 year
            content_security_policy=csp,
            content_security_policy_nonce_in=['script-src'],
            feature_policy={
                'geolocation': "'none'",
                'camera': "'none'",
                'microphone': "'none'",
            },
            referrer_policy='strict-origin-when-cross-origin',
            force_file_save=True
        )
    else:
        # Development mode - relaxed security
        Talisman(
            app,
            force_https=False,
            content_security_policy=csp,
            content_security_policy_nonce_in=['script-src']
        )


def require_https(f):
    """
    Decorator to enforce HTTPS on specific routes
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_app.config.get('FLASK_ENV') == 'production':
            if not request.is_secure:
                abort(403, "HTTPS required")
        return f(*args, **kwargs)
    return decorated_function


def check_ip_whitelist(allowed_ips=None):
    """
    Decorator to restrict access to whitelisted IPs
    Useful for admin endpoints
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if allowed_ips:
                client_ip = request.remote_addr
                if client_ip not in allowed_ips:
                    current_app.logger.warning(
                        f"Unauthorized IP access attempt: {client_ip} to {request.path}"
                    )
                    abort(403, "Access denied from your IP address")
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def sanitize_filename(filename):
    """
    Sanitize uploaded filenames to prevent directory traversal
    """
    # Remove path components
    filename = filename.split('/')[-1].split('\\')[-1]
    
    # Remove dangerous characters
    filename = re.sub(r'[^\w\s\-\.]', '', filename)
    
    # Limit length
    if len(filename) > 255:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:250] + ('.' + ext if ext else '')
    
    return filename
