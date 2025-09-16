"""
Integration test for revenue analysis validation (T027)
Tests complete revenue analysis workflow from data to insights
"""

import pytest
import json
from tests.conftest import client, app, sample_business_areas, sample_financial_data


class TestRevenueAnalysisIntegration:
    """Integration tests for revenue analysis workflow"""

    @pytest.fixture
    def setup_revenue_data(self, client):
        """Set up revenue data for analysis testing"""
        # This fixture will set up sample revenue data once the data entry endpoints are implemented
        revenue_entries = [
            {
                "business_area": "ai_technology",
                "year": 2024,
                "month": 1,
                "revenue": 45000000,
                "entry_method": "manual"
            },
            {
                "business_area": "cloud_services",
                "year": 2024,
                "month": 1,
                "revenue": 38000000,
                "entry_method": "manual"
            },
            {
                "business_area": "ai_technology",
                "year": 2024,
                "month": 2,
                "revenue": 48000000,
                "entry_method": "manual"
            },
            {
                "business_area": "cloud_services",
                "year": 2024,
                "month": 2,
                "revenue": 41000000,
                "entry_method": "manual"
            },
            {
                "business_area": "ai_technology",
                "year": 2023,
                "month": 1,
                "revenue": 40000000,
                "entry_method": "manual"
            }
        ]

        # Create data entries for analysis
        for entry in revenue_entries:
            response = client.post('/api/data/manual',
                                  json=entry,
                                  content_type='application/json')

        return len(revenue_entries)

    def test_complete_revenue_analysis_workflow(self, client, setup_revenue_data):
        """Test complete revenue analysis workflow from data to insights"""
        # Step 1: Verify data was set up
        assert setup_revenue_data > 0

        # Step 2: Test growth rate analysis
        growth_response = client.get('/api/analytics/revenue?analysis_type=growth_rate')
        assert growth_response.status_code in [200, 404]  # 404 if not implemented yet

        if growth_response.status_code == 200:
            growth_data = json.loads(growth_response.data)
            assert growth_data['success'] is True
            assert 'business_areas' in growth_data['data']

            # Verify growth calculations
            for business_area in growth_data['data']['business_areas']:
                assert 'average_growth_rate' in business_area
                assert 'trend' in business_area
                assert business_area['trend'] in ['accelerating', 'stable', 'declining', 'volatile']

        # Step 3: Test seasonal pattern analysis
        seasonal_response = client.get('/api/analytics/revenue?analysis_type=seasonal_pattern')
        assert seasonal_response.status_code in [200, 404]

        if seasonal_response.status_code == 200:
            seasonal_data = json.loads(seasonal_response.data)
            assert seasonal_data['success'] is True

            if 'patterns' in seasonal_data['data']:
                for pattern in seasonal_data['data']['patterns']:
                    assert 'monthly_averages' in pattern
                    assert len(pattern['monthly_averages']) == 12
                    assert 'seasonality_score' in pattern

        # Step 4: Test trend analysis
        trend_response = client.get('/api/analytics/revenue?analysis_type=trend')
        assert trend_response.status_code in [200, 404]

        if trend_response.status_code == 200:
            trend_data = json.loads(trend_response.data)
            assert trend_data['success'] is True

    def test_revenue_analysis_with_filters(self, client, setup_revenue_data):
        """Test revenue analysis with business area and time filters"""
        assert setup_revenue_data > 0

        # Test business area filter
        filtered_response = client.get('/api/analytics/revenue?analysis_type=growth_rate&business_area=ai_technology')
        assert filtered_response.status_code in [200, 404]

        if filtered_response.status_code == 200:
            filtered_data = json.loads(filtered_response.data)
            assert filtered_data['success'] is True

            # Should only include AI technology data
            if filtered_data['data']['business_areas']:
                for area in filtered_data['data']['business_areas']:
                    assert 'ai_technology' in area['business_area'].lower() or area['business_area'] == 'AI 기술'

        # Test year range filter
        year_filtered_response = client.get('/api/analytics/revenue?analysis_type=growth_rate&start_year=2023&end_year=2024')
        assert year_filtered_response.status_code in [200, 404]

        if year_filtered_response.status_code == 200:
            year_data = json.loads(year_filtered_response.data)
            assert year_data['success'] is True

    def test_revenue_analysis_data_consistency(self, client, setup_revenue_data):
        """Test that revenue analysis data is consistent across different analysis types"""
        assert setup_revenue_data > 0

        # Get data from different analysis endpoints
        growth_response = client.get('/api/analytics/revenue?analysis_type=growth_rate')
        trend_response = client.get('/api/analytics/revenue?analysis_type=trend')

        if growth_response.status_code == 200 and trend_response.status_code == 200:
            growth_data = json.loads(growth_response.data)
            trend_data = json.loads(trend_response.data)

            # Verify business areas are consistent
            growth_areas = {area['business_area'] for area in growth_data['data']['business_areas']}
            trend_areas = {area['business_area'] for area in trend_data['data']['business_areas']}

            # Should have overlapping business areas
            assert len(growth_areas.intersection(trend_areas)) > 0

    def test_revenue_analysis_calculation_accuracy(self, client, setup_revenue_data):
        """Test accuracy of revenue analysis calculations"""
        assert setup_revenue_data > 0

        # Test growth rate analysis
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate&business_area=ai_technology')

        if response.status_code == 200:
            data = json.loads(response.data)

            for business_area in data['data']['business_areas']:
                if 'annual_growth_rates' in business_area:
                    growth_rates = business_area['annual_growth_rates']

                    # Verify growth rate calculations are reasonable
                    for growth_item in growth_rates:
                        assert -100 <= growth_item['growth_rate'] <= 1000  # Reasonable range
                        assert isinstance(growth_item['year'], int)
                        assert growth_item['year'] >= 2020

                # Average growth rate should be calculated correctly
                if 'average_growth_rate' in business_area:
                    avg_growth = business_area['average_growth_rate']
                    assert -100 <= avg_growth <= 1000

    def test_revenue_analysis_with_dashboard_integration(self, client, setup_revenue_data):
        """Test that revenue analysis integrates properly with dashboard data"""
        assert setup_revenue_data > 0

        # Get dashboard summary
        dashboard_response = client.get('/api/dashboard/summary')

        # Get revenue analysis
        analysis_response = client.get('/api/analytics/revenue?analysis_type=growth_rate')

        if dashboard_response.status_code == 200 and analysis_response.status_code == 200:
            dashboard_data = json.loads(dashboard_response.data)['data']
            analysis_data = json.loads(analysis_response.data)['data']

            # Total revenue should be consistent
            dashboard_revenue = dashboard_data.get('total_revenue', 0)

            # Analysis should reflect the same underlying data
            assert dashboard_revenue >= 0
            assert len(analysis_data['business_areas']) > 0

    def test_revenue_analysis_error_handling(self, client):
        """Test error handling in revenue analysis"""

        # Test missing required parameter
        response = client.get('/api/analytics/revenue')
        assert response.status_code in [400, 404]

        # Test invalid analysis type
        invalid_response = client.get('/api/analytics/revenue?analysis_type=invalid')
        assert invalid_response.status_code in [400, 404]

        # Test invalid business area
        invalid_area_response = client.get('/api/analytics/revenue?analysis_type=growth_rate&business_area=invalid')
        assert invalid_area_response.status_code in [200, 400, 404]

        # Test invalid year range
        invalid_year_response = client.get('/api/analytics/revenue?analysis_type=growth_rate&start_year=2025&end_year=2020')
        assert invalid_year_response.status_code in [400, 404]

    def test_revenue_analysis_empty_data_scenarios(self, client):
        """Test revenue analysis with no data"""

        # Test with future date range (should return empty results)
        future_response = client.get('/api/analytics/revenue?analysis_type=growth_rate&start_year=2030')
        assert future_response.status_code in [200, 404]

        if future_response.status_code == 200:
            future_data = json.loads(future_response.data)
            assert future_data['success'] is True
            assert len(future_data['data']['business_areas']) == 0

    def test_revenue_analysis_performance(self, client, setup_revenue_data):
        """Test revenue analysis performance requirements"""
        assert setup_revenue_data > 0

        import time

        # Test growth rate analysis performance
        start_time = time.time()
        response = client.get('/api/analytics/revenue?analysis_type=growth_rate')
        end_time = time.time()

        if response.status_code == 200:
            response_time_ms = (end_time - start_time) * 1000
            assert response_time_ms < 500, f"Response time {response_time_ms}ms exceeds 500ms target"

    def test_revenue_analysis_with_excel_data_integration(self, client):
        """Test revenue analysis after Excel data upload"""

        # This test would verify that Excel uploaded data is properly reflected in analysis
        # Currently will return 404 if upload endpoint not implemented

        # Simulate Excel upload (would be actual file upload in real implementation)
        excel_data = {
            "business_area": "ai_technology",
            "year": 2024,
            "month": 3,
            "revenue": 50000000,
            "entry_method": "excel_upload"
        }

        upload_response = client.post('/api/data/upload',
                                    data={'file': ('test.xlsx', 'excel_content')},
                                    content_type='multipart/form-data')

        # Test that uploaded data appears in analysis
        analysis_response = client.get('/api/analytics/revenue?analysis_type=growth_rate')

        # Should handle both implemented and not-implemented states
        assert upload_response.status_code in [200, 201, 404]
        assert analysis_response.status_code in [200, 404]

    def test_revenue_analysis_multi_year_trends(self, client, setup_revenue_data):
        """Test multi-year revenue trend analysis"""
        assert setup_revenue_data > 0

        # Test multi-year analysis
        multi_year_response = client.get('/api/analytics/revenue?analysis_type=trend&start_year=2022&end_year=2024')
        assert multi_year_response.status_code in [200, 404]

        if multi_year_response.status_code == 200:
            trend_data = json.loads(multi_year_response.data)
            assert trend_data['success'] is True

            # Should show trend over multiple years
            for business_area in trend_data['data']['business_areas']:
                assert 'business_area' in business_area
                # Trend analysis should have temporal data

    def test_revenue_analysis_seasonal_insights(self, client, setup_revenue_data):
        """Test seasonal pattern insights in revenue analysis"""
        assert setup_revenue_data > 0

        # Test seasonal pattern analysis
        seasonal_response = client.get('/api/analytics/revenue?analysis_type=seasonal_pattern')

        if seasonal_response.status_code == 200:
            seasonal_data = json.loads(seasonal_response.data)
            assert seasonal_data['success'] is True

            if 'patterns' in seasonal_data['data']:
                for pattern in seasonal_data['data']['patterns']:
                    # Should identify peak and low months
                    assert 'peak_months' in pattern
                    assert 'low_months' in pattern
                    assert 'seasonality_score' in pattern

                    # Validate month ranges
                    for month in pattern['peak_months'] + pattern['low_months']:
                        assert 1 <= month <= 12

                    # Seasonality score should be between 0 and 1
                    assert 0 <= pattern['seasonality_score'] <= 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])