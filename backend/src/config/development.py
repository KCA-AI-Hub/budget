from .database import DevelopmentConfig
from .security import SecurityConfig


class DevelopmentAppConfig(DevelopmentConfig, SecurityConfig):
    """Development configuration combining database and security settings"""

    DEBUG = True
    TESTING = False
    FLASK_ENV = "development"

    # Development-specific overrides
    WTF_CSRF_ENABLED = False  # Disable CSRF for easier development
    SESSION_COOKIE_SECURE = False  # Allow non-HTTPS in development

    # Logging
    LOG_LEVEL = "DEBUG"
