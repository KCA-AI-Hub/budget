import os
import secrets
import hashlib
import logging
from typing import Dict, List, Any, Optional, Tuple
from flask import Flask, request, jsonify, g
from flask_wtf.csrf import CSRFProtect, validate_csrf
# from werkzeug.security import safe_str_cmp  # Removed in newer Werkzeug versions
from functools import wraps
import time

logger = logging.getLogger(__name__)

csrf = CSRFProtect()


class SecurityConfig:
    """Enhanced security configuration for the Budget Management System."""

    # Core security keys
    SECRET_KEY = os.getenv("SECRET_KEY", secrets.token_urlsafe(32))
    WTF_CSRF_SECRET_KEY = os.getenv("WTF_CSRF_SECRET_KEY", secrets.token_urlsafe(32))
    WTF_CSRF_ENABLED = os.getenv("CSRF_ENABLED", "True").lower() == "true"
    WTF_CSRF_TIME_LIMIT = int(os.getenv("CSRF_TIME_LIMIT", "3600"))  # 1 hour

    # File upload security
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", "10485760"))  # 10MB
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "uploads/")

    # Session security
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
    SESSION_COOKIE_HTTPONLY = os.getenv("SESSION_COOKIE_HTTPONLY", "True").lower() == "true"
    SESSION_COOKIE_SAMESITE = os.getenv("SESSION_COOKIE_SAMESITE", "Lax")
    PERMANENT_SESSION_LIFETIME = int(os.getenv("SESSION_LIFETIME", "86400"))  # 24 hours

    # CORS settings
    CORS_ORIGINS = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5000",
        "http://127.0.0.1:5000"
    ]

    # Rate limiting
    RATELIMIT_ENABLED = os.getenv("RATELIMIT_ENABLED", "True").lower() == "true"
    RATELIMIT_DEFAULT = os.getenv("RATELIMIT_DEFAULT", "100 per hour")
    RATELIMIT_STORAGE_URL = os.getenv("RATELIMIT_STORAGE_URL", "memory://")

    # Content Security Policy
    CSP_ENABLED = os.getenv("CSP_ENABLED", "True").lower() == "true"
    CSP_POLICY = {
        'default-src': "'self'",
        'script-src': "'self' 'unsafe-inline' https://cdn.jsdelivr.net",
        'style-src': "'self' 'unsafe-inline' https://cdn.jsdelivr.net",
        'img-src': "'self' data: https:",
        'font-src': "'self' https://fonts.gstatic.com",
        'connect-src': "'self'",
        'frame-ancestors': "'none'",
        'base-uri': "'self'",
        'form-action': "'self'"
    }

    # Security headers
    SECURITY_HEADERS = {
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'DENY',
        'X-XSS-Protection': '1; mode=block',
        'Referrer-Policy': 'strict-origin-when-cross-origin',
        'Permissions-Policy': 'geolocation=(), microphone=(), camera=()',
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains' if SESSION_COOKIE_SECURE else None
    }

    # Input validation
    MAX_JSON_PAYLOAD_SIZE = int(os.getenv("MAX_JSON_PAYLOAD_SIZE", "1048576"))  # 1MB
    ALLOWED_FILE_EXTENSIONS = {'.xlsx', '.xls', '.csv'}
    BLOCKED_FILE_EXTENSIONS = {'.exe', '.bat', '.com', '.cmd', '.scr', '.pif', '.js', '.vbs'}

    # API security
    API_KEY_HEADER = 'X-API-Key'
    API_KEY_ENABLED = os.getenv("API_KEY_ENABLED", "False").lower() == "true"
    VALID_API_KEYS = set(os.getenv("VALID_API_KEYS", "").split(",")) if os.getenv("VALID_API_KEYS") else set()


class RateLimiter:
    """Simple in-memory rate limiter."""

    def __init__(self):
        self.requests = {}
        self.cleanup_interval = 3600  # 1 hour
        self.last_cleanup = time.time()

    def is_allowed(self, identifier: str, limit: int, window: int) -> Tuple[bool, Dict[str, Any]]:
        """
        Check if request is allowed based on rate limit.

        Args:
            identifier: Unique identifier (e.g., IP address)
            limit: Maximum number of requests
            window: Time window in seconds

        Returns:
            Tuple of (is_allowed, rate_limit_info)
        """
        current_time = time.time()

        # Cleanup old entries periodically
        if current_time - self.last_cleanup > self.cleanup_interval:
            self._cleanup_old_entries(current_time)
            self.last_cleanup = current_time

        # Get or create request history for identifier
        if identifier not in self.requests:
            self.requests[identifier] = []

        # Remove old requests outside the window
        self.requests[identifier] = [
            req_time for req_time in self.requests[identifier]
            if current_time - req_time < window
        ]

        # Check if limit exceeded
        current_requests = len(self.requests[identifier])
        is_allowed = current_requests < limit

        if is_allowed:
            self.requests[identifier].append(current_time)

        return is_allowed, {
            'limit': limit,
            'remaining': max(0, limit - current_requests - (1 if is_allowed else 0)),
            'reset_time': int(current_time + window),
            'retry_after': window if not is_allowed else None
        }

    def _cleanup_old_entries(self, current_time: float) -> None:
        """Clean up old entries to prevent memory growth."""
        cutoff_time = current_time - 86400  # 24 hours

        for identifier in list(self.requests.keys()):
            self.requests[identifier] = [
                req_time for req_time in self.requests[identifier]
                if req_time > cutoff_time
            ]

            # Remove empty entries
            if not self.requests[identifier]:
                del self.requests[identifier]


