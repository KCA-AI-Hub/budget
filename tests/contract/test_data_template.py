"""
Contract test for GET /api/data/template endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest


class TestDataTemplateContract:
    """
    Contract tests for GET /api/data/template endpoint

    According to API contract specification:
    - Purpose: Download Excel template file
    - Method: GET
    - Response: Excel file download (.xlsx)
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        # This will fail until the Flask app is created
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    def test_template_download_success_response(self, client):
        """Test that template download returns successful response"""
        response = client.get('/api/data/template')

        # Should return 200 OK status code
        assert response.status_code == 200

    def test_template_download_content_type(self, client):
        """Test that response has correct Content-Type header"""
        response = client.get('/api/data/template')

        # Should have Excel content type
        expected_content_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        assert response.headers['Content-Type'] == expected_content_type

    def test_template_download_content_disposition(self, client):
        """Test that response has correct Content-Disposition header"""
        response = client.get('/api/data/template')

        # Should have attachment disposition with filename
        content_disposition = response.headers.get('Content-Disposition')
        assert content_disposition is not None
        assert 'attachment' in content_disposition
        assert 'budget_template.xlsx' in content_disposition

    def test_template_download_file_content(self, client):
        """Test that response contains actual file content"""
        response = client.get('/api/data/template')

        # Should have content (Excel file data)
        assert len(response.data) > 0

        # Excel files start with specific bytes (PK for ZIP format)
        assert response.data[:2] == b'PK'

    def test_template_download_no_authentication_required(self, client):
        """Test that endpoint doesn't require authentication"""
        # Should work without any authentication headers
        response = client.get('/api/data/template')

        # Should not return 401 Unauthorized
        assert response.status_code != 401
        assert response.status_code == 200

    def test_template_download_file_size(self, client):
        """Test that template file has reasonable size"""
        response = client.get('/api/data/template')

        # Should have reasonable file size (not empty, not too large)
        file_size = len(response.data)
        assert file_size > 1000  # At least 1KB
        assert file_size < 1024 * 1024  # Less than 1MB (reasonable for template)

    def test_template_download_standard_headers(self, client):
        """Test that response includes standard headers"""
        response = client.get('/api/data/template')

        # Should include standard headers (though different from JSON responses)
        assert 'Content-Length' in response.headers
        assert int(response.headers['Content-Length']) > 0

    def test_template_download_caching_headers(self, client):
        """Test caching behavior for template file"""
        response = client.get('/api/data/template')

        # Template files can be cached since they don't change often
        # Should not have no-cache directives
        cache_control = response.headers.get('Cache-Control', '')
        assert 'no-cache' not in cache_control.lower()

    def test_template_download_multiple_requests(self, client):
        """Test that multiple requests return consistent results"""
        # First request
        response1 = client.get('/api/data/template')
        assert response1.status_code == 200

        # Second request
        response2 = client.get('/api/data/template')
        assert response2.status_code == 200

        # Should return same content
        assert response1.data == response2.data
        assert response1.headers['Content-Type'] == response2.headers['Content-Type']

    def test_template_download_performance_target(self, client):
        """Test that response time is reasonable for file download"""
        import time

        start_time = time.time()
        response = client.get('/api/data/template')
        end_time = time.time()

        response_time_s = end_time - start_time

        # Performance target: reasonable for file download
        assert response_time_s < 5, f"Response time {response_time_s}s exceeds 5s target"
        assert response.status_code == 200

    def test_template_download_http_methods(self, client):
        """Test that only GET method is supported"""
        # GET should work
        response = client.get('/api/data/template')
        assert response.status_code == 200

        # POST should not be allowed
        response = client.post('/api/data/template')
        assert response.status_code == 405  # Method Not Allowed

        # PUT should not be allowed
        response = client.put('/api/data/template')
        assert response.status_code == 405

        # DELETE should not be allowed
        response = client.delete('/api/data/template')
        assert response.status_code == 405

    def test_template_download_file_integrity(self, client):
        """Test that downloaded file maintains integrity"""
        response = client.get('/api/data/template')

        # File should be valid Excel format
        # Excel files are ZIP archives, so should start with PK
        assert response.data[:2] == b'PK'

        # Should have ZIP central directory structure
        # Excel files contain various XML files
        assert b'[Content_Types].xml' in response.data or \
               b'_rels' in response.data or \
               b'xl/workbook.xml' in response.data

    def test_template_download_filename_format(self, client):
        """Test that filename follows expected format"""
        response = client.get('/api/data/template')

        content_disposition = response.headers.get('Content-Disposition', '')

        # Should specify correct filename
        assert 'filename="budget_template.xlsx"' in content_disposition or \
               "filename='budget_template.xlsx'" in content_disposition

    def test_template_download_no_query_parameters(self, client):
        """Test that endpoint works without query parameters"""
        # Template should be static, no parameters needed
        response = client.get('/api/data/template')
        assert response.status_code == 200

        # Adding query parameters should still work (ignored)
        response_with_params = client.get('/api/data/template?ignored=true')
        assert response_with_params.status_code == 200

        # Content should be the same
        assert response.data == response_with_params.data


if __name__ == '__main__':
    pytest.main([__file__, '-v'])