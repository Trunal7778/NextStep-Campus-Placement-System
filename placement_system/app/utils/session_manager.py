"""
Session Manager
Handles session idle timeout and activity tracking
"""
from datetime import datetime, timedelta
from flask import session, current_app
from app.models import db


class SessionManager:
    """Manage user sessions with idle timeout"""
    
    @staticmethod
    def check_idle_timeout(user) -> bool:
        """
        Check if user session has timed out due to inactivity
        
        Args:
            user: Current user object
            
        Returns:
            True if session is still valid, False if timed out
        """
        if not user or not user.is_authenticated:
            return False
        
        idle_timeout = current_app.config.get('SESSION_IDLE_TIMEOUT', timedelta(minutes=30))
        
        if not user.last_activity_at:
            # First time checking - update activity
            user.last_activity_at = datetime.utcnow()
            db.session.commit()
            return True
        
        time_since_activity = datetime.utcnow() - user.last_activity_at
        
        if time_since_activity > idle_timeout:
            # Session timed out
            return False
        
        # Update last activity if more than 1 minute since last update (avoid excessive DB writes)
        if time_since_activity > timedelta(minutes=1):
            user.last_activity_at = datetime.utcnow()
            try:
                db.session.commit()
            except Exception:
                # Don't fail request if activity update fails
                db.session.rollback()
        
        return True
    
    @staticmethod
    def update_activity(user):
        """
        Manually update user's last activity timestamp
        
        Args:
            user: Current user object
        """
        if user and user.is_authenticated:
            user.last_activity_at = datetime.utcnow()
            try:
                db.session.commit()
            except Exception:
                db.session.rollback()
