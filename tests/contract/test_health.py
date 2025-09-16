"""
Contract test for GET /api/health endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json


class TestHealthContract:
    """
    Contract tests for GET /api/health endpoint

    According to API contract specification:
    - Purpose: System health check
    - Method: GET
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    def test_health_success_response_structure(self, client):
        """Test that successful response follows the expected JSON structure"""
        response = client.get('/api/health')

        assert response.status_code == 200
        data = json.loads(response.data)

        assert 'success' in data
        assert 'data' in data
        assert data['success'] is True

        health_data = data['data']
        required_fields = ['status', 'database', 'version', 'uptime', 'last_data_update']

        for field in required_fields:
            assert field in health_data, f"Missing required field: {field}"

    def test_health_data_types(self, client):
        """Test that response data types are correct"""
        response = client.get('/api/health')
        data = json.loads(response.data)
        health_data = data['data']

        assert isinstance(health_data['status'], str)
        assert health_data['status'] == 'healthy'
        assert isinstance(health_data['database'], str)
        assert health_data['database'] == 'connected'
        assert isinstance(health_data['version'], str)
        assert isinstance(health_data['uptime'], int)
        assert isinstance(health_data['last_data_update'], str)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])