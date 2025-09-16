"""
FinancialRecord Model

Base model for storing revenue and expense data entries.
Each record represents either revenue or expense for a specific business area and period.
"""
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import Column, Integer, String, Numeric, Text, DateTime, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import relationship, validates
from sqlalchemy.ext.hybrid import hybrid_property
from config.database import db


class FinancialRecord(db.Model):
    """
    FinancialRecord model for storing revenue and expense data

    Attributes:
        id: Primary key
        business_area_id: Foreign key to BusinessArea
        period_id: Foreign key to FinancialPeriod
        record_type: 'revenue' or 'expense'
        amount: Financial amount with 2 decimal precision
        currency: Currency code (default: KRW)
        entry_method: How data was entered ('manual', 'upload', 'import')
        source_file: Optional source file name for uploaded data
        notes: Optional notes about this record
        created_at: Record creation timestamp
        updated_at: Last update timestamp
    """

    __tablename__ = 'financial_record'

    # Primary key
    id = Column(Integer, primary_key=True)

    # Foreign keys
    business_area_id = Column(Integer, ForeignKey('business_area.id', ondelete='CASCADE'), nullable=False, index=True)
    period_id = Column(Integer, ForeignKey('financial_period.id', ondelete='RESTRICT'), nullable=False, index=True)

    # Record data
    record_type = Column(String(10), nullable=False, index=True)  # 'revenue' or 'expense'
    amount = Column(Numeric(precision=15, scale=2), nullable=False)  # Up to 999,999,999,999.99
    currency = Column(String(3), nullable=False, default='KRW')

    # Metadata
    entry_method = Column(String(10), nullable=False, default='manual')  # 'manual', 'upload', 'import'
    source_file = Column(String(255))  # Optional source file for uploaded data
    notes = Column(Text)  # Optional notes

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Constraints
    __table_args__ = (
        # Unique constraint: one record per business area + period + record type
        UniqueConstraint('business_area_id', 'period_id', 'record_type',
                        name='uq_financial_record_area_period_type'),
        # Check constraint: amount must be non-negative
        CheckConstraint('amount >= 0', name='ck_financial_record_amount_positive'),
        # Check constraint: record_type must be valid
        CheckConstraint("record_type IN ('revenue', 'expense')", name='ck_financial_record_type_valid'),
        # Check constraint: entry_method must be valid
        CheckConstraint("entry_method IN ('manual', 'upload', 'import')", name='ck_financial_record_entry_method_valid'),
    )

    # Relationships
    business_area = relationship("BusinessArea", back_populates="financial_records")
    period = relationship("FinancialPeriod", back_populates="financial_records")

    # Validation
    @validates('record_type')
    def validate_record_type(self, key, record_type):
        """Validate record type"""
        valid_types = ['revenue', 'expense']
        if record_type not in valid_types:
            raise ValueError(f"Record type must be one of {valid_types}")
        return record_type

    @validates('amount')
    def validate_amount(self, key, amount):
        """Validate amount is non-negative"""
        if amount is None:
            raise ValueError("Amount cannot be None")

        # Convert to Decimal for proper financial calculations
        if not isinstance(amount, Decimal):
            amount = Decimal(str(amount))

        if amount < 0:
            raise ValueError("Amount must be non-negative")

        # Round to 2 decimal places for financial precision
        return amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    @validates('currency')
    def validate_currency(self, key, currency):
        """Validate currency code"""
        if not currency:
            raise ValueError("Currency cannot be empty")

        # For now, we primarily support KRW, but could expand
        valid_currencies = ['KRW', 'USD', 'EUR', 'JPY']
        if currency not in valid_currencies:
            raise ValueError(f"Currency must be one of {valid_currencies}")

        return currency.upper()

    @validates('entry_method')
    def validate_entry_method(self, key, entry_method):
        """Validate entry method"""
        valid_methods = ['manual', 'upload', 'import']
        if entry_method not in valid_methods:
            raise ValueError(f"Entry method must be one of {valid_methods}")
        return entry_method

    # String representation
    def __repr__(self):
        return f"<FinancialRecord(id={self.id}, business_area_id={self.business_area_id}, " \
               f"period_id={self.period_id}, type='{self.record_type}', amount={self.amount})>"

    def __str__(self):
        return f"{self.business_area.display_name if self.business_area else 'Unknown'} - " \
               f"{self.period.display_name if self.period else 'Unknown'} - " \
               f"{self.record_type}: {self.formatted_amount()}"

    # Instance methods
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'business_area_id': self.business_area_id,
            'business_area': self.business_area.to_dict() if self.business_area else None,
            'period_id': self.period_id,
            'period': self.period.to_dict() if self.period else None,
            'record_type': self.record_type,
            'amount': float(self.amount),
            'currency': self.currency,
            'entry_method': self.entry_method,
            'source_file': self.source_file,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def formatted_amount(self, include_currency=True):
        """Format amount for display"""
        if include_currency:
            if self.currency == 'KRW':
                return f"₩{self.amount:,.0f}"
            else:
                return f"{self.amount:,.2f} {self.currency}"
        else:
            return f"{self.amount:,.2f}"

    @hybrid_property
    def is_revenue(self):
        """Check if this is a revenue record"""
        return self.record_type == 'revenue'

    @hybrid_property
    def is_expense(self):
        """Check if this is an expense record"""
        return self.record_type == 'expense'

    # Class methods for common operations
    @classmethod
    def get_by_business_area(cls, business_area_id, year=None, record_type=None):
        """Get records for a specific business area"""
        query = cls.query.filter_by(business_area_id=business_area_id)

        if year:
            query = query.join(cls.period).filter_by(year=year)

        if record_type:
            query = query.filter_by(record_type=record_type)

        return query.order_by(cls.period_id.desc()).all()

    @classmethod
    def get_by_period(cls, period_id, record_type=None):
        """Get records for a specific period"""
        query = cls.query.filter_by(period_id=period_id)

        if record_type:
            query = query.filter_by(record_type=record_type)

        return query.order_by(cls.business_area_id).all()

    @classmethod
    def get_revenue_records(cls, business_area_id=None, year=None):
        """Get revenue records with optional filters"""
        query = cls.query.filter_by(record_type='revenue')

        if business_area_id:
            query = query.filter_by(business_area_id=business_area_id)

        if year:
            query = query.join(cls.period).filter_by(year=year)

        return query.all()

    @classmethod
    def get_expense_records(cls, business_area_id=None, year=None):
        """Get expense records with optional filters"""
        query = cls.query.filter_by(record_type='expense')

        if business_area_id:
            query = query.filter_by(business_area_id=business_area_id)

        if year:
            query = query.join(cls.period).filter_by(year=year)

        return query.all()

    @classmethod
    def create_or_update(cls, business_area_id, period_id, record_type, amount, **kwargs):
        """Create new record or update existing one"""
        # Check if record already exists
        existing = cls.query.filter_by(
            business_area_id=business_area_id,
            period_id=period_id,
            record_type=record_type
        ).first()

        if existing:
            # Update existing record
            existing.amount = amount
            existing.updated_at = datetime.utcnow()
            for key, value in kwargs.items():
                if hasattr(existing, key):
                    setattr(existing, key, value)
            record = existing
        else:
            # Create new record
            record = cls(
                business_area_id=business_area_id,
                period_id=period_id,
                record_type=record_type,
                amount=amount,
                **kwargs
            )
            db.session.add(record)

        try:
            db.session.commit()
            return record
        except Exception as e:
            db.session.rollback()
            raise e

    @classmethod
    def bulk_create(cls, records_data):
        """Create multiple records efficiently"""
        records = []
        for record_data in records_data:
            record = cls(**record_data)
            records.append(record)

        db.session.add_all(records)
        try:
            db.session.commit()
            return records
        except Exception as e:
            db.session.rollback()
            raise e

    # Business logic methods
    def calculate_net_profit_contribution(self):
        """Calculate this record's contribution to net profit"""
        if self.record_type == 'revenue':
            return self.amount
        elif self.record_type == 'expense':
            return -self.amount
        return Decimal('0')

    def get_yoy_growth_rate(self, previous_year_amount):
        """Calculate year-over-year growth rate"""
        if previous_year_amount is None or previous_year_amount == 0:
            return None

        current_amount = self.amount
        growth_rate = ((current_amount - previous_year_amount) / previous_year_amount) * 100
        return growth_rate.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    def get_quarter_total(self):
        """Get total amount for this record's quarter"""
        from sqlalchemy import func
        quarter = self.period.quarter
        year = self.period.year

        result = db.session.query(func.sum(cls.amount)).join(cls.period).filter(
            cls.business_area_id == self.business_area_id,
            cls.record_type == self.record_type,
            FinancialPeriod.year == year,
            FinancialPeriod.quarter == quarter
        ).scalar()

        return result or Decimal('0')

    def copy_to_period(self, target_period_id, entry_method='manual'):
        """Copy this record to another period"""
        new_record = FinancialRecord(
            business_area_id=self.business_area_id,
            period_id=target_period_id,
            record_type=self.record_type,
            amount=self.amount,
            currency=self.currency,
            entry_method=entry_method,
            notes=f"Copied from {self.period.display_name if self.period else 'previous period'}"
        )

        db.session.add(new_record)
        try:
            db.session.commit()
            return new_record
        except Exception as e:
            db.session.rollback()
            raise e


