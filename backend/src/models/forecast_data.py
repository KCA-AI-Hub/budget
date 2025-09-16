"""
ForecastData Model

Stores ML-generated predictions and forecasts for revenue, expenses, and net profit.
"""
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Boolean, Text, JSON, CheckConstraint, Index
from sqlalchemy.orm import relationship, validates
from config.database import db


class ForecastData(db.Model):
    """
    ForecastData model for storing ML-generated forecasts

    Attributes:
        id: Primary key
        business_area_id: Foreign key to BusinessArea
        target_period_id: Foreign key to FinancialPeriod (the period being forecasted)
        forecast_type: Type of forecast ('revenue', 'expense', 'net_profit')
        predicted_value: Main prediction value
        confidence_lower: Lower bound of confidence interval
        confidence_upper: Upper bound of confidence interval
        confidence_level: Confidence level (e.g., 0.95 for 95%)
        model_name: Name of the ML model used
        model_version: Version of the model
        features_used: JSON object with input features
        generated_at: When forecast was generated
        is_current: Whether this is the current forecast
    """

    __tablename__ = 'forecast_data'

    # Primary key
    id = Column(Integer, primary_key=True)

    # Foreign keys
    business_area_id = Column(Integer, ForeignKey('business_area.id', ondelete='CASCADE'), nullable=False)
    target_period_id = Column(Integer, ForeignKey('financial_period.id', ondelete='CASCADE'), nullable=False)

    # Forecast data
    forecast_type = Column(String(20), nullable=False)  # 'revenue', 'expense', 'net_profit'
    predicted_value = Column(Numeric(precision=15, scale=2), nullable=False)
    confidence_lower = Column(Numeric(precision=15, scale=2), nullable=False)
    confidence_upper = Column(Numeric(precision=15, scale=2), nullable=False)
    confidence_level = Column(Numeric(precision=4, scale=3), nullable=False)  # e.g., 0.95

    # Model metadata
    model_name = Column(String(50), nullable=False)  # 'linear_regression', 'arima', 'prophet'
    model_version = Column(String(20), nullable=False)
    features_used = Column(JSON)  # Store input features as JSON

    # Metadata
    generated_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    is_current = Column(Boolean, nullable=False, default=True)

    # Constraints
    __table_args__ = (
        CheckConstraint('confidence_lower <= predicted_value', name='ck_forecast_lower_bound'),
        CheckConstraint('predicted_value <= confidence_upper', name='ck_forecast_upper_bound'),
        CheckConstraint('confidence_level > 0 AND confidence_level < 1', name='ck_forecast_confidence_level'),
        CheckConstraint("forecast_type IN ('revenue', 'expense', 'net_profit')", name='ck_forecast_type_valid'),
        Index('idx_forecast_lookup', 'business_area_id', 'target_period_id', 'forecast_type'),
    )

    # Relationships
    business_area = relationship("BusinessArea", back_populates="forecast_data")
    target_period = relationship("FinancialPeriod", back_populates="forecast_targets")

    # Validation
    @validates('forecast_type')
    def validate_forecast_type(self, key, forecast_type):
        """Validate forecast type"""
        valid_types = ['revenue', 'expense', 'net_profit']
        if forecast_type not in valid_types:
            raise ValueError(f"Forecast type must be one of {valid_types}")
        return forecast_type

    @validates('confidence_level')
    def validate_confidence_level(self, key, confidence_level):
        """Validate confidence level"""
        if not isinstance(confidence_level, Decimal):
            confidence_level = Decimal(str(confidence_level))

        if confidence_level <= 0 or confidence_level >= 1:
            raise ValueError("Confidence level must be between 0 and 1")

        return confidence_level.quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)

    @validates('model_name')
    def validate_model_name(self, key, model_name):
        """Validate model name"""
        valid_models = ['linear', 'arima', 'prophet', 'auto', 'ensemble']
        if model_name not in valid_models:
            raise ValueError(f"Model name must be one of {valid_models}")
        return model_name

    def __repr__(self):
        return f"<ForecastData(id={self.id}, business_area_id={self.business_area_id}, " \
               f"forecast_type='{self.forecast_type}', predicted_value={self.predicted_value})>"

    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'business_area_id': self.business_area_id,
            'target_period_id': self.target_period_id,
            'forecast_type': self.forecast_type,
            'predicted_value': float(self.predicted_value),
            'confidence_lower': float(self.confidence_lower),
            'confidence_upper': float(self.confidence_upper),
            'confidence_level': float(self.confidence_level),
            'model_name': self.model_name,
            'model_version': self.model_version,
            'features_used': self.features_used,
            'generated_at': self.generated_at.isoformat() if self.generated_at else None,
            'is_current': self.is_current
        }