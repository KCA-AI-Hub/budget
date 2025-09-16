"""
Contract test for POST /api/data/refresh endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json


class TestDataRefreshContract:
    """
    Contract tests for POST /api/data/refresh endpoint

    According to API contract specification:
    - Purpose: Manually trigger data refresh and recalculations
    - Method: POST
    - Content-Type: application/json
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    @pytest.fixture
    def valid_refresh_request(self):
        """Valid refresh request according to contract"""
        return {
            "refresh_type": "all",
            "business_areas": ["ai_technology"],
            "recalculate_metrics": True
        }

    def test_data_refresh_success_response_structure(self, client, valid_refresh_request):
        """Test that successful response follows the expected JSON structure"""
        response = client.post('/api/data/refresh',
                              data=json.dumps(valid_refresh_request),
                              content_type='application/json')

        assert response.status_code == 200
        data = json.loads(response.data)

        assert 'success' in data
        assert 'data' in data
        assert data['success'] is True

        refresh_data = data['data']
        required_fields = ['refresh_id', 'status', 'processing_time_ms', 'affected_records', 'updated_metrics', 'regenerated_forecasts']

        for field in required_fields:
            assert field in refresh_data, f"Missing required field: {field}"

    def test_data_refresh_types(self, client):
        """Test valid refresh_type values"""
        valid_types = ['all', 'calculations', 'forecasts']

        for refresh_type in valid_types:
            request_data = {
                "refresh_type": refresh_type,
                "recalculate_metrics": True
            }

            response = client.post('/api/data/refresh',
                                  data=json.dumps(request_data),
                                  content_type='application/json')

            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True

    def test_data_refresh_invalid_type(self, client):
        """Test error handling for invalid refresh_type"""
        invalid_request = {
            "refresh_type": "invalid",
            "recalculate_metrics": True
        }

        response = client.post('/api/data/refresh',
                              data=json.dumps(invalid_request),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])