"""
Contract test for POST /api/forecast/generate endpoint
Tests the API contract according to specifications in api-contracts.md

This test MUST FAIL initially (TDD approach) until the endpoint is implemented.
"""
import pytest
import json


class TestForecastGenerateContract:
    """
    Contract tests for POST /api/forecast/generate endpoint

    According to API contract specification:
    - Purpose: Generate financial forecasts using ML models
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
    def valid_forecast_request(self):
        """Valid forecast generation request according to contract"""
        return {
            "forecast_type": "revenue",
            "business_area_codes": ["ai_technology", "cloud_services"],
            "forecast_months": 12,
            "confidence_level": 0.95,
            "model_preferences": {
                "model_type": "auto",
                "seasonal_adjustment": True,
                "trend_adjustment": True
            }
        }

    def test_forecast_generate_success_response_structure(self, client, valid_forecast_request):
        """Test that successful response follows the expected JSON structure"""
        response = client.post('/api/forecast/generate',
                              data=json.dumps(valid_forecast_request),
                              content_type='application/json')

        # Should return 201 Created status code
        assert response.status_code == 201

        # Parse JSON response
        data = json.loads(response.data)

        # Validate top-level response structure
        assert 'success' in data
        assert 'data' in data
        assert data['success'] is True

        # Validate forecast data structure according to contract
        forecast_data = data['data']
        required_fields = ['forecast_id', 'model_used', 'model_version', 'generated_at', 'forecasts', 'model_metrics']

        for field in required_fields:
            assert field in forecast_data, f"Missing required field: {field}"

    def test_forecast_generate_forecast_structure(self, client, valid_forecast_request):
        """Test forecast data structure in response"""
        response = client.post('/api/forecast/generate',
                              data=json.dumps(valid_forecast_request),
                              content_type='application/json')

        data = json.loads(response.data)
        forecasts = data['data']['forecasts']

        # Should be array of forecast objects
        assert isinstance(forecasts, list)

        if len(forecasts) > 0:
            forecast = forecasts[0]
            required_fields = ['business_area', 'predictions']

            for field in required_fields:
                assert field in forecast, f"Missing forecast field: {field}"

            # Validate predictions structure
            predictions = forecast['predictions']
            assert isinstance(predictions, list)

            if len(predictions) > 0:
                prediction = predictions[0]
                prediction_fields = ['target_period', 'predicted_value', 'confidence_lower', 'confidence_upper', 'confidence_level']

                for field in prediction_fields:
                    assert field in prediction, f"Missing prediction field: {field}"

    def test_forecast_generate_model_metrics_structure(self, client, valid_forecast_request):
        """Test model_metrics structure in response"""
        response = client.post('/api/forecast/generate',
                              data=json.dumps(valid_forecast_request),
                              content_type='application/json')

        data = json.loads(response.data)
        model_metrics = data['data']['model_metrics']

        # Validate model metrics fields
        required_metrics = ['accuracy_score', 'mean_absolute_error', 'r_squared']
        for field in required_metrics:
            assert field in model_metrics, f"Missing model metric: {field}"
            assert isinstance(model_metrics[field], (int, float))

        # Validate metric ranges
        assert 0 <= model_metrics['accuracy_score'] <= 1
        assert model_metrics['mean_absolute_error'] >= 0
        assert -1 <= model_metrics['r_squared'] <= 1

    def test_forecast_generate_required_fields(self, client):
        """Test validation for required fields"""
        # Test missing forecast_type
        invalid_request = {
            "business_area_codes": ["ai_technology"],
            "forecast_months": 12
        }

        response = client.post('/api/forecast/generate',
                              data=json.dumps(invalid_request),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False

    def test_forecast_generate_forecast_type_validation(self, client):
        """Test forecast_type validation"""
        valid_types = ['revenue', 'expense', 'net_profit']

        for forecast_type in valid_types:
            request_data = {
                "forecast_type": forecast_type,
                "business_area_codes": ["ai_technology"],
                "forecast_months": 12,
                "confidence_level": 0.95
            }

            response = client.post('/api/forecast/generate',
                                  data=json.dumps(request_data),
                                  content_type='application/json')

            assert response.status_code == 201

        # Test invalid forecast_type
        invalid_request = {
            "forecast_type": "invalid",
            "business_area_codes": ["ai_technology"],
            "forecast_months": 12
        }

        response = client.post('/api/forecast/generate',
                              data=json.dumps(invalid_request),
                              content_type='application/json')

        assert response.status_code == 400

    def test_forecast_generate_business_area_validation(self, client):
        """Test business_area_codes validation"""
        # Test valid business area codes
        valid_codes = ['ai_technology', 'cloud_services', 'data_analytics', 'security_solutions', 'other_business']

        for code in valid_codes:
            request_data = {
                "forecast_type": "revenue",
                "business_area_codes": [code],
                "forecast_months": 12,
                "confidence_level": 0.95
            }

            response = client.post('/api/forecast/generate',
                                  data=json.dumps(request_data),
                                  content_type='application/json')

            assert response.status_code == 201

        # Test invalid business area code
        invalid_request = {
            "forecast_type": "revenue",
            "business_area_codes": ["invalid_area"],
            "forecast_months": 12
        }

        response = client.post('/api/forecast/generate',
                              data=json.dumps(invalid_request),
                              content_type='application/json')

        assert response.status_code == 400

    def test_forecast_generate_forecast_months_validation(self, client):
        """Test forecast_months validation"""
        # Test valid range (1-24 months typically)
        valid_months = [1, 6, 12, 18, 24]

        for months in valid_months:
            request_data = {
                "forecast_type": "revenue",
                "business_area_codes": ["ai_technology"],
                "forecast_months": months,
                "confidence_level": 0.95
            }

            response = client.post('/api/forecast/generate',
                                  data=json.dumps(request_data),
                                  content_type='application/json')

            assert response.status_code == 201

        # Test invalid forecast_months
        invalid_months = [0, -1, 100]

        for months in invalid_months:
            invalid_request = {
                "forecast_type": "revenue",
                "business_area_codes": ["ai_technology"],
                "forecast_months": months
            }

            response = client.post('/api/forecast/generate',
                                  data=json.dumps(invalid_request),
                                  content_type='application/json')

            assert response.status_code == 400

    def test_forecast_generate_confidence_level_validation(self, client):
        """Test confidence_level validation"""
        # Test valid confidence levels
        valid_levels = [0.80, 0.90, 0.95, 0.99]

        for level in valid_levels:
            request_data = {
                "forecast_type": "revenue",
                "business_area_codes": ["ai_technology"],
                "forecast_months": 12,
                "confidence_level": level
            }

            response = client.post('/api/forecast/generate',
                                  data=json.dumps(request_data),
                                  content_type='application/json')

            assert response.status_code == 201

        # Test invalid confidence levels
        invalid_levels = [0.0, 1.0, 1.5, -0.1]

        for level in invalid_levels:
            invalid_request = {
                "forecast_type": "revenue",
                "business_area_codes": ["ai_technology"],
                "forecast_months": 12,
                "confidence_level": level
            }

            response = client.post('/api/forecast/generate',
                                  data=json.dumps(invalid_request),
                                  content_type='application/json')

            assert response.status_code == 400

    def test_forecast_generate_model_preferences_validation(self, client):
        """Test model_preferences validation"""
        # Test valid model types
        valid_model_types = ['linear', 'arima', 'prophet', 'auto']

        for model_type in valid_model_types:
            request_data = {
                "forecast_type": "revenue",
                "business_area_codes": ["ai_technology"],
                "forecast_months": 12,
                "confidence_level": 0.95,
                "model_preferences": {
                    "model_type": model_type,
                    "seasonal_adjustment": True,
                    "trend_adjustment": True
                }
            }

            response = client.post('/api/forecast/generate',
                                  data=json.dumps(request_data),
                                  content_type='application/json')

            assert response.status_code == 201

        # Test invalid model_type
        invalid_request = {
            "forecast_type": "revenue",
            "business_area_codes": ["ai_technology"],
            "forecast_months": 12,
            "model_preferences": {
                "model_type": "invalid_model"
            }
        }

        response = client.post('/api/forecast/generate',
                              data=json.dumps(invalid_request),
                              content_type='application/json')

        assert response.status_code == 400

    def test_forecast_generate_confidence_bounds_validation(self, client, valid_forecast_request):
        """Test that confidence bounds are properly calculated"""
        response = client.post('/api/forecast/generate',
                              data=json.dumps(valid_forecast_request),
                              content_type='application/json')

        data = json.loads(response.data)
        forecasts = data['data']['forecasts']

        for forecast in forecasts:
            for prediction in forecast['predictions']:
                # Confidence bounds should be valid
                lower = prediction['confidence_lower']
                upper = prediction['confidence_upper']
                predicted = prediction['predicted_value']

                assert lower <= predicted <= upper, "Predicted value should be within confidence bounds"
                assert lower >= 0, "Confidence lower bound should be non-negative for financial data"

    def test_forecast_generate_empty_business_areas(self, client):
        """Test handling of empty business_area_codes"""
        invalid_request = {
            "forecast_type": "revenue",
            "business_area_codes": [],
            "forecast_months": 12
        }

        response = client.post('/api/forecast/generate',
                              data=json.dumps(invalid_request),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False

    def test_forecast_generate_response_headers(self, client, valid_forecast_request):
        """Test that response includes expected headers"""
        response = client.post('/api/forecast/generate',
                              data=json.dumps(valid_forecast_request),
                              content_type='application/json')

        # Should include standard API headers
        assert response.headers['Content-Type'] == 'application/json'

    def test_forecast_generate_forecast_id_format(self, client, valid_forecast_request):
        """Test that forecast_id follows expected format"""
        response = client.post('/api/forecast/generate',
                              data=json.dumps(valid_forecast_request),
                              content_type='application/json')

        data = json.loads(response.data)
        forecast_id = data['data']['forecast_id']

        # Should follow pattern like "forecast_123456789"
        assert forecast_id.startswith('forecast_')
        assert len(forecast_id) > 9  # More than just the prefix

    def test_forecast_generate_content_type_validation(self, client, valid_forecast_request):
        """Test that Content-Type header is validated"""
        # Test without proper Content-Type
        response = client.post('/api/forecast/generate',
                              data=json.dumps(valid_forecast_request))

        # Should require application/json
        assert response.status_code == 400


if __name__ == '__main__':
    pytest.main([__file__, '-v'])