# Global rate limiter instance
rate_limiter = RateLimiter()


def init_security(app: Flask) -> None:
    """Initialize enhanced security settings with Flask app."""
    # Apply security configuration
    for key, value in SecurityConfig.__dict__.items():
        if not key.startswith('_') and isinstance(value, (str, int, bool, list, dict)):
            app.config[key] = value

    # Initialize CSRF protection
    csrf.init_app(app)

    # Create necessary directories
    upload_folder = app.config.get("UPLOAD_FOLDER", "uploads/")
    os.makedirs(upload_folder, exist_ok=True)

    # Register security middleware
    register_security_middleware(app)

    # Register error handlers
    register_security_error_handlers(app)

    logger.info("Security configuration initialized successfully")


def register_security_middleware(app: Flask) -> None:
    """Register security middleware and request handlers."""

    @app.before_request
    def security_before_request():
        """Execute security checks before each request."""
        # Rate limiting
        if SecurityConfig.RATELIMIT_ENABLED:
            client_ip = get_client_ip()
            is_allowed, rate_info = rate_limiter.is_allowed(client_ip, 100, 3600)  # 100 requests per hour

            if not is_allowed:
                response = jsonify({
                    'error': 'Rate limit exceeded',
                    'message': 'Too many requests. Please try again later.',
                    'retry_after': rate_info['retry_after']
                })
                response.status_code = 429
                response.headers['Retry-After'] = str(rate_info['retry_after'])
                return response

            # Add rate limit info to response headers
            g.rate_limit_info = rate_info

        # Content length check for JSON payloads
        if request.is_json and request.content_length:
            if request.content_length > SecurityConfig.MAX_JSON_PAYLOAD_SIZE:
                response = jsonify({
                    'error': 'Payload too large',
                    'message': f'JSON payload exceeds maximum size of {SecurityConfig.MAX_JSON_PAYLOAD_SIZE} bytes'
                })
                response.status_code = 413
                return response

        # API key validation (if enabled)
        if SecurityConfig.API_KEY_ENABLED and request.endpoint and request.endpoint.startswith('api'):
            api_key = request.headers.get(SecurityConfig.API_KEY_HEADER)
            if not api_key or api_key not in SecurityConfig.VALID_API_KEYS:
                response = jsonify({
                    'error': 'Invalid API key',
                    'message': 'Valid API key required for API access'
                })
                response.status_code = 401
                return response

    @app.after_request
    def security_after_request(response):
        """Add security headers to all responses."""
        # Add standard security headers
        for header, value in SecurityConfig.SECURITY_HEADERS.items():
            if value is not None:
                response.headers[header] = value

        # Add Content Security Policy
        if SecurityConfig.CSP_ENABLED:
            csp_header = '; '.join([
                f"{directive} {' '.join(sources) if isinstance(sources, list) else sources}"
                for directive, sources in SecurityConfig.CSP_POLICY.items()
            ])
            response.headers['Content-Security-Policy'] = csp_header

        # Add rate limit headers
        if hasattr(g, 'rate_limit_info'):
            rate_info = g.rate_limit_info
            response.headers['X-RateLimit-Limit'] = str(rate_info['limit'])
            response.headers['X-RateLimit-Remaining'] = str(rate_info['remaining'])
            response.headers['X-RateLimit-Reset'] = str(rate_info['reset_time'])

        # CORS headers for development
        if app.config.get("FLASK_ENV") == "development":
            origin = request.headers.get('Origin')
            if origin in SecurityConfig.CORS_ORIGINS:
                response.headers["Access-Control-Allow-Origin"] = origin
                response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
                response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-CSRFToken"
                response.headers["Access-Control-Allow-Credentials"] = "true"

        # Prevent caching of sensitive responses
        if request.endpoint and any(sensitive in request.endpoint for sensitive in ['api', 'admin', 'settings']):
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'

        return response


def register_security_error_handlers(app: Flask) -> None:
    """Register security-related error handlers."""

    @app.errorhandler(413)
    def handle_file_too_large(e):
        """Handle file upload too large error."""
        return jsonify({
            'error': 'File too large',
            'message': f'File size exceeds the maximum allowed size of {SecurityConfig.MAX_CONTENT_LENGTH} bytes'
        }), 413

    @app.errorhandler(400)
    def handle_csrf_error(e):
        """Handle CSRF token errors."""
        if 'CSRF' in str(e):
            return jsonify({
                'error': 'CSRF token error',
                'message': 'Invalid or missing CSRF token. Please refresh the page and try again.'
            }), 400
        return jsonify({'error': 'Bad request', 'message': str(e)}), 400


