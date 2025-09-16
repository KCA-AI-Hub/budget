"""
Settings Controller

API endpoints for settings management including user preferences,
configuration management, and settings import/export.
"""
from flask import Blueprint, jsonify, request
from datetime import datetime
from services import SettingsService


settings_bp = Blueprint('settings', __name__, url_prefix='/api/settings')


@settings_bp.route('/', methods=['GET'])
def get_user_settings():
    """
    GET /api/settings/
    Get all settings for a user organized by category.

    Query Parameters:
        user_id (optional): User identifier (default: "default")

    Returns:
        JSON response with user settings organized by category
    """
    try:
        # Get user_id parameter (default to "default")
        user_id = request.args.get('user_id', 'default')

        # Get user settings
        result = SettingsService.get_user_settings(user_id)

        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get user settings: {str(e)}'
        }), 500


@settings_bp.route('/', methods=['POST'])
def update_user_settings():
    """
    POST /api/settings/
    Update user settings (single setting or bulk update).

    Request Body for single setting:
        {
            "user_id": "string" (optional, default: "default"),
            "category": "string",
            "key": "string",
            "value": any
        }

    Request Body for bulk update:
        {
            "user_id": "string" (optional, default: "default"),
            "settings": {
                "category1": {
                    "key1": value1,
                    "key2": value2
                },
                "category2": {
                    "key3": value3
                }
            }
        }

    Returns:
        JSON response with update results
    """
    try:
        # Validate request data
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': 'Request must be JSON'
            }), 400

        data = request.get_json()
        user_id = data.get('user_id', 'default')

        # Check if this is a bulk update or single setting update
        if 'settings' in data:
            # Bulk update
            settings_updates = data['settings']

            if not isinstance(settings_updates, dict):
                return jsonify({
                    'success': False,
                    'error': 'settings must be a dictionary'
                }), 400

            # Update multiple settings
            result = SettingsService.update_multiple_settings(user_id, settings_updates)

        elif all(field in data for field in ['category', 'key', 'value']):
            # Single setting update
            category = data['category']
            key = data['key']
            value = data['value']

            # Update single setting
            result = SettingsService.update_setting(user_id, category, key, value)

        else:
            return jsonify({
                'success': False,
                'error': 'Request must contain either "settings" for bulk update or "category", "key", "value" for single update'
            }), 400

        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to update settings: {str(e)}'
        }), 500


@settings_bp.route('/reset', methods=['POST'])
def reset_settings():
    """
    POST /api/settings/reset
    Reset settings to default values.

    Request Body:
        {
            "user_id": "string" (optional, default: "default"),
            "categories": ["string"] (optional, resets all if not provided)
        }

    Returns:
        JSON response with reset operation result
    """
    try:
        # Parse request data (JSON is optional for this endpoint)
        data = {}
        if request.is_json:
            data = request.get_json() or {}

        user_id = data.get('user_id', 'default')
        categories = data.get('categories', None)

        # Validate categories if provided
        if categories is not None:
            if not isinstance(categories, list):
                return jsonify({
                    'success': False,
                    'error': 'categories must be a list of strings'
                }), 400

            if not all(isinstance(cat, str) for cat in categories):
                return jsonify({
                    'success': False,
                    'error': 'All categories must be strings'
                }), 400

        # Reset settings
        result = SettingsService.reset_settings_to_default(user_id, categories)

        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to reset settings: {str(e)}'
        }), 500


@settings_bp.route('/schema', methods=['GET'])
def get_settings_schema():
    """
    GET /api/settings/schema
    Get the complete settings schema with allowed values and validation rules.

    Returns:
        JSON response with settings schema information
    """
    try:
        # Get settings schema
        schema_data = SettingsService.get_setting_schema()

        return jsonify({
            'success': True,
            'data': schema_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get settings schema: {str(e)}'
        }), 500


@settings_bp.route('/export', methods=['GET'])
def export_settings():
    """
    GET /api/settings/export
    Export user settings for backup or transfer.

    Query Parameters:
        user_id (optional): User identifier (default: "default")

    Returns:
        JSON response with exported settings data
    """
    try:
        # Get user_id parameter
        user_id = request.args.get('user_id', 'default')

        # Export settings
        result = SettingsService.export_settings(user_id)

        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to export settings: {str(e)}'
        }), 500


@settings_bp.route('/import', methods=['POST'])
def import_settings():
    """
    POST /api/settings/import
    Import settings from exported data.

    Request Body:
        {
            "user_id": "string" (optional, default: "default"),
            "import_data": {exported_settings_object},
            "overwrite": boolean (optional, default: false)
        }

    Returns:
        JSON response with import operation result
    """
    try:
        # Validate request data
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': 'Request must be JSON'
            }), 400

        data = request.get_json()

        # Validate required fields
        if 'import_data' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing required field: import_data'
            }), 400

        user_id = data.get('user_id', 'default')
        import_data = data['import_data']
        overwrite = data.get('overwrite', False)

        # Validate import_data structure
        if not isinstance(import_data, dict):
            return jsonify({
                'success': False,
                'error': 'import_data must be a dictionary'
            }), 400

        # Validate overwrite parameter
        if not isinstance(overwrite, bool):
            return jsonify({
                'success': False,
                'error': 'overwrite must be a boolean'
            }), 400

        # Import settings
        result = SettingsService.import_settings(user_id, import_data, overwrite)

        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to import settings: {str(e)}'
        }), 500


@settings_bp.route('/usage-stats', methods=['GET'])
def get_usage_statistics():
    """
    GET /api/settings/usage-stats
    Get statistics about setting usage and preferences across all users.

    Returns:
        JSON response with setting usage statistics
    """
    try:
        # Get usage statistics
        result = SettingsService.get_setting_usage_stats()

        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get usage statistics: {str(e)}'
        }), 500


@settings_bp.route('/categories', methods=['GET'])
def get_setting_categories():
    """
    GET /api/settings/categories
    Get list of available setting categories and their descriptions.

    Returns:
        JSON response with category information
    """
    try:
        categories_info = {
            'categories': {
                'ui': {
                    'description': 'User interface preferences and display settings',
                    'settings': [
                        'theme', 'auto_refresh', 'refresh_interval', 'default_chart_type',
                        'currency_display', 'date_format', 'number_format', 'language'
                    ]
                },
                'notifications': {
                    'description': 'Alert and notification preferences',
                    'settings': [
                        'email_enabled', 'email_address', 'profit_threshold', 'growth_threshold',
                        'alert_frequency', 'alert_types', 'critical_alerts', 'performance_alerts'
                    ]
                },
                'data': {
                    'description': 'Data management and processing preferences',
                    'settings': [
                        'default_currency', 'fiscal_year_start', 'auto_backup', 'data_retention_months',
                        'decimal_places', 'auto_calculate', 'data_validation'
                    ]
                },
                'export': {
                    'description': 'Data export and reporting preferences',
                    'settings': [
                        'default_format', 'include_charts', 'include_metadata',
                        'compression', 'date_range_default'
                    ]
                }
            },
            'total_categories': 4,
            'generated_at': datetime.now().isoformat()
        }

        return jsonify({
            'success': True,
            'data': categories_info
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get category information: {str(e)}'
        }), 500


@settings_bp.errorhandler(404)
def settings_not_found(error):
    """Handle 404 errors for settings endpoints"""
    return jsonify({
        'success': False,
        'error': 'Settings endpoint not found'
    }), 404


@settings_bp.errorhandler(500)
def settings_server_error(error):
    """Handle 500 errors for settings endpoints"""
    return jsonify({
        'success': False,
        'error': 'Internal server error in settings service'
    }), 500