"""
Configuration management for Slang Master
Loads and manages application settings from environment variables
"""

import os
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class Config:
    """Application configuration"""
    
    # Environment
    ENV = os.getenv("ENV", "development")
    DEBUG = ENV == "development"
    
    # API Configuration
    API_TITLE = "Slang Master API"
    API_VERSION = "1.0.0"
    API_DESCRIPTION = "PG-13 Hip-Hop Slang Learning Platform API"
    
    # Server
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", 8000))
    
    # Database
    DATABASE_PATH = os.getenv("DATABASE_PATH", "slang_master.db")
    
    # Security
    SECRET_KEY = os.getenv("SECRET_KEY")
    if not SECRET_KEY:
        logger.warning("SECRET_KEY not set in environment variables. Generate one for production.")
        import secrets
        SECRET_KEY = secrets.token_urlsafe(32)
    
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_HOURS = int(os.getenv("ACCESS_TOKEN_EXPIRE_HOURS", 24))
    REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", 7))
    
    # Password requirements
    MIN_PASSWORD_LENGTH = int(os.getenv("MIN_PASSWORD_LENGTH", 8))
    REQUIRE_PASSWORD_UPPERCASE = os.getenv("REQUIRE_PASSWORD_UPPERCASE", "true").lower() == "true"
    REQUIRE_PASSWORD_NUMBERS = os.getenv("REQUIRE_PASSWORD_NUMBERS", "true").lower() == "true"
    REQUIRE_PASSWORD_SPECIAL = os.getenv("REQUIRE_PASSWORD_SPECIAL", "false").lower() == "true"
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
    CORS_ALLOW_CREDENTIALS = os.getenv("CORS_ALLOW_CREDENTIALS", "true").lower() == "true"
    CORS_ALLOW_METHODS = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    CORS_ALLOW_HEADERS = ["*"]
    
    # Rate Limiting
    RATE_LIMIT_ENABLED = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"
    RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", 100))
    RATE_LIMIT_PERIOD_MINUTES = int(os.getenv("RATE_LIMIT_PERIOD_MINUTES", 15))
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO" if ENV == "production" else "DEBUG")
    LOG_FORMAT = os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    
    # Premium Features
    ENABLE_PREMIUM = os.getenv("ENABLE_PREMIUM", "true").lower() == "true"
    
    # Stripe Configuration (for future use)
    STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")
    STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY")
    
    # Email Configuration (for future use)
    EMAIL_ENABLED = os.getenv("EMAIL_ENABLED", "false").lower() == "true"
    SMTP_SERVER = os.getenv("SMTP_SERVER")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
    SENDER_EMAIL = os.getenv("SENDER_EMAIL")
    
    @classmethod
    def validate(cls) -> bool:
        """Validate critical configuration"""
        errors = []
        
        if cls.ENV == "production":
            if not cls.SECRET_KEY or cls.SECRET_KEY.startswith("temp_"):
                errors.append("SECRET_KEY must be set for production")
            if cls.CORS_ORIGINS == ["*"]:
                errors.append("CORS_ORIGINS should not be '*' in production")
        
        if errors:
            logger.error("Configuration validation failed:")
            for error in errors:
                logger.error(f"  - {error}")
            return False
        
        return True
    
    @classmethod
    def get_database_path(cls) -> str:
        """Get the full database path"""
        return os.path.abspath(cls.DATABASE_PATH)
    
    @classmethod
    def to_dict(cls) -> dict:
        """Return configuration as dictionary (excluding sensitive data)"""
        return {
            "env": cls.ENV,
            "debug": cls.DEBUG,
            "host": cls.HOST,
            "port": cls.PORT,
            "database_path": cls.DATABASE_PATH,
            "algorithm": cls.ALGORITHM,
            "access_token_expire_hours": cls.ACCESS_TOKEN_EXPIRE_HOURS,
            "cors_origins": cls.CORS_ORIGINS,
            "rate_limit_enabled": cls.RATE_LIMIT_ENABLED,
            "rate_limit_requests": cls.RATE_LIMIT_REQUESTS,
            "rate_limit_period_minutes": cls.RATE_LIMIT_PERIOD_MINUTES,
            "enable_premium": cls.ENABLE_PREMIUM
        }


def get_config() -> Config:
    """Get configuration instance"""
    return Config()
