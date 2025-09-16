from .database import ProductionConfig
from .security import SecurityConfig


class ProductionAppConfig(ProductionConfig, SecurityConfig):
    """Production configuration combining database and security settings"""

    DEBUG = False
    TESTING = False
    FLASK_ENV = "production"

    # Production-specific settings
    WTF_CSRF_ENABLED = True  # Enable CSRF in production
    SESSION_COOKIE_SECURE = True  # Require HTTPS in production

    # Logging
    LOG_LEVEL = "INFO"

    # Security overrides for production
    CORS_ORIGINS = []  # Disable CORS in production
