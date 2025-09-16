"""
SettingsService

Manages user preferences and system configuration settings.
Provides centralized settings management with validation and defaults.
"""
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from models import UserSettings, db


class SettingsService:
    """Service for user settings and preferences management"""

    # Default settings categories and their allowed values
    SETTING_CATEGORIES = {
        'ui': {
            'theme': ['light', 'dark', 'auto'],
            'auto_refresh': [True, False],
            'refresh_interval': ['daily', 'weekly', 'monthly', 'manual'],
            'default_chart_type': ['line', 'bar', 'pie', 'area'],
            'currency_display': ['KRW', 'USD', 'EUR', 'JPY'],
            'date_format': ['YYYY-MM-DD', 'DD/MM/YYYY', 'MM/DD/YYYY'],
            'number_format': ['1,234,567', '1.234.567', '1 234 567'],
            'language': ['ko', 'en', 'ja', 'zh']
        },
        'notifications': {
            'email_enabled': [True, False],
            'email_address': None,  # String validation
            'profit_threshold': None,  # Number validation (0.0-1.0)
            'growth_threshold': None,  # Number validation (0.0-1.0)
            'alert_frequency': ['daily', 'weekly', 'monthly', 'quarterly'],
            'alert_types': ['email', 'dashboard', 'both'],
            'critical_alerts': [True, False],
            'performance_alerts': [True, False]
        },
        'data': {
            'default_currency': ['KRW', 'USD', 'EUR', 'JPY'],
            'fiscal_year_start': list(range(1, 13)),  # Months 1-12
            'auto_backup': [True, False],
            'data_retention_months': list(range(12, 121, 12)),  # 12-120 months in 12-month increments
            'decimal_places': [0, 1, 2, 3, 4],
            'auto_calculate': [True, False],
            'data_validation': ['strict', 'moderate', 'lenient']
        },
        'export': {
            'default_format': ['xlsx', 'csv', 'pdf', 'json'],
            'include_charts': [True, False],
            'include_metadata': [True, False],
            'compression': [True, False],
            'date_range_default': ['current_year', 'last_12_months', 'all_data']
        }
    }

    @staticmethod
    def get_user_settings(user_id: str = 'default') -> Dict[str, Any]:
        """
        Get all settings for a user organized by category.

        Args:
            user_id: User identifier

        Returns:
            Dictionary of settings organized by category
        """
        try:
            settings = UserSettings.get_user_settings(user_id)

            # Ensure all categories exist with defaults
            for category in SettingsService.SETTING_CATEGORIES:
                if category not in settings:
                    settings[category] = {}

            return {
                'success': True,
                'user_id': user_id,
                'settings': settings,
                'last_updated': datetime.now().isoformat()
            }

        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to get user settings: {str(e)}'
            }

    @staticmethod
    def update_setting(user_id: str, category: str, key: str, value: Any) -> Dict[str, Any]:
        """
        Update a specific setting for a user.

        Args:
            user_id: User identifier
            category: Setting category
            key: Setting key
            value: New value

        Returns:
            Update result
        """
        try:
            # Validate category
            if category not in SettingsService.SETTING_CATEGORIES:
                return {
                    'success': False,
                    'error': f'Invalid setting category: {category}. Valid categories: {list(SettingsService.SETTING_CATEGORIES.keys())}'
                }

            # Validate key exists in category
            if key not in SettingsService.SETTING_CATEGORIES[category]:
                return {
                    'success': False,
                    'error': f'Invalid setting key: {key} for category {category}. Valid keys: {list(SettingsService.SETTING_CATEGORIES[category].keys())}'
                }

            # Validate value
            validation_result = SettingsService._validate_setting_value(category, key, value)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': validation_result['error']
                }

            # Determine setting type
            setting_type = SettingsService._get_setting_type(value)

            # Update setting
            setting = UserSettings.set_setting(
                user_id=user_id,
                category=category,
                key=key,
                value=value,
                setting_type=setting_type
            )

            return {
                'success': True,
                'setting': setting.to_dict(),
                'message': f'Setting {category}.{key} updated successfully'
            }

        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to update setting: {str(e)}'
            }

    @staticmethod
    def update_multiple_settings(user_id: str, settings_updates: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Update multiple settings at once.

        Args:
            user_id: User identifier
            settings_updates: Dictionary of category -> {key: value} mappings

        Returns:
            Bulk update result
        """
        results = {
            'success': True,
            'updated_settings': [],
            'failed_updates': [],
            'total_updates': 0,
            'successful_updates': 0
        }

        for category, settings in settings_updates.items():
            for key, value in settings.items():
                results['total_updates'] += 1

                update_result = SettingsService.update_setting(user_id, category, key, value)

                if update_result['success']:
                    results['successful_updates'] += 1
                    results['updated_settings'].append({
                        'category': category,
                        'key': key,
                        'value': value
                    })
                else:
                    results['failed_updates'].append({
                        'category': category,
                        'key': key,
                        'value': value,
                        'error': update_result['error']
                    })

        # Set overall success based on whether any updates failed
        results['success'] = len(results['failed_updates']) == 0

        return results

    @staticmethod
    def reset_settings_to_default(user_id: str, categories: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Reset settings to default values.

        Args:
            user_id: User identifier
            categories: List of categories to reset (all if None)

        Returns:
            Reset operation result
        """
        try:
            if categories is None:
                categories = list(SettingsService.SETTING_CATEGORIES.keys())

            # Validate categories
            invalid_categories = [cat for cat in categories if cat not in SettingsService.SETTING_CATEGORIES]
            if invalid_categories:
                return {
                    'success': False,
                    'error': f'Invalid categories: {invalid_categories}'
                }

            # Delete existing settings for specified categories
            for category in categories:
                UserSettings.query.filter_by(
                    user_id=user_id,
                    setting_category=category
                ).delete()

            db.session.commit()

            # Recreate default settings
            UserSettings.create_default_settings(user_id)

            return {
                'success': True,
                'reset_categories': categories,
                'message': f'Settings reset to defaults for categories: {categories}'
            }

        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': f'Failed to reset settings: {str(e)}'
            }

    @staticmethod
    def get_setting_schema() -> Dict[str, Any]:
        """
        Get the complete settings schema with allowed values.

        Returns:
            Settings schema information
        """
        schema = {}

        for category, settings in SettingsService.SETTING_CATEGORIES.items():
            schema[category] = {}

            for key, allowed_values in settings.items():
                if allowed_values is None:
                    # Custom validation settings
                    if key == 'email_address':
                        schema[category][key] = {
                            'type': 'string',
                            'validation': 'email',
                            'required': False
                        }
                    elif key in ['profit_threshold', 'growth_threshold']:
                        schema[category][key] = {
                            'type': 'number',
                            'min': 0.0,
                            'max': 1.0,
                            'required': True
                        }
                else:
                    schema[category][key] = {
                        'type': SettingsService._infer_type_from_values(allowed_values),
                        'allowed_values': allowed_values,
                        'required': True
                    }

        return {
            'schema': schema,
            'categories': list(SettingsService.SETTING_CATEGORIES.keys()),
            'schema_version': '1.0'
        }

    @staticmethod
    def export_settings(user_id: str) -> Dict[str, Any]:
        """
        Export user settings for backup or transfer.

        Args:
            user_id: User identifier

        Returns:
            Exported settings data
        """
        try:
            settings_result = SettingsService.get_user_settings(user_id)

            if not settings_result['success']:
                return settings_result

            export_data = {
                'user_id': user_id,
                'export_date': datetime.now().isoformat(),
                'settings': settings_result['settings'],
                'schema_version': '1.0'
            }

            return {
                'success': True,
                'export_data': export_data
            }

        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to export settings: {str(e)}'
            }

    @staticmethod
    def import_settings(user_id: str, import_data: Dict[str, Any], overwrite: bool = False) -> Dict[str, Any]:
        """
        Import settings from exported data.

        Args:
            user_id: User identifier
            import_data: Exported settings data
            overwrite: Whether to overwrite existing settings

        Returns:
            Import operation result
        """
        try:
            # Validate import data structure
            required_fields = ['user_id', 'export_date', 'settings', 'schema_version']
            for field in required_fields:
                if field not in import_data:
                    return {
                        'success': False,
                        'error': f'Missing required field in import data: {field}'
                    }

            settings_to_import = import_data['settings']

            # If not overwriting, only import settings that don't exist
            if not overwrite:
                existing_settings = SettingsService.get_user_settings(user_id)
                if existing_settings['success']:
                    existing = existing_settings['settings']
                    # Filter out existing settings
                    for category in list(settings_to_import.keys()):
                        if category in existing:
                            for key in list(settings_to_import[category].keys()):
                                if key in existing[category]:
                                    del settings_to_import[category][key]
                            if not settings_to_import[category]:
                                del settings_to_import[category]

            # Import settings
            import_result = SettingsService.update_multiple_settings(user_id, settings_to_import)

            return {
                'success': import_result['success'],
                'imported_settings': import_result['updated_settings'],
                'failed_imports': import_result['failed_updates'],
                'total_imported': import_result['successful_updates'],
                'import_date': datetime.now().isoformat()
            }

        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to import settings: {str(e)}'
            }

    @staticmethod
    def get_setting_usage_stats() -> Dict[str, Any]:
        """
        Get statistics about setting usage and preferences.

        Returns:
            Setting usage statistics
        """
        try:
            # Get all users' settings
            all_settings = UserSettings.query.all()

            stats = {
                'total_users': len(set(setting.user_id for setting in all_settings)),
                'total_settings': len(all_settings),
                'settings_by_category': {},
                'popular_values': {},
                'last_updated': datetime.now().isoformat()
            }

            # Group by category
            for setting in all_settings:
                category = setting.setting_category
                key = setting.setting_key
                value = setting.setting_value

                if category not in stats['settings_by_category']:
                    stats['settings_by_category'][category] = {}

                if key not in stats['settings_by_category'][category]:
                    stats['settings_by_category'][category][key] = {
                        'count': 0,
                        'values': {}
                    }

                stats['settings_by_category'][category][key]['count'] += 1

                # Track value popularity
                value_str = str(value)
                if value_str not in stats['settings_by_category'][category][key]['values']:
                    stats['settings_by_category'][category][key]['values'][value_str] = 0
                stats['settings_by_category'][category][key]['values'][value_str] += 1

            # Calculate most popular values
            for category in stats['settings_by_category']:
                for key in stats['settings_by_category'][category]:
                    values = stats['settings_by_category'][category][key]['values']
                    if values:
                        most_popular = max(values.items(), key=lambda x: x[1])
                        stats['settings_by_category'][category][key]['most_popular'] = {
                            'value': most_popular[0],
                            'count': most_popular[1]
                        }

            return {
                'success': True,
                'statistics': stats
            }

        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to get usage statistics: {str(e)}'
            }

    # Helper methods

    @staticmethod
    def _validate_setting_value(category: str, key: str, value: Any) -> Dict[str, Any]:
        """Validate a setting value against allowed values"""
        allowed_values = SettingsService.SETTING_CATEGORIES[category][key]

        if allowed_values is None:
            # Custom validation
            if key == 'email_address':
                if value is not None and not SettingsService._is_valid_email(str(value)):
                    return {
                        'valid': False,
                        'error': f'Invalid email address format: {value}'
                    }
            elif key in ['profit_threshold', 'growth_threshold']:
                try:
                    num_value = float(value)
                    if not (0.0 <= num_value <= 1.0):
                        return {
                            'valid': False,
                            'error': f'{key} must be between 0.0 and 1.0, got: {num_value}'
                        }
                except (ValueError, TypeError):
                    return {
                        'valid': False,
                        'error': f'{key} must be a number, got: {type(value)}'
                    }
        else:
            # Check against allowed values
            if value not in allowed_values:
                return {
                    'valid': False,
                    'error': f'Invalid value for {key}: {value}. Allowed values: {allowed_values}'
                }

        return {'valid': True}

    @staticmethod
    def _get_setting_type(value: Any) -> str:
        """Determine the setting type from the value"""
        if isinstance(value, bool):
            return 'boolean'
        elif isinstance(value, (int, float)):
            return 'number'
        elif isinstance(value, str):
            return 'string'
        else:
            return 'json'

    @staticmethod
    def _infer_type_from_values(allowed_values: List[Any]) -> str:
        """Infer the setting type from allowed values"""
        if not allowed_values:
            return 'string'

        first_value = allowed_values[0]
        if isinstance(first_value, bool):
            return 'boolean'
        elif isinstance(first_value, (int, float)):
            return 'number'
        else:
            return 'string'

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        """Simple email validation"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None