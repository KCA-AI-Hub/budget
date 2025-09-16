"""
Flask Application Factory for Budget Management System.

Comprehensive application setup with proper configuration management,
security, database initialization, and routing.
"""

import os
import sys
import logging
from typing import Optional
from flask import Flask, jsonify, request
from dotenv import load_dotenv

# Add src directory to Python path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(name)s %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


def create_app(config_name: Optional[str] = None) -> Flask:
    """
    Application factory pattern for creating Flask app instances.

    Args:
        config_name: Configuration environment name

    Returns:
        Configured Flask application instance
    """
    app = Flask(__name__)

    # Determine configuration environment
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    logger.info(f"Creating Flask app with {config_name} configuration")

    # Load configuration
    configure_app(app, config_name)

    # Initialize extensions and components
    initialize_extensions(app)

    # Initialize security
    initialize_security(app)

    # Initialize database (after all other components)
    initialize_database(app)

    # Register blueprints and routes
    register_blueprints(app)
    register_core_routes(app)

    # Register error handlers
    register_error_handlers(app)

    # Add request/response hooks
    register_hooks(app)

    logger.info(f"Flask app created successfully for {config_name} environment")
    return app


def configure_app(app: Flask, config_name: str) -> None:
    """Configure application based on environment."""
    # Use simple configuration approach to avoid import issues
    logger.info(f"Configuring app for {config_name} environment")

    # Base configuration
    app.config.update({
        'SECRET_KEY': os.getenv('SECRET_KEY', 'dev-secret-key-12345'),
        'WTF_CSRF_SECRET_KEY': os.getenv('WTF_CSRF_SECRET_KEY', 'dev-csrf-secret-key-67890'),
        'WTF_CSRF_ENABLED': os.getenv('CSRF_ENABLED', 'True').lower() == 'true',
        'WTF_CSRF_TIME_LIMIT': int(os.getenv('CSRF_TIME_LIMIT', '3600')),
        'MAX_CONTENT_LENGTH': int(os.getenv('MAX_CONTENT_LENGTH', '10485760')),  # 10MB
        'UPLOAD_FOLDER': os.getenv('UPLOAD_FOLDER', 'uploads/'),
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'SQLALCHEMY_RECORD_QUERIES': True,
        'SESSION_COOKIE_HTTPONLY': True,
        'SESSION_COOKIE_SAMESITE': 'Lax',
        'PERMANENT_SESSION_LIFETIME': int(os.getenv('SESSION_LIFETIME', '86400')),  # 24 hours
    })

    # Environment-specific configuration
    if config_name == "development":
        app.config.update({
            'DEBUG': True,
            'SQLALCHEMY_DATABASE_URI': os.getenv(
                'DATABASE_URL',
                f"sqlite:///{os.path.join(os.getcwd(), 'instance', 'budget_dev.db')}"
            ),
            'SQLALCHEMY_ECHO': True,
            'SESSION_COOKIE_SECURE': False,
        })
    elif config_name == "production":
        app.config.update({
            'DEBUG': False,
            'SQLALCHEMY_DATABASE_URI': os.getenv(
                'DATABASE_URL_PROD',
                'postgresql://user:password@localhost/budget_production'
            ),
            'SQLALCHEMY_ECHO': False,
            'SESSION_COOKIE_SECURE': True,
        })
    elif config_name == "testing":
        app.config.update({
            'TESTING': True,
            'DEBUG': False,
            'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
            'SQLALCHEMY_ECHO': False,
            'WTF_CSRF_ENABLED': False,
            'SESSION_COOKIE_SECURE': False,
        })

    logger.info(f"Configuration loaded successfully for {config_name}")


def initialize_extensions(app: Flask) -> None:
    """Initialize Flask extensions."""
    # Import and initialize database
    try:
        from config.database import init_db
    except ImportError:
        from .config.database import init_db

    init_db(app)
    logger.info("Extensions initialized successfully")


def initialize_database(app: Flask) -> None:
    """Initialize database tables and connections."""
    try:
        # Database is already initialized by init_db in initialize_extensions
        # Just verify the connection here
        with app.app_context():
            try:
                from config.database import health_check
            except ImportError:
                from .config.database import health_check

            # Verify database connection
            health_status = health_check()
            if health_status['status'] == 'healthy':
                logger.info("Database health check passed")
            else:
                logger.warning(f"Database health check warning: {health_status}")

    except Exception as e:
        logger.warning(f"Database health check failed: {e}")
        # Don't raise here, just log the warning


