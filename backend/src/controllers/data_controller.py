"""
Data Controller

API endpoints for data management including manual entry,
Excel file processing, and financial record management.
"""
from flask import Blueprint, jsonify, request
from services import DataService
import io


data_bp = Blueprint('data', __name__, url_prefix='/api/data')


@data_bp.route('/manual-entry', methods=['POST'])
def save_manual_entry():
    """
    POST /api/data/manual-entry
    Save manually entered financial data.

    Request Body:
        {
            "business_area_id": int,
            "period_id": int,
            "record_type": "revenue" | "expense",
            "amount": number
        }

    Returns:
        JSON response with save result and record details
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
        required_fields = ['business_area_id', 'period_id', 'record_type', 'amount']
        missing_fields = [field for field in required_fields if field not in data]

        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {missing_fields}'
            }), 400

        # Save manual entry
        result = DataService.save_manual_entry(data)

        if result['success']:
            status_code = 200 if result['action'] == 'updated' else 201
            return jsonify(result), status_code
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to save manual entry: {str(e)}'
        }), 500


@data_bp.route('/excel-upload', methods=['POST'])
def upload_excel_file():
    """
    POST /api/data/excel-upload
    Upload and process Excel file with financial data.

    Form Data:
        file: Excel file (.xlsx or .xls)
        upload_method (optional): "file_select" | "drag_drop" (default: "file_select")

    Returns:
        JSON response with upload and processing results
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file provided'
            }), 400

        file = request.files['file']

        # Check if file was selected
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400

        # Get upload method
        upload_method = request.form.get('upload_method', 'file_select')

        # Read file data
        file_data = file.read()
        filename = file.filename

        # Process Excel file
        result = DataService.process_excel_file(file_data, filename, upload_method)

        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to upload Excel file: {str(e)}'
        }), 500


@data_bp.route('/records', methods=['GET'])
def get_financial_records():
    """
    GET /api/data/records
    Get financial records with optional filtering.

    Query Parameters:
        business_area_id (optional): Filter by business area
        period_id (optional): Filter by period
        record_type (optional): Filter by record type ("revenue" | "expense")

    Returns:
        JSON response with filtered financial records
    """
    try:
        # Get filter parameters
        business_area_id = request.args.get('business_area_id')
        period_id = request.args.get('period_id')
        record_type = request.args.get('record_type')

        # Convert string parameters to integers where needed
        if business_area_id:
            try:
                business_area_id = int(business_area_id)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': f'Invalid business_area_id: {business_area_id}. Must be an integer.'
                }), 400

        if period_id:
            try:
                period_id = int(period_id)
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': f'Invalid period_id: {period_id}. Must be an integer.'
                }), 400

        # Validate record_type
        if record_type and record_type not in ['revenue', 'expense']:
            return jsonify({
                'success': False,
                'error': f'Invalid record_type: {record_type}. Must be "revenue" or "expense".'
            }), 400

        # Get financial records
        records = DataService.get_financial_records(business_area_id, period_id, record_type)

        return jsonify({
            'success': True,
            'data': {
                'records': records,
                'total_records': len(records),
                'filters_applied': {
                    'business_area_id': business_area_id,
                    'period_id': period_id,
                    'record_type': record_type
                }
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get financial records: {str(e)}'
        }), 500


@data_bp.route('/upload-history', methods=['GET'])
def get_upload_history():
    """
    GET /api/data/upload-history
    Get file upload history and processing summary.

    Query Parameters:
        limit (optional): Maximum number of records to return (default: 50)

    Returns:
        JSON response with upload history and summary
    """
    try:
        # Get limit parameter
        limit = request.args.get('limit', 50)
        try:
            limit = int(limit)
            if limit < 1 or limit > 500:
                return jsonify({
                    'success': False,
                    'error': 'limit must be between 1 and 500'
                }), 400
        except ValueError:
            return jsonify({
                'success': False,
                'error': f'Invalid limit format: {limit}. Must be an integer.'
            }), 400

        # Get upload history and summary
        upload_history = DataService.get_upload_history(limit)
        upload_summary = DataService.get_upload_summary()

        return jsonify({
            'success': True,
            'data': {
                'upload_history': upload_history,
                'summary': upload_summary,
                'total_returned': len(upload_history)
            }
        }), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get upload history: {str(e)}'
        }), 500


@data_bp.route('/records/<int:record_id>', methods=['DELETE'])
def delete_financial_record(record_id):
    """
    DELETE /api/data/records/{record_id}
    Delete a specific financial record.

    Path Parameters:
        record_id: ID of the record to delete

    Returns:
        JSON response with deletion result
    """
    try:
        # Delete financial record
        result = DataService.delete_financial_record(record_id)

        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 404 if 'not found' in result['error'].lower() else 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to delete financial record: {str(e)}'
        }), 500


@data_bp.route('/validate-excel', methods=['POST'])
def validate_excel_file():
    """
    POST /api/data/validate-excel
    Validate Excel file without processing (preview mode).

    Form Data:
        file: Excel file (.xlsx or .xls)

    Returns:
        JSON response with validation results and preview data
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file provided'
            }), 400

        file = request.files['file']

        # Check if file was selected
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400

        # Read file data
        file_data = file.read()
        filename = file.filename

        # Validate Excel file
        validation_result = DataService.validate_excel_file(file_data, filename)

        if validation_result['valid']:
            return jsonify({
                'success': True,
                'validation': validation_result
            }), 200
        else:
            return jsonify({
                'success': False,
                'validation': validation_result
            }), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to validate Excel file: {str(e)}'
        }), 500


@data_bp.errorhandler(413)
def file_too_large(error):
    """Handle file size limit exceeded"""
    return jsonify({
        'success': False,
        'error': 'File size exceeds maximum limit (10MB)'
    }), 413


@data_bp.errorhandler(404)
def data_not_found(error):
    """Handle 404 errors for data endpoints"""
    return jsonify({
        'success': False,
        'error': 'Data endpoint not found'
    }), 404


@data_bp.errorhandler(500)
def data_server_error(error):
    """Handle 500 errors for data endpoints"""
    return jsonify({
        'success': False,
        'error': 'Internal server error in data service'
    }), 500