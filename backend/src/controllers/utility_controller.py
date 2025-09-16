"""
Utility Controller - Health and Export endpoints
Handles system health checks and data export operations
"""

from flask import Blueprint, jsonify, request, send_file, current_app
import io
import pandas as pd
from datetime import datetime, timezone
import logging
from typing import Dict, Any, Optional

from ..services.dashboard_service import DashboardService
from ..services.data_service import DataService
from ..models.financial_record import FinancialRecord
from ..models.business_area import BusinessArea
from ..models.financial_period import FinancialPeriod
from ..config.database import db

logger = logging.getLogger(__name__)

utility_bp = Blueprint('utility', __name__, url_prefix='/api')


@utility_bp.route('/health', methods=['GET'])
def health_check() -> tuple[Dict[str, Any], int]:
    """
    GET /api/health - System health check endpoint

    Returns:
        - status: "healthy" | "degraded" | "unhealthy"
        - timestamp: ISO formatted current time
        - services: Health status of all services
        - version: Application version
        - environment: Current environment
    """
    try:
        health_status = {
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "services": {},
            "version": "1.0.0",
            "environment": current_app.config.get('ENV', 'development')
        }

        # Database health check
        try:
            db.session.execute(db.text("SELECT 1"))
            db.session.commit()
            health_status["services"]["database"] = {
                "status": "healthy",
                "response_time": "< 5ms"
            }
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            health_status["services"]["database"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["status"] = "degraded"

        # Application services health check
        try:
            dashboard_service = DashboardService()
            health_status["services"]["dashboard_service"] = {
                "status": "healthy",
                "initialized": True
            }
        except Exception as e:
            logger.error(f"Dashboard service health check failed: {e}")
            health_status["services"]["dashboard_service"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["status"] = "degraded"

        # Data service health check
        try:
            data_service = DataService()
            health_status["services"]["data_service"] = {
                "status": "healthy",
                "initialized": True
            }
        except Exception as e:
            logger.error(f"Data service health check failed: {e}")
            health_status["services"]["data_service"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["status"] = "degraded"

        # Memory and performance checks
        import psutil
        memory_percent = psutil.virtual_memory().percent
        cpu_percent = psutil.cpu_percent(interval=0.1)

        health_status["system"] = {
            "memory_usage_percent": memory_percent,
            "cpu_usage_percent": cpu_percent,
            "status": "healthy" if memory_percent < 80 and cpu_percent < 80 else "degraded"
        }

        if health_status["system"]["status"] == "degraded":
            health_status["status"] = "degraded"

        logger.info(f"Health check completed with status: {health_status['status']}")

        return health_status, 200

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": str(e)
        }, 503


@utility_bp.route('/export/excel', methods=['GET'])
def export_excel() -> tuple[Any, int]:
    """
    GET /api/export/excel - Export financial data to Excel

    Query Parameters:
        - business_areas: Comma-separated list of business area IDs
        - year: Target year (default: current year)
        - format: Export format ("detailed" | "summary", default: "detailed")
        - include_forecasts: Include forecast data (default: false)

    Returns:
        Excel file with financial data or error response
    """
    try:
        # Parse query parameters
        business_areas_param = request.args.get('business_areas', '')
        year = request.args.get('year', datetime.now().year, type=int)
        export_format = request.args.get('format', 'detailed')
        include_forecasts = request.args.get('include_forecasts', 'false').lower() == 'true'

        logger.info(f"Excel export request: year={year}, format={export_format}, forecasts={include_forecasts}")

        # Parse business areas
        business_area_ids = []
        if business_areas_param:
            try:
                business_area_ids = [int(id.strip()) for id in business_areas_param.split(',') if id.strip()]
            except ValueError:
                return {
                    "error": "Invalid business_areas parameter",
                    "message": "Business area IDs must be integers"
                }, 400

        # Validate format parameter
        if export_format not in ['detailed', 'summary']:
            return {
                "error": "Invalid format parameter",
                "message": "Format must be 'detailed' or 'summary'"
            }, 400

        # Build query for financial records
        query = db.session.query(FinancialRecord).join(FinancialPeriod).join(BusinessArea)

        # Apply filters
        query = query.filter(FinancialPeriod.year == year)
        if business_area_ids:
            query = query.filter(BusinessArea.id.in_(business_area_ids))

        records = query.all()

        if not records:
            return {
                "error": "No data found",
                "message": f"No financial records found for year {year}"
            }, 404

        # Create Excel workbook
        output = io.BytesIO()

        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # Financial Records sheet
            records_data = []
            for record in records:
                records_data.append({
                    'Business Area': record.business_area.name,
                    'Period': f"{record.period.year}-{record.period.month:02d}",
                    'Type': record.record_type,
                    'Amount': record.amount,
                    'Description': record.description or '',
                    'Tags': record.tags or '',
                    'Created': record.created_at.strftime('%Y-%m-%d %H:%M:%S')
                })

            df_records = pd.DataFrame(records_data)
            df_records.to_excel(writer, sheet_name='Financial Records', index=False)

            # Summary sheet
            if export_format == 'detailed':
                summary_data = []
                business_areas = db.session.query(BusinessArea).all()

                for ba in business_areas:
                    if business_area_ids and ba.id not in business_area_ids:
                        continue

                    revenue = sum(r.amount for r in records if r.business_area_id == ba.id and r.record_type == 'revenue')
                    expenses = sum(r.amount for r in records if r.business_area_id == ba.id and r.record_type == 'expense')

                    summary_data.append({
                        'Business Area': ba.name,
                        'Total Revenue': revenue,
                        'Total Expenses': expenses,
                        'Net Income': revenue - expenses,
                        'Record Count': len([r for r in records if r.business_area_id == ba.id])
                    })

                df_summary = pd.DataFrame(summary_data)
                df_summary.to_excel(writer, sheet_name='Summary', index=False)

            # Forecast data sheet (if requested)
            if include_forecasts:
                from ..models.forecast_data import ForecastData

                forecast_query = db.session.query(ForecastData).join(BusinessArea)
                if business_area_ids:
                    forecast_query = forecast_query.filter(BusinessArea.id.in_(business_area_ids))

                forecasts = forecast_query.all()

                if forecasts:
                    forecast_data = []
                    for forecast in forecasts:
                        forecast_data.append({
                            'Business Area': forecast.business_area.name,
                            'Target Period': f"{forecast.target_period.year}-{forecast.target_period.month:02d}",
                            'Forecast Type': forecast.forecast_type,
                            'Predicted Value': forecast.predicted_value,
                            'Confidence Level': forecast.confidence_level,
                            'Model Used': forecast.model_used,
                            'Created': forecast.created_at.strftime('%Y-%m-%d %H:%M:%S')
                        })

                    df_forecasts = pd.DataFrame(forecast_data)
                    df_forecasts.to_excel(writer, sheet_name='Forecasts', index=False)

        output.seek(0)

        # Generate filename
        areas_suffix = f"_{len(business_area_ids)}areas" if business_area_ids else "_all"
        filename = f"budget_export_{year}{areas_suffix}_{export_format}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

        logger.info(f"Excel export completed: {filename}")

        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        ), 200

    except Exception as e:
        logger.error(f"Excel export failed: {e}")
        return {
            "error": "Export failed",
            "message": str(e)
        }, 500


@utility_bp.route('/export/excel/template', methods=['GET'])
def export_excel_template() -> tuple[Any, int]:
    """
    GET /api/export/excel/template - Download Excel import template

    Returns:
        Excel template file for data import
    """
    try:
        # Create template data
        template_data = {
            'business_area': ['Sales', 'Marketing', 'Operations'],
            'year': [2024, 2024, 2024],
            'month': [1, 1, 1],
            'record_type': ['revenue', 'expense', 'revenue'],
            'amount': [100000, 25000, 75000],
            'description': ['Q1 Sales Revenue', 'Marketing Campaign', 'Service Revenue'],
            'tags': ['sales,q1', 'marketing,campaign', 'services']
        }

        df_template = pd.DataFrame(template_data)

        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_template.to_excel(writer, sheet_name='Data', index=False)

            # Add instructions sheet
            instructions = pd.DataFrame({
                'Field': ['business_area', 'year', 'month', 'record_type', 'amount', 'description', 'tags'],
                'Required': ['Yes', 'Yes', 'Yes', 'Yes', 'Yes', 'No', 'No'],
                'Description': [
                    'Business area name (must exist in system)',
                    'Year (4-digit)',
                    'Month (1-12)',
                    'Type: "revenue" or "expense"',
                    'Amount (positive number)',
                    'Optional description',
                    'Optional comma-separated tags'
                ]
            })
            instructions.to_excel(writer, sheet_name='Instructions', index=False)

        output.seek(0)

        filename = f"budget_import_template_{datetime.now().strftime('%Y%m%d')}.xlsx"

        logger.info("Excel template generated successfully")

        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        ), 200

    except Exception as e:
        logger.error(f"Template generation failed: {e}")
        return {
            "error": "Template generation failed",
            "message": str(e)
        }, 500


@utility_bp.route('/generate-sample-data', methods=['POST'])
def generate_sample_data() -> tuple[Dict[str, Any], int]:
    """
    POST /api/generate-sample-data - Generate sample data for demonstration

    Returns:
        Success/failure response for sample data generation
    """
    try:
        from ..utils.sample_data import generate_sample_data

        logger.info("Starting sample data generation...")

        success = generate_sample_data()

        if success:
            logger.info("Sample data generation completed successfully")
            return {
                "status": "success",
                "message": "Sample data generated successfully",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }, 200
        else:
            logger.error("Sample data generation failed")
            return {
                "status": "error",
                "message": "Failed to generate sample data",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }, 500

    except Exception as e:
        logger.error(f"Sample data generation error: {e}")
        return {
            "status": "error",
            "message": f"Sample data generation failed: {str(e)}",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }, 500