# Helper classes for specialized data access
class RevenueData:
    """Helper class for revenue-specific operations"""

    @staticmethod
    def get_by_business_area(business_area_id, year=None):
        """Get revenue records for specific business area"""
        return FinancialRecord.get_revenue_records(business_area_id, year)

    @staticmethod
    def get_growth_rate(business_area_id, current_year, previous_year):
        """Calculate year-over-year revenue growth rate"""
        current_total = RevenueData.get_year_total(business_area_id, current_year)
        previous_total = RevenueData.get_year_total(business_area_id, previous_year)

        if previous_total == 0:
            return None

        growth_rate = ((current_total - previous_total) / previous_total) * 100
        return growth_rate.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    @staticmethod
    def get_year_total(business_area_id, year):
        """Get total revenue for business area in specific year"""
        from sqlalchemy import func
        result = db.session.query(func.sum(FinancialRecord.amount)).join(FinancialRecord.period).filter(
            FinancialRecord.business_area_id == business_area_id,
            FinancialRecord.record_type == 'revenue',
            FinancialPeriod.year == year
        ).scalar()

        return result or Decimal('0')

    @staticmethod
    def get_seasonal_pattern(business_area_id):
        """Analyze monthly revenue patterns across years"""
        from sqlalchemy import func
        results = db.session.query(
            FinancialPeriod.month,
            func.avg(FinancialRecord.amount).label('avg_amount')
        ).join(FinancialRecord.period).filter(
            FinancialRecord.business_area_id == business_area_id,
            FinancialRecord.record_type == 'revenue'
        ).group_by(FinancialPeriod.month).order_by(FinancialPeriod.month).all()

        return {month: float(avg_amount) for month, avg_amount in results}


