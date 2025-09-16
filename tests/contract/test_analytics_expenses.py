"""
Contract test for GET /api/analytics/expenses endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json


class TestAnalyticsExpensesContract:
    """
    Contract tests for GET /api/analytics/expenses endpoint

    According to API contract specification:
    - Purpose: Get detailed expense analysis data
    - Method: GET
    - Query Parameters: business_area (optional), year (optional), analysis_type (required)
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        # This will fail until the Flask app is created
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    def test_expenses_analysis_success_response_structure(self, client):
        """Test that successful response follows the expected JSON structure"""
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios')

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

    def test_expenses_analysis_required_analysis_type(self, client):
        """Test that analysis_type parameter is required"""
        response = client.get('/api/analytics/expenses')

        # Should return 400 Bad Request for missing required parameter
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_expenses_analysis_valid_analysis_types(self, client):
        """Test valid analysis_type parameter values"""
        valid_types = ['category_breakdown', 'efficiency_ratios', 'trend']

        for analysis_type in valid_types:
            response = client.get(f'/api/analytics/expenses?analysis_type={analysis_type}')
            assert response.status_code == 200

            data = json.loads(response.data)
            assert data['success'] is True
            assert data['data']['analysis_type'] == analysis_type

    def test_expenses_analysis_invalid_analysis_type(self, client):
        """Test error handling for invalid analysis_type parameter"""
        response = client.get('/api/analytics/expenses?analysis_type=invalid')

        # Should return 400 Bad Request
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_expenses_efficiency_ratios_response_structure(self, client):
        """Test efficiency_ratios analysis response structure"""
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios')
        data = json.loads(response.data)
        analysis_data = data['data']

        assert analysis_data['analysis_type'] == 'efficiency_ratios'
        assert isinstance(analysis_data['business_areas'], list)

        # Validate business area structure if data exists
        if len(analysis_data['business_areas']) > 0:
            business_area = analysis_data['business_areas'][0]
            required_fields = ['business_area', 'year', 'ratios', 'benchmarks']

            for field in required_fields:
                assert field in business_area, f"Missing field: {field}"

            # Validate ratios structure
            ratios = business_area['ratios']
            expected_ratio_fields = ['personnel_ratio', 'operating_ratio', 'investment_ratio']
            for field in expected_ratio_fields:
                assert field in ratios, f"Missing ratio field: {field}"
                assert isinstance(ratios[field], (int, float))

            # Validate benchmarks structure
            benchmarks = business_area['benchmarks']
            for field in expected_ratio_fields:
                assert field in benchmarks, f"Missing benchmark field: {field}"
                benchmark = benchmarks[field]
                assert 'industry_average' in benchmark
                assert 'status' in benchmark
                assert isinstance(benchmark['industry_average'], (int, float))
                assert benchmark['status'] in ['above_average', 'below_average', 'average']

    def test_expenses_category_breakdown_response_structure(self, client):
        """Test category_breakdown analysis response structure"""
        response = client.get('/api/analytics/expenses?analysis_type=category_breakdown')
        data = json.loads(response.data)
        analysis_data = data['data']

        assert analysis_data['analysis_type'] == 'category_breakdown'
        # Should have business_areas or categories structure

    def test_expenses_trend_analysis_response_structure(self, client):
        """Test trend analysis response structure"""
        response = client.get('/api/analytics/expenses?analysis_type=trend')
        data = json.loads(response.data)
        analysis_data = data['data']

        assert analysis_data['analysis_type'] == 'trend'
        # Should have business_areas or trend data structure

    def test_expenses_analysis_with_business_area_filter(self, client):
        """Test expenses analysis with business_area query parameter"""
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios&business_area=ai_technology')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

        # Should filter to specific business area
        business_areas = data['data']['business_areas']
        if len(business_areas) > 0:
            # If filtered, should only contain the requested business area
            for area in business_areas:
                assert 'ai_technology' in area['business_area'].lower() or area['business_area'] == 'AI 기술'

    def test_expenses_analysis_with_year_filter(self, client):
        """Test expenses analysis with year parameter"""
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios&year=2024')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

        # Year filter should be applied
        business_areas = data['data']['business_areas']
        if len(business_areas) > 0:
            for business_area in business_areas:
                if 'year' in business_area:
                    assert business_area['year'] == 2024

    def test_expenses_analysis_invalid_year_filter(self, client):
        """Test error handling for invalid year parameter"""
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios&year=invalid')
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False

        # Test year out of range
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios&year=2019')
        assert response.status_code == 400

    def test_expenses_analysis_invalid_business_area(self, client):
        """Test error handling for invalid business_area parameter"""
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios&business_area=invalid_area')

        # Should return 400 Bad Request or empty results
        assert response.status_code in [200, 400]

        if response.status_code == 200:
            data = json.loads(response.data)
            # Should return empty results for invalid business area
            assert len(data['data']['business_areas']) == 0

    def test_expenses_analysis_data_types_validation(self, client):
        """Test that response data types are correct"""
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios')
        data = json.loads(response.data)
        analysis_data = data['data']

        # Validate analysis_type
        assert isinstance(analysis_data['analysis_type'], str)

        # Validate business_areas array
        assert isinstance(analysis_data['business_areas'], list)

        for business_area in analysis_data['business_areas']:
            assert isinstance(business_area['business_area'], str)
            if 'year' in business_area:
                assert isinstance(business_area['year'], int)

    def test_expenses_efficiency_ratios_calculations(self, client):
        """Test business logic validation in efficiency ratios"""
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios')
        data = json.loads(response.data)

        for business_area in data['data']['business_areas']:
            if 'ratios' in business_area:
                ratios = business_area['ratios']

                # All ratios should be percentages (0-100)
                for ratio_name, ratio_value in ratios.items():
                    assert 0 <= ratio_value <= 100, f"{ratio_name} should be between 0-100%"

                # Sum of all ratios should be approximately 100% (within tolerance)
                total_ratio = sum(ratios.values())
                assert 95 <= total_ratio <= 105, f"Total ratios should sum to ~100%, got {total_ratio}%"

    def test_expenses_benchmark_comparisons(self, client):
        """Test benchmark comparison logic"""
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios')
        data = json.loads(response.data)

        for business_area in data['data']['business_areas']:
            if 'ratios' in business_area and 'benchmarks' in business_area:
                ratios = business_area['ratios']
                benchmarks = business_area['benchmarks']

                for ratio_name in ratios:
                    if ratio_name in benchmarks:
                        actual = ratios[ratio_name]
                        benchmark = benchmarks[ratio_name]
                        industry_avg = benchmark['industry_average']
                        status = benchmark['status']

                        # Status should reflect comparison with industry average
                        if status == 'above_average':
                            assert actual > industry_avg * 1.05  # Some tolerance
                        elif status == 'below_average':
                            assert actual < industry_avg * 0.95
                        # 'average' would be within tolerance range

    def test_expenses_analysis_response_headers(self, client):
        """Test that response includes expected headers"""
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios')

        # Should include standard API headers
        assert response.headers['Content-Type'] == 'application/json'

    def test_expenses_analysis_performance_target(self, client):
        """Test that response time meets performance target (<500ms)"""
        import time

        start_time = time.time()
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios')
        end_time = time.time()

        response_time_ms = (end_time - start_time) * 1000

        # Performance target: <500ms according to contract
        assert response_time_ms < 500, f"Response time {response_time_ms}ms exceeds 500ms target"
        assert response.status_code == 200

    def test_expenses_analysis_empty_data_handling(self, client):
        """Test handling when no data is available"""
        # Test with parameters that might return no data
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios&year=2030')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True

        # Should return empty business_areas array when no data
        assert isinstance(data['data']['business_areas'], list)

    def test_expenses_analysis_all_business_areas(self, client):
        """Test that analysis covers all valid business areas"""
        response = client.get('/api/analytics/expenses?analysis_type=efficiency_ratios')
        data = json.loads(response.data)

        # Should have analysis for standard business areas (if data exists)
        expected_areas = ['AI 기술', '클라우드 서비스', '데이터 분석', '보안 솔루션', '기타 사업']
        actual_areas = [area['business_area'] for area in data['data']['business_areas']]

        # At least some expected areas should be present (if any data exists)
        if actual_areas:
            has_expected_areas = any(area in expected_areas for area in actual_areas)
            assert has_expected_areas, "Should include standard business areas"

    def test_expenses_category_breakdown_structure(self, client):
        """Test category breakdown specific structure"""
        response = client.get('/api/analytics/expenses?analysis_type=category_breakdown')
        data = json.loads(response.data)

        # Category breakdown should show expense categories
        # Structure may vary but should be logical for expense categorization
        assert data['success'] is True
        assert 'business_areas' in data['data'] or 'categories' in data['data']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])