"""
Authentication Service
Handles user authentication, registration, and authorization logic
"""
import secrets
from datetime import datetime, timedelta
from typing import Optional, Tuple
from sqlalchemy import func
from flask import request
from app.models import db, User, StudentProfile, CompanyProfile, LoginAttempt
from app.utils.validators import validate_email, validate_password
from app.utils.password_validator import PasswordValidator
from app.config import Config


class AuthService:
    """Service class for authentication operations"""
    
    @staticmethod
    def authenticate_user(email: str, password: str) -> Tuple[bool, Optional[User], Optional[str]]:
        """
        Authenticate user with email and password
        
        Args:
            email: User email
            password: Plain text password
            
        Returns:
            Tuple of (success, user_object, error_message)
        """
        if not email or not password:
            return False, None, "Email and password are required"
        
        email_lower = email.lower().strip()
        ip_address = request.remote_addr if request else None
        
        # Check if account is locked
        is_locked, minutes_remaining = LoginAttempt.is_account_locked(email_lower)
        if is_locked:
            return False, None, f"Account locked due to too many failed login attempts. Try again in {minutes_remaining} minutes."
        
        # Find user by email (case-insensitive)
        user = User.query.filter(func.lower(User.email) == email_lower).first()
        
        if not user:
            # Record failed attempt
            LoginAttempt.record_attempt(email_lower, ip_address, success=False)
            return False, None, "Invalid credentials"
        
        # Verify password
        if not user.check_password(password):
            # Record failed attempt
            LoginAttempt.record_attempt(email_lower, ip_address, success=False)
            # Check if this was the last allowed attempt
            is_locked, minutes = LoginAttempt.is_account_locked(email_lower)
            if is_locked:
                return False, None, f"Too many failed login attempts. Account locked for {minutes} minutes."
            return False, None, "Invalid credentials"
        
        # Check if user is active
        if not user.is_active:
            return False, None, "Account is blocked. Contact placement office."
        
        # Successful login - record it and clear failed attempts
        LoginAttempt.record_attempt(email_lower, ip_address, success=True)
        LoginAttempt.clear_attempts(email_lower)
        
        # Update last activity
        user.last_activity_at = datetime.utcnow()
        db.session.commit()
        
        return True, user, None
    
    @staticmethod
    def register_student(
        name: str,
        email: str,
        password: str,
        phone: str
    ) -> Tuple[bool, Optional[User], Optional[str]]:
        """
        Register a new student user
        
        Args:
            name: Student full name
            email: Student email
            password: Plain text password
            phone: Student phone number
            
        Returns:
            Tuple of (success, user_object, error_message)
        """
        # Validate inputs
        is_valid, error = validate_email(email)
        if not is_valid:
            return False, None, error
        
        # Use production-grade password validator
        is_valid, error = PasswordValidator.validate_password_strength(password)
        if not is_valid:
            return False, None, error
        
        # Validate phone
        if not phone or len(phone.strip()) < 10:
            return False, None, "Valid phone number required"
        
        # Check if email already exists
        email_lower = email.lower().strip()
        if User.query.filter_by(email=email_lower).first():
            return False, None, "Email already registered"
        
        try:
            # Create user
            user = User(
                name=name.strip(),
                email=email_lower,
                role='student',
                approved=True,  # Auto-approved for immediate access
                is_active=True
            )
            user.set_password(password)
            
            # Create student profile
            profile = StudentProfile(
                phone=phone.strip(),
                # Defaults allow minimal registration; students update real values in profile later
                university='',
                degree='',
                branch='',
                year=1,
                cgpa=0.0,
                graduation_year=datetime.now().year + 3,
                percentage_10th=0.0,
                board_10th='',
                year_10th=datetime.now().year - 6,
                percentage_12th=0.0,
                board_12th='',
                year_12th=datetime.now().year - 4,
                work_authorization='',
                relocation_preference='',
                placement_status='Not Placed'
            )
            
            user.student_profile = profile
            
            db.session.add(user)
            db.session.commit()
            
            return True, user, None
            
        except Exception as e:
            db.session.rollback()
            return False, None, f"Registration failed: {str(e)}"
    
    @staticmethod
    def register_company(
        contact_name: str,
        email: str,
        password: str,
        phone: str,
        company_name: str,
        contact_person_email: str,
        company_type: str,
        industry: str,
        street_address: str,
        city: str,
        postal_code: str,
        country: str,
        hq_state: str,
        default_job_location: str,
        work_model: str,
        website: str = None,
        description: str = None,
        registration_id: str = None
    ) -> Tuple[bool, Optional[User], Optional[str]]:
        """
        Register a new company user
        
        Args:
            contact_name: Contact person name
            email: Company email
            password: Plain text password
            phone: Company phone number
            company_name: Company name
            contact_person_email: Primary contact person email (for verification)
            company_type: Type of company (Product/Services/Startup)
            industry: Industry segment
            street_address: Company headquarters street address
            city: Company headquarters city
            postal_code: Company headquarters postal code
            country: Company headquarters country
            hq_state: Headquarters state/region
            default_job_location: Default job location(s)
            work_model: Work model (Onsite/Hybrid/Remote)
            website: Company website URL
            description: Company description
            registration_id: GST/VAT/EIN or other registration ID
            
        Returns:
            Tuple of (success, user_object, error_message)
        """
        # Validate inputs
        is_valid, error = validate_email(email)
        if not is_valid:
            return False, None, error
        
        # Validate contact email
        is_valid, error = validate_email(contact_person_email)
        if not is_valid:
            return False, None, "Invalid contact person email"
        
        # Use production-grade password validator
        is_valid, error = PasswordValidator.validate_password_strength(password)
        if not is_valid:
            return False, None, error
        
        # Validate phone
        if not phone or len(phone.strip()) < 10:
            return False, None, "Valid phone number required"
        
        # Check if email already exists
        email_lower = email.lower().strip()
        if User.query.filter_by(email=email_lower).first():
            return False, None, "Email already registered"
        
        try:
            # Create user
            user = User(
                name=contact_name.strip(),
                email=email_lower,
                role='company',
                approved=True,  # Auto-approved for immediate access
                is_active=True
            )
            user.set_password(password)
            
            # Create company profile
            profile = CompanyProfile(
                phone=phone.strip(),
                company_name=company_name.strip(),
                contact_person_email=contact_person_email.strip().lower(),
                company_type=company_type.strip(),
                industry=industry.strip(),
                street_address=street_address.strip(),
                city=city.strip(),
                postal_code=postal_code.strip(),
                country=country.strip(),
                hq_country=country.strip(),  # Use country for hq_country
                hq_state=hq_state.strip() if hq_state else None,
                default_job_location=default_job_location.strip() if default_job_location else None,
                work_model=work_model.strip() if work_model else None,
                registration_id=registration_id.strip() if registration_id else None,
                domain_verified=False,  # To be verified by admin
                terms_accepted=True,
                website=website.strip() if website else None,
                description=description.strip() if description else None,
                status='pending'  # Requires admin verification
            )
            
            user.company_profile = profile
            
            db.session.add(user)
            db.session.commit()
            
            return True, user, None
            
        except Exception as e:
            db.session.rollback()
            return False, None, f"Registration failed: {str(e)}"
    
    @staticmethod
    def approve_user(user_id: int) -> Tuple[bool, Optional[str]]:
        """
        Approve a user (admin action)
        
        Args:
            user_id: User ID to approve
            
        Returns:
            Tuple of (success, error_message)
        """
        user = User.query.get(user_id)
        if not user:
            return False, "User not found"
        
        try:
            user.approved = True
            
            # Update profile status for company
            if user.role == 'company' and user.company_profile:
                user.company_profile.status = 'approved'
            
            db.session.commit()
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def block_user(user_id: int) -> Tuple[bool, Optional[str]]:
        """
        Block a user (admin action)
        
        Args:
            user_id: User ID to block
            
        Returns:
            Tuple of (success, error_message)
        """
        user = User.query.get(user_id)
        if not user:
            return False, "User not found"
        
        try:
            user.is_active = False
            
            # Update profile status for company
            if user.role == 'company' and user.company_profile:
                user.company_profile.status = 'blocked'
            
            db.session.commit()
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def unblock_user(user_id: int) -> Tuple[bool, Optional[str]]:
        """
        Unblock a user (admin action)
        
        Args:
            user_id: User ID to unblock
            
        Returns:
            Tuple of (success, error_message)
        """
        user = User.query.get(user_id)
        if not user:
            return False, "User not found"
        
        try:
            user.is_active = True
            
            # Update profile status for company
            if user.role == 'company' and user.company_profile:
                user.company_profile.status = 'approved'
            
            db.session.commit()
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def generate_reset_token() -> str:
        """Generate a secure password reset token"""
        return secrets.token_urlsafe(32)
    
    @staticmethod
    def request_password_reset(email: str) -> Tuple[bool, Optional[str]]:
        """
        Request password reset - generates token and sends email
        
        Args:
            email: User email address
            
        Returns:
            Tuple of (success, error_message)
        """
        user = User.query.filter_by(email=email.lower().strip()).first()
        
        # Don't reveal if email exists (security best practice)
        if not user:
            return True, None  # Return success even if user doesn't exist
        
        try:
            # Generate reset token
            token = AuthService.generate_reset_token()
            expiry = datetime.utcnow() + Config.PASSWORD_RESET_EXPIRY
            
            user.reset_token = token
            user.reset_token_expiry = expiry
            
            db.session.commit()
            
            # Send email (if configured)
            try:
                from flask import current_app, url_for
                from flask_mail import Message
                
                if current_app.config.get('MAIL_USERNAME'):
                    reset_url = url_for('auth.reset_password', token=token, _external=True)
                    msg = Message(
                        subject='Password Reset Request',
                        recipients=[user.email],
                        body=f'''
Hello {user.name},

You requested a password reset for your account.

Click the link below to reset your password:
{reset_url}

This link will expire in 1 hour.

If you didn't request this, please ignore this email.

Best regards,
UpsidePath Technologies Team
                        ''',
                        html=f'''
<h2>Password Reset Request</h2>
<p>Hello {user.name},</p>
<p>You requested a password reset for your account.</p>
<p><a href="{reset_url}">Click here to reset your password</a></p>
<p>This link will expire in 1 hour.</p>
<p>If you didn't request this, please ignore this email.</p>
                        '''
                    )
                    mail = current_app.extensions.get('mail')
                    if mail:
                        mail.send(msg)
            except Exception as e:
                # Log error but don't fail the request
                import logging
                logging.getLogger(__name__).error(f"Failed to send password reset email: {e}")
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
    
    @staticmethod
    def reset_password(token: str, new_password: str) -> Tuple[bool, Optional[str]]:
        """
        Reset password using token
        
        Args:
            token: Password reset token
            new_password: New plain text password
            
        Returns:
            Tuple of (success, error_message)
        """
        if not token or not new_password:
            return False, "Token and password are required"
        
        # Validate password
        is_valid, error = validate_password(new_password)
        if not is_valid:
            return False, error
        
        # Find user by token
        user = User.query.filter_by(reset_token=token).first()
        
        if not user:
            return False, "Invalid or expired reset token"
        
        # Check token expiry
        if not user.reset_token_expiry or user.reset_token_expiry < datetime.utcnow():
            # Clear expired token
            user.reset_token = None
            user.reset_token_expiry = None
            db.session.commit()
            return False, "Reset token has expired. Please request a new one."
        
        try:
            # Set new password
            user.set_password(new_password)
            
            # Clear reset token
            user.reset_token = None
            user.reset_token_expiry = None
            
            db.session.commit()
            return True, None
            
        except Exception as e:
            db.session.rollback()
            return False, str(e)
