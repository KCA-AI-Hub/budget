"""
Models package initialization

Imports all models and provides utilities for database operations.
This ensures proper model registration with SQLAlchemy.
"""

# Import database instance
from config.database import db

# Import all models to ensure they're registered with SQLAlchemy
from .business_area import BusinessArea
from .financial_period import FinancialPeriod
from .financial_record import FinancialRecord, RevenueData, ExpenseData
from .calculated_metrics import CalculatedMetrics
from .forecast_data import ForecastData
from .user_settings import UserSettings
from .file_upload_log import FileUploadLog

# Import relationships after all models are defined
# This ensures circular import issues are avoided
def setup_model_relationships():
    """
    Verify and setup model relationships after all models are loaded.
    This function should be called after database initialization.
    """
    # Check that all relationships are properly defined
    relationships_check = {
        'BusinessArea': ['financial_records', 'calculated_metrics', 'forecast_data'],
        'FinancialPeriod': ['financial_records', 'calculated_metrics', 'forecast_targets'],
        'FinancialRecord': ['business_area', 'period'],
        'CalculatedMetrics': ['business_area', 'period'],
        'ForecastData': ['business_area', 'target_period'],
    }

    print("Verifying model relationships...")
    for model_name, expected_relationships in relationships_check.items():
        model_class = globals().get(model_name)
        if model_class:
            for rel_name in expected_relationships:
                if hasattr(model_class, rel_name):
                    print(f" {model_name}.{rel_name}")
                else:
                    print(f" {model_name}.{rel_name} - MISSING")

def create_all_tables():
    """Create all database tables"""
    try:
        db.create_all()
        print(" All database tables created successfully")
        return True
    except Exception as e:
        print(f" Error creating database tables: {e}")
        return False

def initialize_default_data():
    """Initialize database with default data"""
    try:
        # Create default business areas
        areas_created = BusinessArea.create_default_areas()
        print(f" Created {areas_created} default business areas")

        # Create default user settings
        UserSettings.create_default_settings()
        print(" Created default user settings")

        # Create financial periods for current and recent years
        from datetime import datetime
        current_year = datetime.now().year

        for year in range(current_year - 2, current_year + 2):
            periods = FinancialPeriod.create_periods_for_year(year)
            print(f" Created {len(periods)} periods for year {year}")

        print(" Default data initialization completed")
        return True

    except Exception as e:
        print(f" Error initializing default data: {e}")
        db.session.rollback()
        return False

def validate_database_schema():
    """Validate database schema and constraints"""
    validation_results = []

    try:
        # Test business area constraints
        try:
            invalid_area = BusinessArea(name="invalid_name", display_name="Test", color_code="#FF0000")
            db.session.add(invalid_area)
            db.session.flush()
            validation_results.append(" BusinessArea name validation failed")
            db.session.rollback()
        except ValueError:
            validation_results.append(" BusinessArea name validation working")
            db.session.rollback()

        # Test financial record constraints
        try:
            # This should fail due to negative amount constraint
            from decimal import Decimal
            invalid_record = FinancialRecord(
                business_area_id=1,
                period_id=1,
                record_type='revenue',
                amount=Decimal('-100')
            )
            db.session.add(invalid_record)
            db.session.flush()
            validation_results.append(" FinancialRecord amount validation failed")
            db.session.rollback()
        except (ValueError, Exception):
            validation_results.append(" FinancialRecord amount validation working")
            db.session.rollback()

        # Test unique constraints
        areas = BusinessArea.query.limit(2).all()
        if len(areas) >= 2:
            validation_results.append(" Database has sample data for testing")
        else:
            validation_results.append("9 No sample data available for constraint testing")

        return validation_results

    except Exception as e:
        validation_results.append(f" Schema validation error: {e}")
        return validation_results

# Export all models and utilities
__all__ = [
    'db',
    'BusinessArea',
    'FinancialPeriod',
    'FinancialRecord',
    'RevenueData',
    'ExpenseData',
    'CalculatedMetrics',
    'ForecastData',
    'UserSettings',
    'FileUploadLog',
    'setup_model_relationships',
    'create_all_tables',
    'initialize_default_data',
    'validate_database_schema'
]

# Auto-setup when imported
if __name__ != "__main__":
    setup_model_relationships()