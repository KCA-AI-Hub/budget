"""
Error Handling Middleware
Centralized error handling and logging for the Flask application
"""

from flask import jsonify, request, current_app
import logging
import traceback
from datetime import datetime, timezone
from typing import Dict, Any, Tuple
import sys
import uuid

logger = logging.getLogger(__name__)


class ApplicationError(Exception):
    """Base application error"""
    def __init__(self, message: str, status_code: int = 500, error_code: str = None):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or 'APPLICATION_ERROR'
        super().__init__(self.message)


class ValidationError(ApplicationError):
    """Validation error"""
    def __init__(self, message: str, field: str = None):
        self.field = field
        super().__init__(message, 400, 'VALIDATION_ERROR')


class BusinessLogicError(ApplicationError):
    """Business logic error"""
    def __init__(self, message: str):
        super().__init__(message, 422, 'BUSINESS_LOGIC_ERROR')


class ResourceNotFoundError(ApplicationError):
    """Resource not found error"""
    def __init__(self, resource: str, identifier: str = None):
        message = f"{resource} not found"
        if identifier:
            message += f" with identifier: {identifier}"
        super().__init__(message, 404, 'RESOURCE_NOT_FOUND')


class AuthorizationError(ApplicationError):
    """Authorization error"""
    def __init__(self, message: str = "Access denied"):
        super().__init__(message, 403, 'AUTHORIZATION_ERROR')


class DatabaseError(ApplicationError):
    """Database operation error"""
    def __init__(self, message: str = "Database operation failed"):
        super().__init__(message, 500, 'DATABASE_ERROR')


class ExternalServiceError(ApplicationError):
    """External service error"""
    def __init__(self, service: str, message: str = None):
        msg = f"External service '{service}' error"
        if message:
            msg += f": {message}"
        super().__init__(msg, 503, 'EXTERNAL_SERVICE_ERROR')


def register_error_handlers(app):
    """Register error handlers with Flask app"""

    @app.errorhandler(400)
    def bad_request(error):
        return handle_error(
            error_type="Bad Request",
            message="Invalid request data",
            status_code=400,
            error_code="BAD_REQUEST"
        )

    @app.errorhandler(401)
    def unauthorized(error):
        return handle_error(
            error_type="Unauthorized",
            message="Authentication required",
            status_code=401,
            error_code="UNAUTHORIZED"
        )

    @app.errorhandler(403)
    def forbidden(error):
        return handle_error(
            error_type="Forbidden",
            message="Access denied",
            status_code=403,
            error_code="FORBIDDEN"
        )

    @app.errorhandler(404)
    def not_found(error):
        return handle_error(
            error_type="Not Found",
            message="Requested resource not found",
            status_code=404,
            error_code="NOT_FOUND"
        )

    @app.errorhandler(405)
    def method_not_allowed(error):
        return handle_error(
            error_type="Method Not Allowed",
            message="HTTP method not allowed for this endpoint",
            status_code=405,
            error_code="METHOD_NOT_ALLOWED"
        )

    @app.errorhandler(422)
    def unprocessable_entity(error):
        return handle_error(
            error_type="Unprocessable Entity",
            message="Request data validation failed",
            status_code=422,
            error_code="UNPROCESSABLE_ENTITY"
        )

    @app.errorhandler(429)
    def too_many_requests(error):
        return handle_error(
            error_type="Too Many Requests",
            message="Rate limit exceeded",
            status_code=429,
            error_code="RATE_LIMIT_EXCEEDED"
        )

    @app.errorhandler(500)
    def internal_server_error(error):
        return handle_error(
            error_type="Internal Server Error",
            message="An unexpected error occurred",
            status_code=500,
            error_code="INTERNAL_SERVER_ERROR"
        )

    @app.errorhandler(503)
    def service_unavailable(error):
        return handle_error(
            error_type="Service Unavailable",
            message="Service temporarily unavailable",
            status_code=503,
            error_code="SERVICE_UNAVAILABLE"
        )

    # Custom application errors
    @app.errorhandler(ApplicationError)
    def handle_application_error(error):
        return handle_error(
            error_type=error.__class__.__name__,
            message=error.message,
            status_code=error.status_code,
            error_code=error.error_code,
            field=getattr(error, 'field', None)
        )

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return handle_error(
            error_type="Validation Error",
            message=error.message,
            status_code=error.status_code,
            error_code=error.error_code,
            field=error.field
        )

    @app.errorhandler(BusinessLogicError)
    def handle_business_logic_error(error):
        return handle_error(
            error_type="Business Logic Error",
            message=error.message,
            status_code=error.status_code,
            error_code=error.error_code
        )

    @app.errorhandler(ResourceNotFoundError)
    def handle_resource_not_found_error(error):
        return handle_error(
            error_type="Resource Not Found",
            message=error.message,
            status_code=error.status_code,
            error_code=error.error_code
        )

    @app.errorhandler(DatabaseError)
    def handle_database_error(error):
        return handle_error(
            error_type="Database Error",
            message=error.message,
            status_code=error.status_code,
            error_code=error.error_code
        )

    @app.errorhandler(ExternalServiceError)
    def handle_external_service_error(error):
        return handle_error(
            error_type="External Service Error",
            message=error.message,
            status_code=error.status_code,
            error_code=error.error_code
        )

    # SQLAlchemy errors
    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        # Log the full traceback for debugging
        error_id = str(uuid.uuid4())
        logger.error(f"Unexpected error [{error_id}]: {str(error)}")
        logger.error(f"Traceback [{error_id}]:\n{traceback.format_exc()}")

        # Don't expose internal errors in production
        if current_app.config.get('ENV') == 'production':
            message = "An unexpected error occurred. Please try again later."
        else:
            message = str(error)

        return handle_error(
            error_type="Unexpected Error",
            message=message,
            status_code=500,
            error_code="UNEXPECTED_ERROR",
            error_id=error_id
        )


