"""
Date Validation Utilities
Comprehensive date validation for interview scheduling and other date-sensitive operations
"""
from datetime import datetime, timedelta
from typing import Tuple, Optional


class DateValidator:
    """
    Utility class for robust date validation
    
    Handles multiple date formats, timezone awareness, and business logic validation
    """
    
    # Supported date formats
    DATETIME_FORMATS = [
        '%Y-%m-%dT%H:%M:%S',     # ISO format with seconds
        '%Y-%m-%dT%H:%M',         # ISO format without seconds
        '%Y-%m-%d %H:%M:%S',      # Space-separated with seconds
        '%Y-%m-%d %H:%M',         # Space-separated without seconds
        '%d/%m/%Y %H:%M',         # DD/MM/YYYY format
        '%m/%d/%Y %H:%M',         # MM/DD/YYYY format
    ]
    
    DATE_FORMATS = [
        '%Y-%m-%d',               # ISO date
        '%d/%m/%Y',               # DD/MM/YYYY
        '%m/%d/%Y',               # MM/DD/YYYY
        '%d-%m-%Y',               # DD-MM-YYYY
    ]
    
    @staticmethod
    def parse_datetime(date_string: str, allow_past: bool = False) -> Tuple[bool, Optional[datetime], Optional[str]]:
        """
        Parse and validate datetime string with multiple format support
        
        Args:
            date_string: Date string to parse
            allow_past: Whether to allow dates in the past
            
        Returns:
            Tuple of (is_valid, datetime_object, error_message)
        """
        if not date_string or not date_string.strip():
            return False, None, "Date is required"
        
        date_string = date_string.strip()
        parsed_date = None
        
        # Try ISO format first (most common from HTML5 datetime-local)
        try:
            parsed_date = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            pass
        
        # Try all supported formats
        if not parsed_date:
            for fmt in DateValidator.DATETIME_FORMATS:
                try:
                    parsed_date = datetime.strptime(date_string, fmt)
                    break
                except ValueError:
                    continue
        
        # If still not parsed, return error
        if not parsed_date:
            return False, None, f"Invalid date format. Please use YYYY-MM-DD HH:MM format"
        
        # Validate date is not in the past (unless allowed)
        if not allow_past and parsed_date < datetime.now():
            return False, None, "Interview date cannot be in the past"
        
        # Validate date is not too far in the future (e.g., 2 years)
        max_future_date = datetime.now() + timedelta(days=730)  # 2 years
        if parsed_date > max_future_date:
            return False, None, "Interview date cannot be more than 2 years in the future"
        
        return True, parsed_date, None
    
    @staticmethod
    def parse_date(date_string: str, allow_past: bool = True) -> Tuple[bool, Optional[datetime], Optional[str]]:
        """
        Parse and validate date string (without time)
        
        Args:
            date_string: Date string to parse
            allow_past: Whether to allow dates in the past
            
        Returns:
            Tuple of (is_valid, datetime_object, error_message)
        """
        if not date_string or not date_string.strip():
            return False, None, "Date is required"
        
        date_string = date_string.strip()
        parsed_date = None
        
        # Try all supported date formats
        for fmt in DateValidator.DATE_FORMATS:
            try:
                parsed_date = datetime.strptime(date_string, fmt)
                break
            except ValueError:
                continue
        
        # If still not parsed, return error
        if not parsed_date:
            return False, None, f"Invalid date format. Please use YYYY-MM-DD format"
        
        # Validate date is not in the past (unless allowed)
        if not allow_past and parsed_date.date() < datetime.now().date():
            return False, None, "Date cannot be in the past"
        
        return True, parsed_date, None
    
    @staticmethod
    def validate_interview_date(
        interview_date: datetime,
        min_notice_hours: int = 24
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate interview date with business logic
        
        Args:
            interview_date: Interview datetime to validate
            min_notice_hours: Minimum notice period in hours (default 24)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        now = datetime.now()
        
        # Check minimum notice period
        min_date = now + timedelta(hours=min_notice_hours)
        if interview_date < min_date:
            return False, f"Interview must be scheduled at least {min_notice_hours} hours in advance"
        
        # Check it's not on a weekend (optional business rule)
        # Uncomment if you want to enforce weekday-only interviews
        # if interview_date.weekday() >= 5:  # 5=Saturday, 6=Sunday
        #     return False, "Interview cannot be scheduled on weekends"
        
        # Check business hours (optional - 8 AM to 6 PM)
        # Uncomment if you want to enforce business hours
        # if interview_date.hour < 8 or interview_date.hour >= 18:
        #     return False, "Interview must be scheduled between 8 AM and 6 PM"
        
        return True, None
    
    @staticmethod
    def format_datetime_display(dt: datetime) -> str:
        """
        Format datetime for user-friendly display
        
        Args:
            dt: Datetime object to format
            
        Returns:
            Formatted string (e.g., "January 15, 2026 at 2:30 PM")
        """
        return dt.strftime('%B %d, %Y at %I:%M %p')
    
    @staticmethod
    def format_date_display(dt: datetime) -> str:
        """
        Format date for user-friendly display
        
        Args:
            dt: Datetime object to format
            
        Returns:
            Formatted string (e.g., "January 15, 2026")
        """
        return dt.strftime('%B %d, %Y')
    
    @staticmethod
    def get_time_until(target_date: datetime) -> str:
        """
        Get human-readable time until target date
        
        Args:
            target_date: Target datetime
            
        Returns:
            Human-readable string (e.g., "in 3 days", "in 5 hours")
        """
        now = datetime.now()
        delta = target_date - now
        
        if delta.days > 0:
            return f"in {delta.days} day{'s' if delta.days > 1 else ''}"
        elif delta.seconds >= 3600:
            hours = delta.seconds // 3600
            return f"in {hours} hour{'s' if hours > 1 else ''}"
        elif delta.seconds >= 60:
            minutes = delta.seconds // 60
            return f"in {minutes} minute{'s' if minutes > 1 else ''}"
        else:
            return "very soon"
