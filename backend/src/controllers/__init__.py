"""
Controllers Package

API endpoint controllers for the Budget Management System.
Handles HTTP requests and responses for all application functionality.
"""

from .dashboard_controller import dashboard_bp
from .data_controller import data_bp
from .analytics_controller import analytics_bp
from .forecast_controller import forecast_bp
from .settings_controller import settings_bp

# Blueprint registration list
BLUEPRINTS = [
    dashboard_bp,
    data_bp,
    analytics_bp,
    forecast_bp,
    settings_bp
]

__all__ = [
    'BLUEPRINTS',
    'dashboard_bp',
    'data_bp',
    'analytics_bp',
    'forecast_bp',
    'settings_bp'
]