def handle_error(
    error_type: str,
    message: str,
    status_code: int,
    error_code: str,
    field: str = None,
    error_id: str = None
) -> Tuple[Dict[str, Any], int]:
    """
    Centralized error response handler

    Returns standardized error response format:
    {
        "error": "Error type",
        "message": "Human readable message",
        "error_code": "MACHINE_READABLE_CODE",
        "timestamp": "ISO timestamp",
        "request_id": "unique request ID",
        "details": { optional error details }
    }
    """

    # Generate unique request ID for tracking
    request_id = error_id or str(uuid.uuid4())[:8]

    # Build error response
    error_response = {
        "error": error_type,
        "message": message,
        "error_code": error_code,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": request_id
    }

    # Add optional details
    details = {}

    if field:
        details["field"] = field

    # Add request context in development
    if current_app.config.get('ENV') != 'production':
        details.update({
            "method": request.method,
            "endpoint": request.endpoint,
            "url": request.url,
            "user_agent": request.user_agent.string
        })

    if details:
        error_response["details"] = details

    # Log error with appropriate level
    log_message = f"[{request_id}] {error_type}: {message}"

    if status_code >= 500:
        logger.error(log_message)
    elif status_code >= 400:
        logger.warning(log_message)
    else:
        logger.info(log_message)

    # Add security headers
    response_data = jsonify(error_response)
    response_data.headers['X-Content-Type-Options'] = 'nosniff'
    response_data.headers['X-Frame-Options'] = 'DENY'
    response_data.headers['X-Request-ID'] = request_id

    return response_data, status_code


def log_request_info():
    """Log request information for debugging"""
    if current_app.config.get('ENV') == 'development':
        logger.debug(f"Request: {request.method} {request.url}")
        logger.debug(f"Headers: {dict(request.headers)}")
        if request.is_json:
            logger.debug(f"JSON: {request.get_json()}")


def handle_database_integrity_error(error):
    """Handle SQLAlchemy integrity errors"""
    error_message = str(error.orig)

    if 'UNIQUE constraint failed' in error_message:
        return BusinessLogicError("Record with this information already exists")
    elif 'FOREIGN KEY constraint failed' in error_message:
        return BusinessLogicError("Referenced resource does not exist")
    elif 'NOT NULL constraint failed' in error_message:
        field = error_message.split('.')[-1] if '.' in error_message else 'field'
        return ValidationError(f"Field '{field}' is required", field)
    else:
        return DatabaseError("Database operation failed")


def handle_file_upload_error(error):
    """Handle file upload specific errors"""
    if 'File too large' in str(error):
        return ValidationError("File size exceeds maximum allowed limit")
    elif 'Invalid file type' in str(error):
        return ValidationError("File type not supported")
    elif 'File corrupted' in str(error):
        return ValidationError("File appears to be corrupted")
    else:
        return ApplicationError("File upload failed")


class ErrorReporter:
    """Error reporting utility"""

    @staticmethod
    def report_error(error: Exception, context: Dict[str, Any] = None):
        """Report error to external monitoring service"""
        error_data = {
            "error_type": type(error).__name__,
            "message": str(error),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "context": context or {}
        }

        # In production, you would send this to an error tracking service
        # like Sentry, Rollbar, or Bugsnag
        logger.error(f"Error reported: {error_data}")

    @staticmethod
    def report_performance_issue(operation: str, duration: float, threshold: float = 1.0):
        """Report performance issues"""
        if duration > threshold:
            logger.warning(f"Performance issue: {operation} took {duration:.2f}s (threshold: {threshold}s)")


def create_error_context() -> Dict[str, Any]:
    """Create error context for debugging"""
    return {
        "user_agent": request.user_agent.string,
        "method": request.method,
        "url": request.url,
        "endpoint": request.endpoint,
        "remote_addr": request.remote_addr,
        "content_type": request.content_type,
        "content_length": request.content_length
    }