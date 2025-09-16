"""
Input Validation Middleware
Provides request validation, sanitization and schema validation
"""

from functools import wraps
from flask import request, jsonify, current_app
import json
import re
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable, Union
import logging

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Custom validation error"""
    def __init__(self, message: str, field: str = None):
        self.message = message
        self.field = field
        super().__init__(self.message)


class RequestValidator:
    """Request validation utility class"""

    @staticmethod
    def validate_json_required() -> Callable:
        """Decorator to ensure request has valid JSON"""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                if not request.is_json:
                    return jsonify({
                        "error": "Content-Type must be application/json",
                        "message": "Request must contain valid JSON data"
                    }), 400

                try:
                    request.get_json(force=True)
                except Exception as e:
                    return jsonify({
                        "error": "Invalid JSON",
                        "message": "Request body contains invalid JSON"
                    }), 400

                return f(*args, **kwargs)
            return decorated_function
        return decorator

    @staticmethod
    def validate_schema(schema: Dict[str, Any]) -> Callable:
        """
        Decorator to validate request JSON against schema

        Schema format:
        {
            "field_name": {
                "required": bool,
                "type": str|int|float|bool|list|dict,
                "min_length": int (for strings),
                "max_length": int (for strings),
                "min_value": int|float (for numbers),
                "max_value": int|float (for numbers),
                "pattern": str (regex for strings),
                "allowed_values": list (enum validation),
                "custom_validator": callable
            }
        }
        """
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                try:
                    data = request.get_json() or {}
                    errors = RequestValidator._validate_data(data, schema)

                    if errors:
                        return jsonify({
                            "error": "Validation failed",
                            "message": "Request data validation failed",
                            "validation_errors": errors
                        }), 400

                    return f(*args, **kwargs)

                except Exception as e:
                    logger.error(f"Schema validation error: {e}")
                    return jsonify({
                        "error": "Validation error",
                        "message": str(e)
                    }), 400

            return decorated_function
        return decorator

    @staticmethod
    def _validate_data(data: Dict[str, Any], schema: Dict[str, Any]) -> List[Dict[str, str]]:
        """Internal method to validate data against schema"""
        errors = []

        # Check required fields
        for field, rules in schema.items():
            if rules.get('required', False) and field not in data:
                errors.append({
                    "field": field,
                    "message": f"Field '{field}' is required"
                })
                continue

            if field not in data:
                continue

            value = data[field]

            # Type validation
            expected_type = rules.get('type')
            if expected_type and not RequestValidator._validate_type(value, expected_type):
                errors.append({
                    "field": field,
                    "message": f"Field '{field}' must be of type {expected_type.__name__}"
                })
                continue

            # String validations
            if isinstance(value, str):
                if 'min_length' in rules and len(value) < rules['min_length']:
                    errors.append({
                        "field": field,
                        "message": f"Field '{field}' must be at least {rules['min_length']} characters"
                    })

                if 'max_length' in rules and len(value) > rules['max_length']:
                    errors.append({
                        "field": field,
                        "message": f"Field '{field}' must be at most {rules['max_length']} characters"
                    })

                if 'pattern' in rules and not re.match(rules['pattern'], value):
                    errors.append({
                        "field": field,
                        "message": f"Field '{field}' does not match required pattern"
                    })

            # Numeric validations
            if isinstance(value, (int, float)):
                if 'min_value' in rules and value < rules['min_value']:
                    errors.append({
                        "field": field,
                        "message": f"Field '{field}' must be at least {rules['min_value']}"
                    })

                if 'max_value' in rules and value > rules['max_value']:
                    errors.append({
                        "field": field,
                        "message": f"Field '{field}' must be at most {rules['max_value']}"
                    })

            # Enum validation
            if 'allowed_values' in rules and value not in rules['allowed_values']:
                errors.append({
                    "field": field,
                    "message": f"Field '{field}' must be one of: {', '.join(map(str, rules['allowed_values']))}"
                })

            # Custom validation
            if 'custom_validator' in rules:
                try:
                    if not rules['custom_validator'](value):
                        errors.append({
                            "field": field,
                            "message": f"Field '{field}' failed custom validation"
                        })
                except Exception as e:
                    errors.append({
                        "field": field,
                        "message": f"Field '{field}' validation error: {str(e)}"
                    })

        return errors

    @staticmethod
    def _validate_type(value: Any, expected_type: type) -> bool:
        """Validate value type"""
        if expected_type == str:
            return isinstance(value, str)
        elif expected_type == int:
            return isinstance(value, int) and not isinstance(value, bool)
        elif expected_type == float:
            return isinstance(value, (int, float)) and not isinstance(value, bool)
        elif expected_type == bool:
            return isinstance(value, bool)
        elif expected_type == list:
            return isinstance(value, list)
        elif expected_type == dict:
            return isinstance(value, dict)
        else:
            return isinstance(value, expected_type)

    @staticmethod
    def validate_query_params(params_schema: Dict[str, Any]) -> Callable:
        """Decorator to validate URL query parameters"""
        def decorator(f):
            @wraps(f)
            def decorated_function(*args, **kwargs):
                errors = []

                for param, rules in params_schema.items():
                    value = request.args.get(param)

                    # Required validation
                    if rules.get('required', False) and not value:
                        errors.append({
                            "parameter": param,
                            "message": f"Query parameter '{param}' is required"
                        })
                        continue

                    if not value:
                        continue

                    # Type conversion and validation
                    expected_type = rules.get('type', str)
                    try:
                        if expected_type == int:
                            value = int(value)
                        elif expected_type == float:
                            value = float(value)
                        elif expected_type == bool:
                            value = value.lower() in ('true', '1', 'yes', 'on')
                    except ValueError:
                        errors.append({
                            "parameter": param,
                            "message": f"Query parameter '{param}' must be of type {expected_type.__name__}"
                        })
                        continue

                    # Enum validation
                    if 'allowed_values' in rules and value not in rules['allowed_values']:
                        errors.append({
                            "parameter": param,
                            "message": f"Query parameter '{param}' must be one of: {', '.join(map(str, rules['allowed_values']))}"
                        })

                if errors:
                    return jsonify({
                        "error": "Query parameter validation failed",
                        "validation_errors": errors
                    }), 400

                return f(*args, **kwargs)

            return decorated_function
        return decorator


# Common validation schemas
BUSINESS_AREA_SCHEMA = {
    "name": {
        "required": True,
        "type": str,
        "min_length": 1,
        "max_length": 100
    },
    "description": {
        "type": str,
        "max_length": 500
    }
}

FINANCIAL_RECORD_SCHEMA = {
    "business_area_id": {
        "required": True,
        "type": int,
        "min_value": 1
    },
    "year": {
        "required": True,
        "type": int,
        "min_value": 2000,
        "max_value": 2100
    },
    "month": {
        "required": True,
        "type": int,
        "min_value": 1,
        "max_value": 12
    },
    "record_type": {
        "required": True,
        "type": str,
        "allowed_values": ["revenue", "expense"]
    },
    "amount": {
        "required": True,
        "type": float,
        "min_value": 0
    },
    "description": {
        "type": str,
        "max_length": 500
    },
    "tags": {
        "type": str,
        "max_length": 200
    }
}

FORECAST_REQUEST_SCHEMA = {
    "forecast_type": {
        "required": True,
        "type": str,
        "allowed_values": ["revenue", "expense", "growth"]
    },
    "business_areas": {
        "required": True,
        "type": list
    },
    "forecast_months": {
        "required": True,
        "type": int,
        "min_value": 1,
        "max_value": 24
    },
    "confidence_level": {
        "type": float,
        "min_value": 0.5,
        "max_value": 0.99
    },
    "model_preferences": {
        "type": list
    }
}

USER_SETTINGS_SCHEMA = {
    "ui": {
        "type": dict
    },
    "notifications": {
        "type": dict
    },
    "data": {
        "type": dict
    }
}


# Custom validators
def validate_year_month(value: str) -> bool:
    """Validate YYYY-MM format"""
    try:
        datetime.strptime(value, '%Y-%m')
        return True
    except ValueError:
        return False


def validate_business_area_exists(area_id: int) -> bool:
    """Validate business area exists in database"""
    from ..models.business_area import BusinessArea
    return BusinessArea.query.get(area_id) is not None


def validate_file_extension(filename: str, allowed_extensions: List[str]) -> bool:
    """Validate file extension"""
    if not filename:
        return False
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions


# Sanitization functions
def sanitize_string(value: str) -> str:
    """Sanitize string input"""
    if not isinstance(value, str):
        return value

    # Remove HTML tags
    import html
    value = html.escape(value)

    # Remove potentially dangerous characters
    value = re.sub(r'[<>"\'\&]', '', value)

    return value.strip()


def sanitize_financial_amount(value: Union[str, int, float]) -> float:
    """Sanitize and validate financial amounts"""
    try:
        if isinstance(value, str):
            # Remove currency symbols and commas
            value = re.sub(r'[,$€£¥]', '', value)
            value = float(value)
        elif isinstance(value, int):
            value = float(value)

        if value < 0:
            raise ValueError("Amount cannot be negative")

        # Round to 2 decimal places for financial accuracy
        return round(value, 2)

    except (ValueError, TypeError):
        raise ValidationError("Invalid amount format")


# Security middleware
def csrf_protect():
    """CSRF protection middleware"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if request.method in ['POST', 'PUT', 'DELETE', 'PATCH']:
                csrf_token = request.headers.get('X-CSRF-Token')
                if not csrf_token:
                    return jsonify({
                        "error": "CSRF token missing",
                        "message": "CSRF token required for this operation"
                    }), 403

                # In a real application, you would validate the CSRF token here
                # For now, we'll accept any non-empty token
                if not csrf_token.strip():
                    return jsonify({
                        "error": "Invalid CSRF token",
                        "message": "CSRF token is invalid"
                    }), 403

            return f(*args, **kwargs)
        return decorated_function
    return decorator


def rate_limit(max_requests: int = 100, per_seconds: int = 60):
    """Basic rate limiting middleware"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # In a real application, you would implement proper rate limiting
            # using Redis or another storage mechanism
            # For now, we'll just log the request
            client_ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
            logger.info(f"Rate limit check for {client_ip}: {request.endpoint}")

            return f(*args, **kwargs)
        return decorated_function
    return decorator