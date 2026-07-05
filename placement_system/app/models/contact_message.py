from datetime import datetime, timedelta
from app.models import db


class ContactMessage(db.Model):
    """Store messages submitted through the Contact Us page"""
    __tablename__ = 'faq_info'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False, index=True)
    email = db.Column(db.String(255), nullable=False, index=True)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), default='unread', nullable=False)  # unread, read, replied, archived
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    replied_at = db.Column(db.DateTime)
    admin_notes = db.Column(db.Text)  # For admin to add notes/replies
    deleted_at = db.Column(db.DateTime, index=True)

    def __repr__(self):
        return f'<ContactMessage {self.name} - {self.created_at.strftime("%Y-%m-%d %H:%M")}>'

    def mark_as_read(self):
        """Mark message as read"""
        self.status = 'read'
        db.session.commit()

    def mark_as_replied(self, notes=''):
        """Mark message as replied with optional notes"""
        self.status = 'replied'
        self.replied_at = datetime.utcnow()
        if notes:
            self.admin_notes = notes
        db.session.commit()

    def mark_as_archived(self):
        """Archive the message"""
        self.status = 'archived'
        db.session.commit()

    def mark_as_deleted(self):
        """Soft delete the message (moves to recycle bin)"""
        self.status = 'deleted'
        self.deleted_at = datetime.utcnow()
        db.session.commit()

    def unarchive(self):
        """Restore an archived message back to read state"""
        self.status = 'read'
        db.session.commit()

    def restore_from_recycle(self):
        """Restore a deleted message back to read state"""
        self.status = 'read'
        self.deleted_at = None
        db.session.commit()

    @staticmethod
    def get_unread_count():
        """Get count of unread messages"""
        return ContactMessage.query.filter_by(status='unread').count()

    @staticmethod
    def get_all_by_status(status='unread'):
        """Get all messages by status, ordered by newest first"""
        return ContactMessage.query.filter_by(status=status).order_by(
            ContactMessage.created_at.desc()
        ).all()

    @staticmethod
    def get_all_messages(limit=None):
        """Get all messages ordered by newest first"""
        query = ContactMessage.query.order_by(ContactMessage.created_at.desc())
        if limit:
            return query.limit(limit).all()
        return query.all()

    @staticmethod
    def purge_expired(days=30):
        """Permanently delete messages in recycle bin older than N days"""
        cutoff = datetime.utcnow() - timedelta(days=days)
        expired = ContactMessage.query.filter(
            ContactMessage.status == 'deleted',
            ContactMessage.deleted_at != None,  # noqa: E711
            ContactMessage.deleted_at < cutoff
        ).all()
        if not expired:
            return 0
        count = len(expired)
        for msg in expired:
            db.session.delete(msg)
        db.session.commit()
        return count
