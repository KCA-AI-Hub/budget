"""
Database initialization script

Creates all tables and populates with initial data.
This script should be run once when setting up the database.
"""
import os
import sys

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config.database import init_db, get_db_config
from models import (
    create_all_tables,
    initialize_default_data,
    validate_database_schema,
    setup_model_relationships
)


def main():
    """Main database initialization function"""
    print("=== Budget Management System - Database Initialization ===\n")

    try:
        # Create a temporary Flask app for database operations
        from flask import Flask
        app = Flask(__name__)

        # Configure database
        config_name = os.getenv('FLASK_ENV', 'development')
        config_class = get_db_config(config_name)
        app.config.from_object(config_class)

        print(f"Using configuration: {config_name}")
        print(f"Database URI: {app.config.get('SQLALCHEMY_DATABASE_URI', 'Not set')}\n")

        # Initialize database
        with app.app_context():
            print("Step 1: Initializing database connection...")
            init_db(app)

            print("Step 2: Setting up model relationships...")
            setup_model_relationships()

            print("Step 3: Creating database tables...")
            if create_all_tables():
                print("✓ Database tables created successfully\n")
            else:
                print("✗ Failed to create database tables")
                return False

            print("Step 4: Initializing default data...")
            if initialize_default_data():
                print("✓ Default data initialized successfully\n")
            else:
                print("✗ Failed to initialize default data")
                return False

            print("Step 5: Validating database schema...")
            validation_results = validate_database_schema()
            for result in validation_results:
                print(result)

            print("\n=== Database Initialization Complete ===")
            print("You can now start the application!")
            return True

    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)