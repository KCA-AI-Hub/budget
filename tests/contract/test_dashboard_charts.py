"""
Contract test for GET /api/dashboard/charts/monthly-trend endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json
from datetime import datetime


class TestDashboardChartsContract:
    """
    Contract tests for /api/dashboard/charts/monthly-trend endpoint

    According to API contract specification:
    - Purpose: Get monthly revenue/expense trend data for charts
    - Method: GET
    - Query Parameters: period (required), business_area (optional), year (optional)
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        # This will fail until the Flask app is created
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    def test_monthly_trend_success_response_structure(self, client):
        """Test that successful response follows the expected JSON structure"""
        response = client.get('/api/dashboard/charts/monthly-trend?period=3months')

        # Should return 200 status code
        assert response.status_code == 200

        # Parse JSON response
        data = json.loads(response.data)

        # Validate top-level response structure
        assert 'success' in data
        assert 'data' in data
        assert data['success'] is True

        # Validate data structure according to contract
        chart_data = data['data']
        required_fields = ['chart_type', 'labels', 'datasets']

        for field in required_fields:
            assert field in chart_data, f"Missing required field: {field}"

        # Validate chart_type
        assert chart_data['chart_type'] == 'line'

        # Validate datasets structure
        assert isinstance(chart_data['datasets'], list)
        assert len(chart_data['datasets']) >= 2  # Revenue and expense datasets

        for dataset in chart_data['datasets']:
            dataset_fields = ['label', 'data', 'backgroundColor', 'borderColor']
            for field in dataset_fields:
                assert field in dataset, f"Missing dataset field: {field}"

    def test_monthly_trend_data_types(self, client):
        """Test that response data types match the contract specification"""
        response = client.get('/api/dashboard/charts/monthly-trend?period=6months')
        data = json.loads(response.data)
        chart_data = data['data']

        # Validate labels are list of strings
        assert isinstance(chart_data['labels'], list)
        for label in chart_data['labels']:
            assert isinstance(label, str)

        # Validate datasets structure
        for dataset in chart_data['datasets']:
            assert isinstance(dataset['label'], str)
            assert isinstance(dataset['data'], list)
            assert isinstance(dataset['backgroundColor'], str)
            assert isinstance(dataset['borderColor'], str)

            # Validate numeric data
            for value in dataset['data']:
                assert isinstance(value, (int, float))

    def test_monthly_trend_required_period_parameter(self, client):
        """Test that period parameter is required"""
        response = client.get('/api/dashboard/charts/monthly-trend')

        # Should return 400 Bad Request for missing required parameter
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_monthly_trend_valid_period_values(self, client):
        """Test valid period parameter values"""
        valid_periods = ['3months', '6months', '12months']

        for period in valid_periods:
            response = client.get(f'/api/dashboard/charts/monthly-trend?period={period}')
            assert response.status_code == 200

            data = json.loads(response.data)
            assert data['success'] is True

    def test_monthly_trend_invalid_period_value(self, client):
        """Test error handling for invalid period parameter"""
        response = client.get('/api/dashboard/charts/monthly-trend?period=invalid')

        # Should return 400 Bad Request
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_monthly_trend_with_business_area_filter(self, client):
        """Test monthly trend with business_area query parameter"""
        response = client.get('/api/dashboard/charts/monthly-trend?period=3months&business_area=ai_technology')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

    def test_monthly_trend_with_year_filter(self, client):
        """Test monthly trend with year query parameter"""
        response = client.get('/api/dashboard/charts/monthly-trend?period=12months&year=2024')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

    def test_monthly_trend_response_headers(self, client):
        """Test that response includes expected headers"""
        response = client.get('/api/dashboard/charts/monthly-trend?period=3months')

        # Should include standard API headers
        assert response.headers['Content-Type'] == 'application/json'

    def test_monthly_trend_example_data_format(self, client):
        """Test that response data matches contract example format"""
        response = client.get('/api/dashboard/charts/monthly-trend?period=3months')
        data = json.loads(response.data)
        chart_data = data['data']

        # Should have at least revenue and expense datasets
        dataset_labels = [ds['label'] for ds in chart_data['datasets']]
        assert '수익' in dataset_labels
        assert '지출' in dataset_labels

        # Data arrays should have same length as labels
        for dataset in chart_data['datasets']:
            assert len(dataset['data']) == len(chart_data['labels'])

    def test_monthly_trend_performance_target(self, client):
        """Test that response time meets performance target (<200ms)"""
        import time

        start_time = time.time()
        response = client.get('/api/dashboard/charts/monthly-trend?period=3months')
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        # Performance target: <200ms according to contract
        assert response_time_ms < 200, f"Response time {response_time_ms}ms exceeds 200ms target"
        assert response.status_code == 200


if __name__ == '__main__':
    pytest.main([__file__, '-v'])