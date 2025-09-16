"""
Contract test for POST /api/data/upload/confirm endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json


class TestUploadConfirmContract:
    """
    Contract tests for POST /api/data/upload/confirm endpoint

    According to API contract specification:
    - Purpose: Confirm and finalize Excel data import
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
    def valid_confirm_data(self):
        """Valid upload confirmation data according to contract"""
        return {
            "upload_id": "upload_123456789",
            "confirmed_data": [
                {
                    "row_number": 2,
                    "year": 2024,
                    "month": 1,
                    "business_area_code": "ai_technology",
                    "revenue": 40000000,
                    "expenses": 28000000,
                    "confirmed": True
                },
                {
                    "row_number": 3,
                    "year": 2024,
                    "month": 1,
                    "business_area_code": "cloud_services",
                    "revenue": 35000000,
                    "expenses": 25000000,
                    "confirmed": True
                }
            ]
        }

    def test_upload_confirm_success_response_structure(self, client, valid_confirm_data):
        """Test that successful response follows the expected JSON structure"""
        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(valid_confirm_data),
                              content_type='application/json')

        # Should return 201 Created status code
        assert response.status_code == 201

        # Parse JSON response
        data = json.loads(response.data)

        # Validate top-level response structure
        assert 'success' in data
        assert 'data' in data
        assert data['success'] is True

        # Should follow same structure as final import response
        response_data = data['data']
        expected_fields = ['import_summary', 'affected_periods']

        for field in expected_fields:
            assert field in response_data, f"Missing required field: {field}"

    def test_upload_confirm_required_fields(self, client):
        """Test validation for required fields"""
        # Test missing upload_id
        invalid_data = {
            "confirmed_data": []
        }

        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

        # Test missing confirmed_data
        invalid_data = {
            "upload_id": "upload_123456789"
        }

        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400

    def test_upload_confirm_upload_id_validation(self, client):
        """Test upload_id validation"""
        # Test invalid upload_id format
        invalid_data = {
            "upload_id": "invalid_id",
            "confirmed_data": [
                {
                    "row_number": 2,
                    "year": 2024,
                    "month": 1,
                    "business_area_code": "ai_technology",
                    "revenue": 40000000,
                    "expenses": 28000000,
                    "confirmed": True
                }
            ]
        }

        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        # Should return 400 for invalid upload_id
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False

        # Test non-existent upload_id
        invalid_data['upload_id'] = "upload_nonexistent123"
        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        # Should return 404 for non-existent upload_id
        assert response.status_code == 404

    def test_upload_confirm_confirmed_data_structure(self, client, valid_confirm_data):
        """Test confirmed_data structure validation"""
        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(valid_confirm_data),
                              content_type='application/json')

        # Validate that each confirmed_data item has required fields
        for confirmed_item in valid_confirm_data['confirmed_data']:
            required_fields = [
                'row_number', 'year', 'month', 'business_area_code',
                'revenue', 'expenses', 'confirmed'
            ]
            for field in required_fields:
                assert field in confirmed_item, f"Missing field {field} in confirmed_data item"

    def test_upload_confirm_data_type_validation(self, client):
        """Test data type validation for confirmed_data"""
        invalid_data = {
            "upload_id": "upload_123456789",
            "confirmed_data": [
                {
                    "row_number": "invalid",  # Should be int
                    "year": 2024,
                    "month": 1,
                    "business_area_code": "ai_technology",
                    "revenue": 40000000,
                    "expenses": 28000000,
                    "confirmed": True
                }
            ]
        }

        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False

    def test_upload_confirm_year_month_validation(self, client):
        """Test year and month validation in confirmed data"""
        # Test invalid year
        invalid_data = {
            "upload_id": "upload_123456789",
            "confirmed_data": [
                {
                    "row_number": 2,
                    "year": 2019,  # Outside valid range
                    "month": 1,
                    "business_area_code": "ai_technology",
                    "revenue": 40000000,
                    "expenses": 28000000,
                    "confirmed": True
                }
            ]
        }

        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400

        # Test invalid month
        invalid_data['confirmed_data'][0]['year'] = 2024
        invalid_data['confirmed_data'][0]['month'] = 13  # Invalid month

        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400

    def test_upload_confirm_business_area_validation(self, client):
        """Test business area code validation"""
        invalid_data = {
            "upload_id": "upload_123456789",
            "confirmed_data": [
                {
                    "row_number": 2,
                    "year": 2024,
                    "month": 1,
                    "business_area_code": "invalid_business_area",
                    "revenue": 40000000,
                    "expenses": 28000000,
                    "confirmed": True
                }
            ]
        }

        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False

    def test_upload_confirm_negative_amounts(self, client):
        """Test that negative amounts are rejected"""
        # Test negative revenue
        invalid_data = {
            "upload_id": "upload_123456789",
            "confirmed_data": [
                {
                    "row_number": 2,
                    "year": 2024,
                    "month": 1,
                    "business_area_code": "ai_technology",
                    "revenue": -40000000,  # Negative revenue
                    "expenses": 28000000,
                    "confirmed": True
                }
            ]
        }

        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400

        # Test negative expenses
        invalid_data['confirmed_data'][0]['revenue'] = 40000000
        invalid_data['confirmed_data'][0]['expenses'] = -28000000

        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400

    def test_upload_confirm_confirmed_flag_validation(self, client):
        """Test confirmed flag validation"""
        # Test with confirmed=false (should be allowed)
        data_with_unconfirmed = {
            "upload_id": "upload_123456789",
            "confirmed_data": [
                {
                    "row_number": 2,
                    "year": 2024,
                    "month": 1,
                    "business_area_code": "ai_technology",
                    "revenue": 40000000,
                    "expenses": 28000000,
                    "confirmed": False
                }
            ]
        }

        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(data_with_unconfirmed),
                              content_type='application/json')

        # Should accept unconfirmed items (they just won't be imported)
        assert response.status_code == 201

    def test_upload_confirm_empty_confirmed_data(self, client):
        """Test handling of empty confirmed_data array"""
        empty_data = {
            "upload_id": "upload_123456789",
            "confirmed_data": []
        }

        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(empty_data),
                              content_type='application/json')

        # Should be allowed (no data to import)
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['data']['import_summary']['records_imported'] == 0

    def test_upload_confirm_import_summary_structure(self, client, valid_confirm_data):
        """Test import_summary structure in response"""
        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(valid_confirm_data),
                              content_type='application/json')

        data = json.loads(response.data)
        import_summary = data['data']['import_summary']

        # Validate import_summary fields
        expected_fields = ['total_rows_processed', 'records_imported', 'records_updated', 'errors', 'processing_time_ms']
        for field in expected_fields:
            assert field in import_summary, f"Missing import_summary field: {field}"

        # Validate data types
        assert isinstance(import_summary['total_rows_processed'], int)
        assert isinstance(import_summary['records_imported'], int)
        assert isinstance(import_summary['records_updated'], int)
        assert isinstance(import_summary['errors'], int)
        assert isinstance(import_summary['processing_time_ms'], int)

    def test_upload_confirm_affected_periods_structure(self, client, valid_confirm_data):
        """Test affected_periods structure in response"""
        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(valid_confirm_data),
                              content_type='application/json')

        data = json.loads(response.data)
        affected_periods = data['data']['affected_periods']

        # Should be array of period strings
        assert isinstance(affected_periods, list)
        for period in affected_periods:
            assert isinstance(period, str)
            assert '년' in period and '월' in period  # Korean format

    def test_upload_confirm_content_type_validation(self, client, valid_confirm_data):
        """Test that Content-Type header is validated"""
        # Test without proper Content-Type
        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(valid_confirm_data))

        # Should require application/json
        assert response.status_code == 400

    def test_upload_confirm_response_headers(self, client, valid_confirm_data):
        """Test that response includes expected headers"""
        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(valid_confirm_data),
                              content_type='application/json')

        # Should include standard API headers
        assert response.headers['Content-Type'] == 'application/json'

    def test_upload_confirm_processing_accuracy(self, client, valid_confirm_data):
        """Test that processing counts are accurate"""
        response = client.post('/api/data/upload/confirm',
                              data=json.dumps(valid_confirm_data),
                              content_type='application/json')

        assert response.status_code == 201
        data = json.loads(response.data)
        import_summary = data['data']['import_summary']

        # Count confirmed items
        confirmed_count = sum(1 for item in valid_confirm_data['confirmed_data'] if item['confirmed'])
        expected_records = confirmed_count * 2  # 2 records per item (revenue + expense)

        # Should process only confirmed items
        assert import_summary['total_rows_processed'] == len(valid_confirm_data['confirmed_data'])
        # Records imported should match confirmed items × 2 (or account for updates)
        assert import_summary['records_imported'] + import_summary['records_updated'] == expected_records


if __name__ == '__main__':
    pytest.main([__file__, '-v'])