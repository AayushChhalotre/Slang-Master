"""
Security utilities for Slang Master
Handles password hashing, JWT token generation, and validation
"""

import jwt
import bcrypt
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Tuple
from functools import wraps
import logging

logger = logging.getLogger(__name__)


class SecurityManager:
    """Manages password hashing and JWT token operations"""
    
    def __init__(self, secret_key: str, algorithm: str = "HS256", token_expiry_hours: int = 24):
        """
        Initialize SecurityManager
        
        Args:
            secret_key: Secret key for JWT signing
            algorithm: JWT algorithm to use
            token_expiry_hours: Token expiry time in hours
        """
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.token_expiry_hours = token_expiry_hours
        self.bcrypt_rounds = 12
    
    def hash_password(self, password: str) -> str:
        """
        Hash a password using bcrypt
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password
        """
        try:
            salt = bcrypt.gensalt(rounds=self.bcrypt_rounds)
            hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
            return hashed.decode('utf-8')
        except Exception as e:
            logger.error(f"Error hashing password: {e}")
            raise
    
    def verify_password(self, password: str, hashed_password: str) -> bool:
        """
        Verify a password against its hash
        
        Args:
            password: Plain text password to verify
            hashed_password: Hashed password from database
            
        Returns:
            True if password matches, False otherwise
        """
        try:
            return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
        except Exception as e:
            logger.error(f"Error verifying password: {e}")
            return False
    
    def generate_token(self, user_id: int, email: str = None) -> str:
        """
        Generate a JWT token for a user
        
        Args:
            user_id: User's ID
            email: User's email (optional)
            
        Returns:
            JWT token
        """
        try:
            now = datetime.now(timezone.utc)
            expiry = now + timedelta(hours=self.token_expiry_hours)
            
            payload = {
                "user_id": user_id,
                "email": email,
                "iat": now,
                "exp": expiry,
                "type": "access"
            }
            
            token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
            return token
        except Exception as e:
            logger.error(f"Error generating token: {e}")
            raise
    
    def verify_token(self, token: str) -> Optional[Dict]:
        """
        Verify and decode a JWT token
        
        Args:
            token: JWT token to verify
            
        Returns:
            Decoded payload if valid, None if invalid
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token has expired")
            return None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid token: {e}")
            return None
        except Exception as e:
            logger.error(f"Error verifying token: {e}")
            return None
    
    def get_token_expiry(self) -> datetime:
        """Get the expiry time for a new token"""
        return datetime.now(timezone.utc) + timedelta(hours=self.token_expiry_hours)
    
    def generate_refresh_token(self) -> str:
        """Generate a secure refresh token"""
        return secrets.token_urlsafe(32)


class PasswordValidator:
    """Validates password strength"""
    
    @staticmethod
    def validate(password: str, min_length: int = 8) -> Tuple[bool, str]:
        """
        Validate password strength
        
        Args:
            password: Password to validate
            min_length: Minimum password length
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if len(password) < min_length:
            return False, f"Password must be at least {min_length} characters"
        
        if not any(c.isupper() for c in password):
            return False, "Password must contain at least one uppercase letter"
        
        if not any(c.islower() for c in password):
            return False, "Password must contain at least one lowercase letter"
        
        if not any(c.isdigit() for c in password):
            return False, "Password must contain at least one number"
        
        return True, ""


def create_security_manager(secret_key: str = None, token_expiry_hours: int = 24) -> SecurityManager:
    """Factory function to create a SecurityManager instance"""
    if not secret_key:
        secret_key = secrets.token_urlsafe(32)
        logger.warning("No secret key provided. Generated a temporary one. Use production secret key in environment variables.")
    
    return SecurityManager(secret_key, token_expiry_hours=token_expiry_hours)
