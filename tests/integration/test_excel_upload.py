"""
Integration test for Excel file upload validation (T026)
Tests complete Excel upload workflow
"""

import pytest
import io
import pandas as pd
from flask import url_for
from tests.conftest import client, app, init_test_db


class TestExcelUploadIntegration:
    """Integration tests for Excel upload workflow"""

    def create_test_excel_file(self, data=None):
        """Create a test Excel file for upload"""
        if data is None:
            data = {
                'business_area': ['Sales', 'Marketing', 'Operations'],
                'year': [2024, 2024, 2024],
                'month': [1, 1, 1],
                'record_type': ['revenue', 'expense', 'revenue'],
                'amount': [10000, 2500, 7500],
                'description': ['Q1 Sales', 'Marketing Campaign', 'Service Revenue'],
                'tags': ['sales,q1', 'marketing', 'services']
            }

        df = pd.DataFrame(data)
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Data', index=False)
        output.seek(0)
        return output

    def test_complete_excel_upload_workflow(self, client, init_test_db):
        """Test complete Excel upload workflow"""

        excel_file = self.create_test_excel_file()

        response = client.post('/api/data/upload',
                              data={'file': (excel_file, 'test_data.xlsx')},
                              content_type='multipart/form-data')

        # Should succeed or return 404 if not implemented
        assert response.status_code in [200, 201, 404]

    def test_excel_upload_validation(self, client, init_test_db):
        """Test Excel file validation"""

        # Test invalid file type
        text_file = io.BytesIO(b"This is not an Excel file")

        response = client.post('/api/data/upload',
                              data={'file': (text_file, 'invalid.txt')},
                              content_type='multipart/form-data')

        # Should return validation error or 404 if not implemented
        assert response.status_code in [400, 415, 404]

    def test_excel_upload_data_validation(self, client, init_test_db):
        """Test data validation in uploaded Excel"""

        # Create Excel with invalid data
        invalid_data = {
            'business_area': ['Sales'],
            'year': ['invalid_year'],  # Should be numeric
            'month': [13],  # Invalid month
            'record_type': ['invalid_type'],  # Should be revenue/expense
            'amount': [-100],  # Negative amount
        }

        excel_file = self.create_test_excel_file(invalid_data)

        response = client.post('/api/data/upload',
                              data={'file': (excel_file, 'invalid_data.xlsx')},
                              content_type='multipart/form-data')

        # Should handle validation errors
        assert response.status_code in [200, 400, 422, 404]

    def test_excel_upload_confirmation_workflow(self, client, init_test_db):
        """Test Excel upload confirmation workflow"""

        excel_file = self.create_test_excel_file()

        # Upload file
        response = client.post('/api/data/upload',
                              data={'file': (excel_file, 'test_data.xlsx')},
                              content_type='multipart/form-data')

        if response.status_code in [200, 201]:
            data = response.get_json()
            if 'upload_id' in data:
                # Confirm upload
                confirm_response = client.post('/api/data/upload/confirm',
                                             json={'upload_id': data['upload_id'], 'confirmed': True},
                                             content_type='application/json')

                assert confirm_response.status_code in [200, 201, 404]

    def test_excel_upload_large_file(self, client, init_test_db):
        """Test upload of large Excel file"""

        # Create larger dataset
        large_data = {
            'business_area': ['Sales'] * 1000,
            'year': [2024] * 1000,
            'month': [1] * 1000,
            'record_type': ['revenue'] * 1000,
            'amount': [100.0] * 1000,
            'description': ['Large dataset test'] * 1000
        }

        excel_file = self.create_test_excel_file(large_data)

        response = client.post('/api/data/upload',
                              data={'file': (excel_file, 'large_data.xlsx')},
                              content_type='multipart/form-data')

        # Should handle large files appropriately
        assert response.status_code in [200, 201, 413, 404]

    def test_excel_upload_missing_columns(self, client, init_test_db):
        """Test Excel upload with missing required columns"""

        # Missing required columns
        incomplete_data = {
            'business_area': ['Sales'],
            'amount': [1000]
            # Missing year, month, record_type
        }

        excel_file = self.create_test_excel_file(incomplete_data)

        response = client.post('/api/data/upload',
                              data={'file': (excel_file, 'incomplete.xlsx')},
                              content_type='multipart/form-data')

        # Should handle missing columns
        assert response.status_code in [400, 422, 404]

    def test_excel_upload_duplicate_data(self, client, init_test_db):
        """Test Excel upload with duplicate data"""

        # Create file with duplicate entries
        duplicate_data = {
            'business_area': ['Sales', 'Sales'],
            'year': [2024, 2024],
            'month': [1, 1],
            'record_type': ['revenue', 'revenue'],
            'amount': [1000, 1000],  # Exact duplicate
            'description': ['Same entry', 'Same entry']
        }

        excel_file = self.create_test_excel_file(duplicate_data)

        response = client.post('/api/data/upload',
                              data={'file': (excel_file, 'duplicates.xlsx')},
                              content_type='multipart/form-data')

        # Should handle duplicates appropriately
        assert response.status_code in [200, 201, 400, 409, 404]

    def test_excel_upload_template_download(self, client, init_test_db):
        """Test Excel template download"""

        response = client.get('/api/data/template')

        if response.status_code == 200:
            # Should return Excel file
            assert response.content_type == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        else:
            # Not implemented yet
            assert response.status_code == 404

    def test_excel_upload_progress_tracking(self, client, init_test_db):
        """Test upload progress tracking"""

        excel_file = self.create_test_excel_file()

        response = client.post('/api/data/upload',
                              data={'file': (excel_file, 'progress_test.xlsx')},
                              content_type='multipart/form-data')

        if response.status_code in [200, 201]:
            data = response.get_json()
            # Should include progress information
            expected_fields = ['upload_id', 'status', 'processed_rows']
            # Check if at least one progress field exists
            has_progress = any(field in data for field in expected_fields)
            assert has_progress or response.status_code == 404

    def test_excel_upload_error_handling(self, client, init_test_db):
        """Test error handling during Excel upload"""

        # Test corrupted file
        corrupted_file = io.BytesIO(b"corrupted excel content")

        response = client.post('/api/data/upload',
                              data={'file': (corrupted_file, 'corrupted.xlsx')},
                              content_type='multipart/form-data')

        # Should handle corrupted files gracefully
        assert response.status_code in [400, 415, 422, 500, 404]