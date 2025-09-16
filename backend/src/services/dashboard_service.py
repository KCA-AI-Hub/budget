"""
DashboardService

Provides business logic for dashboard summary calculations and data aggregation.
Handles revenue, expense, and profit calculations across business areas and periods.
"""
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, List, Optional, Any
from sqlalchemy import and_, func, extract
from models import (
    BusinessArea, FinancialPeriod, FinancialRecord,
    CalculatedMetrics, ForecastData, db
)


class DashboardService:
    """Service for dashboard calculations and summary data"""

    @staticmethod
    def get_dashboard_summary(year: Optional[int] = None) -> Dict[str, Any]:
        """
        Get comprehensive dashboard summary for specified year.

        Args:
            year: Target year (defaults to current year)

        Returns:
            Dictionary containing revenue, expense, profit, and growth metrics
        """
        if year is None:
            year = datetime.now().year

        # Get revenue for the current year
        revenue_data = db.session.query(
            func.sum(FinancialRecord.amount).label('total_revenue')
        ).filter(
            and_(
                FinancialRecord.record_type == 'revenue',
                FinancialPeriod.year == year
            )
        ).join(FinancialPeriod).scalar() or Decimal('0')

        # Get expenses for the current year
        expense_data = db.session.query(
            func.sum(FinancialRecord.amount).label('total_expenses')
        ).filter(
            and_(
                FinancialRecord.record_type == 'expense',
                FinancialPeriod.year == year
            )
        ).join(FinancialPeriod).scalar() or Decimal('0')

        # Calculate basic metrics
        total_revenue = float(revenue_data)
        total_expenses = float(expense_data)
        net_profit = total_revenue - total_expenses
        profit_margin = (net_profit / total_revenue * 100) if total_revenue > 0 else 0.0

        # Calculate year-over-year growth
        growth_metrics = DashboardService._calculate_growth_metrics(year)

        # Get trends
        trends = DashboardService._calculate_trends({
            'revenue_growth': growth_metrics['revenue_growth'],
            'expense_growth': growth_metrics['expense_growth'],
            'profit_growth': growth_metrics['profit_growth']
        })

        # Get business area breakdown
        business_areas = DashboardService._get_business_area_breakdown(revenue_data, expense_data, year)

        return {
            'year': year,
            'total_revenue': total_revenue,
            'total_expenses': total_expenses,
            'net_profit': net_profit,
            'profit_margin': round(profit_margin, 2),
            'yoy_revenue_growth': round(growth_metrics['revenue_growth'], 2),
            'yoy_expense_growth': round(growth_metrics['expense_growth'], 2),
            'revenue_trend': trends['revenue_trend'],
            'expense_trend': trends['expense_trend'],
            'profit_trend': trends['profit_trend'],
            'business_areas': business_areas,
            'last_updated': datetime.now().isoformat()
        }

    @staticmethod
    def get_monthly_trends(year: int) -> Dict[str, Any]:
        """
        Get monthly revenue and expense trends for chart display.

        Args:
            year: Target year for trends

        Returns:
            Monthly trend data for charts
        """
        months = []
        revenue_data = []
        expense_data = []

        for month in range(1, 13):
            month_name = f"{year}-{month:02d}"
            months.append(month_name)

            # Get revenue for the month
            monthly_revenue = db.session.query(
                func.sum(FinancialRecord.amount)
            ).filter(
                and_(
                    FinancialRecord.record_type == 'revenue',
                    FinancialPeriod.year == year,
                    FinancialPeriod.month == month
                )
            ).join(FinancialPeriod).scalar() or Decimal('0')

            # Get expenses for the month
            monthly_expenses = db.session.query(
                func.sum(FinancialRecord.amount)
            ).filter(
                and_(
                    FinancialRecord.record_type == 'expense',
                    FinancialPeriod.year == year,
                    FinancialPeriod.month == month
                )
            ).join(FinancialPeriod).scalar() or Decimal('0')

            revenue_data.append(float(monthly_revenue))
            expense_data.append(float(monthly_expenses))

        return {
            'chart_type': 'line',
            'labels': months,
            'datasets': [
                {
                    'label': '수익',
                    'data': revenue_data,
                    'backgroundColor': '#3B82F6',
                    'borderColor': '#1E40AF'
                },
                {
                    'label': '지출',
                    'data': expense_data,
                    'backgroundColor': '#EF4444',
                    'borderColor': '#DC2626'
                }
            ]
        }

    @staticmethod
    def get_business_area_performance() -> List[Dict[str, Any]]:
        """
        Get business area performance data.

        Returns:
            List of business area performance metrics
        """
        business_areas = BusinessArea.query.all()
        performance_data = []

        for area in business_areas:
            # Get current year revenue and expenses
            current_year = datetime.now().year

            revenue = db.session.query(
                func.sum(FinancialRecord.amount)
            ).filter(
                and_(
                    FinancialRecord.business_area_id == area.id,
                    FinancialRecord.record_type == 'revenue',
                    FinancialPeriod.year == current_year
                )
            ).join(FinancialPeriod).scalar() or Decimal('0')

            expenses = db.session.query(
                func.sum(FinancialRecord.amount)
            ).filter(
                and_(
                    FinancialRecord.business_area_id == area.id,
                    FinancialRecord.record_type == 'expense',
                    FinancialPeriod.year == current_year
                )
            ).join(FinancialPeriod).scalar() or Decimal('0')

            net_profit = revenue - expenses
            profit_margin = float((net_profit / revenue * 100)) if revenue > 0 else 0.0

            performance_data.append({
                'business_area_id': area.id,
                'name': area.name,
                'revenue': float(revenue),
                'expenses': float(expenses),
                'profit': float(net_profit),
                'profit_margin': round(profit_margin, 2)
            })

        return performance_data

    @staticmethod
    def get_forecast_summary(months_ahead: int = 6) -> Dict[str, Any]:
        """
        Get forecast summary for dashboard display.

        Args:
            months_ahead: Number of months to forecast

        Returns:
            Forecast summary data
        """
        # Get target periods for forecasting
        current_date = datetime.now()
        target_periods = []

        for i in range(1, months_ahead + 1):
            target_month = current_date.month + i
            target_year = current_date.year

            if target_month > 12:
                target_month -= 12
                target_year += 1

            period = FinancialPeriod.query.filter_by(
                year=target_year,
                month=target_month
            ).first()

            if period:
                target_periods.append(period)

        if not target_periods:
            return {
                'forecast_period': f'{months_ahead} months',
                'total_revenue_forecast': 0.0,
                'total_expense_forecast': 0.0,
                'net_profit_forecast': 0.0,
                'confidence_level': 0.0,
                'business_area_forecasts': []
            }

        # Get latest forecasts for target periods
        period_ids = [p.id for p in target_periods]

        revenue_forecasts = db.session.query(
            func.sum(ForecastData.predicted_value).label('total_revenue')
        ).filter(
            and_(
                ForecastData.target_period_id.in_(period_ids),
                ForecastData.forecast_type == 'revenue',
                ForecastData.is_current == True
            )
        ).scalar() or Decimal('0')

        expense_forecasts = db.session.query(
            func.sum(ForecastData.predicted_value).label('total_expense')
        ).filter(
            and_(
                ForecastData.target_period_id.in_(period_ids),
                ForecastData.forecast_type == 'expense',
                ForecastData.is_current == True
            )
        ).scalar() or Decimal('0')

        # Get average confidence level
        avg_confidence = db.session.query(
            func.avg(ForecastData.confidence_score)
        ).filter(
            and_(
                ForecastData.target_period_id.in_(period_ids),
                ForecastData.is_current == True
            )
        ).scalar() or 0.0

        # Get business area breakdown
        business_forecasts = []
        business_areas = BusinessArea.query.all()

        for area in business_areas:
            area_revenue = db.session.query(
                func.sum(ForecastData.predicted_value)
            ).filter(
                and_(
                    ForecastData.target_period_id.in_(period_ids),
                    ForecastData.forecast_type == 'revenue',
                    ForecastData.business_area_id == area.id,
                    ForecastData.is_current == True
                )
            ).scalar() or Decimal('0')

            area_expenses = db.session.query(
                func.sum(ForecastData.predicted_value)
            ).filter(
                and_(
                    ForecastData.target_period_id.in_(period_ids),
                    ForecastData.forecast_type == 'expense',
                    ForecastData.business_area_id == area.id,
                    ForecastData.is_current == True
                )
            ).scalar() or Decimal('0')

            business_forecasts.append({
                'business_area_id': area.id,
                'name': area.name,
                'revenue_forecast': float(area_revenue),
                'expense_forecast': float(area_expenses),
                'profit_forecast': float(area_revenue - area_expenses)
            })

        return {
            'forecast_period': f'{months_ahead} months',
            'total_revenue_forecast': float(revenue_forecasts),
            'total_expense_forecast': float(expense_forecasts),
            'net_profit_forecast': float(revenue_forecasts - expense_forecasts),
            'confidence_level': float(avg_confidence) if avg_confidence else 0.0,
            'business_area_forecasts': business_forecasts
        }

    @staticmethod
    def get_business_distribution(chart_type: str, year: int = None, metric: str = 'revenue'):
        """
        Get business area distribution for charts

        Args:
            chart_type: "pie" or "bar"
            year: Optional year filter
            metric: "revenue", "expenses", or "profit"

        Returns:
            Chart data with labels and datasets
        """
        current_year = year or datetime.now().year

        # Get business areas
        business_areas = BusinessArea.query.all()
        if not business_areas:
            return {
                'chart_type': chart_type,
                'labels': [],
                'datasets': []
            }

        labels = []
        data_values = []
        colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899', '#6366F1', '#14B8A6']

        for area in business_areas:
            labels.append(area.name)

            if metric == 'revenue':
                value = db.session.query(
                    func.sum(FinancialRecord.amount)
                ).filter(
                    and_(
                        FinancialRecord.business_area_id == area.id,
                        FinancialRecord.record_type == 'revenue',
                        FinancialPeriod.year == current_year
                    )
                ).join(FinancialPeriod).scalar() or Decimal('0')
            elif metric == 'expenses':
                value = db.session.query(
                    func.sum(FinancialRecord.amount)
                ).filter(
                    and_(
                        FinancialRecord.business_area_id == area.id,
                        FinancialRecord.record_type == 'expense',
                        FinancialPeriod.year == current_year
                    )
                ).join(FinancialPeriod).scalar() or Decimal('0')
            else:  # profit
                revenue = db.session.query(
                    func.sum(FinancialRecord.amount)
                ).filter(
                    and_(
                        FinancialRecord.business_area_id == area.id,
                        FinancialRecord.record_type == 'revenue',
                        FinancialPeriod.year == current_year
                    )
                ).join(FinancialPeriod).scalar() or Decimal('0')

                expenses = db.session.query(
                    func.sum(FinancialRecord.amount)
                ).filter(
                    and_(
                        FinancialRecord.business_area_id == area.id,
                        FinancialRecord.record_type == 'expense',
                        FinancialPeriod.year == current_year
                    )
                ).join(FinancialPeriod).scalar() or Decimal('0')

                value = revenue - expenses

            data_values.append(float(value))

        # Prepare chart dataset
        if chart_type == 'pie':
            dataset = {
                'label': f'사업별 {metric} 비중',
                'data': data_values,
                'backgroundColor': colors[:len(labels)],
                'borderColor': '#FFFFFF'
            }
        else:  # bar
            dataset = {
                'label': f'사업별 {metric}',
                'data': data_values,
                'backgroundColor': colors[0],
                'borderColor': colors[1]
            }

        return {
            'chart_type': chart_type,
            'labels': labels,
            'datasets': [dataset]
        }

    @staticmethod
    def get_business_performance(year: int = None, period: str = 'monthly'):
        """
        Get comprehensive business performance metrics

        Args:
            year: Optional year filter
            period: "monthly" or "quarterly"

        Returns:
            Business performance data
        """
        current_year = year or datetime.now().year
        business_areas = BusinessArea.query.all()

        performance_data = []

        for area in business_areas:
            # Get revenue and expenses for the business area
            revenue_query = db.session.query(
                func.sum(FinancialRecord.amount).label('total_revenue')
            ).filter(
                and_(
                    FinancialRecord.business_area_id == area.id,
                    FinancialRecord.record_type == 'revenue',
                    FinancialPeriod.year == current_year
                )
            ).join(FinancialPeriod)

            expense_query = db.session.query(
                func.sum(FinancialRecord.amount).label('total_expenses')
            ).filter(
                and_(
                    FinancialRecord.business_area_id == area.id,
                    FinancialRecord.record_type == 'expense',
                    FinancialPeriod.year == current_year
                )
            ).join(FinancialPeriod)

            total_revenue = revenue_query.scalar() or Decimal('0')
            total_expenses = expense_query.scalar() or Decimal('0')
            net_profit = total_revenue - total_expenses
            profit_margin = float((net_profit / total_revenue * 100)) if total_revenue > 0 else 0.0

            # Get period-wise breakdown
            if period == 'monthly':
                period_data = []
                for month in range(1, 13):
                    month_revenue = db.session.query(
                        func.sum(FinancialRecord.amount)
                    ).filter(
                        and_(
                            FinancialRecord.business_area_id == area.id,
                            FinancialRecord.record_type == 'revenue',
                            FinancialPeriod.year == current_year,
                            FinancialPeriod.month == month
                        )
                    ).join(FinancialPeriod).scalar() or Decimal('0')

                    month_expenses = db.session.query(
                        func.sum(FinancialRecord.amount)
                    ).filter(
                        and_(
                            FinancialRecord.business_area_id == area.id,
                            FinancialRecord.record_type == 'expense',
                            FinancialPeriod.year == current_year,
                            FinancialPeriod.month == month
                        )
                    ).join(FinancialPeriod).scalar() or Decimal('0')

                    period_data.append({
                        'period': f'{current_year}-{month:02d}',
                        'revenue': float(month_revenue),
                        'expenses': float(month_expenses),
                        'profit': float(month_revenue - month_expenses)
                    })
            else:  # quarterly
                period_data = []
                for quarter in range(1, 5):
                    start_month = (quarter - 1) * 3 + 1
                    end_month = quarter * 3

                    quarter_revenue = db.session.query(
                        func.sum(FinancialRecord.amount)
                    ).filter(
                        and_(
                            FinancialRecord.business_area_id == area.id,
                            FinancialRecord.record_type == 'revenue',
                            FinancialPeriod.year == current_year,
                            FinancialPeriod.month.between(start_month, end_month)
                        )
                    ).join(FinancialPeriod).scalar() or Decimal('0')

                    quarter_expenses = db.session.query(
                        func.sum(FinancialRecord.amount)
                    ).filter(
                        and_(
                            FinancialRecord.business_area_id == area.id,
                            FinancialRecord.record_type == 'expense',
                            FinancialPeriod.year == current_year,
                            FinancialPeriod.month.between(start_month, end_month)
                        )
                    ).join(FinancialPeriod).scalar() or Decimal('0')

                    period_data.append({
                        'period': f'{current_year}-Q{quarter}',
                        'revenue': float(quarter_revenue),
                        'expenses': float(quarter_expenses),
                        'profit': float(quarter_revenue - quarter_expenses)
                    })

            performance_data.append({
                'business_area_id': area.id,
                'business_area_name': area.name,
                'total_revenue': float(total_revenue),
                'total_expenses': float(total_expenses),
                'net_profit': float(net_profit),
                'profit_margin': profit_margin,
                'period_breakdown': period_data
            })

        return {
            'year': current_year,
            'period_type': period,
            'business_areas': performance_data,
            'summary': {
                'total_areas': len(business_areas),
                'last_updated': datetime.now().isoformat()
            }
        }

    # Private helper methods remain the same
    @staticmethod
    def _calculate_trends(growth_data: Dict[str, float]) -> Dict[str, str]:
        """Calculate trend indicators based on growth rates."""
        def get_trend(growth_rate: float) -> str:
            if growth_rate > 5.0:
                return 'up'
            elif growth_rate < -5.0:
                return 'down'
            else:
                return 'stable'

        return {
            'revenue_trend': get_trend(growth_data.get('revenue_growth', 0.0)),
            'expense_trend': get_trend(growth_data.get('expense_growth', 0.0)),
            'profit_trend': get_trend(growth_data.get('profit_growth', 0.0))
        }

    @staticmethod
    def _calculate_growth_metrics(year: int) -> Dict[str, float]:
        """Calculate year-over-year growth metrics."""
        prev_year = year - 1

        # Current year data
        current_revenue = db.session.query(
            func.sum(FinancialRecord.amount)
        ).filter(
            and_(
                FinancialRecord.record_type == 'revenue',
                FinancialPeriod.year == year
            )
        ).join(FinancialPeriod).scalar() or Decimal('0')

        current_expense = db.session.query(
            func.sum(FinancialRecord.amount)
        ).filter(
            and_(
                FinancialRecord.record_type == 'expense',
                FinancialPeriod.year == year
            )
        ).join(FinancialPeriod).scalar() or Decimal('0')

        # Previous year data
        prev_revenue = db.session.query(
            func.sum(FinancialRecord.amount)
        ).filter(
            and_(
                FinancialRecord.record_type == 'revenue',
                FinancialPeriod.year == prev_year
            )
        ).join(FinancialPeriod).scalar() or Decimal('0')

        prev_expense = db.session.query(
            func.sum(FinancialRecord.amount)
        ).filter(
            and_(
                FinancialRecord.record_type == 'expense',
                FinancialPeriod.year == prev_year
            )
        ).join(FinancialPeriod).scalar() or Decimal('0')

        # Calculate growth rates
        revenue_growth = ((current_revenue - prev_revenue) / prev_revenue * 100) if prev_revenue > 0 else Decimal('0')
        expense_growth = ((current_expense - prev_expense) / prev_expense * 100) if prev_expense > 0 else Decimal('0')

        current_profit = current_revenue - current_expense
        prev_profit = prev_revenue - prev_expense
        profit_growth = ((current_profit - prev_profit) / prev_profit * 100) if prev_profit != 0 else Decimal('0')

        return {
            'revenue_growth': float(revenue_growth),
            'expense_growth': float(expense_growth),
            'profit_growth': float(profit_growth)
        }

    @staticmethod
    def _get_business_area_breakdown(revenue_data: Dict, expense_data: Dict, year: int) -> List[Dict[str, Any]]:
        """Get detailed breakdown by business area"""
        business_areas = BusinessArea.query.all()
        breakdown = []

        for area in business_areas:
            # Get revenue for this business area
            area_revenue = db.session.query(
                func.sum(FinancialRecord.amount)
            ).filter(
                and_(
                    FinancialRecord.business_area_id == area.id,
                    FinancialRecord.record_type == 'revenue',
                    FinancialPeriod.year == year
                )
            ).join(FinancialPeriod).scalar() or Decimal('0')

            # Get expenses for this business area
            area_expenses = db.session.query(
                func.sum(FinancialRecord.amount)
            ).filter(
                and_(
                    FinancialRecord.business_area_id == area.id,
                    FinancialRecord.record_type == 'expense',
                    FinancialPeriod.year == year
                )
            ).join(FinancialPeriod).scalar() or Decimal('0')

            area_profit = area_revenue - area_expenses
            area_margin = float((area_profit / area_revenue * 100)) if area_revenue > 0 else 0.0

            breakdown.append({
                'business_area_id': area.id,
                'name': area.name,
                'revenue': float(area_revenue),
                'expenses': float(area_expenses),
                'profit': float(area_profit),
                'profit_margin': round(area_margin, 2)
            })

        return breakdown