class ExpenseData:
    """Helper class for expense-specific operations"""

    @staticmethod
    def get_by_business_area(business_area_id, year=None):
        """Get expense records for specific business area"""
        return FinancialRecord.get_expense_records(business_area_id, year)

    @staticmethod
    def calculate_ratios(business_area_id, year):
        """Calculate expense ratios (placeholder for complex calculation)"""
        total_expenses = ExpenseData.get_year_total(business_area_id, year)

        if total_expenses == 0:
            return {
                'personnel_ratio': 0,
                'operating_ratio': 0,
                'investment_ratio': 0
            }

        # For now, return placeholder ratios
        # In a real system, you'd categorize expenses by type
        return {
            'personnel_ratio': 45.0,  # Personnel costs as % of total expenses
            'operating_ratio': 35.0,  # Operating costs as % of total expenses
            'investment_ratio': 20.0  # Investment costs as % of total expenses
        }

    @staticmethod
    def get_year_total(business_area_id, year):
        """Get total expenses for business area in specific year"""
        from sqlalchemy import func
        result = db.session.query(func.sum(FinancialRecord.amount)).join(FinancialRecord.period).filter(
            FinancialRecord.business_area_id == business_area_id,
            FinancialRecord.record_type == 'expense',
            FinancialPeriod.year == year
        ).scalar()

        return result or Decimal('0')

    @staticmethod
    def get_efficiency_metrics(business_area_id, year):
        """Calculate efficiency indicators"""
        total_expenses = ExpenseData.get_year_total(business_area_id, year)
        total_revenue = RevenueData.get_year_total(business_area_id, year)

        if total_revenue == 0:
            return {'expense_ratio': 0, 'efficiency_score': 0}

        expense_ratio = (total_expenses / total_revenue) * 100
        efficiency_score = max(0, 100 - float(expense_ratio))

        return {
            'expense_ratio': float(expense_ratio.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)),
            'efficiency_score': efficiency_score
        }