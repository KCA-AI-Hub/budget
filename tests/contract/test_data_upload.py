"""
Contract test for POST /api/data/upload endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json
import io
from werkzeug.datastructures import FileStorage


class TestDataUploadContract:
    """
    Contract tests for POST /api/data/upload endpoint

    According to API contract specification:
    - Purpose: Upload and process Excel file
    - Method: POST
    - Content-Type: multipart/form-data
    - Parameters: file (required), preview_only (optional)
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
    def mock_excel_file(self):
        """Mock Excel file for testing"""
        # Create a mock file-like object
        file_content = b'Mock Excel file content'
        file_obj = io.BytesIO(file_content)
        return FileStorage(
            stream=file_obj,
            filename='budget_2024.xlsx',
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

    @pytest.fixture
    def mock_invalid_file(self):
        """Mock invalid file for testing"""
        file_content = b'Not an Excel file'
        file_obj = io.BytesIO(file_content)
        return FileStorage(
            stream=file_obj,
            filename='invalid.txt',
            content_type='text/plain'
        )

    def test_upload_success_preview_response_structure(self, client, mock_excel_file):
        """Test that successful preview response follows the expected JSON structure"""
        response = client.post('/api/data/upload',
                              data={'file': mock_excel_file, 'preview_only': 'true'},
                              content_type='multipart/form-data')

        # Should return 200 OK for preview
        assert response.status_code == 200

        # Parse JSON response
        data = json.loads(response.data)

        # Validate top-level response structure
        assert 'success' in data
        assert 'data' in data
        assert data['success'] is True

        # Validate preview data structure according to contract
        response_data = data['data']
        required_fields = ['file_info', 'preview_data', 'validation_summary']

        for field in required_fields:
            assert field in response_data, f"Missing required field: {field}"

    def test_upload_file_info_structure(self, client, mock_excel_file):
        """Test file_info structure in response"""
        response = client.post('/api/data/upload',
                              data={'file': mock_excel_file, 'preview_only': 'true'},
                              content_type='multipart/form-data')

        data = json.loads(response.data)
        file_info = data['data']['file_info']

        # Validate file_info fields
        required_file_fields = ['filename', 'size', 'upload_id']
        for field in required_file_fields:
            assert field in file_info, f"Missing file_info field: {field}"

        # Validate data types
        assert isinstance(file_info['filename'], str)
        assert isinstance(file_info['size'], int)
        assert isinstance(file_info['upload_id'], str)

        # Validate values
        assert file_info['filename'] == 'budget_2024.xlsx'
        assert file_info['size'] > 0
        assert file_info['upload_id'].startswith('upload_')

    def test_upload_preview_data_structure(self, client, mock_excel_file):
        """Test preview_data structure in response"""
        response = client.post('/api/data/upload',
                              data={'file': mock_excel_file, 'preview_only': 'true'},
                              content_type='multipart/form-data')

        data = json.loads(response.data)
        preview_data = data['data']['preview_data']

        # Should be an array
        assert isinstance(preview_data, list)

        if len(preview_data) > 0:
            # Validate preview data item structure
            preview_item = preview_data[0]
            expected_fields = ['year', 'month', 'business_area', 'revenue', 'expenses', 'row_number']

            for field in expected_fields:
                assert field in preview_item, f"Missing preview field: {field}"

            # Validate data types
            assert isinstance(preview_item['year'], int)
            assert isinstance(preview_item['month'], int)
            assert isinstance(preview_item['business_area'], str)
            assert isinstance(preview_item['revenue'], (int, float))
            assert isinstance(preview_item['expenses'], (int, float))
            assert isinstance(preview_item['row_number'], int)

    def test_upload_validation_summary_structure(self, client, mock_excel_file):
        """Test validation_summary structure in response"""
        response = client.post('/api/data/upload',
                              data={'file': mock_excel_file, 'preview_only': 'true'},
                              content_type='multipart/form-data')

        data = json.loads(response.data)
        validation_summary = data['data']['validation_summary']

        # Validate validation_summary fields
        required_validation_fields = ['total_rows', 'valid_rows', 'errors']
        for field in required_validation_fields:
            assert field in validation_summary, f"Missing validation field: {field}"

        # Validate data types
        assert isinstance(validation_summary['total_rows'], int)
        assert isinstance(validation_summary['valid_rows'], int)
        assert isinstance(validation_summary['errors'], list)

        # Validate business logic
        assert validation_summary['valid_rows'] <= validation_summary['total_rows']

        # Validate error structure if errors exist
        for error in validation_summary['errors']:
            assert 'row' in error
            assert 'column' in error
            assert 'error' in error

    def test_upload_final_import_response_structure(self, client, mock_excel_file):
        """Test final import response structure (without preview_only)"""
        response = client.post('/api/data/upload',
                              data={'file': mock_excel_file},
                              content_type='multipart/form-data')

        # Should return 201 Created for final import
        assert response.status_code == 201

        data = json.loads(response.data)
        assert data['success'] is True

        # Validate final import data structure
        response_data = data['data']
        required_fields = ['import_summary', 'affected_periods']

        for field in required_fields:
            assert field in response_data, f"Missing required field: {field}"

    def test_upload_import_summary_structure(self, client, mock_excel_file):
        """Test import_summary structure in final import response"""
        response = client.post('/api/data/upload',
                              data={'file': mock_excel_file},
                              content_type='multipart/form-data')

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

    def test_upload_required_file_parameter(self, client):
        """Test that file parameter is required"""
        response = client.post('/api/data/upload',
                              data={},
                              content_type='multipart/form-data')

        # Should return 400 Bad Request for missing file
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_upload_invalid_file_type(self, client, mock_invalid_file):
        """Test handling of invalid file types"""
        response = client.post('/api/data/upload',
                              data={'file': mock_invalid_file},
                              content_type='multipart/form-data')

        # Should return 400 Bad Request for invalid file type
        assert response.status_code == 400

        data = json.loads(response.data)
        assert data['success'] is False
        assert data['error']['code'] == 'FILE_PROCESSING_ERROR'

    def test_upload_file_size_validation(self, client):
        """Test file size validation (10MB limit)"""
        # Create a file that's too large (mock)
        large_content = b'x' * (11 * 1024 * 1024)  # 11MB
        large_file = FileStorage(
            stream=io.BytesIO(large_content),
            filename='large_file.xlsx',
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

        response = client.post('/api/data/upload',
                              data={'file': large_file},
                              content_type='multipart/form-data')

        # Should return 400 Bad Request for file too large
        assert response.status_code == 400

    def test_upload_supported_excel_formats(self, client):
        """Test that both .xlsx and .xls formats are supported"""
        # Test .xlsx
        xlsx_file = FileStorage(
            stream=io.BytesIO(b'mock content'),
            filename='test.xlsx',
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

        response = client.post('/api/data/upload',
                              data={'file': xlsx_file, 'preview_only': 'true'},
                              content_type='multipart/form-data')

        # Should accept .xlsx
        assert response.status_code in [200, 400]  # 400 for processing error, not format error

        # Test .xls
        xls_file = FileStorage(
            stream=io.BytesIO(b'mock content'),
            filename='test.xls',
            content_type='application/vnd.ms-excel'
        )

        response = client.post('/api/data/upload',
                              data={'file': xls_file, 'preview_only': 'true'},
                              content_type='multipart/form-data')

        # Should accept .xls
        assert response.status_code in [200, 400]  # 400 for processing error, not format error

    def test_upload_preview_only_parameter(self, client, mock_excel_file):
        """Test preview_only parameter behavior"""
        # Test with preview_only=true
        response = client.post('/api/data/upload',
                              data={'file': mock_excel_file, 'preview_only': 'true'},
                              content_type='multipart/form-data')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'preview_data' in data['data']

        # Test with preview_only=false (or omitted)
        mock_excel_file.stream.seek(0)  # Reset stream
        response = client.post('/api/data/upload',
                              data={'file': mock_excel_file, 'preview_only': 'false'},
                              content_type='multipart/form-data')

        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'import_summary' in data['data']

    def test_upload_response_headers(self, client, mock_excel_file):
        """Test that response includes expected headers"""
        response = client.post('/api/data/upload',
                              data={'file': mock_excel_file, 'preview_only': 'true'},
                              content_type='multipart/form-data')

        # Should include standard API headers
        assert response.headers['Content-Type'] == 'application/json'

    def test_upload_performance_target(self, client, mock_excel_file):
        """Test that processing time meets performance target (<10s for 10MB files)"""
        import time

        start_time = time.time()
        response = client.post('/api/data/upload',
                              data={'file': mock_excel_file, 'preview_only': 'true'},
                              content_type='multipart/form-data')
        end_time = time.time()

        processing_time_s = end_time - start_time

        # Performance target: <10s for 10MB files (our test file is much smaller)
        assert processing_time_s < 10, f"Processing time {processing_time_s}s exceeds 10s target"
        assert response.status_code == 200

    def test_upload_error_response_format(self, client, mock_invalid_file):
        """Test that error responses follow standard format"""
        response = client.post('/api/data/upload',
                              data={'file': mock_invalid_file},
                              content_type='multipart/form-data')

        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data
        assert 'code' in data['error']
        assert 'message' in data['error']
        assert 'details' in data['error']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])