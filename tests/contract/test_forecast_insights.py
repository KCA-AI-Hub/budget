"""
Contract test for GET /api/forecast/insights endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json


class TestForecastInsightsContract:
    """
    Contract tests for GET /api/forecast/insights endpoint

    According to API contract specification:
    - Purpose: Get AI-generated insights and recommendations
    - Method: GET
    - Query Parameters: forecast_id (optional), business_area (optional), insight_type (optional)
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    def test_forecast_insights_success_response_structure(self, client):
        """Test that successful response follows the expected JSON structure"""
        response = client.get('/api/forecast/insights')

        assert response.status_code == 200
        data = json.loads(response.data)

        assert 'success' in data
        assert 'data' in data
        assert data['success'] is True

        insights_data = data['data']
        assert 'insights' in insights_data
        assert isinstance(insights_data['insights'], list)

    def test_forecast_insights_structure(self, client):
        """Test insight object structure"""
        response = client.get('/api/forecast/insights')
        data = json.loads(response.data)
        insights = data['data']['insights']

        if len(insights) > 0:
            insight = insights[0]
            required_fields = ['type', 'business_area', 'severity', 'title', 'description', 'confidence', 'recommendations']

            for field in required_fields:
                assert field in insight, f"Missing insight field: {field}"

            # Validate data types
            assert isinstance(insight['type'], str)
            assert insight['type'] in ['revenue_outlook', 'risk_warning', 'growth_opportunities']
            assert isinstance(insight['severity'], str)
            assert insight['severity'] in ['positive', 'negative', 'medium', 'high']
            assert isinstance(insight['confidence'], (int, float))
            assert 0 <= insight['confidence'] <= 1
            assert isinstance(insight['recommendations'], list)

    def test_forecast_insights_with_filters(self, client):
        """Test insights with various filter parameters"""
        # Test with forecast_id
        response = client.get('/api/forecast/insights?forecast_id=forecast_123456789')
        assert response.status_code == 200

        # Test with business_area
        response = client.get('/api/forecast/insights?business_area=ai_technology')
        assert response.status_code == 200

        # Test with insight_type
        response = client.get('/api/forecast/insights?insight_type=revenue_outlook')
        assert response.status_code == 200


if __name__ == '__main__':
    pytest.main([__file__, '-v'])