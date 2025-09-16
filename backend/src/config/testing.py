from .database import TestingConfig
from .security import SecurityConfig


class TestingAppConfig(TestingConfig, SecurityConfig):
    """Testing configuration combining database and security settings"""

    DEBUG = False
    TESTING = True
    FLASK_ENV = "testing"

    # Testing-specific overrides
    WTF_CSRF_ENABLED = False  # Disable CSRF for easier testing
    SESSION_COOKIE_SECURE = False  # Allow non-HTTPS in testing

    # Logging
    LOG_LEVEL = "ERROR"  # Minimize log output during tests

    # Override secret keys for testing
    SECRET_KEY = "test-secret-key"
    WTF_CSRF_SECRET_KEY = "test-csrf-secret-key"
