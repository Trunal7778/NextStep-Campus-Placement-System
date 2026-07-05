"""
Notification Model
System notifications for users
"""
from datetime import datetime
from app.models import db


class Notification(db.Model):
    """
    Notification model for user notifications
    
    Attributes:
        id: Primary key
        user_id: Foreign key to User
        title: Notification title
        message: Notification message
        type: Notification type (info, success, warning, error)
        is_read: Whether notification has been read
        link: Optional link to related resource
        created_at: Timestamp of creation
    """
    
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(
        db.String(50),
        default='info',
        nullable=False
    )  # info, success, warning, error
    is_read = db.Column(db.Boolean, default=False, index=True)
    link = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Relationships
    user = db.relationship('User', backref='notifications')
    
    def __repr__(self):
        return f'<Notification {self.id} for User {self.user_id}>'
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.is_read = True
        db.session.commit()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'message': self.message,
            'type': self.type,
            'is_read': self.is_read,
            'link': self.link,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