def get_client_ip() -> str:
    """Get client IP address, handling proxies."""
    # Check for forwarded IP addresses
    forwarded_ips = request.headers.get('X-Forwarded-For')
    if forwarded_ips:
        return forwarded_ips.split(',')[0].strip()

    # Check for real IP header
    real_ip = request.headers.get('X-Real-IP')
    if real_ip:
        return real_ip

    # Fall back to remote address
    return request.remote_addr or '127.0.0.1'


def validate_file_upload(file) -> Tuple[bool, str]:
    """
    Enhanced file upload validation with security checks.

    Args:
        file: Uploaded file object

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not file or not file.filename:
        return False, "No file provided"

    filename = file.filename.lower()

    # Check for blocked extensions
    file_ext = os.path.splitext(filename)[1]
    if file_ext in SecurityConfig.BLOCKED_FILE_EXTENSIONS:
        return False, f"File type {file_ext} is not allowed for security reasons"

    # Check for allowed extensions
    if file_ext not in SecurityConfig.ALLOWED_FILE_EXTENSIONS:
        allowed = ', '.join(SecurityConfig.ALLOWED_FILE_EXTENSIONS)
        return False, f"File type {file_ext} not allowed. Only {allowed} files are permitted"

    # Check for suspicious filename patterns
    suspicious_patterns = [
        '../', '..\\',  # Path traversal
        '<script', '</script>',  # Script injection
        'javascript:', 'vbscript:',  # Script protocols
    ]

    for pattern in suspicious_patterns:
        if pattern in filename:
            return False, "Filename contains suspicious content"

    # Check filename length
    if len(filename) > 255:
        return False, "Filename is too long"

    # Check for null bytes
    if '\x00' in filename:
        return False, "Filename contains invalid characters"

    return True, "File validation passed"


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe storage.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename
    """
    # Remove or replace dangerous characters
    safe_chars = '-_.() abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    sanitized = ''.join(c if c in safe_chars else '_' for c in filename)

    # Remove multiple consecutive underscores
    while '__' in sanitized:
        sanitized = sanitized.replace('__', '_')

    # Trim underscores from start and end
    sanitized = sanitized.strip('_')

    # Ensure filename is not empty
    if not sanitized:
        sanitized = 'unnamed_file'

    return sanitized


def require_csrf():
    """Decorator to require CSRF token validation."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            try:
                validate_csrf(request.headers.get('X-CSRFToken'))
            except Exception as e:
                return jsonify({
                    'error': 'CSRF validation failed',
                    'message': 'Invalid CSRF token'
                }), 400
            return f(*args, **kwargs)
        return wrapper
    return decorator


def require_api_key():
    """Decorator to require valid API key."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not SecurityConfig.API_KEY_ENABLED:
                return f(*args, **kwargs)

            api_key = request.headers.get(SecurityConfig.API_KEY_HEADER)
            if not api_key or api_key not in SecurityConfig.VALID_API_KEYS:
                return jsonify({
                    'error': 'Invalid API key',
                    'message': 'Valid API key required'
                }), 401
            return f(*args, **kwargs)
        return wrapper
    return decorator


def rate_limit(limit: int = 60, window: int = 3600):
    """
    Decorator for endpoint-specific rate limiting.

    Args:
        limit: Maximum number of requests
        window: Time window in seconds
    """
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not SecurityConfig.RATELIMIT_ENABLED:
                return f(*args, **kwargs)

            client_ip = get_client_ip()
            endpoint_key = f"{client_ip}:{request.endpoint}"

            is_allowed, rate_info = rate_limiter.is_allowed(endpoint_key, limit, window)

            if not is_allowed:
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'message': f'Too many requests to this endpoint. Limit: {limit} per {window//60} minutes',
                    'retry_after': rate_info['retry_after']
                }), 429

            return f(*args, **kwargs)
        return wrapper
    return decorator


def generate_csrf_token() -> str:
    """Generate a new CSRF token."""
    return csrf.generate_csrf()


def validate_input_length(data: Dict[str, Any], max_lengths: Dict[str, int]) -> Tuple[bool, str]:
    """
    Validate input field lengths.

    Args:
        data: Input data dictionary
        max_lengths: Maximum lengths for each field

    Returns:
        Tuple of (is_valid, error_message)
    """
    for field, max_length in max_lengths.items():
        if field in data and isinstance(data[field], str):
            if len(data[field]) > max_length:
                return False, f"Field '{field}' exceeds maximum length of {max_length} characters"

    return True, "Input validation passed"


def hash_sensitive_data(data: str) -> str:
    """
    Hash sensitive data for logging or storage.

    Args:
        data: Sensitive data to hash

    Returns:
        SHA256 hash of the data
    """
    return hashlib.sha256(data.encode()).hexdigest()


# Export security functions and decorators
__all__ = [
    'SecurityConfig',
    'csrf',
    'init_security',
    'validate_file_upload',
    'sanitize_filename',
    'require_csrf',
    'require_api_key',
    'rate_limit',
    'generate_csrf_token',
    'validate_input_length',
    'hash_sensitive_data',
    'get_client_ip'
]
