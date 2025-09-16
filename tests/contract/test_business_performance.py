"""
Contract test for GET /api/dashboard/business-performance endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json


class TestBusinessPerformanceContract:
    """
    Contract tests for /api/dashboard/business-performance endpoint

    According to API contract specification:
    - Purpose: Get business performance table data
    - Method: GET
    - Query Parameters: year (optional), sort_by (optional), sort_order (optional)
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        # This will fail until the Flask app is created
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    def test_business_performance_success_response_structure(self, client):
        """Test that successful response follows the expected JSON structure"""
        response = client.get('/api/dashboard/business-performance')

        # Should return 200 status code
        assert response.status_code == 200

        # Parse JSON response
        data = json.loads(response.data)

        # Validate top-level response structure
        assert 'success' in data
        assert 'data' in data
        assert data['success'] is True

        # Validate data structure - should be array of business performance objects
        performance_data = data['data']
        assert isinstance(performance_data, list)

        if len(performance_data) > 0:
            # Validate business performance object structure
            business_item = performance_data[0]
            required_fields = [
                'business_area', 'business_area_code', 'revenue', 'expenses',
                'net_profit', 'profit_margin', 'yoy_growth', 'status', 'color_code'
            ]

            for field in required_fields:
                assert field in business_item, f"Missing required field: {field}"

    def test_business_performance_data_types(self, client):
        """Test that response data types match the contract specification"""
        response = client.get('/api/dashboard/business-performance')
        data = json.loads(response.data)
        performance_data = data['data']

        if len(performance_data) > 0:
            business_item = performance_data[0]

            # Validate string fields
            string_fields = ['business_area', 'business_area_code', 'status', 'color_code']
            for field in string_fields:
                assert isinstance(business_item[field], str), \
                    f"Field {field} should be string, got {type(business_item[field])}"

            # Validate numeric fields
            numeric_fields = ['revenue', 'expenses', 'net_profit', 'profit_margin', 'yoy_growth']
            for field in numeric_fields:
                assert isinstance(business_item[field], (int, float)), \
                    f"Field {field} should be numeric, got {type(business_item[field])}"

            # Validate business logic
            assert business_item['revenue'] >= 0
            assert business_item['expenses'] >= 0
            # Net profit can be negative, profit margin can be negative
            assert -100 <= business_item['profit_margin'] <= 100

            # Status should be valid
            assert business_item['status'] in ['growth', 'stable', 'decline']

            # Color code should be valid hex
            assert business_item['color_code'].startswith('#')
            assert len(business_item['color_code']) == 7

    def test_business_performance_with_year_filter(self, client):
        """Test business performance with year query parameter"""
        response = client.get('/api/dashboard/business-performance?year=2024')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

    def test_business_performance_sorting_by_revenue(self, client):
        """Test business performance sorting by revenue"""
        # Test ascending sort
        response = client.get('/api/dashboard/business-performance?sort_by=revenue&sort_order=asc')
        assert response.status_code == 200

        data = json.loads(response.data)
        assert data['success'] is True

        # Test descending sort (default)
        response = client.get('/api/dashboard/business-performance?sort_by=revenue&sort_order=desc')
        assert response.status_code == 200

        data = json.loads(response.data)
        assert data['success'] is True

        # Validate sorting if data is present
        performance_data = data['data']
        if len(performance_data) > 1:
            # Should be sorted by revenue descending
            for i in range(len(performance_data) - 1):
                assert performance_data[i]['revenue'] >= performance_data[i + 1]['revenue']

    def test_business_performance_sorting_by_profit(self, client):
        """Test business performance sorting by profit"""
        response = client.get('/api/dashboard/business-performance?sort_by=profit&sort_order=desc')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

    def test_business_performance_sorting_by_growth_rate(self, client):
        """Test business performance sorting by growth_rate"""
        response = client.get('/api/dashboard/business-performance?sort_by=growth_rate&sort_order=desc')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

    def test_business_performance_invalid_sort_by(self, client):
        """Test error handling for invalid sort_by parameter"""
        response = client.get('/api/dashboard/business-performance?sort_by=invalid_field')

        # Should return 400 Bad Request
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_business_performance_invalid_sort_order(self, client):
        """Test error handling for invalid sort_order parameter"""
        response = client.get('/api/dashboard/business-performance?sort_order=invalid')

        # Should return 400 Bad Request
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_business_performance_invalid_year(self, client):
        """Test error handling for invalid year parameter"""
        response = client.get('/api/dashboard/business-performance?year=invalid')

        # Should return 400 Bad Request
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_business_performance_default_sorting(self, client):
        """Test that default sorting is by revenue descending"""
        response = client.get('/api/dashboard/business-performance')

        assert response.status_code == 200
        data = json.loads(response.data)
        performance_data = data['data']

        # Default should be sorted by revenue descending
        if len(performance_data) > 1:
            for i in range(len(performance_data) - 1):
                assert performance_data[i]['revenue'] >= performance_data[i + 1]['revenue']

    def test_business_performance_business_logic_validation(self, client):
        """Test business logic validation in performance data"""
        response = client.get('/api/dashboard/business-performance')
        data = json.loads(response.data)
        performance_data = data['data']

        for business_item in performance_data:
            # Net profit should equal revenue - expenses
            calculated_profit = business_item['revenue'] - business_item['expenses']
            assert abs(business_item['net_profit'] - calculated_profit) < 1, \
                "Net profit calculation inconsistency"

            # Profit margin should be calculated correctly
            if business_item['revenue'] > 0:
                calculated_margin = (business_item['net_profit'] / business_item['revenue']) * 100
                assert abs(business_item['profit_margin'] - calculated_margin) < 0.01, \
                    "Profit margin calculation inconsistency"

    def test_business_performance_example_data_format(self, client):
        """Test that response data format matches contract example"""
        response = client.get('/api/dashboard/business-performance')
        data = json.loads(response.data)
        performance_data = data['data']

        # Should have data for our 5 business areas (if any data exists)
        expected_business_codes = [
            'ai_technology', 'cloud_services', 'data_analytics',
            'security_solutions', 'other_business'
        ]

        # At least validate structure is correct for any existing data
        for business_item in performance_data:
            assert business_item['business_area_code'] in expected_business_codes or \
                   business_item['business_area_code'].endswith('_technology') or \
                   business_item['business_area_code'].endswith('_services') or \
                   business_item['business_area_code'].endswith('_analytics') or \
                   business_item['business_area_code'].endswith('_solutions') or \
                   business_item['business_area_code'].endswith('_business')

    def test_business_performance_response_headers(self, client):
        """Test that response includes expected headers"""
        response = client.get('/api/dashboard/business-performance')

        # Should include standard API headers
        assert response.headers['Content-Type'] == 'application/json'

    def test_business_performance_performance_target(self, client):
        """Test that response time meets performance target (<200ms)"""
        import time

        start_time = time.time()
        response = client.get('/api/dashboard/business-performance')
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        # Performance target: <200ms according to contract
        assert response_time_ms < 200, f"Response time {response_time_ms}ms exceeds 200ms target"
        assert response.status_code == 200


if __name__ == '__main__':
    pytest.main([__file__, '-v'])