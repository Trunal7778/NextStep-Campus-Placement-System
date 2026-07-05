"""
User Model
Represents authenticated users in the system (Admin, Student, Company)
"""
from datetime import datetime
from flask_login import UserMixin
from sqlalchemy.orm import validates
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import db


class User(db.Model, UserMixin):
    """
    User model for authentication and authorization
    
    Attributes:
        id: Primary key
        name: Full name of user
        email: Unique email address (used for login)
        password_hash: Hashed password
        role: User role (admin, student, company)
        approved: Whether user is approved by admin
        is_active: Whether user account is active/blocked
        created_at: Timestamp of account creation
        
    Relationships:
        student_profile: One-to-one with StudentProfile (for students)
        company_profile: One-to-one with CompanyProfile (for companies)
    """
    
    __tablename__ = 'user'
    
    # Columns
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, index=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(
        db.String(20), 
        nullable=False, 
        index=True
    )  # admin | student | company
    approved = db.Column(db.Boolean, default=False, index=True)
    is_active = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Password Reset Fields
    reset_token = db.Column(db.String(100), nullable=True, index=True)
    reset_token_expiry = db.Column(db.DateTime, nullable=True)
    
    # Password Change Tracking
    password_changed_at = db.Column(db.DateTime, nullable=True)
    must_change_password = db.Column(db.Boolean, default=False)
    
    # Session Tracking for idle timeout
    last_activity_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Onboarding Tracking
    tutorial_seen_at = db.Column(db.DateTime, nullable=True, index=True)
    
    # Relationships
    student_profile = db.relationship(
        'StudentProfile',
        backref='user',
        uselist=False,
        cascade='all, delete-orphan',
        lazy=True
    )
    
    company_profile = db.relationship(
        'CompanyProfile',
        backref='user',
        uselist=False,
        cascade='all, delete-orphan',
        lazy=True
    )
    
    def __repr__(self):
        return f'<User {self.email} ({self.role})>'
    
    def set_password(self, password: str) -> None:
        """
        Hash and set user password
        
        Args:
            password: Plain text password
        """
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        """
        Verify password against stored hash
        
        Args:
            password: Plain text password to verify
            
        Returns:
            True if password matches, False otherwise
        """
        return check_password_hash(self.password_hash, password)
    
    def has_role(self, role: str) -> bool:
        """
        Check if user has specific role
        
        Args:
            role: Role name to check
            
        Returns:
            True if user has the role
        """
        return self.role == role
    
    @validates('email')
    def normalize_email(self, key, address: str) -> str:  # type: ignore[override]
        """Force all stored emails to lowercase/trimmed for consistency."""
        return address.strip().lower() if address else address

    def is_approved_and_active(self) -> bool:
        """
        Check if user is both approved and active
        
        Returns:
            True if user can access the system
        """
        return self.approved and self.is_active
    
    def to_dict(self):
        """Convert user to dictionary representation"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'approved': self.approved,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'tutorial_seen_at': self.tutorial_seen_at.isoformat() if self.tutorial_seen_at else None
        }
