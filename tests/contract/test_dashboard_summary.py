"""
Contract test for GET /api/dashboard/summary endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json
from datetime import datetime
from decimal import Decimal


class TestDashboardSummaryContract:
    """
    Contract tests for /api/dashboard/summary endpoint

    According to API contract specification:
    - Purpose: Retrieve dashboard summary cards data
    - Method: GET
    - Authentication: None (single-user system)
    - Query Parameters: year (optional), currency (optional)
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        # This will fail until the Flask app is created
        from backend.src.app import create_app
        from models import db

        app = create_app("testing")
        with app.app_context():
            # Create all database tables for testing
            db.create_all()

            with app.test_client() as client:
                yield client

    def test_dashboard_summary_success_response_structure(self, client):
        """Test that successful response follows the expected JSON structure"""
        response = client.get('/api/dashboard/summary')

        # Should return 200 status code
        assert response.status_code == 200

        # Parse JSON response
        data = json.loads(response.data)

        # Validate top-level response structure
        assert 'success' in data
        assert 'data' in data
        assert 'message' in data
        assert 'timestamp' in data
        assert 'version' in data

        # Success should be True
        assert data['success'] is True

        # Validate data structure according to contract
        summary_data = data['data']
        required_fields = [
            'total_revenue', 'total_expenses', 'net_profit', 'profit_margin',
            'yoy_revenue_growth', 'yoy_expense_growth', 'revenue_trend',
            'expense_trend', 'profit_trend', 'last_updated'
        ]

        for field in required_fields:
            assert field in summary_data, f"Missing required field: {field}"

    def test_dashboard_summary_data_types(self, client):
        """Test that response data types match the contract specification"""
        response = client.get('/api/dashboard/summary')
        data = json.loads(response.data)
        summary_data = data['data']

        # Validate numeric fields are numbers
        numeric_fields = ['total_revenue', 'total_expenses', 'net_profit', 'profit_margin',
                         'yoy_revenue_growth', 'yoy_expense_growth']

        for field in numeric_fields:
            assert isinstance(summary_data[field], (int, float)), \
                f"Field {field} should be numeric, got {type(summary_data[field])}"

        # Validate trend fields are strings
        trend_fields = ['revenue_trend', 'expense_trend', 'profit_trend']
        for field in trend_fields:
            assert isinstance(summary_data[field], str), \
                f"Field {field} should be string, got {type(summary_data[field])}"
            assert summary_data[field] in ['up', 'down', 'stable'], \
                f"Field {field} should be 'up', 'down', or 'stable', got {summary_data[field]}"

        # Validate timestamp format
        assert isinstance(summary_data['last_updated'], str)
        # Should be valid ISO format
        datetime.fromisoformat(summary_data['last_updated'].replace('Z', '+00:00'))

    def test_dashboard_summary_with_year_parameter(self, client):
        """Test dashboard summary with year query parameter"""
        response = client.get('/api/dashboard/summary?year=2024')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

    def test_dashboard_summary_with_currency_parameter(self, client):
        """Test dashboard summary with currency query parameter"""
        response = client.get('/api/dashboard/summary?currency=KRW')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

    def test_dashboard_summary_with_invalid_year(self, client):
        """Test error handling for invalid year parameter"""
        response = client.get('/api/dashboard/summary?year=invalid')

        # Should return 400 Bad Request according to contract
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data
        assert data['error']['code'] == 'VALIDATION_ERROR'

    def test_dashboard_summary_response_headers(self, client):
        """Test that response includes expected headers"""
        response = client.get('/api/dashboard/summary')

        # Should include standard API headers
        assert response.headers['Content-Type'] == 'application/json'
        assert 'X-API-Version' in response.headers
        assert 'X-Response-Time' in response.headers

    def test_dashboard_summary_performance_target(self, client):
        """Test that response time meets performance target (<200ms)"""
        import time

        start_time = time.time()
        response = client.get('/api/dashboard/summary')
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        # Performance target: <200ms according to contract
        assert response_time_ms < 200, f"Response time {response_time_ms}ms exceeds 200ms target"
        assert response.status_code == 200

    def test_dashboard_summary_example_data_format(self, client):
        """Test that response data format matches contract example"""
        response = client.get('/api/dashboard/summary')
        data = json.loads(response.data)
        summary_data = data['data']

        # Verify example values are reasonable (not testing exact values)
        assert summary_data['total_revenue'] >= 0
        assert summary_data['total_expenses'] >= 0
        assert summary_data['profit_margin'] >= -100 and summary_data['profit_margin'] <= 100

        # Net profit should equal revenue - expenses (basic business logic)
        calculated_profit = summary_data['total_revenue'] - summary_data['total_expenses']
        assert abs(summary_data['net_profit'] - calculated_profit) < 1, \
            "Net profit calculation inconsistency"

    def test_dashboard_summary_no_authentication_required(self, client):
        """Test that endpoint doesn't require authentication (single-user system)"""
        # Should work without any authentication headers
        response = client.get('/api/dashboard/summary')

        # Should not return 401 Unauthorized
        assert response.status_code != 401
        assert response.status_code == 200


if __name__ == '__main__':
    pytest.main([__file__, '-v'])