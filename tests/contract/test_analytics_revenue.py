"""
Contract test for GET /api/analytics/revenue endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json


class TestAnalyticsRevenueContract:
    """
    Contract tests for GET /api/analytics/revenue endpoint

    According to API contract specification:
    - Purpose: Get detailed revenue analysis data
    - Method: GET
    - Query Parameters: business_area (optional), start_year (optional),
                       end_year (optional), analysis_type (required)
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        # This will fail until the Flask app is created
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    def test_revenue_analysis_success_response_structure(self, client):
        """Test that successful response follows the expected JSON structure"""
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate')

        # Should return 200 status code
        assert response.status_code == 200

        # Parse JSON response
        data = json.loads(response.data)

        # Validate top-level response structure
        assert 'success' in data
        assert 'data' in data
        assert data['success'] is True

        # Validate data structure according to contract
        analysis_data = data['data']
        required_fields = ['analysis_type', 'business_areas']

        for field in required_fields:
            assert field in analysis_data, f"Missing required field: {field}"

    def test_revenue_analysis_required_analysis_type(self, client):
        """Test that analysis_type parameter is required"""
        response = client.get('/api/analytics/revenue')

        # Should return 400 Bad Request for missing required parameter
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_revenue_analysis_valid_analysis_types(self, client):
        """Test valid analysis_type parameter values"""
        valid_types = ['growth_rate', 'seasonal_pattern', 'trend']

        for analysis_type in valid_types:
            response = client.get(f'/api/analytics/revenue?analysis_type={analysis_type}')
            assert response.status_code == 200

            data = json.loads(response.data)
            assert data['success'] is True
            assert data['data']['analysis_type'] == analysis_type

    def test_revenue_analysis_invalid_analysis_type(self, client):
        """Test error handling for invalid analysis_type parameter"""
        response = client.get('/api/analytics/revenue?analysis_type=invalid')

        # Should return 400 Bad Request
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_revenue_growth_rate_response_structure(self, client):
        """Test growth_rate analysis response structure"""
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate')
        data = json.loads(response.data)
        analysis_data = data['data']

        assert analysis_data['analysis_type'] == 'growth_rate'
        assert isinstance(analysis_data['business_areas'], list)

        # Validate business area structure if data exists
        if len(analysis_data['business_areas']) > 0:
            business_area = analysis_data['business_areas'][0]
            required_fields = ['business_area', 'annual_growth_rates', 'average_growth_rate', 'trend']

            for field in required_fields:
                assert field in business_area, f"Missing field: {field}"

            # Validate annual_growth_rates structure
            assert isinstance(business_area['annual_growth_rates'], list)
            if len(business_area['annual_growth_rates']) > 0:
                growth_rate_item = business_area['annual_growth_rates'][0]
                assert 'year' in growth_rate_item
                assert 'growth_rate' in growth_rate_item
                assert isinstance(growth_rate_item['year'], int)
                assert isinstance(growth_rate_item['growth_rate'], (int, float))

    def test_revenue_seasonal_pattern_response_structure(self, client):
        """Test seasonal_pattern analysis response structure"""
        response = client.get('/api/analytics/revenue?analysis_type=seasonal_pattern')
        data = json.loads(response.data)
        analysis_data = data['data']

        assert analysis_data['analysis_type'] == 'seasonal_pattern'
        assert 'patterns' in analysis_data

        # Validate patterns structure if data exists
        if len(analysis_data['patterns']) > 0:
            pattern = analysis_data['patterns'][0]
            required_fields = ['business_area', 'monthly_averages', 'peak_months', 'low_months', 'seasonality_score']

            for field in required_fields:
                assert field in pattern, f"Missing field: {field}"

            # Validate data types
            assert isinstance(pattern['monthly_averages'], list)
            assert len(pattern['monthly_averages']) == 12  # 12 months
            assert isinstance(pattern['peak_months'], list)
            assert isinstance(pattern['low_months'], list)
            assert isinstance(pattern['seasonality_score'], (int, float))

            # Validate month ranges
            for month in pattern['peak_months'] + pattern['low_months']:
                assert 1 <= month <= 12

    def test_revenue_trend_analysis_response_structure(self, client):
        """Test trend analysis response structure"""
        response = client.get('/api/analytics/revenue?analysis_type=trend')
        data = json.loads(response.data)
        analysis_data = data['data']

        assert analysis_data['analysis_type'] == 'trend'
        # Trend analysis should have business_areas or similar structure

    def test_revenue_analysis_with_business_area_filter(self, client):
        """Test revenue analysis with business_area query parameter"""
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate&business_area=ai_technology')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

        # Should filter to specific business area
        business_areas = data['data']['business_areas']
        if len(business_areas) > 0:
            # If filtered, should only contain the requested business area
            for area in business_areas:
                assert 'ai_technology' in area['business_area'].lower() or area['business_area'] == 'AI 기술'

    def test_revenue_analysis_with_year_filters(self, client):
        """Test revenue analysis with start_year and end_year parameters"""
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate&start_year=2022&end_year=2024')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

        # Year filters should be applied to analysis
        business_areas = data['data']['business_areas']
        if len(business_areas) > 0:
            business_area = business_areas[0]
            if 'annual_growth_rates' in business_area:
                for growth_item in business_area['annual_growth_rates']:
                    assert 2022 <= growth_item['year'] <= 2024

    def test_revenue_analysis_invalid_year_filters(self, client):
        """Test error handling for invalid year parameters"""
        # Test invalid start_year
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate&start_year=invalid')
        assert response.status_code == 400

        # Test invalid end_year
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate&end_year=invalid')
        assert response.status_code == 400

        # Test end_year before start_year
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate&start_year=2024&end_year=2022')
        assert response.status_code == 400

    def test_revenue_analysis_invalid_business_area(self, client):
        """Test error handling for invalid business_area parameter"""
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate&business_area=invalid_area')

        # Should return 400 Bad Request or empty results
        assert response.status_code in [200, 400]

        if response.status_code == 200:
            data = json.loads(response.data)
            # Should return empty results for invalid business area
            assert len(data['data']['business_areas']) == 0

    def test_revenue_analysis_data_types_validation(self, client):
        """Test that response data types are correct"""
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate')
        data = json.loads(response.data)
        analysis_data = data['data']

        # Validate analysis_type
        assert isinstance(analysis_data['analysis_type'], str)

        # Validate business_areas array
        assert isinstance(analysis_data['business_areas'], list)

        for business_area in analysis_data['business_areas']:
            assert isinstance(business_area['business_area'], str)
            assert isinstance(business_area['average_growth_rate'], (int, float))
            assert isinstance(business_area['trend'], str)

    def test_revenue_analysis_business_logic_validation(self, client):
        """Test business logic validation in revenue analysis"""
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate')
        data = json.loads(response.data)

        for business_area in data['data']['business_areas']:
            # Average growth rate should be reasonable
            avg_growth = business_area['average_growth_rate']
            assert -100 <= avg_growth <= 1000  # Reasonable growth rate range

            # Trend should be valid
            assert business_area['trend'] in ['accelerating', 'stable', 'declining', 'volatile']

    def test_revenue_analysis_response_headers(self, client):
        """Test that response includes expected headers"""
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate')

        # Should include standard API headers
        assert response.headers['Content-Type'] == 'application/json'

    def test_revenue_analysis_performance_target(self, client):
        """Test that response time meets performance target (<500ms)"""
        import time

        start_time = time.time()
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate')
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        # Performance target: <500ms according to contract
        assert response_time_ms < 500, f"Response time {response_time_ms}ms exceeds 500ms target"
        assert response.status_code == 200

    def test_revenue_analysis_empty_data_handling(self, client):
        """Test handling when no data is available"""
        # Test with parameters that might return no data
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate&start_year=2030')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

        # Should return empty business_areas array when no data
        assert isinstance(data['data']['business_areas'], list)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])