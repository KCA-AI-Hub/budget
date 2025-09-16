"""
Integration test for dashboard overview validation
Tests end-to-end dashboard functionality according to quickstart.md scenarios

This test MUST FAIL initially (TDD approach) until the full system is implemented.
"""
import pytest
import json


class TestDashboardOverviewIntegration:
    """
    Integration tests for dashboard overview functionality

    Tests complete user journey from data entry to dashboard display
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    @pytest.fixture
    def sample_data_setup(self, client):
        """Set up sample data for integration testing"""
        # This will set up test data once the manual data entry endpoint is implemented
        sample_data = {
            "year": 2024,
            "month": 3,
            "business_areas": [
                {
                    "business_area_code": "ai_technology",
                    "revenue": 45000000,
                    "expenses": 32000000
                },
                {
                    "business_area_code": "cloud_services",
                    "revenue": 38000000,
                    "expenses": 28000000
                }
            ],
            "entry_method": "manual",
            "notes": "Integration test data"
        }

        response = client.post('/api/data/manual',
                              data=json.dumps(sample_data),
                              content_type='application/json')

        return response.status_code == 201

    def test_complete_dashboard_workflow(self, client, sample_data_setup):
        """Test complete dashboard workflow from data entry to display"""
        # Step 1: Verify data was entered successfully
        assert sample_data_setup

        # Step 2: Test dashboard summary loads correctly
        summary_response = client.get('/api/dashboard/summary')
        assert summary_response.status_code == 200

        summary_data = json.loads(summary_response.data)
        assert summary_data['success'] is True
        assert summary_data['data']['total_revenue'] > 0
        assert summary_data['data']['total_expenses'] > 0

        # Step 3: Test chart data is generated correctly
        chart_response = client.get('/api/dashboard/charts/monthly-trend?period=3months')
        assert chart_response.status_code == 200

        chart_data = json.loads(chart_response.data)
        assert chart_data['success'] is True
        assert len(chart_data['data']['datasets']) >= 2  # Revenue and expense datasets

        # Step 4: Test business performance data
        performance_response = client.get('/api/dashboard/business-performance')
        assert performance_response.status_code == 200

        performance_data = json.loads(performance_response.data)
        assert performance_data['success'] is True
        assert len(performance_data['data']) > 0

        # Step 5: Verify calculations are correct
        business_areas = performance_data['data']
        for area in business_areas:
            calculated_profit = area['revenue'] - area['expenses']
            assert abs(area['net_profit'] - calculated_profit) < 1

    def test_dashboard_data_consistency(self, client, sample_data_setup):
        """Test that dashboard data is consistent across different endpoints"""
        assert sample_data_setup

        # Get summary data
        summary_response = client.get('/api/dashboard/summary')
        summary_data = json.loads(summary_response.data)['data']

        # Get business performance data
        performance_response = client.get('/api/dashboard/business-performance')
        performance_data = json.loads(performance_response.data)['data']

        # Verify totals match
        total_revenue_from_performance = sum(area['revenue'] for area in performance_data)
        total_expenses_from_performance = sum(area['expenses'] for area in performance_data)

        assert abs(summary_data['total_revenue'] - total_revenue_from_performance) < 1
        assert abs(summary_data['total_expenses'] - total_expenses_from_performance) < 1

    def test_dashboard_empty_state(self, client):
        """Test dashboard behavior with no data"""
        # Without sample data setup, dashboard should handle empty state gracefully

        summary_response = client.get('/api/dashboard/summary')
        assert summary_response.status_code == 200

        summary_data = json.loads(summary_response.data)
        assert summary_data['success'] is True

        # Should have zero values for empty state
        assert summary_data['data']['total_revenue'] == 0
        assert summary_data['data']['total_expenses'] == 0
        assert summary_data['data']['net_profit'] == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])