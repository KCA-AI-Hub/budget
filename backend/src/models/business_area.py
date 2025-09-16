"""
BusinessArea Model

Represents the 5 business divisions for financial tracking:
- AI 기술 (ai_technology)
- 클라우드 서비스 (cloud_services)
- 데이터 분석 (data_analytics)
- 보안 솔루션 (security_solutions)
- 기타 사업 (other_business)
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship, validates
from config.database import db


class BusinessArea(db.Model):
    """
    BusinessArea model for tracking different business divisions

    Attributes:
        id: Primary key
        name: Unique business area code (e.g., 'ai_technology')
        display_name: Korean display name (e.g., 'AI 기술')
        description: Optional description of the business area
        color_code: Hex color code for UI visualization
        sort_order: Display ordering (1-5)
        is_active: Whether this business area is currently active
        created_at: Record creation timestamp
        updated_at: Last update timestamp
    """

    __tablename__ = 'business_area'

    # Primary key
    id = Column(Integer, primary_key=True)

    # Core business area fields
    name = Column(String(50), unique=True, nullable=False, index=True)
    display_name = Column(String(100), nullable=False)
    description = Column(String(500))
    color_code = Column(String(7), nullable=False)  # Hex color like #3B82F6
    sort_order = Column(Integer, nullable=False, default=1)
    is_active = Column(Boolean, nullable=False, default=True)

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships (will be added when other models are created)
    financial_records = relationship("FinancialRecord", back_populates="business_area", cascade="all, delete-orphan")
    calculated_metrics = relationship("CalculatedMetrics", back_populates="business_area", cascade="all, delete-orphan")
    forecast_data = relationship("ForecastData", back_populates="business_area", cascade="all, delete-orphan")

    # Validation
    @validates('name')
    def validate_name(self, key, name):
        """Validate business area name"""
        if not name or len(name.strip()) == 0:
            raise ValueError("Business area name cannot be empty")

        # Check if name follows expected pattern
        valid_names = {
            'ai_technology', 'cloud_services', 'data_analytics',
            'security_solutions', 'other_business'
        }
        if name not in valid_names:
            raise ValueError(f"Invalid business area name: {name}. Must be one of {valid_names}")

        return name.strip()

    @validates('display_name')
    def validate_display_name(self, key, display_name):
        """Validate display name"""
        if not display_name or len(display_name.strip()) == 0:
            raise ValueError("Display name cannot be empty")
        return display_name.strip()

    @validates('color_code')
    def validate_color_code(self, key, color_code):
        """Validate hex color code"""
        if not color_code:
            raise ValueError("Color code cannot be empty")

        # Check if it's a valid hex color
        if not color_code.startswith('#') or len(color_code) != 7:
            raise ValueError("Color code must be a valid hex color (e.g., #3B82F6)")

        try:
            int(color_code[1:], 16)  # Try to parse as hex
        except ValueError:
            raise ValueError("Color code must be a valid hex color")

        return color_code.upper()

    @validates('sort_order')
    def validate_sort_order(self, key, sort_order):
        """Validate sort order"""
        if sort_order is None or sort_order < 1 or sort_order > 100:
            raise ValueError("Sort order must be between 1 and 100")
        return sort_order

    # String representation
    def __repr__(self):
        return f"<BusinessArea(id={self.id}, name='{self.name}', display_name='{self.display_name}')>"

    def __str__(self):
        return self.display_name

    # Instance methods
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'name': self.name,
            'display_name': self.display_name,
            'description': self.description,
            'color_code': self.color_code,
            'sort_order': self.sort_order,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    # Class methods for common operations
    @classmethod
    def get_active_areas(cls):
        """Get all active business areas ordered by sort_order"""
        return cls.query.filter_by(is_active=True).order_by(cls.sort_order).all()

    @classmethod
    def get_by_name(cls, name):
        """Get business area by name"""
        return cls.query.filter_by(name=name, is_active=True).first()

    @classmethod
    def get_default_areas(cls):
        """Get default business area data for initial setup"""
        return [
            {
                'name': 'ai_technology',
                'display_name': 'AI 기술',
                'description': 'AI 기술 및 머신러닝 관련 사업',
                'color_code': '#3B82F6',
                'sort_order': 1
            },
            {
                'name': 'cloud_services',
                'display_name': '클라우드 서비스',
                'description': '클라우드 인프라 및 서비스 사업',
                'color_code': '#10B981',
                'sort_order': 2
            },
            {
                'name': 'data_analytics',
                'display_name': '데이터 분석',
                'description': '빅데이터 분석 및 인사이트 서비스',
                'color_code': '#F59E0B',
                'sort_order': 3
            },
            {
                'name': 'security_solutions',
                'display_name': '보안 솔루션',
                'description': '사이버 보안 및 정보보호 솔루션',
                'color_code': '#EF4444',
                'sort_order': 4
            },
            {
                'name': 'other_business',
                'display_name': '기타 사업',
                'description': '기타 사업 영역',
                'color_code': '#8B5CF6',
                'sort_order': 5
            }
        ]

    @classmethod
    def create_default_areas(cls):
        """Create default business areas if they don't exist"""
        existing_areas = cls.query.count()
        if existing_areas == 0:
            default_areas = cls.get_default_areas()
            for area_data in default_areas:
                area = cls(**area_data)
                db.session.add(area)

            try:
                db.session.commit()
                return len(default_areas)
            except Exception as e:
                db.session.rollback()
                raise e
        return 0

    # Business logic methods
    def get_total_revenue(self, year=None):
        """Get total revenue for this business area"""
        # Will be implemented when FinancialRecord model is created
        pass

    def get_total_expenses(self, year=None):
        """Get total expenses for this business area"""
        # Will be implemented when FinancialRecord model is created
        pass

    def get_net_profit(self, year=None):
        """Get net profit for this business area"""
        # Will be implemented when FinancialRecord model is created
        pass

    def get_growth_rate(self, current_year, previous_year):
        """Calculate year-over-year growth rate"""
        # Will be implemented when FinancialRecord model is created
        pass