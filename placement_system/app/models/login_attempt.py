"""
Login Attempt Tracking Model
Tracks failed login attempts for account lockout functionality
"""
from datetime import datetime, timedelta
from app.models import db
from flask import current_app


class LoginAttempt(db.Model):
    """Track login attempts for account lockout"""
    
    __tablename__ = 'login_attempt'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), nullable=False, index=True)
    ip_address = db.Column(db.String(50))
    attempted_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    success = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<LoginAttempt {self.email} at {self.attempted_at}>'
    
    @staticmethod
    def record_attempt(email: str, ip_address: str, success: bool):
        """Record a login attempt"""
        attempt = LoginAttempt(
            email=email.lower(),
            ip_address=ip_address,
            success=success
        )
        db.session.add(attempt)
        db.session.commit()
    
    @staticmethod
    def get_recent_failed_attempts(email: str, since: datetime = None) -> int:
        """Get count of recent failed attempts"""
        if since is None:
            # Default: check last hour
            reset_after = current_app.config.get('RESET_ATTEMPTS_AFTER', timedelta(hours=1))
            since = datetime.utcnow() - reset_after
        
        return LoginAttempt.query.filter(
            LoginAttempt.email == email.lower(),
            LoginAttempt.success == False,
            LoginAttempt.attempted_at >= since
        ).count()
    
    @staticmethod
    def is_account_locked(email: str) -> tuple:
        """
        Check if account is locked due to too many failed attempts
        
        Returns:
            Tuple of (is_locked, minutes_remaining)
        """
        max_attempts = current_app.config.get('MAX_LOGIN_ATTEMPTS', 5)
        lockout_duration = current_app.config.get('LOCKOUT_DURATION', timedelta(minutes=15))
        
        # Get the timestamp of the Nth failed attempt (where N = max_attempts)
        failed_attempts = LoginAttempt.query.filter(
            LoginAttempt.email == email.lower(),
            LoginAttempt.success == False
        ).order_by(LoginAttempt.attempted_at.desc()).limit(max_attempts).all()
        
        if len(failed_attempts) < max_attempts:
            return False, 0
        
        # Check if the oldest of the recent attempts is within lockout period
        oldest_attempt = failed_attempts[-1]
        time_since = datetime.utcnow() - oldest_attempt.attempted_at
        
        if time_since < lockout_duration:
            minutes_remaining = int((lockout_duration - time_since).total_seconds() / 60)
            return True, minutes_remaining
        
        return False, 0
    
    @staticmethod
    def clear_attempts(email: str):
        """Clear all failed attempts for user (after successful login)"""
        LoginAttempt.query.filter(
            LoginAttempt.email == email.lower(),
            LoginAttempt.success == False
        ).delete()
        db.session.commit()
    
    @staticmethod
    def cleanup_old_attempts(days: int = 30):
        """Clean up old login attempts (for maintenance)"""
        cutoff = datetime.utcnow() - timedelta(days=days)
        LoginAttempt.query.filter(
            LoginAttempt.attempted_at < cutoff
        ).delete()
        db.session.commit()
