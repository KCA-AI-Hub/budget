import os
import logging
from typing import Dict, Any, Optional
from flask import Flask, g
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text, event
from contextlib import contextmanager

logger = logging.getLogger(__name__)

db = SQLAlchemy()


class DatabaseConfig:
    """Base database configuration."""
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_RECORD_QUERIES = True
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 3600,
        'pool_pre_ping': True
    }


class DevelopmentConfig(DatabaseConfig):
    """Development database configuration."""
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(os.getcwd(), 'instance', 'budget_dev.db')}"
    )
    SQLALCHEMY_ECHO = True
    SQLALCHEMY_ENGINE_OPTIONS = {
        **DatabaseConfig.SQLALCHEMY_ENGINE_OPTIONS,
        'connect_args': {'check_same_thread': False, 'timeout': 20}
    }


class ProductionConfig(DatabaseConfig):
    """Production database configuration."""
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL_PROD",
        "postgresql://user:password@localhost/budget_production"
    )
    SQLALCHEMY_ECHO = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        **DatabaseConfig.SQLALCHEMY_ENGINE_OPTIONS,
        'pool_size': 10,
        'max_overflow': 20
    }


class TestingConfig(DatabaseConfig):
    """Testing database configuration."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ECHO = False


def init_db(app: Flask) -> None:
    """Initialize database with Flask app and enhanced configuration."""
    db.init_app(app)

    with app.app_context():
        # Ensure instance directory exists for SQLite
        instance_dir = os.path.join(os.getcwd(), 'instance')
        os.makedirs(instance_dir, exist_ok=True)

        # Configure SQLite pragmas for better performance
        if 'sqlite' in app.config.get('SQLALCHEMY_DATABASE_URI', ''):
            @event.listens_for(db.engine, "connect")
            def set_sqlite_pragma(dbapi_connection, connection_record):
                cursor = dbapi_connection.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.execute("PRAGMA journal_mode=WAL")
                cursor.execute("PRAGMA synchronous=NORMAL")
                cursor.execute("PRAGMA cache_size=10000")
                cursor.execute("PRAGMA temp_store=MEMORY")
                cursor.close()

        # Create tables if they don't exist
        db.create_all()

        # Verify database connection
        try:
            db.session.execute(text("SELECT 1"))
            db.session.commit()
            logger.info("Database connection and initialization successful")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            raise

    # Register teardown handler
    app.teardown_appcontext(close_db)


def get_db_config(config_name: str = "development") -> type:
    """Get database configuration class by name."""
    configs = {
        "development": DevelopmentConfig,
        "production": ProductionConfig,
        "testing": TestingConfig,
    }
    return configs.get(config_name, DevelopmentConfig)


def close_db(error=None) -> None:
    """Close database session on request teardown."""
    if hasattr(g, 'db_session'):
        g.db_session.close()


def health_check() -> Dict[str, Any]:
    """
    Perform database health check.

    Returns:
        Dictionary with health check results
    """
    try:
        result = db.session.execute(text("SELECT 1"))
        result.fetchone()

        # Get database info
        engine = db.engine
        url_str = str(engine.url)

        # Safely hide password if present
        try:
            if hasattr(engine.url, 'password') and engine.url.password:
                url_str = url_str.replace(str(engine.url.password), '***')
        except:
            url_str = "hidden"

        database_info = {
            "url": url_str,
            "driver": str(engine.url.drivername),
            "pool_size": str(getattr(engine.pool, 'size', 'N/A')),
            "checked_out": str(getattr(engine.pool, 'checkedout', 'N/A'))
        }

        return {
            "status": "healthy",
            "database": database_info
        }

    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@contextmanager
def db_transaction():
    """
    Context manager for database transactions with automatic rollback on error.

    Usage:
        with db_transaction():
            # database operations
            pass
    """
    try:
        db.session.begin()
        yield db.session
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        logger.error(f"Transaction rolled back due to: {e}")
        raise
    finally:
        db.session.close()


def reset_database() -> None:
    """Reset database by dropping and recreating all tables. Use with caution!"""
    logger.warning("Resetting database - all data will be lost!")

    try:
        db.drop_all()
        db.create_all()
        logger.info("Database reset completed successfully")
    except Exception as e:
        logger.error(f"Database reset failed: {e}")
        raise


def create_tables() -> None:
    """Create all database tables."""
    try:
        db.create_all()
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create tables: {e}")
        raise


def drop_tables() -> None:
    """Drop all database tables. Use with caution!"""
    try:
        db.drop_all()
        logger.info("Database tables dropped successfully")
    except Exception as e:
        logger.error(f"Failed to drop tables: {e}")
        raise


# Export commonly used items
__all__ = [
    'db',
    'init_db',
    'get_db_config',
    'health_check',
    'db_transaction',
    'reset_database',
    'create_tables',
    'drop_tables',
    'close_db'
]
