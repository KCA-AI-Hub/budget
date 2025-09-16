"""
DataService

Handles data input, validation, and processing for financial records.
Manages manual data entry and Excel file processing operations.
"""
import hashlib
import io
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Dict, List, Optional, Any, Tuple, BinaryIO
import pandas as pd
from sqlalchemy import and_
from models import (
    BusinessArea, FinancialPeriod, FinancialRecord,
    FileUploadLog, db
)


class DataService:
    """Service for data input and processing operations"""

    # Excel file constraints from specification
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS = ['.xlsx', '.xls']

    @staticmethod
    def save_manual_entry(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Save manually entered financial data.

        Args:
            data: Dictionary containing financial record data

        Returns:
            Result dictionary with success status and record details
        """
        try:
            # Validate required fields
            required_fields = ['business_area_id', 'period_id', 'record_type', 'amount']
            for field in required_fields:
                if field not in data:
                    return {
                        'success': False,
                        'error': f'Missing required field: {field}'
                    }

            # Validate business area exists
            business_area = BusinessArea.query.get(data['business_area_id'])
            if not business_area:
                return {
                    'success': False,
                    'error': f'Invalid business area ID: {data["business_area_id"]}'
                }

            # Validate financial period exists
            period = FinancialPeriod.query.get(data['period_id'])
            if not period:
                return {
                    'success': False,
                    'error': f'Invalid period ID: {data["period_id"]}'
                }

            # Validate record type
            if data['record_type'] not in ['revenue', 'expense']:
                return {
                    'success': False,
                    'error': f'Invalid record type: {data["record_type"]}. Must be "revenue" or "expense"'
                }

            # Validate and convert amount
            try:
                amount = Decimal(str(data['amount']))
                if amount < 0:
                    return {
                        'success': False,
                        'error': 'Amount must be non-negative'
                    }
            except (InvalidOperation, ValueError) as e:
                return {
                    'success': False,
                    'error': f'Invalid amount format: {data["amount"]}'
                }

            # Check for existing record (unique constraint)
            existing_record = FinancialRecord.query.filter(
                and_(
                    FinancialRecord.business_area_id == data['business_area_id'],
                    FinancialRecord.period_id == data['period_id'],
                    FinancialRecord.record_type == data['record_type']
                )
            ).first()

            if existing_record:
                # Update existing record
                existing_record.amount = amount
                existing_record.updated_at = datetime.utcnow()

                db.session.commit()

                return {
                    'success': True,
                    'action': 'updated',
                    'record_id': existing_record.id,
                    'record': existing_record.to_dict()
                }
            else:
                # Create new record
                record = FinancialRecord(
                    business_area_id=data['business_area_id'],
                    period_id=data['period_id'],
                    record_type=data['record_type'],
                    amount=amount
                )

                db.session.add(record)
                db.session.commit()

                return {
                    'success': True,
                    'action': 'created',
                    'record_id': record.id,
                    'record': record.to_dict()
                }

        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': f'Database error: {str(e)}'
            }

    @staticmethod
    def validate_excel_file(file_data: bytes, filename: str) -> Dict[str, Any]:
        """
        Validate Excel file before processing.

        Args:
            file_data: File content as bytes
            filename: Original filename

        Returns:
            Validation result dictionary
        """
        # Check file size
        if len(file_data) > DataService.MAX_FILE_SIZE:
            return {
                'valid': False,
                'error': f'File size exceeds maximum limit of {DataService.MAX_FILE_SIZE} bytes'
            }

        # Check file extension
        if not any(filename.lower().endswith(ext) for ext in DataService.ALLOWED_EXTENSIONS):
            return {
                'valid': False,
                'error': f'Invalid file extension. Allowed extensions: {DataService.ALLOWED_EXTENSIONS}'
            }

        # Check for duplicate file (by hash)
        file_hash = hashlib.sha256(file_data).hexdigest()
        existing_log = FileUploadLog.query.filter_by(file_hash=file_hash).first()
        if existing_log:
            return {
                'valid': False,
                'error': f'File already uploaded: {existing_log.filename} on {existing_log.created_at}',
                'duplicate_of': existing_log.to_dict()
            }

        # Try to read Excel file
        try:
            file_stream = io.BytesIO(file_data)
            df = pd.read_excel(file_stream, sheet_name=0)  # Read first sheet

            if df.empty:
                return {
                    'valid': False,
                    'error': 'Excel file is empty or has no data'
                }

            # Check required columns
            required_columns = ['business_area', 'period', 'record_type', 'amount']
            missing_columns = [col for col in required_columns if col not in df.columns]

            if missing_columns:
                return {
                    'valid': False,
                    'error': f'Missing required columns: {missing_columns}',
                    'available_columns': list(df.columns)
                }

            return {
                'valid': True,
                'row_count': len(df),
                'columns': list(df.columns),
                'file_hash': file_hash,
                'preview': df.head(5).to_dict('records')  # First 5 rows for preview
            }

        except Exception as e:
            return {
                'valid': False,
                'error': f'Failed to read Excel file: {str(e)}'
            }

    @staticmethod
    def process_excel_file(file_data: bytes, filename: str, upload_method: str = 'file_select') -> Dict[str, Any]:
        """
        Process Excel file and import financial records.

        Args:
            file_data: File content as bytes
            filename: Original filename
            upload_method: How file was uploaded ('drag_drop' or 'file_select')

        Returns:
            Processing result dictionary
        """
        # First validate the file
        validation_result = DataService.validate_excel_file(file_data, filename)
        if not validation_result['valid']:
            return {
                'success': False,
                'error': validation_result['error']
            }

        # Create upload log entry
        try:
            upload_log = FileUploadLog.create_upload_log(
                filename=filename,
                file_size=len(file_data),
                file_content=file_data,
                upload_method=upload_method
            )
        except ValueError as e:
            return {
                'success': False,
                'error': str(e)  # Duplicate file error
            }

        # Start processing
        upload_log.start_processing()

        try:
            # Read Excel file
            file_stream = io.BytesIO(file_data)
            df = pd.read_excel(file_stream, sheet_name=0)

            # Process each row
            processed_records = []
            errors = []

            for index, row in df.iterrows():
                row_result = DataService._process_excel_row(row, index + 1)
                if row_result['success']:
                    processed_records.append(row_result['record'])
                else:
                    errors.append(f"Row {index + 1}: {row_result['error']}")

            # Complete processing
            if errors:
                error_message = f"Processed {len(processed_records)} records with {len(errors)} errors: " + "; ".join(errors[:5])
                if len(errors) > 5:
                    error_message += f" (and {len(errors) - 5} more errors)"

                upload_log.fail_processing(error_message)

                return {
                    'success': False,
                    'records_processed': len(processed_records),
                    'error_count': len(errors),
                    'errors': errors,
                    'upload_log_id': upload_log.id
                }
            else:
                upload_log.complete_processing(len(processed_records))

                return {
                    'success': True,
                    'records_processed': len(processed_records),
                    'error_count': 0,
                    'processed_records': processed_records,
                    'upload_log_id': upload_log.id
                }

        except Exception as e:
            upload_log.fail_processing(f"File processing error: {str(e)}")
            return {
                'success': False,
                'error': f'File processing failed: {str(e)}',
                'upload_log_id': upload_log.id
            }

    @staticmethod
    def _process_excel_row(row: pd.Series, row_number: int) -> Dict[str, Any]:
        """
        Process a single Excel row into a financial record.

        Args:
            row: Pandas Series representing the row
            row_number: Row number for error reporting

        Returns:
            Processing result for the row
        """
        try:
            # Extract and validate business area
            business_area_name = str(row['business_area']).strip()
            business_area = BusinessArea.query.filter_by(name=business_area_name).first()
            if not business_area:
                return {
                    'success': False,
                    'error': f'Invalid business area: {business_area_name}'
                }

            # Extract and validate period
            period_str = str(row['period']).strip()
            # Expected format: "YYYY-MM" or "YYYY/MM"
            try:
                if '-' in period_str:
                    year, month = period_str.split('-')
                elif '/' in period_str:
                    year, month = period_str.split('/')
                else:
                    raise ValueError("Invalid period format")

                year = int(year)
                month = int(month)

                period = FinancialPeriod.query.filter_by(year=year, month=month).first()
                if not period:
                    return {
                        'success': False,
                        'error': f'Period not found: {year}-{month:02d}'
                    }
            except (ValueError, TypeError):
                return {
                    'success': False,
                    'error': f'Invalid period format: {period_str}. Expected YYYY-MM or YYYY/MM'
                }

            # Validate record type
            record_type = str(row['record_type']).strip().lower()
            if record_type not in ['revenue', 'expense']:
                return {
                    'success': False,
                    'error': f'Invalid record type: {record_type}. Must be "revenue" or "expense"'
                }

            # Validate amount
            try:
                amount = Decimal(str(row['amount']))
                if amount < 0:
                    return {
                        'success': False,
                        'error': f'Amount must be non-negative: {amount}'
                    }
            except (InvalidOperation, ValueError):
                return {
                    'success': False,
                    'error': f'Invalid amount: {row["amount"]}'
                }

            # Save the record using manual entry method
            save_result = DataService.save_manual_entry({
                'business_area_id': business_area.id,
                'period_id': period.id,
                'record_type': record_type,
                'amount': amount
            })

            if save_result['success']:
                return {
                    'success': True,
                    'record': save_result['record']
                }
            else:
                return {
                    'success': False,
                    'error': save_result['error']
                }

        except Exception as e:
            return {
                'success': False,
                'error': f'Row processing error: {str(e)}'
            }

    @staticmethod
    def get_upload_history(limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get file upload history.

        Args:
            limit: Maximum number of records to return

        Returns:
            List of upload log records
        """
        upload_logs = FileUploadLog.get_recent_uploads(limit)
        return [log.to_dict() for log in upload_logs]

    @staticmethod
    def get_upload_summary() -> Dict[str, Any]:
        """
        Get summary of file upload processing.

        Returns:
            Upload processing summary
        """
        summary = FileUploadLog.get_processing_summary()
        return {
            'processing_summary': summary,
            'total_files': sum(status_data['count'] for status_data in summary.values()),
            'total_records': sum(status_data['total_records'] for status_data in summary.values())
        }

    @staticmethod
    def delete_financial_record(record_id: int) -> Dict[str, Any]:
        """
        Delete a financial record.

        Args:
            record_id: ID of the record to delete

        Returns:
            Deletion result
        """
        try:
            record = FinancialRecord.query.get(record_id)
            if not record:
                return {
                    'success': False,
                    'error': f'Financial record not found: {record_id}'
                }

            record_data = record.to_dict()
            db.session.delete(record)
            db.session.commit()

            return {
                'success': True,
                'deleted_record': record_data
            }

        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': f'Failed to delete record: {str(e)}'
            }

    @staticmethod
    def get_financial_records(business_area_id: Optional[int] = None,
                            period_id: Optional[int] = None,
                            record_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get financial records with optional filtering.

        Args:
            business_area_id: Filter by business area
            period_id: Filter by period
            record_type: Filter by record type

        Returns:
            List of financial records
        """
        query = FinancialRecord.query

        if business_area_id:
            query = query.filter_by(business_area_id=business_area_id)
        if period_id:
            query = query.filter_by(period_id=period_id)
        if record_type:
            query = query.filter_by(record_type=record_type)

        records = query.order_by(FinancialRecord.created_at.desc()).all()
        return [record.to_dict() for record in records]