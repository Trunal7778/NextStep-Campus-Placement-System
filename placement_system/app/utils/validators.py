"""
Validator Utilities
Input validation functions
"""
import re
from typing import Optional, Tuple


def validate_email(email: str) -> Tuple[bool, Optional[str]]:
    """
    Validate email format
    
    Args:
        email: Email address to validate
        
    Returns:
        Tuple of (is_valid, error_message)
        
    Example:
        >>> validate_email("user@example.com")
        (True, None)
        >>> validate_email("invalid-email")
        (False, "Invalid email format")
    """
    if not email:
        return False, "Email is required"
    
    # Basic email regex pattern
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(email_pattern, email):
        return False, "Invalid email format"
    
    if len(email) > 255:
        return False, "Email too long (max 255 characters)"
    
    return True, None


def validate_cgpa(cgpa: float) -> Tuple[bool, Optional[str]]:
    """
    Validate CGPA value
    
    Args:
        cgpa: CGPA value to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if cgpa is None:
        return False, "CGPA is required"
    
    try:
        cgpa_float = float(cgpa)
    except (ValueError, TypeError):
        return False, "CGPA must be a number"
    
    if cgpa_float < 0.0 or cgpa_float > 10.0:
        return False, "CGPA must be between 0 and 10"
    
    return True, None


def validate_year(year: int) -> Tuple[bool, Optional[str]]:
    """
    Validate academic year
    
    Args:
        year: Year value to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if year is None:
        return False, "Year is required"
    
    try:
        year_int = int(year)
    except (ValueError, TypeError):
        return False, "Year must be a number"
    
    if year_int < 1 or year_int > 6:
        return False, "Year must be between 1 and 6"
    
    return True, None


def validate_password(password: str) -> Tuple[bool, Optional[str]]:
    """
    Validate password strength
    
    Args:
        password: Password to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not password:
        return False, "Password is required"
    
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    
    if len(password) > 128:
        return False, "Password too long (max 128 characters)"
    
    # Optional: Add more strength requirements
    # has_uppercase = any(c.isupper() for c in password)
    # has_lowercase = any(c.islower() for c in password)
    # has_digit = any(c.isdigit() for c in password)
    
    return True, None


def validate_required_field(value: str, field_name: str, max_length: int = None) -> Tuple[bool, Optional[str]]:
    """
    Validate required text field
    
    Args:
        value: Field value
        field_name: Name of the field (for error message)
        max_length: Maximum allowed length
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not value or not value.strip():
        return False, f"{field_name} is required"
    
    if max_length and len(value) > max_length:
        return False, f"{field_name} too long (max {max_length} characters)"
    
    return True, None


def validate_file_upload(filename: str, file_size: int = None, max_size_mb: int = 5) -> Tuple[bool, Optional[str]]:
    """
    Validate file upload
    
    Args:
        filename: Name of the uploaded file
        file_size: Size of file in bytes
        max_size_mb: Maximum allowed size in MB
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not filename:
        return False, "No file selected"
    
    # Check extension
    if '.' not in filename:
        return False, "File must have an extension"
    
    ext = filename.rsplit('.', 1)[1].lower()
    if ext != 'pdf':
        return False, "Only PDF files are allowed"
    
    # Check file size
    if file_size is not None:
        max_size_bytes = max_size_mb * 1024 * 1024
        if file_size > max_size_bytes:
            return False, f"File size exceeds {max_size_mb}MB limit"
    
    return True, None


def validate_skills(skills: str) -> Tuple[bool, Optional[str]]:
    """
    Validate skills format (comma-separated)
    
    Args:
        skills: Comma-separated skills string
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not skills or not skills.strip():
        return False, "At least one skill is required"
    
    skills_list = [s.strip() for s in skills.split(',') if s.strip()]
    
    if len(skills_list) == 0:
        return False, "At least one valid skill is required"
    
    if len(skills_list) > 50:
        return False, "Too many skills (max 50)"
    
    return True, None


def validate_branches(branches: str) -> Tuple[bool, Optional[str]]:
    """
    Validate branches format (comma-separated)
    
    Args:
        branches: Comma-separated branches string
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not branches or not branches.strip():
        return False, "At least one branch is required"
    
    branches_list = [b.strip() for b in branches.split(',') if b.strip()]
    
    if len(branches_list) == 0:
        return False, "At least one valid branch is required"
    
    return True, None
