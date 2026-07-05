"""
Helper Utilities
Reusable utility functions for the application
"""
import os
from datetime import datetime
from typing import Set
from werkzeug.utils import secure_filename


def csv_to_set(value: str) -> Set[str]:
    """
    Convert comma-separated string to set of lowercase strings
    
    Args:
        value: Comma-separated string
        
    Returns:
        Set of lowercase trimmed strings
        
    Example:
        >>> csv_to_set("Python, Java, SQL")
        {'python', 'java', 'sql'}
    """
    if not value:
        return set()
    return {item.strip().lower() for item in value.split(',') if item.strip()}


def allowed_file(filename: str, allowed_extensions: Set[str] = None) -> bool:
    """
    Check if file extension is allowed
    
    Args:
        filename: Name of the file
        allowed_extensions: Set of allowed extensions (default: {'pdf', 'doc', 'docx'})
        
    Returns:
        True if file extension is allowed
        
    Example:
        >>> allowed_file("resume.pdf")
        True
        >>> allowed_file("document.docx")
        True
    """
    if allowed_extensions is None:
        allowed_extensions = {'pdf', 'doc', 'docx'}
    
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def generate_secure_filename(user_id: int, original_filename: str) -> str:
    """
    Generate secure filename for uploaded files
    
    Args:
        user_id: User ID
        original_filename: Original filename
        
    Returns:
        Secure filename with timestamp
        
    Example:
        >>> generate_secure_filename(5, "my resume.pdf")
        '5_20251219120530.pdf'
    """
    # Get file extension
    ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'pdf'
    
    # Generate timestamp-based filename
    timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
    filename = f"{user_id}_{timestamp}.{ext}"
    
    return secure_filename(filename)


def format_datetime(dt: datetime, format_string: str = '%Y-%m-%d %H:%M:%S') -> str:
    """
    Format datetime object to string
    
    Args:
        dt: Datetime object
        format_string: Format string (default: '%Y-%m-%d %H:%M:%S')
        
    Returns:
        Formatted datetime string
    """
    if not dt:
        return ''
    return dt.strftime(format_string)


def format_date(dt: datetime) -> str:
    """
    Format datetime object to date string
    
    Args:
        dt: Datetime object
        
    Returns:
        Formatted date string (YYYY-MM-DD)
    """
    return format_datetime(dt, '%Y-%m-%d')


def get_file_size_mb(filepath: str) -> float:
    """
    Get file size in megabytes
    
    Args:
        filepath: Path to file
        
    Returns:
        File size in MB
    """
    if not os.path.exists(filepath):
        return 0.0
    
    size_bytes = os.path.getsize(filepath)
    return size_bytes / (1024 * 1024)


def file_size_within_limit(file_storage, max_bytes: int) -> bool:
    """Check uploaded FileStorage size without consuming the stream."""
    if not file_storage or max_bytes is None:
        return False
    stream = getattr(file_storage, 'stream', None)
    if not stream:
        return False
    current_pos = stream.tell()
    stream.seek(0, os.SEEK_END)
    size = stream.tell()
    stream.seek(current_pos)
    return size <= max_bytes


def sanitize_input(text: str, max_length: int = None) -> str:
    """
    Sanitize user input by stripping whitespace
    
    Args:
        text: Input text
        max_length: Maximum length to truncate to
        
    Returns:
        Sanitized text
    """
    if not text:
        return ''
    
    text = text.strip()
    
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    return text


def calculate_percentage(part: int, total: int) -> float:
    """
    Calculate percentage with safety check
    
    Args:
        part: Part value
        total: Total value
        
    Returns:
        Percentage value (0-100)
    """
    if total == 0:
        return 0.0
    return round((part / total) * 100, 2)


def paginate_query(query, page: int = 1, per_page: int = 20):
    """
    Paginate SQLAlchemy query
    
    Args:
        query: SQLAlchemy query object
        page: Page number (1-indexed)
        per_page: Items per page
        
    Returns:
        Paginated query object
    """
    return query.paginate(page=page, per_page=per_page, error_out=False)
