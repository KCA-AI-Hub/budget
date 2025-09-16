"""
Analytics Controller

API endpoints for analytics functionality including revenue analysis,
expense analysis, profitability analysis, and trend comparisons.
"""
from flask import Blueprint, jsonify, request
from datetime import datetime
from services import AnalyticsService


analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')


@analytics_bp.route('/revenue', methods=['GET'])
def get_revenue_analysis():
    """
    GET /api/analytics/revenue
    Get comprehensive revenue analysis for specified year.

    Query Parameters:
        year (required): Target year for analysis
        business_area_id (optional): Filter by business area

    Returns:
        JSON response with revenue analysis data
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

        # Get business area filter
        business_area_id = request.args.get('business_area_id')
        if business_area_id:
            try:
                business_area_id = int(business_area_id)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': f'Invalid business_area_id: {business_area_id}. Must be an integer.'
                }), 400

        # Get revenue analysis
        analysis_data = AnalyticsService.get_revenue_analysis(year, business_area_id)

        return jsonify({
            'success': True,
            'data': analysis_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get revenue analysis: {str(e)}'
        }), 500


@analytics_bp.route('/expenses', methods=['GET'])
def get_expense_analysis():
    """
    GET /api/analytics/expenses
    Get comprehensive expense analysis for specified year.

    Query Parameters:
        year (required): Target year for analysis
        business_area_id (optional): Filter by business area

    Returns:
        JSON response with expense analysis data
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

        # Get business area filter
        business_area_id = request.args.get('business_area_id')
        if business_area_id:
            try:
                business_area_id = int(business_area_id)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': f'Invalid business_area_id: {business_area_id}. Must be an integer.'
                }), 400

        # Get expense analysis
        analysis_data = AnalyticsService.get_expense_analysis(year, business_area_id)

        return jsonify({
            'success': True,
            'data': analysis_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get expense analysis: {str(e)}'
        }), 500


@analytics_bp.route('/profitability', methods=['GET'])
def get_profitability_analysis():
    """
    GET /api/analytics/profitability
    Get comprehensive profitability analysis for specified year.

    Query Parameters:
        year (required): Target year for analysis
        business_area_id (optional): Filter by business area

    Returns:
        JSON response with profitability analysis data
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

        # Get business area filter
        business_area_id = request.args.get('business_area_id')
        if business_area_id:
            try:
                business_area_id = int(business_area_id)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': f'Invalid business_area_id: {business_area_id}. Must be an integer.'
                }), 400

        # Get profitability analysis
        analysis_data = AnalyticsService.get_profitability_analysis(year, business_area_id)

        return jsonify({
            'success': True,
            'data': analysis_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get profitability analysis: {str(e)}'
        }), 500


@analytics_bp.route('/trends', methods=['GET'])
def get_trend_analysis():
    """
    GET /api/analytics/trends
    Get multi-year trend analysis.

    Query Parameters:
        start_year (required): Starting year for analysis
        end_year (required): Ending year for analysis
        business_area_id (optional): Filter by business area

    Returns:
        JSON response with trend analysis data
    """
    try:
        # Validate year parameters
        start_year = request.args.get('start_year')
        end_year = request.args.get('end_year')

        if not start_year or not end_year:
            return jsonify({
                'success': False,
                'error': 'Both start_year and end_year parameters are required'
            }), 400

        try:
            start_year = int(start_year)
            end_year = int(end_year)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'Invalid year format. Both start_year and end_year must be 4-digit integers.'
            }), 400

        # Validate year range
        if start_year >= end_year:
            return jsonify({
                'success': False,
                'error': 'start_year must be less than end_year'
            }), 400

        if end_year - start_year > 10:
            return jsonify({
                'success': False,
                'error': 'Year range cannot exceed 10 years'
            }), 400

        # Get business area filter
        business_area_id = request.args.get('business_area_id')
        if business_area_id:
            try:
                business_area_id = int(business_area_id)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': f'Invalid business_area_id: {business_area_id}. Must be an integer.'
                }), 400

        # Get trend analysis
        analysis_data = AnalyticsService.get_trend_analysis(start_year, end_year, business_area_id)

        return jsonify({
            'success': True,
            'data': analysis_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get trend analysis: {str(e)}'
        }), 500


@analytics_bp.route('/compare', methods=['GET'])
def get_comparative_analysis():
    """
    GET /api/analytics/compare
    Compare financial performance between two years.

    Query Parameters:
        year1 (required): First year for comparison
        year2 (required): Second year for comparison
        business_area_id (optional): Filter by business area

    Returns:
        JSON response with comparative analysis data
    """
    try:
        # Validate year parameters
        year1 = request.args.get('year1')
        year2 = request.args.get('year2')

        if not year1 or not year2:
            return jsonify({
                'success': False,
                'error': 'Both year1 and year2 parameters are required'
            }), 400

        try:
            year1 = int(year1)
            year2 = int(year2)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'Invalid year format. Both year1 and year2 must be 4-digit integers.'
            }), 400

        # Validate years are different
        if year1 == year2:
            return jsonify({
                'success': False,
                'error': 'year1 and year2 must be different'
            }), 400

        # Get business area filter
        business_area_id = request.args.get('business_area_id')
        if business_area_id:
            try:
                business_area_id = int(business_area_id)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': f'Invalid business_area_id: {business_area_id}. Must be an integer.'
                }), 400

        # Get comparative analysis
        analysis_data = AnalyticsService.get_comparative_analysis(year1, year2, business_area_id)

        return jsonify({
            'success': True,
            'data': analysis_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get comparative analysis: {str(e)}'
        }), 500


@analytics_bp.route('/summary', methods=['GET'])
def get_analytics_summary():
    """
    GET /api/analytics/summary
    Get a summary of available analytics data and capabilities.

    Returns:
        JSON response with analytics summary
    """
    try:
        current_year = datetime.now().year

        # Get basic analytics summary
        summary_data = {
            'available_analyses': [
                'revenue',
                'expenses',
                'profitability',
                'trends',
                'comparative'
            ],
            'supported_years': list(range(current_year - 5, current_year + 2)),
            'current_year': current_year,
            'analysis_types': {
                'revenue': 'Monthly breakdown, growth metrics, business area comparison',
                'expenses': 'Cost analysis, efficiency metrics, pattern analysis',
                'profitability': 'Margin analysis, ROI calculations, area comparison',
                'trends': 'Multi-year trend analysis with growth rates',
                'comparative': 'Year-over-year comparison with detailed breakdowns'
            },
            'query_parameters': {
                'year': 'Required for most analyses (4-digit integer)',
                'business_area_id': 'Optional filter by business area (integer)',
                'start_year/end_year': 'Required for trend analysis',
                'year1/year2': 'Required for comparative analysis'
            },
            'generated_at': datetime.now().isoformat()
        }

        return jsonify({
            'success': True,
            'data': summary_data
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get analytics summary: {str(e)}'
        }), 500


@analytics_bp.errorhandler(404)
def analytics_not_found(error):
    """Handle 404 errors for analytics endpoints"""
    return jsonify({
        'success': False,
        'error': 'Analytics endpoint not found'
    }), 404


@analytics_bp.errorhandler(500)
def analytics_server_error(error):
    """Handle 500 errors for analytics endpoints"""
    return jsonify({
        'success': False,
        'error': 'Internal server error in analytics service'
    }), 500