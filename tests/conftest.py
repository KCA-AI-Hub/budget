"""
Pytest configuration and shared fixtures for Budget Management System tests

This file provides common test fixtures and configuration for all test modules.
"""
import pytest
import tempfile
import os
from unittest.mock import Mock


@pytest.fixture
def app():
    """
    Create Flask app instance for testing

    This fixture creates a test app configuration with:
    - Testing database (SQLite in memory)
    - CSRF disabled for easier testing
    - Debug mode enabled
    """
    # Mock the app until it's implemented
    # This will be replaced when the actual Flask app is created
    try:
        from backend.src.app import create_app
        app = create_app('testing')
        return app
    except ImportError:
        # Return mock app until implementation is complete
        mock_app = Mock()
        mock_app.config = {
            'TESTING': True,
            'DATABASE_URL': 'sqlite:///:memory:',
            'WTF_CSRF_ENABLED': False,
            'SECRET_KEY': 'test-secret-key'
        }
        return mock_app


@pytest.fixture
def client(app):
    """
    Create Flask test client

    Provides a test client for making HTTP requests to the application
    """
    try:
        return app.test_client()
    except AttributeError:
        # Return mock client until implementation is complete
        mock_client = Mock()
        # Configure mock responses that will fail initially (TDD)
        mock_client.get.return_value = Mock(
            status_code=404,
            data=b'{"success": false, "error": {"code": "NOT_IMPLEMENTED", "message": "Endpoint not implemented yet"}}',
            headers={'Content-Type': 'application/json'}
        )
        return mock_client


@pytest.fixture
def runner(app):
    """
    Create Flask CLI test runner
    """
    try:
        return app.test_cli_runner()
    except AttributeError:
        return Mock()


@pytest.fixture
def temp_db():
    """
    Create temporary database for testing
    """
    db_fd, db_path = tempfile.mkstemp()
    yield db_path
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def sample_business_areas():
    """
    Sample business area data for testing
    """
    return [
        {
            'id': 1,
            'name': 'ai_technology',
            'display_name': 'AI 기술',
            'color_code': '#3B82F6',
            'sort_order': 1,
            'is_active': True
        },
        {
            'id': 2,
            'name': 'cloud_services',
            'display_name': '클라우드 서비스',
            'color_code': '#10B981',
            'sort_order': 2,
            'is_active': True
        },
        {
            'id': 3,
            'name': 'data_analytics',
            'display_name': '데이터 분석',
            'color_code': '#F59E0B',
            'sort_order': 3,
            'is_active': True
        },
        {
            'id': 4,
            'name': 'security_solutions',
            'display_name': '보안 솔루션',
            'color_code': '#EF4444',
            'sort_order': 4,
            'is_active': True
        },
        {
            'id': 5,
            'name': 'other_business',
            'display_name': '기타 사업',
            'color_code': '#8B5CF6',
            'sort_order': 5,
            'is_active': True
        }
    ]


@pytest.fixture
def sample_financial_data():
    """
    Sample financial data for testing dashboard calculations
    """
    return {
        'total_revenue': 1250000000,
        'total_expenses': 950000000,
        'net_profit': 300000000,
        'profit_margin': 24.0,
        'yoy_revenue_growth': 15.5,
        'yoy_expense_growth': 12.3,
        'revenue_trend': 'up',
        'expense_trend': 'up',
        'profit_trend': 'up'
    }


@pytest.fixture
def sample_chart_data():
    """
    Sample chart data for testing chart endpoints
    """
    return {
        'monthly_trend': {
            'chart_type': 'line',
            'labels': ['2024-01', '2024-02', '2024-03'],
            'datasets': [
                {
                    'label': '수익',
                    'data': [100000000, 120000000, 110000000],
                    'backgroundColor': '#3B82F6',
                    'borderColor': '#1E40AF'
                },
                {
                    'label': '지출',
                    'data': [80000000, 90000000, 85000000],
                    'backgroundColor': '#EF4444',
                    'borderColor': '#DC2626'
                }
            ]
        },
        'business_distribution': {
            'chart_type': 'pie',
            'labels': ['AI 기술', '클라우드 서비스', '데이터 분석', '보안 솔루션', '기타 사업'],
            'datasets': [
                {
                    'label': '사업별 수익 비중',
                    'data': [450000000, 320000000, 280000000, 150000000, 50000000],
                    'backgroundColor': ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6'],
                    'borderColor': '#FFFFFF'
                }
            ]
        }
    }


@pytest.fixture
def sample_file_upload():
    """
    Sample file upload data for testing
    """
    return {
        'filename': 'budget_2024.xlsx',
        'size': 2048576,
        'content_type': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    }


def pytest_configure(config):
    """
    Pytest configuration
    """
    # Add custom markers
    config.addinivalue_line(
        "markers", "contract: marks tests as API contract tests"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )
    config.addinivalue_line(
        "markers", "slow: marks tests as slow running"
    )


def pytest_collection_modifyitems(config, items):
    """
    Automatically mark tests based on their location
    """
    for item in items:
        # Mark contract tests
        if "contract" in str(item.fspath):
            item.add_marker(pytest.mark.contract)

        # Mark integration tests
        if "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)

        # Mark unit tests
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)