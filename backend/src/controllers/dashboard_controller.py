"""
Dashboard Controller

API endpoints for dashboard functionality including summary data,
charts, business area performance, and forecast summaries.
"""
from flask import Blueprint, jsonify, request
from datetime import datetime
from services.dashboard_service import DashboardService


dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/api/dashboard')


@dashboard_bp.route('/summary', methods=['GET'])
def get_dashboard_summary():
    """
    GET /api/dashboard/summary
    Get comprehensive dashboard summary for specified year.

    Query Parameters:
        year (optional): Target year (defaults to current year)

    Returns:
        JSON response with dashboard summary data
    """
    try:
        # Get year parameter (default to current year)
        year = request.args.get('year')
        if year:
            try:
                year = int(year)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'VALIDATION_ERROR',
                        'message': f'Invalid year format: {year}. Must be a 4-digit integer.',
                        'details': {'parameter': 'year', 'value': year}
                    },
                    'timestamp': datetime.now().isoformat() + 'Z',
                    'version': '1.0.0'
                }), 400

        # Get dashboard summary
        summary_data = DashboardService.get_dashboard_summary(year)

        return jsonify({
            'success': True,
            'data': summary_data,
            'message': 'Dashboard summary retrieved successfully',
            'timestamp': datetime.now().isoformat() + 'Z',
            'version': '1.0.0'
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': f'Failed to get dashboard summary: {str(e)}',
                'details': {}
            },
            'timestamp': datetime.now().isoformat() + 'Z',
            'version': '1.0.0'
        }), 500


@dashboard_bp.route('/charts/monthly-trends', methods=['GET'])
def get_monthly_trends():
    """
    GET /api/dashboard/charts/monthly-trends
    Get monthly revenue and expense trends for chart display.

    Query Parameters:
        year (required): Target year for trends

    Returns:
        JSON response with monthly trend data
    """
    try:
        # Validate year parameter
        year = request.args.get('year')
        if not year:
            return jsonify({
                'success': False,
                'error': 'Year parameter is required'
            }), 400

        try:
            year = int(year)
        except ValueError:
            return jsonify({
                'success': False,
                'error': f'Invalid year format: {year}. Must be a 4-digit integer.'
            }), 400

        # Get monthly trends
        trends_data = DashboardService.get_monthly_trends(year)

        return jsonify({
            'success': True,
            'data': trends_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get monthly trends: {str(e)}'
        }), 500


@dashboard_bp.route('/charts/business-distribution', methods=['GET'])
def get_business_distribution():
    """
    GET /api/dashboard/charts/business-distribution
    Get business area revenue distribution for pie/bar charts.

    Query Parameters:
        chart_type (required): "pie" or "bar"
        year (optional): Filter by specific year
        metric (optional): "revenue", "expenses", "profit" (default: revenue)

    Returns:
        JSON response with business distribution chart data
    """
    try:
        # Validate chart_type parameter
        chart_type = request.args.get('chart_type')
        if not chart_type:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'chart_type parameter is required',
                    'details': {'parameter': 'chart_type', 'allowed_values': ['pie', 'bar']}
                },
                'timestamp': datetime.now().isoformat() + 'Z',
                'version': '1.0.0'
            }), 400

        if chart_type not in ['pie', 'bar']:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': f'Invalid chart_type: {chart_type}. Must be "pie" or "bar".',
                    'details': {'parameter': 'chart_type', 'value': chart_type}
                },
                'timestamp': datetime.now().isoformat() + 'Z',
                'version': '1.0.0'
            }), 400

        # Get optional parameters
        year = request.args.get('year')
        if year:
            try:
                year = int(year)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'VALIDATION_ERROR',
                        'message': f'Invalid year format: {year}. Must be a 4-digit integer.',
                        'details': {'parameter': 'year', 'value': year}
                    },
                    'timestamp': datetime.now().isoformat() + 'Z',
                    'version': '1.0.0'
                }), 400

        metric = request.args.get('metric', 'revenue')
        if metric not in ['revenue', 'expenses', 'profit']:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': f'Invalid metric: {metric}. Must be "revenue", "expenses", or "profit".',
                    'details': {'parameter': 'metric', 'value': metric}
                },
                'timestamp': datetime.now().isoformat() + 'Z',
                'version': '1.0.0'
            }), 400

        # Get business distribution data
        distribution_data = DashboardService.get_business_distribution(chart_type, year, metric)

        return jsonify({
            'success': True,
            'data': distribution_data,
            'message': f'Business {metric} distribution retrieved successfully',
            'timestamp': datetime.now().isoformat() + 'Z',
            'version': '1.0.0'
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': f'Failed to get business distribution: {str(e)}',
                'details': {}
            },
            'timestamp': datetime.now().isoformat() + 'Z',
            'version': '1.0.0'
        }), 500


@dashboard_bp.route('/business-performance', methods=['GET'])
def get_business_performance():
    """
    GET /api/dashboard/business-performance
    Get comprehensive business area performance metrics.

    Query Parameters:
        year (optional): Filter by specific year
        period (optional): "monthly" or "quarterly" (default: monthly)

    Returns:
        JSON response with business performance data
    """
    try:
        # Get optional parameters
        year = request.args.get('year')
        if year:
            try:
                year = int(year)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'VALIDATION_ERROR',
                        'message': f'Invalid year format: {year}. Must be a 4-digit integer.',
                        'details': {'parameter': 'year', 'value': year}
                    },
                    'timestamp': datetime.now().isoformat() + 'Z',
                    'version': '1.0.0'
                }), 400

        period = request.args.get('period', 'monthly')
        if period not in ['monthly', 'quarterly']:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': f'Invalid period: {period}. Must be "monthly" or "quarterly".',
                    'details': {'parameter': 'period', 'value': period}
                },
                'timestamp': datetime.now().isoformat() + 'Z',
                'version': '1.0.0'
            }), 400

        # Get business performance data
        performance_data = DashboardService.get_business_performance(year, period)

        return jsonify({
            'success': True,
            'data': performance_data,
            'message': f'Business performance data retrieved successfully',
            'timestamp': datetime.now().isoformat() + 'Z',
            'version': '1.0.0'
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': f'Failed to get business performance: {str(e)}',
                'details': {}
            },
            'timestamp': datetime.now().isoformat() + 'Z',
            'version': '1.0.0'
        }), 500


@dashboard_bp.route('/forecast-summary', methods=['GET'])
def get_forecast_summary():
    """
    GET /api/dashboard/forecast-summary
    Get forecast summary for dashboard display.

    Query Parameters:
        months_ahead (optional): Number of months to forecast (default: 6)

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
        forecast_data = DashboardService.get_forecast_summary(months_ahead)

        return jsonify({
            'success': True,
            'data': forecast_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get forecast summary: {str(e)}'
        }), 500


@dashboard_bp.errorhandler(404)
def dashboard_not_found(error):
    """Handle 404 errors for dashboard endpoints"""
    return jsonify({
        'success': False,
        'error': 'Dashboard endpoint not found'
    }), 404


@dashboard_bp.errorhandler(500)
def dashboard_server_error(error):
    """Handle 500 errors for dashboard endpoints"""
    return jsonify({
        'success': False,
        'error': 'Internal server error in dashboard service'
    }), 500