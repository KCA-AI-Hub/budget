"""
Contract test for GET /api/export/excel endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest


class TestExportExcelContract:
    """
    Contract tests for GET /api/export/excel endpoint

    According to API contract specification:
    - Purpose: Export business performance data to Excel
    - Method: GET
    - Response: Excel file download (.xlsx)
    """

    @pytest.fixture
    def client(self):
        """Flask test client fixture - will be available after app is implemented"""
        from backend.src.app import create_app
        app = create_app(testing=True)
        with app.test_client() as client:
            yield client

    def test_export_excel_success_response(self, client):
        """Test that export returns successful response"""
        response = client.get('/api/export/excel')
        assert response.status_code == 200

    def test_export_excel_content_type(self, client):
        """Test that response has correct Content-Type header"""
        response = client.get('/api/export/excel')
        expected_content_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        assert response.headers['Content-Type'] == expected_content_type

    def test_export_excel_content_disposition(self, client):
        """Test that response has correct Content-Disposition header"""
        response = client.get('/api/export/excel')
        content_disposition = response.headers.get('Content-Disposition')
        assert content_disposition is not None
        assert 'attachment' in content_disposition
        assert 'business_performance' in content_disposition

    def test_export_excel_with_parameters(self, client):
        """Test export with query parameters"""
        response = client.get('/api/export/excel?year=2024&business_areas=ai_technology,cloud_services&include_forecasts=true')
        assert response.status_code == 200

    def test_export_excel_file_content(self, client):
        """Test that response contains actual Excel file content"""
        response = client.get('/api/export/excel')
        assert len(response.data) > 0
        assert response.data[:2] == b'PK'  # Excel files are ZIP format


if __name__ == '__main__':
    pytest.main([__file__, '-v'])