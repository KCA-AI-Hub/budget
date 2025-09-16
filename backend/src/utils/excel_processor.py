"""
Excel processing pipeline for Budget Management System.

Handles Excel file upload, parsing, validation, and data transformation
for financial data import functionality.
"""

import os
import logging
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, date
from dataclasses import dataclass
from enum import Enum
import numpy as np
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class ProcessingStatus(Enum):
    """Status of Excel processing."""
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"


@dataclass
class ProcessingResult:
    """Result of Excel processing operation."""
    status: ProcessingStatus
    data: List[Dict[str, Any]]
    total_rows: int
    valid_rows: int
    errors: List[str]
    warnings: List[str]
    preview: List[Dict[str, Any]]


class ExcelProcessor:
    """Excel file processor for financial data."""

    # Supported file extensions
    ALLOWED_EXTENSIONS = {'.xlsx', '.xls', '.csv'}

    # Maximum file size (10MB)
    MAX_FILE_SIZE = 10 * 1024 * 1024

    # Expected column mapping (flexible)
    COLUMN_MAPPING = {
        'date': ['date', 'transaction_date', 'record_date', '날짜', '거래일자'],
        'amount': ['amount', 'value', 'sum', 'total', '금액', '액수'],
        'description': ['description', 'memo', 'note', 'detail', '설명', '메모', '내역'],
        'category': ['category', 'type', 'business_area', '카테고리', '분류', '사업영역'],
        'account': ['account', 'account_name', 'bank', '계좌', '계좌명'],
        'reference': ['reference', 'ref_no', 'transaction_id', '참조번호', '거래번호']
    }

    def __init__(self, upload_folder: str = None):
        """
        Initialize Excel processor.

        Args:
            upload_folder: Directory for temporary file storage
        """
        self.upload_folder = upload_folder or os.path.join(os.getcwd(), 'temp', 'uploads')
        os.makedirs(self.upload_folder, exist_ok=True)

    def validate_file(self, file: FileStorage) -> Tuple[bool, str]:
        """
        Validate uploaded file.

        Args:
            file: Uploaded file object

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not file or not file.filename:
            return False, "No file provided"

        # Check file extension
        _, ext = os.path.splitext(file.filename.lower())
        if ext not in self.ALLOWED_EXTENSIONS:
            return False, f"Unsupported file type. Allowed: {', '.join(self.ALLOWED_EXTENSIONS)}"

        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)  # Reset file pointer

        if file_size > self.MAX_FILE_SIZE:
            return False, f"File too large. Maximum size: {self.MAX_FILE_SIZE // (1024*1024)}MB"

        if file_size == 0:
            return False, "File is empty"

        return True, ""

    def save_temporary_file(self, file: FileStorage) -> str:
        """
        Save uploaded file temporarily.

        Args:
            file: Uploaded file object

        Returns:
            Path to saved file
        """
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        temp_filename = f"{timestamp}_{filename}"
        temp_path = os.path.join(self.upload_folder, temp_filename)

        file.save(temp_path)
        logger.info(f"File saved temporarily: {temp_path}")

        return temp_path

    def read_excel_file(self, file_path: str) -> pd.DataFrame:
        """
        Read Excel or CSV file into DataFrame.

        Args:
            file_path: Path to the file

        Returns:
            Pandas DataFrame

        Raises:
            ValidationError: If file cannot be read
        """
        try:
            _, ext = os.path.splitext(file_path.lower())

            if ext == '.csv':
                # Try different encodings for CSV
                encodings = ['utf-8', 'cp949', 'euc-kr', 'latin-1']
                df = None

                for encoding in encodings:
                    try:
                        df = pd.read_csv(file_path, encoding=encoding)
                        break
                    except UnicodeDecodeError:
                        continue

                if df is None:
                    raise ValidationError("Unable to read CSV file with any supported encoding")

            else:  # Excel files
                df = pd.read_excel(file_path, engine='openpyxl')

            logger.info(f"Successfully read file: {file_path}, Shape: {df.shape}")
            return df

        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            raise ValidationError(f"Unable to read file: {str(e)}")

    def detect_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        Detect column mapping based on column names.

        Args:
            df: Input DataFrame

        Returns:
            Dictionary mapping standard names to actual column names
        """
        detected = {}
        columns_lower = [col.lower().strip() for col in df.columns]

        for standard_name, possible_names in self.COLUMN_MAPPING.items():
            for possible_name in possible_names:
                if possible_name.lower() in columns_lower:
                    actual_column = df.columns[columns_lower.index(possible_name.lower())]
                    detected[standard_name] = actual_column
                    break

        logger.info(f"Detected columns: {detected}")
        return detected

    def validate_data_types(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> List[str]:
        """
        Validate data types and formats.

        Args:
            df: Input DataFrame
            column_mapping: Column name mapping

        Returns:
            List of validation errors
        """
        errors = []

        # Check if required columns exist
        required_columns = ['date', 'amount']
        for req_col in required_columns:
            if req_col not in column_mapping:
                errors.append(f"Required column '{req_col}' not found")

        if errors:
            return errors

        # Validate date column
        if 'date' in column_mapping:
            date_col = column_mapping['date']
            try:
                pd.to_datetime(df[date_col], errors='raise')
            except:
                try:
                    # Try Korean date formats
                    df[date_col] = pd.to_datetime(df[date_col], format='%Y-%m-%d', errors='coerce')
                    if df[date_col].isna().any():
                        errors.append(f"Invalid date format in column '{date_col}'")
                except:
                    errors.append(f"Unable to parse dates in column '{date_col}'")

        # Validate amount column
        if 'amount' in column_mapping:
            amount_col = column_mapping['amount']
            try:
                pd.to_numeric(df[amount_col], errors='raise')
            except:
                # Try to clean numeric data (remove commas, currency symbols)
                cleaned = df[amount_col].astype(str).str.replace(',', '').str.replace('₩', '').str.replace('원', '')
                try:
                    pd.to_numeric(cleaned, errors='raise')
                except:
                    errors.append(f"Invalid numeric format in column '{amount_col}'")

        return errors

    def clean_and_transform_data(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> pd.DataFrame:
        """
        Clean and transform data for processing.

        Args:
            df: Input DataFrame
            column_mapping: Column name mapping

        Returns:
            Cleaned DataFrame
        """
        # Create a copy to avoid modifying original
        cleaned_df = df.copy()

        # Transform date column
        if 'date' in column_mapping:
            date_col = column_mapping['date']
            cleaned_df['processed_date'] = pd.to_datetime(cleaned_df[date_col], errors='coerce')

        # Transform amount column
        if 'amount' in column_mapping:
            amount_col = column_mapping['amount']
            # Remove currency symbols and commas
            amount_str = cleaned_df[amount_col].astype(str).str.replace(',', '').str.replace('₩', '').str.replace('원', '')
            cleaned_df['processed_amount'] = pd.to_numeric(amount_str, errors='coerce')

        # Transform other columns
        for standard_name, actual_col in column_mapping.items():
            if standard_name in ['description', 'category', 'account', 'reference']:
                cleaned_df[f'processed_{standard_name}'] = cleaned_df[actual_col].astype(str).str.strip()

        # Remove rows with critical missing data
        initial_count = len(cleaned_df)
        cleaned_df = cleaned_df.dropna(subset=['processed_date', 'processed_amount'])
        final_count = len(cleaned_df)

        if initial_count != final_count:
            logger.warning(f"Removed {initial_count - final_count} rows with missing critical data")

        return cleaned_df

    def generate_preview(self, df: pd.DataFrame, max_rows: int = 5) -> List[Dict[str, Any]]:
        """
        Generate preview of processed data.

        Args:
            df: Processed DataFrame
            max_rows: Maximum number of rows for preview

        Returns:
            List of dictionaries representing preview data
        """
        preview_df = df.head(max_rows)
        preview = []

        for _, row in preview_df.iterrows():
            preview_row = {}
            for col in df.columns:
                value = row[col]
                if pd.isna(value):
                    preview_row[col] = None
                elif isinstance(value, (datetime, date)):
                    preview_row[col] = value.isoformat()
                elif isinstance(value, np.number):
                    preview_row[col] = float(value) if not np.isnan(value) else None
                else:
                    preview_row[col] = str(value)
            preview.append(preview_row)

        return preview

    def process_file(self, file: FileStorage, column_mapping: Optional[Dict[str, str]] = None) -> ProcessingResult:
        """
        Complete file processing pipeline.

        Args:
            file: Uploaded file object
            column_mapping: Optional custom column mapping

        Returns:
            ProcessingResult object
        """
        errors = []
        warnings = []
        processed_data = []

        try:
            # Step 1: Validate file
            is_valid, error_msg = self.validate_file(file)
            if not is_valid:
                return ProcessingResult(
                    status=ProcessingStatus.ERROR,
                    data=[],
                    total_rows=0,
                    valid_rows=0,
                    errors=[error_msg],
                    warnings=[],
                    preview=[]
                )

            # Step 2: Save temporary file
            temp_path = self.save_temporary_file(file)

            try:
                # Step 3: Read file
                df = self.read_excel_file(temp_path)
                total_rows = len(df)

                if total_rows == 0:
                    return ProcessingResult(
                        status=ProcessingStatus.ERROR,
                        data=[],
                        total_rows=0,
                        valid_rows=0,
                        errors=["File contains no data"],
                        warnings=[],
                        preview=[]
                    )

                # Step 4: Detect or use provided column mapping
                if column_mapping is None:
                    column_mapping = self.detect_columns(df)

                if not column_mapping:
                    return ProcessingResult(
                        status=ProcessingStatus.ERROR,
                        data=[],
                        total_rows=total_rows,
                        valid_rows=0,
                        errors=["Unable to detect required columns"],
                        warnings=[],
                        preview=[]
                    )

                # Step 5: Validate data types
                validation_errors = self.validate_data_types(df, column_mapping)
                errors.extend(validation_errors)

                if validation_errors:
                    return ProcessingResult(
                        status=ProcessingStatus.ERROR,
                        data=[],
                        total_rows=total_rows,
                        valid_rows=0,
                        errors=errors,
                        warnings=warnings,
                        preview=[]
                    )

                # Step 6: Clean and transform data
                cleaned_df = self.clean_and_transform_data(df, column_mapping)
                valid_rows = len(cleaned_df)

                if valid_rows < total_rows:
                    warnings.append(f"Removed {total_rows - valid_rows} rows with invalid data")

                # Step 7: Convert to list of dictionaries
                processed_data = cleaned_df.to_dict('records')

                # Step 8: Generate preview
                preview = self.generate_preview(cleaned_df)

                # Determine final status
                if errors:
                    status = ProcessingStatus.ERROR
                elif warnings:
                    status = ProcessingStatus.WARNING
                else:
                    status = ProcessingStatus.SUCCESS

                return ProcessingResult(
                    status=status,
                    data=processed_data,
                    total_rows=total_rows,
                    valid_rows=valid_rows,
                    errors=errors,
                    warnings=warnings,
                    preview=preview
                )

            finally:
                # Clean up temporary file
                try:
                    os.remove(temp_path)
                except Exception as e:
                    logger.warning(f"Failed to remove temporary file {temp_path}: {e}")

        except Exception as e:
            logger.error(f"Unexpected error during file processing: {e}")
            return ProcessingResult(
                status=ProcessingStatus.ERROR,
                data=[],
                total_rows=0,
                valid_rows=0,
                errors=[f"Processing failed: {str(e)}"],
                warnings=warnings,
                preview=[]
            )

    def generate_template(self) -> pd.DataFrame:
        """
        Generate Excel template for data entry.

        Returns:
            DataFrame with template structure
        """
        template_data = {
            'Date': ['2024-01-01', '2024-01-02', '2024-01-03'],
            'Amount': [100000, -50000, 75000],
            'Description': ['Revenue from sales', 'Office supplies', 'Consulting fee'],
            'Category': ['Revenue', 'Expense', 'Revenue'],
            'Account': ['Main Account', 'Operating Account', 'Main Account'],
            'Reference': ['INV-001', 'PO-123', 'CON-456']
        }

        return pd.DataFrame(template_data)

    def cleanup_old_files(self, max_age_hours: int = 24) -> int:
        """
        Clean up old temporary files.

        Args:
            max_age_hours: Maximum age in hours for files to keep

        Returns:
            Number of files removed
        """
        if not os.path.exists(self.upload_folder):
            return 0

        current_time = datetime.now()
        removed_count = 0

        for filename in os.listdir(self.upload_folder):
            file_path = os.path.join(self.upload_folder, filename)

            try:
                file_modified = datetime.fromtimestamp(os.path.getmtime(file_path))
                age_hours = (current_time - file_modified).total_seconds() / 3600

                if age_hours > max_age_hours:
                    os.remove(file_path)
                    removed_count += 1
                    logger.info(f"Removed old file: {filename}")

            except Exception as e:
                logger.warning(f"Error checking file {filename}: {e}")

        return removed_count


# Export main classes and functions
__all__ = [
    'ExcelProcessor',
    'ProcessingResult',
    'ProcessingStatus',
    'ValidationError'
]