"""
Password Validation Utility
Enforces production-grade password security requirements
"""
import re
from typing import Tuple
from flask import current_app


class PasswordValidator:
    """Production-grade password validation"""
    
    @staticmethod
    def validate_password_strength(password: str) -> Tuple[bool, str]:
        """
        Validate password against security policy
        
        Args:
            password: Plain text password
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not password:
            return False, "Password is required"
        
        # Get configuration
        min_length = current_app.config.get('PASSWORD_MIN_LENGTH', 8)
        require_uppercase = current_app.config.get('PASSWORD_REQUIRE_UPPERCASE', True)
        require_lowercase = current_app.config.get('PASSWORD_REQUIRE_LOWERCASE', True)
        require_digit = current_app.config.get('PASSWORD_REQUIRE_DIGIT', True)
        require_special = current_app.config.get('PASSWORD_REQUIRE_SPECIAL', True)
        special_chars = current_app.config.get('PASSWORD_SPECIAL_CHARS', '!@#$%^&*()_+-=[]{}|;:,.<>?')
        
        errors = []
        
        # Check length
        if len(password) < min_length:
            errors.append(f"at least {min_length} characters")
        
        # Check uppercase
        if require_uppercase and not re.search(r'[A-Z]', password):
            errors.append("one uppercase letter")
        
        # Check lowercase
        if require_lowercase and not re.search(r'[a-z]', password):
            errors.append("one lowercase letter")
        
        # Check digit
        if require_digit and not re.search(r'\d', password):
            errors.append("one number")
        
        # Check special character
        if require_special and not any(char in special_chars for char in password):
            errors.append(f"one special character ({special_chars[:10]}...)")
        
        if errors:
            return False, f"Password must contain {', '.join(errors)}"
        
        return True, ""
    
    @staticmethod
    def get_password_strength_score(password: str) -> int:
        """
        Calculate password strength score (0-100)
        
        Args:
            password: Plain text password
            
        Returns:
            Score from 0 (very weak) to 100 (very strong)
        """
        if not password:
            return 0
        
        score = 0
        
        # Length score (max 30 points)
        if len(password) >= 8:
            score += 10
        if len(password) >= 12:
            score += 10
        if len(password) >= 16:
            score += 10
        
        # Character variety (max 40 points)
        if re.search(r'[a-z]', password):
            score += 10
        if re.search(r'[A-Z]', password):
            score += 10
        if re.search(r'\d', password):
            score += 10
        if re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password):
            score += 10
        
        # Complexity bonus (max 30 points)
        # Check for multiple character types
        char_types = 0
        if re.search(r'[a-z]', password):
            char_types += 1
        if re.search(r'[A-Z]', password):
            char_types += 1
        if re.search(r'\d', password):
            char_types += 1
        if re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password):
            char_types += 1
        
        score += char_types * 7.5
        
        return min(score, 100)
    
    @staticmethod
    def get_strength_label(score: int) -> str:
        """Get human-readable strength label"""
        if score < 40:
            return "Weak"
        elif score < 60:
            return "Fair"
        elif score < 80:
            return "Good"
        else:
            return "Strong"