def initialize_security(app: Flask) -> None:
    """Initialize security configuration and middleware."""
    try:
        # Simple security initialization without complex imports
        from flask_wtf.csrf import CSRFProtect

        csrf = CSRFProtect()
        csrf.init_app(app)

        # Create upload folder if it doesn't exist
        upload_folder = app.config.get("UPLOAD_FOLDER", "uploads/")
        os.makedirs(upload_folder, exist_ok=True)

        # Add basic security headers
        @app.after_request
        def add_security_headers(response):
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["X-XSS-Protection"] = "1; mode=block"

            # CORS headers for development
            if app.config.get("DEBUG", False):
                response.headers["Access-Control-Allow-Origin"] = "http://localhost:3000"
                response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
                response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-CSRFToken"
                response.headers["Access-Control-Allow-Credentials"] = "true"

            return response

        logger.info("Basic security initialization completed")

    except Exception as e:
        logger.warning(f"Security initialization failed: {e}")
        # Don't raise, continue without advanced security features


def register_blueprints(app: Flask) -> None:
    """Register application blueprints for modular routing."""
    try:
        # Dashboard Controller
        try:
            from controllers.dashboard_controller import dashboard_bp
            app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
            logger.info("Dashboard blueprint registered")
        except ImportError as e:
            logger.warning(f"Dashboard controller not available: {e}")

        # Data Controller
        try:
            from controllers.data_controller import data_bp
            app.register_blueprint(data_bp, url_prefix='/api/data')
            logger.info("Data blueprint registered")
        except ImportError as e:
            logger.warning(f"Data controller not available: {e}")

        # Analytics Controller
        try:
            from controllers.analytics_controller import analytics_bp
            app.register_blueprint(analytics_bp, url_prefix='/api/analytics')
            logger.info("Analytics blueprint registered")
        except ImportError as e:
            logger.warning(f"Analytics controller not available: {e}")

        # Forecast Controller
        try:
            from controllers.forecast_controller import forecast_bp
            app.register_blueprint(forecast_bp, url_prefix='/api/forecast')
            logger.info("Forecast blueprint registered")
        except ImportError as e:
            logger.warning(f"Forecast controller not available: {e}")

        # Settings Controller
        try:
            from controllers.settings_controller import settings_bp
            app.register_blueprint(settings_bp, url_prefix='/api/settings')
            logger.info("Settings blueprint registered")
        except ImportError as e:
            logger.warning(f"Settings controller not available: {e}")

        # Utility Controller
        try:
            from controllers.utility_controller import utility_bp
            app.register_blueprint(utility_bp)
            logger.info("Utility blueprint registered")
        except ImportError as e:
            logger.warning(f"Utility controller not available: {e}")

        logger.info("Blueprint registration completed (controllers pending implementation)")

    except Exception as e:
        logger.error(f"Blueprint registration failed: {e}")


