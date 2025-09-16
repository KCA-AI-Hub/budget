"""
UserSettings Model

Stores user preferences and configuration settings.
Uses flexible JSON storage for different setting types.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, UniqueConstraint
from sqlalchemy.orm import validates
from config.database import db


class UserSettings(db.Model):
    """
    UserSettings model for storing user preferences

    Attributes:
        id: Primary key
        user_id: User identifier (default: 'default' for single-user system)
        setting_category: Category of setting ('ui', 'notifications', 'data')
        setting_key: Specific setting key ('theme', 'auto_refresh', etc.)
        setting_value: JSON value storage
        setting_type: Data type ('boolean', 'string', 'number', 'json')
        description: Human-readable description
        is_active: Whether setting is active
        created_at: Record creation timestamp
        updated_at: Last update timestamp
    """

    __tablename__ = 'user_settings'

    # Primary key
    id = Column(Integer, primary_key=True)

    # User and setting identification
    user_id = Column(String(50), nullable=False, default='default')
    setting_category = Column(String(50), nullable=False)
    setting_key = Column(String(100), nullable=False)

    # Setting data
    setting_value = Column(JSON, nullable=False)
    setting_type = Column(String(20), nullable=False)
    description = Column(String(255))
    is_active = Column(Boolean, nullable=False, default=True)

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Unique constraint
    __table_args__ = (
        UniqueConstraint('user_id', 'setting_category', 'setting_key',
                        name='uq_user_settings_user_category_key'),
    )

    # Validation
    @validates('setting_type')
    def validate_setting_type(self, key, setting_type):
        """Validate setting type"""
        valid_types = ['boolean', 'string', 'number', 'json']
        if setting_type not in valid_types:
            raise ValueError(f"Setting type must be one of {valid_types}")
        return setting_type

    def __repr__(self):
        return f"<UserSettings(id={self.id}, category='{self.setting_category}', " \
               f"key='{self.setting_key}', value={self.setting_value})>"

    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'setting_category': self.setting_category,
            'setting_key': self.setting_key,
            'setting_value': self.setting_value,
            'setting_type': self.setting_type,
            'description': self.description,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    @classmethod
    def get_user_settings(cls, user_id='default'):
        """Get all settings for a user organized by category"""
        settings = cls.query.filter_by(user_id=user_id, is_active=True).all()

        result = {}
        for setting in settings:
            if setting.setting_category not in result:
                result[setting.setting_category] = {}
            result[setting.setting_category][setting.setting_key] = setting.setting_value

        return result

    @classmethod
    def create_default_settings(cls, user_id='default'):
        """Create default settings for a user"""
        default_settings = [
            # UI Settings
            {'category': 'ui', 'key': 'theme', 'value': 'light', 'type': 'string', 'desc': 'UI theme'},
            {'category': 'ui', 'key': 'auto_refresh', 'value': True, 'type': 'boolean', 'desc': 'Auto refresh data'},
            {'category': 'ui', 'key': 'refresh_interval', 'value': 'daily', 'type': 'string', 'desc': 'Refresh frequency'},
            {'category': 'ui', 'key': 'default_chart_type', 'value': 'line', 'type': 'string', 'desc': 'Default chart type'},
            {'category': 'ui', 'key': 'currency_display', 'value': 'KRW', 'type': 'string', 'desc': 'Currency display'},

            # Notification Settings
            {'category': 'notifications', 'key': 'email_enabled', 'value': False, 'type': 'boolean', 'desc': 'Email notifications'},
            {'category': 'notifications', 'key': 'email_address', 'value': None, 'type': 'string', 'desc': 'Email address'},
            {'category': 'notifications', 'key': 'profit_threshold', 'value': 0.1, 'type': 'number', 'desc': 'Profit alert threshold'},
            {'category': 'notifications', 'key': 'growth_threshold', 'value': 0.05, 'type': 'number', 'desc': 'Growth alert threshold'},
            {'category': 'notifications', 'key': 'alert_frequency', 'value': 'weekly', 'type': 'string', 'desc': 'Alert frequency'},

            # Data Settings
            {'category': 'data', 'key': 'default_currency', 'value': 'KRW', 'type': 'string', 'desc': 'Default currency'},
            {'category': 'data', 'key': 'fiscal_year_start', 'value': 1, 'type': 'number', 'desc': 'Fiscal year start month'},
            {'category': 'data', 'key': 'auto_backup', 'value': True, 'type': 'boolean', 'desc': 'Automatic backup'},
            {'category': 'data', 'key': 'data_retention_months', 'value': 60, 'type': 'number', 'desc': 'Data retention period'},
        ]

        for setting_data in default_settings:
            cls.set_setting(
                user_id=user_id,
                category=setting_data['category'],
                key=setting_data['key'],
                value=setting_data['value'],
                setting_type=setting_data['type'],
                description=setting_data['desc']
            )

    @classmethod
    def set_setting(cls, user_id, category, key, value, setting_type, description=None):
        """Set a user setting"""
        setting = cls.query.filter_by(
            user_id=user_id,
            setting_category=category,
            setting_key=key
        ).first()

        if setting:
            setting.setting_value = value
            setting.setting_type = setting_type
            setting.updated_at = datetime.utcnow()
            if description:
                setting.description = description
        else:
            setting = cls(
                user_id=user_id,
                setting_category=category,
                setting_key=key,
                setting_value=value,
                setting_type=setting_type,
                description=description
            )
            db.session.add(setting)

        try:
            db.session.commit()
            return setting
        except Exception as e:
            db.session.rollback()
            raise e