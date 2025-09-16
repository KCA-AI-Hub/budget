"""
FinancialPeriod Model

Represents time periods for financial data with monthly granularity.
Each period represents a specific month in a year (e.g., 2024년 3월).
"""
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Boolean, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship, validates
from config.database import db


class FinancialPeriod(db.Model):
    """
    FinancialPeriod model for tracking monthly financial periods

    Attributes:
        id: Primary key
        year: Year (2020-2030)
        month: Month (1-12)
        quarter: Calculated quarter (1-4)
        display_name: Korean display name (e.g., "2024년 3월")
        is_closed: Whether this period is closed for data entry
        created_at: Record creation timestamp
        updated_at: Last update timestamp
    """

    __tablename__ = 'financial_period'

    # Primary key
    id = Column(Integer, primary_key=True)

    # Period fields
    year = Column(Integer, nullable=False, index=True)
    month = Column(Integer, nullable=False, index=True)
    quarter = Column(Integer, nullable=False)  # Calculated from month
    display_name = Column(String(20), nullable=False)  # e.g., "2024년 3월"
    is_closed = Column(Boolean, nullable=False, default=False)

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Unique constraint on year + month combination
    __table_args__ = (
        UniqueConstraint('year', 'month', name='uq_financial_period_year_month'),
    )

    # Relationships (will be added when other models are created)
    financial_records = relationship("FinancialRecord", back_populates="period", cascade="all, delete-orphan")
    calculated_metrics = relationship("CalculatedMetrics", back_populates="period", cascade="all, delete-orphan")
    forecast_targets = relationship("ForecastData", back_populates="target_period", cascade="all, delete-orphan")

    # Validation
    @validates('year')
    def validate_year(self, key, year):
        """Validate year is within business planning range"""
        if year is None or year < 2020 or year > 2030:
            raise ValueError("Year must be between 2020 and 2030")
        return year

    @validates('month')
    def validate_month(self, key, month):
        """Validate month is valid calendar month"""
        if month is None or month < 1 or month > 12:
            raise ValueError("Month must be between 1 and 12")
        return month

    def __init__(self, year, month, **kwargs):
        """Initialize FinancialPeriod with automatic quarter and display_name calculation"""
        # Validate inputs first
        if year is None or year < 2020 or year > 2030:
            raise ValueError("Year must be between 2020 and 2030")
        if month is None or month < 1 or month > 12:
            raise ValueError("Month must be between 1 and 12")

        # Set basic fields
        self.year = year
        self.month = month

        # Calculate quarter (1-4)
        self.quarter = ((month - 1) // 3) + 1

        # Generate Korean display name
        self.display_name = f"{year}년 {month}월"

        # Set other fields from kwargs
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)

    # String representation
    def __repr__(self):
        return f"<FinancialPeriod(id={self.id}, year={self.year}, month={self.month}, quarter={self.quarter})>"

    def __str__(self):
        return self.display_name

    # Instance methods
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'year': self.year,
            'month': self.month,
            'quarter': self.quarter,
            'display_name': self.display_name,
            'is_closed': self.is_closed,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def get_quarter(self):
        """Get quarter number (1-4)"""
        return self.quarter

    def get_display_name(self):
        """Get Korean formatted display name"""
        return self.display_name

    def is_current_period(self):
        """Check if this period represents the current month"""
        now = datetime.now()
        return self.year == now.year and self.month == now.month

    def is_future_period(self):
        """Check if this period is in the future"""
        now = datetime.now()
        if self.year > now.year:
            return True
        elif self.year == now.year and self.month > now.month:
            return True
        return False

    def is_past_period(self):
        """Check if this period is in the past"""
        return not (self.is_current_period() or self.is_future_period())

    def get_date_range(self):
        """Get the start and end date for this period"""
        from calendar import monthrange

        start_date = date(self.year, self.month, 1)
        last_day = monthrange(self.year, self.month)[1]
        end_date = date(self.year, self.month, last_day)

        return start_date, end_date

    def get_previous_period(self):
        """Get the previous month's period"""
        if self.month == 1:
            # January -> previous December
            return FinancialPeriod.get_or_create(self.year - 1, 12)
        else:
            return FinancialPeriod.get_or_create(self.year, self.month - 1)

    def get_next_period(self):
        """Get the next month's period"""
        if self.month == 12:
            # December -> next January
            return FinancialPeriod.get_or_create(self.year + 1, 1)
        else:
            return FinancialPeriod.get_or_create(self.year, self.month + 1)

    # Class methods for common operations
    @classmethod
    def get_or_create(cls, year, month):
        """Get existing period or create new one"""
        period = cls.query.filter_by(year=year, month=month).first()
        if not period:
            period = cls(year=year, month=month)
            db.session.add(period)
            try:
                db.session.commit()
            except Exception as e:
                db.session.rollback()
                raise e
        return period

    @classmethod
    def get_year_periods(cls, year):
        """Get all periods for a specific year"""
        return cls.query.filter_by(year=year).order_by(cls.month).all()

    @classmethod
    def get_quarter_periods(cls, year, quarter):
        """Get all periods for a specific quarter"""
        return cls.query.filter_by(year=year, quarter=quarter).order_by(cls.month).all()

    @classmethod
    def get_current_period(cls):
        """Get the current month's period"""
        now = datetime.now()
        return cls.get_or_create(now.year, now.month)

    @classmethod
    def get_recent_periods(cls, limit=12):
        """Get recent periods, limited by count"""
        return cls.query.order_by(cls.year.desc(), cls.month.desc()).limit(limit).all()

    @classmethod
    def get_periods_range(cls, start_year, start_month, end_year, end_month):
        """Get periods within a date range"""
        # Build query for date range
        query = cls.query

        # Start date condition
        start_condition = (cls.year > start_year) | \
                         ((cls.year == start_year) & (cls.month >= start_month))

        # End date condition
        end_condition = (cls.year < end_year) | \
                       ((cls.year == end_year) & (cls.month <= end_month))

        return query.filter(start_condition & end_condition)\
                   .order_by(cls.year, cls.month).all()

    @classmethod
    def create_periods_for_year(cls, year):
        """Create all 12 periods for a given year"""
        created_periods = []
        for month in range(1, 13):
            period = cls.get_or_create(year, month)
            created_periods.append(period)
        return created_periods

    @classmethod
    def get_available_years(cls):
        """Get list of years that have periods"""
        result = db.session.query(cls.year).distinct().order_by(cls.year.desc()).all()
        return [row[0] for row in result]

    # Business logic methods
    def close_period(self):
        """Close this period for data entry"""
        self.is_closed = True
        self.updated_at = datetime.utcnow()
        db.session.commit()

    def reopen_period(self):
        """Reopen this period for data entry"""
        self.is_closed = False
        self.updated_at = datetime.utcnow()
        db.session.commit()

    def get_financial_summary(self):
        """Get financial summary for this period"""
        # Will be implemented when FinancialRecord model is created
        pass

    def has_data(self):
        """Check if this period has any financial data"""
        # Will be implemented when FinancialRecord model is created
        return False