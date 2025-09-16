"""
Forecast Controller

API endpoints for forecasting functionality including individual forecasts,
bulk forecast generation, and forecast accuracy analysis.
"""
from flask import Blueprint, jsonify, request
from datetime import datetime
from services import ForecastService


forecast_bp = Blueprint('forecast', __name__, url_prefix='/api/forecast')


@forecast_bp.route('/generate', methods=['POST'])
def generate_forecast():
    """
    POST /api/forecast/generate
    Generate forecast for specified business area and period.

    Request Body:
        {
            "business_area_id": int,
            "target_period_id": int,
            "forecast_type": "revenue" | "expense" | "net_profit",
            "model_name": "linear" | "arima" | "prophet" | "auto" | "ensemble" (optional, default: "auto"),
            "confidence_level": float (optional, default: 0.95)
        }

    Returns:
        JSON response with forecast results
    """
    try:
        # Validate request data
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': 'Request must be JSON'
            }), 400

        data = request.get_json()

        # Validate required fields
        required_fields = ['business_area_id', 'target_period_id', 'forecast_type']
        missing_fields = [field for field in required_fields if field not in data]

        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {missing_fields}'
            }), 400

        # Validate field types and values
        try:
            business_area_id = int(data['business_area_id'])
            target_period_id = int(data['target_period_id'])
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'business_area_id and target_period_id must be integers'
            }), 400

        forecast_type = data['forecast_type']
        if forecast_type not in ['revenue', 'expense', 'net_profit']:
            return jsonify({
                'success': False,
                'error': 'forecast_type must be "revenue", "expense", or "net_profit"'
            }), 400

        # Optional parameters with defaults
        model_name = data.get('model_name', 'auto')
        confidence_level = data.get('confidence_level', 0.95)

        # Validate model name
        if model_name not in ['linear', 'arima', 'prophet', 'auto', 'ensemble']:
            return jsonify({
                'success': False,
                'error': 'model_name must be one of: linear, arima, prophet, auto, ensemble'
            }), 400

        # Validate confidence level
        try:
            confidence_level = float(confidence_level)
            if not (0.5 <= confidence_level <= 0.99):
                return jsonify({
                    'success': False,
                    'error': 'confidence_level must be between 0.5 and 0.99'
                }), 400
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'confidence_level must be a number between 0.5 and 0.99'
            }), 400

        # Generate forecast
        result = ForecastService.generate_forecast(
            business_area_id=business_area_id,
            target_period_id=target_period_id,
            forecast_type=forecast_type,
            model_name=model_name,
            confidence_level=confidence_level
        )

        if result['success']:
            return jsonify(result), 201
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to generate forecast: {str(e)}'
        }), 500


@forecast_bp.route('/bulk-generate', methods=['POST'])
def generate_bulk_forecasts():
    """
    POST /api/forecast/bulk-generate
    Generate forecasts for multiple periods and business areas.

    Request Body:
        {
            "months_ahead": int (optional, default: 6),
            "business_area_ids": [int] (optional, defaults to all areas)
        }

    Returns:
        JSON response with bulk forecast generation results
    """
    try:
        # Parse request data (JSON is optional for this endpoint)
        data = {}
        if request.is_json:
            data = request.get_json() or {}

        # Get parameters with defaults
        months_ahead = data.get('months_ahead', 6)
        business_area_ids = data.get('business_area_ids', None)

        # Validate months_ahead
        try:
            months_ahead = int(months_ahead)
            if months_ahead < 1 or months_ahead > 24:
                return jsonify({
                    'success': False,
                    'error': 'months_ahead must be between 1 and 24'
                }), 400
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'error': 'months_ahead must be an integer between 1 and 24'
            }), 400

        # Validate business_area_ids if provided
        if business_area_ids is not None:
            if not isinstance(business_area_ids, list):
                return jsonify({
                    'success': False,
                    'error': 'business_area_ids must be a list of integers'
                }), 400

            try:
                business_area_ids = [int(id) for id in business_area_ids]
            except (ValueError, TypeError):
                return jsonify({
                    'success': False,
                    'error': 'All business_area_ids must be integers'
                }), 400

        # Generate bulk forecasts
        result = ForecastService.generate_bulk_forecasts(months_ahead, business_area_ids)

        return jsonify(result), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to generate bulk forecasts: {str(e)}'
        }), 500


@forecast_bp.route('/summary', methods=['GET'])
def get_forecast_summary():
    """
    GET /api/forecast/summary
    Get summary of all current forecasts.

    Query Parameters:
        months_ahead (optional): Number of months to include (default: 6)

    Returns:
        JSON response with forecast summary data
    """
    try:
        # Get months_ahead parameter
        months_ahead = request.args.get('months_ahead', 6)
        try:
            months_ahead = int(months_ahead)
            if months_ahead < 1 or months_ahead > 24:
                return jsonify({
                    'success': False,
                    'error': 'months_ahead must be between 1 and 24'
                }), 400
        except ValueError:
            return jsonify({
                'success': False,
                'error': f'Invalid months_ahead format: {months_ahead}. Must be an integer.'
            }), 400

        # Get forecast summary
        summary_data = ForecastService.get_forecast_summary(months_ahead)

        return jsonify({
            'success': True,
            'data': summary_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get forecast summary: {str(e)}'
        }), 500


@forecast_bp.route('/accuracy', methods=['GET'])
def get_forecast_accuracy():
    """
    GET /api/forecast/accuracy
    Get forecast accuracy metrics and model performance comparison.

    Returns:
        JSON response with forecast accuracy analysis
    """
    try:
        # Get forecast accuracy analysis
        accuracy_data = ForecastService.get_forecast_accuracy()

        return jsonify({
            'success': True,
            'data': accuracy_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get forecast accuracy: {str(e)}'
        }), 500


@forecast_bp.route('/models', methods=['GET'])
def get_available_models():
    """
    GET /api/forecast/models
    Get information about available forecasting models.

    Returns:
        JSON response with model information
    """
    try:
        model_info = {
            'available_models': ForecastService.AVAILABLE_MODELS,
            'model_descriptions': {
                'linear': 'Simple linear regression for trend-based forecasting',
                'arima': 'ARIMA model for time series with seasonality',
                'prophet': 'Prophet model for complex seasonal patterns',
                'auto': 'Automatically selects best model based on data',
                'ensemble': 'Combines multiple models for improved accuracy'
            },
            'default_model': 'auto',
            'default_confidence_level': float(ForecastService.DEFAULT_CONFIDENCE_LEVEL),
            'supported_forecast_types': ['revenue', 'expense', 'net_profit'],
            'confidence_level_range': {
                'min': 0.5,
                'max': 0.99,
                'default': 0.95
            },
            'model_selection_criteria': {
                'linear': 'Best for < 6 data points with clear trends',
                'arima': 'Best for 6-12 data points with moderate seasonality',
                'prophet': 'Best for > 12 data points with complex patterns',
                'auto': 'Automatically selects based on data characteristics',
                'ensemble': 'Combines all models for maximum accuracy'
            }
        }

        return jsonify({
            'success': True,
            'data': model_info
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get model information: {str(e)}'
        }), 500


@forecast_bp.errorhandler(404)
def forecast_not_found(error):
    """Handle 404 errors for forecast endpoints"""
    return jsonify({
        'success': False,
        'error': 'Forecast endpoint not found'
    }), 404


@forecast_bp.errorhandler(500)
def forecast_server_error(error):
    """Handle 500 errors for forecast endpoints"""
    return jsonify({
        'success': False,
        'error': 'Internal server error in forecast service'
    }), 500