"""
CalculatedMetrics Model

Stores pre-calculated financial metrics for performance optimization.
Metrics include net profit, profit margins, growth rates, and efficiency ratios.
"""
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Boolean, Text, Index
from sqlalchemy.orm import relationship, validates
from config.database import db


class CalculatedMetrics(db.Model):
    """
    CalculatedMetrics model for storing pre-calculated financial metrics

    Attributes:
        id: Primary key
        business_area_id: Foreign key to BusinessArea
        period_id: Foreign key to FinancialPeriod
        metric_type: Type of metric ('net_profit', 'profit_margin', 'growth_rate', 'efficiency_ratio')
        metric_subtype: Subtype for categorization (e.g., 'yoy_growth', 'personnel_ratio')
        value: Calculated metric value with 4 decimal precision
        calculation_method: Formula or method used for calculation
        calculated_at: When this metric was calculated
        is_current: Whether this is the current version (for versioning)
    """

    __tablename__ = 'calculated_metrics'

    # Primary key
    id = Column(Integer, primary_key=True)

    # Foreign keys
    business_area_id = Column(Integer, ForeignKey('business_area.id', ondelete='CASCADE'), nullable=False)
    period_id = Column(Integer, ForeignKey('financial_period.id', ondelete='CASCADE'), nullable=False)

    # Metric data
    metric_type = Column(String(50), nullable=False)  # Main metric category
    metric_subtype = Column(String(50))  # Optional subcategory
    value = Column(Numeric(precision=15, scale=4), nullable=False)  # High precision for percentages
    calculation_method = Column(Text)  # Description of calculation method

    # Metadata
    calculated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    is_current = Column(Boolean, nullable=False, default=True)

    # Relationships
    business_area = relationship("BusinessArea", back_populates="calculated_metrics")
    period = relationship("FinancialPeriod", back_populates="calculated_metrics")

    # Indexes for performance
    __table_args__ = (
        Index('idx_calc_metrics_lookup', 'business_area_id', 'period_id', 'metric_type', 'metric_subtype'),
        Index('idx_calc_metrics_current', 'is_current', 'metric_type'),
    )

    # Validation
    @validates('metric_type')
    def validate_metric_type(self, key, metric_type):
        """Validate metric type"""
        valid_types = [
            'net_profit', 'profit_margin', 'growth_rate', 'efficiency_ratio',
            'revenue_total', 'expense_total', 'seasonal_index', 'benchmark_score'
        ]
        if metric_type not in valid_types:
            raise ValueError(f"Metric type must be one of {valid_types}")
        return metric_type

    @validates('value')
    def validate_value(self, key, value):
        """Validate and format metric value"""
        if value is None:
            raise ValueError("Metric value cannot be None")

        if not isinstance(value, Decimal):
            value = Decimal(str(value))

        return value.quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP)

    def __repr__(self):
        return f"<CalculatedMetrics(id={self.id}, business_area_id={self.business_area_id}, " \
               f"metric_type='{self.metric_type}', value={self.value})>"

    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'business_area_id': self.business_area_id,
            'period_id': self.period_id,
            'metric_type': self.metric_type,
            'metric_subtype': self.metric_subtype,
            'value': float(self.value),
            'calculation_method': self.calculation_method,
            'calculated_at': self.calculated_at.isoformat() if self.calculated_at else None,
            'is_current': self.is_current
        }

    @classmethod
    def calculate_and_store_metrics(cls, business_area_id, period_id):
        """Calculate and store all metrics for a business area and period"""
        # Import here to avoid circular imports
        from .financial_record import FinancialRecord, RevenueData, ExpenseData

        # Get revenue and expense records
        revenue_records = FinancialRecord.get_revenue_records(business_area_id)
        expense_records = FinancialRecord.get_expense_records(business_area_id)

        # Calculate metrics
        metrics_to_store = []

        # Calculate totals for the period
        period_revenue = sum(r.amount for r in revenue_records if r.period_id == period_id)
        period_expense = sum(e.amount for e in expense_records if e.period_id == period_id)

        # Net profit
        net_profit = period_revenue - period_expense
        metrics_to_store.append({
            'business_area_id': business_area_id,
            'period_id': period_id,
            'metric_type': 'net_profit',
            'value': net_profit,
            'calculation_method': 'revenue - expenses'
        })

        # Profit margin
        if period_revenue > 0:
            profit_margin = (net_profit / period_revenue) * 100
            metrics_to_store.append({
                'business_area_id': business_area_id,
                'period_id': period_id,
                'metric_type': 'profit_margin',
                'value': profit_margin,
                'calculation_method': '(net_profit / revenue) * 100'
            })

        # Store metrics
        for metric_data in metrics_to_store:
            cls.create_or_update(**metric_data)

    @classmethod
    def create_or_update(cls, business_area_id, period_id, metric_type, value, **kwargs):
        """Create or update a metric"""
        # Mark existing metrics as outdated
        existing = cls.query.filter_by(
            business_area_id=business_area_id,
            period_id=period_id,
            metric_type=metric_type,
            metric_subtype=kwargs.get('metric_subtype'),
            is_current=True
        ).first()

        if existing:
            existing.is_current = False

        # Create new metric
        new_metric = cls(
            business_area_id=business_area_id,
            period_id=period_id,
            metric_type=metric_type,
            value=value,
            **kwargs
        )

        db.session.add(new_metric)
        try:
            db.session.commit()
            return new_metric
        except Exception as e:
            db.session.rollback()
            raise e