def register_core_routes(app: Flask) -> None:
    """Register core application routes."""

    @app.route("/")
    def index():
        """Root endpoint with API information."""
        return jsonify({
            "name": "Budget Management System API",
            "version": "1.0.0",
            "status": "running",
            "environment": app.config.get('FLASK_ENV', 'development'),
            "endpoints": {
                "health": "/api/health",
                "dashboard": "/api/dashboard/*",
                "data": "/api/data/*",
                "analytics": "/api/analytics/*",
                "forecast": "/api/forecast/*",
                "settings": "/api/settings/*"
            }
        })

    @app.route("/api/health")
    def health_check():
        """Comprehensive health check endpoint."""
        try:
            try:
                from config.database import health_check as db_health_check
            except ImportError:
                from .config.database import health_check as db_health_check

            # Check database health
            db_status = db_health_check()

            # Check application health
            app_status = {
                "status": "healthy",
                "timestamp": request.environ.get('REQUEST_START_TIME', 'unknown'),
                "environment": app.config.get('FLASK_ENV', 'development'),
                "debug_mode": bool(app.debug),
                "csrf_enabled": bool(app.config.get('WTF_CSRF_ENABLED', False))
            }

            overall_status = "healthy" if db_status['status'] == "healthy" else "unhealthy"

            return jsonify({
                "status": overall_status,
                "application": app_status,
                "database": db_status,
                "version": "1.0.0"
            })

        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return jsonify({
                "status": "unhealthy",
                "error": str(e),
                "version": "1.0.0"
            }), 500

    @app.route("/api/csrf-token", methods=["GET"])
    def get_csrf_token():
        """Get CSRF token for frontend."""
        try:
            from flask_wtf.csrf import generate_csrf
            token = generate_csrf()
            return jsonify({"csrf_token": token})
        except Exception as e:
            logger.error(f"CSRF token generation failed: {e}")
            return jsonify({"csrf_token": "dummy-token-for-dev"})

    @app.route("/api/config", methods=["GET"])
    def get_client_config():
        """Get client-side configuration."""
        return jsonify({
            "csrf_enabled": app.config.get('WTF_CSRF_ENABLED', False),
            "max_file_size": app.config.get('MAX_CONTENT_LENGTH', 10485760),
            "allowed_file_types": ['.xlsx', '.xls', '.csv'],
            "environment": app.config.get('FLASK_ENV', 'development')
        })


def register_error_handlers(app: Flask) -> None:
    """Register global error handlers."""

    try:
        # Try to use our comprehensive error handlers
        from middleware.error_handler import register_error_handlers as register_comprehensive_handlers
        register_comprehensive_handlers(app)
        logger.info("Comprehensive error handlers registered")
    except ImportError:
        # Fallback to basic error handlers
        @app.errorhandler(404)
        def not_found(error):
            """Handle 404 errors."""
            return jsonify({
                "error": "Not Found",
                "message": "The requested resource was not found",
                "status_code": 404
            }), 404

        @app.errorhandler(500)
        def internal_error(error):
            """Handle 500 errors."""
            logger.error(f"Internal server error: {error}")
            return jsonify({
                "error": "Internal Server Error",
                "message": "An unexpected error occurred",
                "status_code": 500
            }), 500

        @app.errorhandler(403)
        def forbidden(error):
            """Handle 403 errors."""
            return jsonify({
                "error": "Forbidden",
                "message": "Access denied to this resource",
                "status_code": 403
            }), 403

        @app.errorhandler(405)
        def method_not_allowed(error):
            """Handle 405 errors."""
            return jsonify({
                "error": "Method Not Allowed",
                "message": "The requested method is not allowed for this resource",
                "status_code": 405
            }), 405

        logger.info("Basic error handlers registered")


def register_hooks(app: Flask) -> None:
    """Register request/response hooks."""

    @app.before_request
    def before_request():
        """Execute before each request."""
        # Log request info (excluding sensitive data)
        if not request.endpoint or request.endpoint != 'static':
            logger.debug(f"Request: {request.method} {request.path}")

        # Add request start time for performance monitoring
        import time
        request.environ['REQUEST_START_TIME'] = str(int(time.time() * 1000))

    @app.after_request
    def after_request(response):
        """Execute after each request."""
        # Log response info
        if not request.endpoint or request.endpoint != 'static':
            logger.debug(f"Response: {response.status_code} for {request.method} {request.path}")

        # Add API headers required by contract
        response.headers['X-API-Version'] = '1.0.0'

        # Calculate response time if request start time is available
        if 'REQUEST_START_TIME' in request.environ:
            import time
            start_time = int(request.environ['REQUEST_START_TIME'])
            response_time = int(time.time() * 1000) - start_time
            response.headers['X-Response-Time'] = f'{response_time}ms'

        return response

    @app.teardown_appcontext
    def teardown_db(error):
        """Clean up database connections."""
        # Database cleanup is handled by the database configuration
        pass


def create_wsgi_app():
    """Create WSGI application for production deployment."""
    return create_app('production')


if __name__ == "__main__":
    # Development server
    app = create_app()

    # Get configuration from environment
    debug_mode = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    port = int(os.getenv("FLASK_PORT", "5000"))
    host = os.getenv("FLASK_HOST", "127.0.0.1")

    logger.info(f"Starting development server on {host}:{port}")
    app.run(debug=debug_mode, port=port, host=host)
