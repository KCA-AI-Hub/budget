"""
Contract test for POST /api/data/manual endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json


class TestDataManualContract:
    """
    Contract tests for POST /api/data/manual endpoint

    According to API contract specification:
    - Purpose: Save manually entered financial data
    - Method: POST
    - Content-Type: application/json
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        # This will fail until the Flask app is created
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    @pytest.fixture
    def valid_manual_data(self):
        """Valid manual data entry according to contract"""
        return {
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
            "notes": "Q1 2024 manual entry"
        }

    def test_manual_data_success_response_structure(self, client, valid_manual_data):
        """Test that successful response follows the expected JSON structure"""
        response = client.post('/api/data/manual',
                              data=json.dumps(valid_manual_data),
                              content_type='application/json')

        # Should return 201 Created status code
        assert response.status_code == 201

        # Parse JSON response
        data = json.loads(response.data)

        # Validate top-level response structure
        assert 'success' in data
        assert 'data' in data
        assert data['success'] is True

        # Validate data structure according to contract
        response_data = data['data']
        required_fields = ['records_saved', 'period', 'validation_errors', 'warnings']

        for field in required_fields:
            assert field in response_data, f"Missing required field: {field}"

    def test_manual_data_response_data_types(self, client, valid_manual_data):
        """Test that response data types match the contract specification"""
        response = client.post('/api/data/manual',
                              data=json.dumps(valid_manual_data),
                              content_type='application/json')

        data = json.loads(response.data)
        response_data = data['data']

        # Validate data types
        assert isinstance(response_data['records_saved'], int)
        assert isinstance(response_data['period'], str)
        assert isinstance(response_data['validation_errors'], list)
        assert isinstance(response_data['warnings'], list)

        # Validate period format
        assert '2024년 3월' in response_data['period'] or \
               response_data['period'] == '2024년 3월'

    def test_manual_data_required_fields(self, client):
        """Test validation for required fields"""
        # Test missing year
        invalid_data = {
            "month": 3,
            "business_areas": []
        }

        response = client.post('/api/data/manual',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data
        assert data['error']['code'] == 'VALIDATION_ERROR'

    def test_manual_data_year_validation(self, client):
        """Test year validation rules"""
        # Test invalid year (too low)
        invalid_data = {
            "year": 2019,
            "month": 3,
            "business_areas": [
                {
                    "business_area_code": "ai_technology",
                    "revenue": 45000000,
                    "expenses": 32000000
                }
            ]
        }

        response = client.post('/api/data/manual',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False

        # Test invalid year (too high)
        invalid_data['year'] = 2031
        response = client.post('/api/data/manual',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400

    def test_manual_data_month_validation(self, client):
        """Test month validation rules"""
        # Test invalid month (too low)
        invalid_data = {
            "year": 2024,
            "month": 0,
            "business_areas": [
                {
                    "business_area_code": "ai_technology",
                    "revenue": 45000000,
                    "expenses": 32000000
                }
            ]
        }

        response = client.post('/api/data/manual',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400

        # Test invalid month (too high)
        invalid_data['month'] = 13
        response = client.post('/api/data/manual',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400

    def test_manual_data_business_area_validation(self, client):
        """Test business area data validation"""
        # Test invalid business area code
        invalid_data = {
            "year": 2024,
            "month": 3,
            "business_areas": [
                {
                    "business_area_code": "invalid_area",
                    "revenue": 45000000,
                    "expenses": 32000000
                }
            ]
        }

        response = client.post('/api/data/manual',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False

    def test_manual_data_negative_amounts_validation(self, client):
        """Test that negative amounts are rejected"""
        # Test negative revenue
        invalid_data = {
            "year": 2024,
            "month": 3,
            "business_areas": [
                {
                    "business_area_code": "ai_technology",
                    "revenue": -45000000,
                    "expenses": 32000000
                }
            ]
        }

        response = client.post('/api/data/manual',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400

        # Test negative expenses
        invalid_data['business_areas'][0]['revenue'] = 45000000
        invalid_data['business_areas'][0]['expenses'] = -32000000

        response = client.post('/api/data/manual',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400

    def test_manual_data_duplicate_period_conflict(self, client, valid_manual_data):
        """Test handling of duplicate data for same period"""
        # First submission should succeed
        response1 = client.post('/api/data/manual',
                               data=json.dumps(valid_manual_data),
                               content_type='application/json')

        # Second submission for same period should return conflict
        response2 = client.post('/api/data/manual',
                               data=json.dumps(valid_manual_data),
                               content_type='application/json')

        # First should succeed, second should conflict
        assert response1.status_code == 201
        assert response2.status_code == 409

        data2 = json.loads(response2.data)
        assert data2['success'] is False
        assert data2['error']['code'] == 'BUSINESS_RULE_VIOLATION'

    def test_manual_data_valid_business_area_codes(self, client):
        """Test all valid business area codes"""
        valid_codes = [
            'ai_technology', 'cloud_services', 'data_analytics',
            'security_solutions', 'other_business'
        ]

        for code in valid_codes:
            valid_data = {
                "year": 2024,
                "month": 3,
                "business_areas": [
                    {
                        "business_area_code": code,
                        "revenue": 45000000,
                        "expenses": 32000000
                    }
                ]
            }

            response = client.post('/api/data/manual',
                                  data=json.dumps(valid_data),
                                  content_type='application/json')

            # Should accept all valid codes
            assert response.status_code in [201, 409]  # 409 if duplicate

    def test_manual_data_content_type_validation(self, client, valid_manual_data):
        """Test that Content-Type header is validated"""
        # Test without proper Content-Type
        response = client.post('/api/data/manual',
                              data=json.dumps(valid_manual_data))

        # Should require application/json
        assert response.status_code == 400

    def test_manual_data_empty_business_areas(self, client):
        """Test handling of empty business areas array"""
        invalid_data = {
            "year": 2024,
            "month": 3,
            "business_areas": []
        }

        response = client.post('/api/data/manual',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False

    def test_manual_data_response_headers(self, client, valid_manual_data):
        """Test that response includes expected headers"""
        response = client.post('/api/data/manual',
                              data=json.dumps(valid_manual_data),
                              content_type='application/json')

        # Should include standard API headers
        assert response.headers['Content-Type'] == 'application/json'

    def test_manual_data_records_count_accuracy(self, client, valid_manual_data):
        """Test that records_saved count is accurate"""
        response = client.post('/api/data/manual',
                              data=json.dumps(valid_manual_data),
                              content_type='application/json')

        assert response.status_code == 201
        data = json.loads(response.data)

        # Should save 2 business areas × 2 record types = 4 records
        expected_records = len(valid_manual_data['business_areas']) * 2
        assert data['data']['records_saved'] == expected_records


if __name__ == '__main__':
    pytest.main([__file__, '-v'])