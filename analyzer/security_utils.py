# security_utils.py - Security utilities for the application

import os
import secrets
import hashlib
import hmac
from typing import Optional, Dict, Any
from django.conf import settings
from django.core.exceptions import ValidationError
import logging

logger = logging.getLogger(__name__)

def generate_secure_token(length: int = 32) -> str:
    """Generate a cryptographically secure random token."""
    return secrets.token_urlsafe(length)

def generate_api_key() -> str:
    """Generate a secure API key."""
    return secrets.token_hex(32)

def hash_sensitive_data(data: str, salt: Optional[str] = None) -> tuple:
    """Hash sensitive data with salt."""
    if salt is None:
        salt = secrets.token_hex(16)
    
    # Use PBKDF2 for password hashing
    hash_obj = hashlib.pbkdf2_hmac('sha256', data.encode('utf-8'), salt.encode('utf-8'), 100000)
    return hash_obj.hex(), salt

def verify_hash(data: str, hash_value: str, salt: str) -> bool:
    """Verify hashed data."""
    try:
        hash_obj = hashlib.pbkdf2_hmac('sha256', data.encode('utf-8'), salt.encode('utf-8'), 100000)
        return hmac.compare_digest(hash_obj.hex(), hash_value)
    except Exception as e:
        logger.error(f"Hash verification failed: {e}")
        return False

def sanitize_input(input_data: str, max_length: int = 1000) -> str:
    """Sanitize user input to prevent injection attacks."""
    if not isinstance(input_data, str):
        raise ValidationError("Input must be a string")
    
    # Remove potentially dangerous characters
    dangerous_chars = ['<', '>', '"', "'", '&', 'javascript:', 'data:', 'vbscript:']
    sanitized = input_data
    
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, '')
    
    # Limit length
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized.strip()

def validate_api_credentials(credentials: Dict[str, Any]) -> bool:
    """Validate API credentials format."""
    required_fields = ['client_id', 'access_token']
    
    for field in required_fields:
        if field not in credentials or not credentials[field]:
            return False
        
        # Basic format validation
        if not isinstance(credentials[field], str):
            return False
        
        if len(credentials[field]) < 8:  # Minimum length check
            return False
    
    return True

def rate_limit_key(request, endpoint: str) -> str:
    """Generate a unique key for rate limiting."""
    user_ip = get_client_ip(request)
    return f"rate_limit:{endpoint}:{user_ip}"

def get_client_ip(request) -> str:
    """Get client IP address from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip or 'unknown'

def mask_sensitive_data(data: str, mask_char: str = '*', visible_chars: int = 4) -> str:
    """Mask sensitive data for logging."""
    if len(data) <= visible_chars:
        return mask_char * len(data)
    
    return data[:visible_chars] + mask_char * (len(data) - visible_chars)

class SecurityHeaders:
    """Security headers middleware utilities."""
    
    @staticmethod
    def get_security_headers() -> Dict[str, str]:
        """Get recommended security headers."""
        return {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'X-XSS-Protection': '1; mode=block',
            'Referrer-Policy': 'strict-origin-when-cross-origin',
            'Content-Security-Policy': "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';",
        }

def log_security_event(event_type: str, details: Dict[str, Any], request=None):
    """Log security-related events."""
    log_data = {
        'event_type': event_type,
        'timestamp': logger.handlers[0].formatter.formatTime(logger.makeRecord(
            logger.name, logging.INFO, __file__, 0, '', (), None
        )),
        'details': details
    }
    
    if request:
        log_data['ip_address'] = get_client_ip(request)
        log_data['user_agent'] = request.META.get('HTTP_USER_AGENT', 'unknown')
    
    logger.warning(f"Security Event: {log_data}")
