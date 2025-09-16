"""
FileUploadLog Model

Tracks Excel file uploads and their processing status.
Provides audit trail and duplicate detection for file uploads.
"""
from datetime import datetime
import hashlib
from sqlalchemy import Column, Integer, String, DateTime, Text, Index, CheckConstraint
from sqlalchemy.orm import validates
from config.database import db


class FileUploadLog(db.Model):
    """
    FileUploadLog model for tracking file uploads

    Attributes:
        id: Primary key
        filename: Original filename
        file_size: File size in bytes
        file_hash: SHA-256 hash for duplicate detection
        upload_method: How file was uploaded ('drag_drop', 'file_select')
        processing_status: Current status ('uploaded', 'processing', 'completed', 'failed')
        records_imported: Number of records successfully imported
        error_message: Error details if processing failed
        processed_at: When processing was completed
        created_at: Upload timestamp
    """

    __tablename__ = 'file_upload_log'

    # Primary key
    id = Column(Integer, primary_key=True)

    # File information
    filename = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)  # Size in bytes
    file_hash = Column(String(64), nullable=False, index=True)  # SHA-256 hash

    # Upload metadata
    upload_method = Column(String(20), nullable=False, default='file_select')
    processing_status = Column(String(20), nullable=False, default='uploaded')
    records_imported = Column(Integer, nullable=False, default=0)
    error_message = Column(Text)

    # Timestamps
    processed_at = Column(DateTime)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Constraints
    __table_args__ = (
        CheckConstraint('file_size > 0', name='ck_file_upload_size_positive'),
        CheckConstraint('records_imported >= 0', name='ck_file_upload_records_positive'),
        CheckConstraint("upload_method IN ('drag_drop', 'file_select')", name='ck_file_upload_method_valid'),
        CheckConstraint("processing_status IN ('uploaded', 'processing', 'completed', 'failed')",
                       name='ck_file_upload_status_valid'),
        Index('idx_file_upload_hash', 'file_hash'),  # For duplicate detection
        Index('idx_file_upload_status', 'processing_status'),
    )

    # Validation
    @validates('filename')
    def validate_filename(self, key, filename):
        """Validate filename"""
        if not filename:
            raise ValueError("Filename cannot be empty")

        # Check if it's an Excel file
        valid_extensions = ['.xlsx', '.xls']
        if not any(filename.lower().endswith(ext) for ext in valid_extensions):
            raise ValueError("File must be an Excel file (.xlsx or .xls)")

        return filename

    @validates('file_size')
    def validate_file_size(self, key, file_size):
        """Validate file size"""
        if file_size <= 0:
            raise ValueError("File size must be positive")

        # Check maximum file size (10MB as per spec)
        max_size = 10 * 1024 * 1024  # 10MB
        if file_size > max_size:
            raise ValueError(f"File size exceeds maximum limit of {max_size} bytes")

        return file_size

    @validates('upload_method')
    def validate_upload_method(self, key, upload_method):
        """Validate upload method"""
        valid_methods = ['drag_drop', 'file_select']
        if upload_method not in valid_methods:
            raise ValueError(f"Upload method must be one of {valid_methods}")
        return upload_method

    @validates('processing_status')
    def validate_processing_status(self, key, processing_status):
        """Validate processing status"""
        valid_statuses = ['uploaded', 'processing', 'completed', 'failed']
        if processing_status not in valid_statuses:
            raise ValueError(f"Processing status must be one of {valid_statuses}")
        return processing_status

    def __repr__(self):
        return f"<FileUploadLog(id={self.id}, filename='{self.filename}', " \
               f"status='{self.processing_status}', records={self.records_imported})>"

    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'filename': self.filename,
            'file_size': self.file_size,
            'file_hash': self.file_hash,
            'upload_method': self.upload_method,
            'processing_status': self.processing_status,
            'records_imported': self.records_imported,
            'error_message': self.error_message,
            'processed_at': self.processed_at.isoformat() if self.processed_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    @staticmethod
    def calculate_file_hash(file_content):
        """Calculate SHA-256 hash of file content"""
        return hashlib.sha256(file_content).hexdigest()

    @classmethod
    def create_upload_log(cls, filename, file_size, file_content, upload_method='file_select'):
        """Create new upload log entry"""
        file_hash = cls.calculate_file_hash(file_content)

        # Check for duplicate
        existing = cls.query.filter_by(file_hash=file_hash).first()
        if existing:
            raise ValueError(f"File already uploaded: {existing.filename} on {existing.created_at}")

        upload_log = cls(
            filename=filename,
            file_size=file_size,
            file_hash=file_hash,
            upload_method=upload_method
        )

        db.session.add(upload_log)
        try:
            db.session.commit()
            return upload_log
        except Exception as e:
            db.session.rollback()
            raise e

    def start_processing(self):
        """Mark file as being processed"""
        self.processing_status = 'processing'
        db.session.commit()

    def complete_processing(self, records_imported):
        """Mark processing as completed"""
        self.processing_status = 'completed'
        self.records_imported = records_imported
        self.processed_at = datetime.utcnow()
        db.session.commit()

    def fail_processing(self, error_message):
        """Mark processing as failed"""
        self.processing_status = 'failed'
        self.error_message = error_message
        self.processed_at = datetime.utcnow()
        db.session.commit()

    @classmethod
    def get_recent_uploads(cls, limit=10):
        """Get recent file uploads"""
        return cls.query.order_by(cls.created_at.desc()).limit(limit).all()

    @classmethod
    def get_processing_summary(cls):
        """Get summary of processing status"""
        from sqlalchemy import func

        summary = db.session.query(
            cls.processing_status,
            func.count().label('count'),
            func.sum(cls.records_imported).label('total_records')
        ).group_by(cls.processing_status).all()

        return {
            status: {'count': count, 'total_records': total_records or 0}
            for status, count, total_records in summary
        }