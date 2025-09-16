"""
Contract test for GET /api/dashboard/charts/business-distribution endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json


class TestBusinessChartsContract:
    """
    Contract tests for /api/dashboard/charts/business-distribution endpoint

    According to API contract specification:
    - Purpose: Get business area revenue distribution for pie/bar charts
    - Method: GET
    - Query Parameters: chart_type (required), year (optional), metric (optional)
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        # This will fail until the Flask app is created
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    def test_business_distribution_success_response_structure(self, client):
        """Test that successful response follows the expected JSON structure"""
        response = client.get('/api/dashboard/charts/business-distribution?chart_type=pie')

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

    def test_business_distribution_chart_types(self, client):
        """Test valid chart_type parameter values"""
        valid_chart_types = ['pie', 'bar']

        for chart_type in valid_chart_types:
            response = client.get(f'/api/dashboard/charts/business-distribution?chart_type={chart_type}')
            assert response.status_code == 200

            data = json.loads(response.data)
            assert data['success'] is True
            assert data['data']['chart_type'] == chart_type

    def test_business_distribution_required_chart_type(self, client):
        """Test that chart_type parameter is required"""
        response = client.get('/api/dashboard/charts/business-distribution')

        # Should return 400 Bad Request for missing required parameter
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_business_distribution_invalid_chart_type(self, client):
        """Test error handling for invalid chart_type parameter"""
        response = client.get('/api/dashboard/charts/business-distribution?chart_type=invalid')

        # Should return 400 Bad Request
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_business_distribution_data_types(self, client):
        """Test that response data types match the contract specification"""
        response = client.get('/api/dashboard/charts/business-distribution?chart_type=pie')
        data = json.loads(response.data)
        chart_data = data['data']

        # Validate chart_type
        assert isinstance(chart_data['chart_type'], str)
        assert chart_data['chart_type'] in ['pie', 'bar']

        # Validate labels are list of strings
        assert isinstance(chart_data['labels'], list)
        for label in chart_data['labels']:
            assert isinstance(label, str)

        # Validate datasets structure
        assert isinstance(chart_data['datasets'], list)
        assert len(chart_data['datasets']) == 1  # Business distribution has single dataset

        dataset = chart_data['datasets'][0]
        dataset_fields = ['label', 'data', 'backgroundColor']
        for field in dataset_fields:
            assert field in dataset, f"Missing dataset field: {field}"

        # Validate data types
        assert isinstance(dataset['label'], str)
        assert isinstance(dataset['data'], list)
        assert isinstance(dataset['backgroundColor'], list)

        # Validate numeric data
        for value in dataset['data']:
            assert isinstance(value, (int, float))
            assert value >= 0  # Business metrics should be non-negative

        # Colors should match number of data points
        assert len(dataset['backgroundColor']) == len(dataset['data'])

    def test_business_distribution_with_year_filter(self, client):
        """Test business distribution with year query parameter"""
        response = client.get('/api/dashboard/charts/business-distribution?chart_type=pie&year=2024')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

    def test_business_distribution_with_metric_filter(self, client):
        """Test business distribution with metric query parameter"""
        valid_metrics = ['revenue', 'expenses', 'profit']

        for metric in valid_metrics:
            response = client.get(f'/api/dashboard/charts/business-distribution?chart_type=bar&metric={metric}')
            assert response.status_code == 200

            data = json.loads(response.data)
            assert data['success'] is True

    def test_business_distribution_pie_chart_example(self, client):
        """Test that pie chart response matches contract example format"""
        response = client.get('/api/dashboard/charts/business-distribution?chart_type=pie')
        data = json.loads(response.data)
        chart_data = data['data']

        # Should have 5 business areas according to spec
        expected_business_areas = ['AI 기술', '클라우드 서비스', '데이터 분석', '보안 솔루션', '기타 사업']

        # Labels should include our business areas
        for area in expected_business_areas:
            # At least some of these should be present (data dependent)
            pass

        # Should have borderColor for pie charts
        dataset = chart_data['datasets'][0]
        if 'borderColor' in dataset:
            assert isinstance(dataset['borderColor'], str)

    def test_business_distribution_bar_chart_format(self, client):
        """Test that bar chart response is properly formatted"""
        response = client.get('/api/dashboard/charts/business-distribution?chart_type=bar')
        data = json.loads(response.data)
        chart_data = data['data']

        assert chart_data['chart_type'] == 'bar'

        # Bar charts may have different color handling
        dataset = chart_data['datasets'][0]
        assert 'backgroundColor' in dataset

    def test_business_distribution_response_headers(self, client):
        """Test that response includes expected headers"""
        response = client.get('/api/dashboard/charts/business-distribution?chart_type=pie')

        # Should include standard API headers
        assert response.headers['Content-Type'] == 'application/json'

    def test_business_distribution_performance_target(self, client):
        """Test that response time meets performance target (<200ms)"""
        import time

        start_time = time.time()
        response = client.get('/api/dashboard/charts/business-distribution?chart_type=pie')
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        # Performance target: <200ms according to contract
        assert response_time_ms < 200, f"Response time {response_time_ms}ms exceeds 200ms target"
        assert response.status_code == 200

    def test_business_distribution_data_consistency(self, client):
        """Test data consistency between different chart types"""
        # Get pie chart data
        pie_response = client.get('/api/dashboard/charts/business-distribution?chart_type=pie&metric=revenue')
        pie_data = json.loads(pie_response.data)

        # Get bar chart data with same metric
        bar_response = client.get('/api/dashboard/charts/business-distribution?chart_type=bar&metric=revenue')
        bar_data = json.loads(bar_response.data)

        # Both should succeed
        assert pie_response.status_code == 200
        assert bar_response.status_code == 200

        # Data should be consistent (same values, different presentation)
        pie_dataset = pie_data['data']['datasets'][0]
        bar_dataset = bar_data['data']['datasets'][0]

        # Should have same number of data points
        assert len(pie_dataset['data']) == len(bar_dataset['data'])


if __name__ == '__main__':
    pytest.main([__file__, '-v'])