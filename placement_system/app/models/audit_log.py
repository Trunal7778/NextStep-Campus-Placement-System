"""
Audit Log Model
Security audit trail for admin actions
"""
from datetime import datetime
from app.models import db


class AuditLog(db.Model):
    """
    Audit log model for tracking security events
    
    Attributes:
        id: Primary key
        user_id: Foreign key to User (who performed action)
        action: Action performed (e.g., 'LOGIN', 'APPROVE_USER', 'BLOCK_USER')
        resource_type: Type of resource affected (e.g., 'user', 'job', 'application')
        resource_id: ID of resource affected
        details: Additional details about the action
        ip_address: IP address of requester
        user_agent: User agent string
        created_at: Timestamp of action
    """
    
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True, index=True)
    action = db.Column(db.String(100), nullable=False, index=True)
    resource_type = db.Column(db.String(50))
    resource_id = db.Column(db.Integer)
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    user = db.relationship('User', backref='audit_logs')
    
    def __repr__(self):
        return f'<AuditLog {self.action} by User {self.user_id}>'
    
    @staticmethod
    def log_action(
        user_id=None,
        action=None,
        resource_type=None,
        resource_id=None,
        details=None,
        ip_address=None,
        user_agent=None
    ):
        """
        Create an audit log entry
        
        Args:
            user_id: User who performed action
            action: Action name
            resource_type: Type of resource
            resource_id: ID of resource
            details: Additional details
            ip_address: IP address
            user_agent: User agent string
        """
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            ip_address=ip_address,
            user_agent=user_agent
        )
        db.session.add(log)
        db.session.commit()
        return log
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action': self.action,
            'resource_type': self.resource_type,
            'resource_id': self.resource_id,
            'details': self.details,
            'ip_address': self.ip_address,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

