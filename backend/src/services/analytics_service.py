"""
AnalyticsService

Provides advanced analytics and insights for revenue and expense analysis.
Handles trend analysis, performance metrics, and comparative analytics.
"""
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, List, Optional, Any, Tuple
from sqlalchemy import and_, func, extract, desc, asc
from models import (
    BusinessArea, FinancialPeriod, FinancialRecord,
    CalculatedMetrics, db
)


class AnalyticsService:
    """Service for financial analytics and insights"""

    @staticmethod
    def get_revenue_analysis(year: int, business_area_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Get comprehensive revenue analysis for specified year.

        Args:
            year: Target year
            business_area_id: Optional filter by business area

        Returns:
            Revenue analysis data including trends and comparisons
        """
        # Base query for revenue records
        query = FinancialRecord.query.join(FinancialPeriod).filter(
            and_(
                FinancialPeriod.year == year,
                FinancialRecord.record_type == 'revenue'
            )
        )

        if business_area_id:
            query = query.filter(FinancialRecord.business_area_id == business_area_id)

        records = query.all()

        # Monthly breakdown
        monthly_data = AnalyticsService._get_monthly_breakdown(records, year, 'revenue')

        # Business area breakdown
        area_breakdown = AnalyticsService._get_business_area_breakdown(records, year, 'revenue')

        # Growth analysis
        growth_metrics = AnalyticsService._calculate_revenue_growth(year, business_area_id)

        # Top performers
        top_periods = AnalyticsService._get_top_performing_periods(year, 'revenue', business_area_id)

        # Calculate statistics
        total_revenue = sum(record.amount for record in records)
        avg_monthly = total_revenue / 12 if total_revenue > 0 else Decimal('0')

        # Revenue distribution analysis
        distribution = AnalyticsService._analyze_revenue_distribution(records)

        return {
            'year': year,
            'business_area_id': business_area_id,
            'total_revenue': float(total_revenue),
            'average_monthly_revenue': float(avg_monthly),
            'monthly_breakdown': monthly_data,
            'business_area_breakdown': area_breakdown,
            'growth_metrics': growth_metrics,
            'top_performing_periods': top_periods,
            'revenue_distribution': distribution,
            'analysis_date': datetime.now().isoformat()
        }

    @staticmethod
    def get_expense_analysis(year: int, business_area_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Get comprehensive expense analysis for specified year.

        Args:
            year: Target year
            business_area_id: Optional filter by business area

        Returns:
            Expense analysis data including trends and cost optimization insights
        """
        # Base query for expense records
        query = FinancialRecord.query.join(FinancialPeriod).filter(
            and_(
                FinancialPeriod.year == year,
                FinancialRecord.record_type == 'expense'
            )
        )

        if business_area_id:
            query = query.filter(FinancialRecord.business_area_id == business_area_id)

        records = query.all()

        # Monthly breakdown
        monthly_data = AnalyticsService._get_monthly_breakdown(records, year, 'expense')

        # Business area breakdown
        area_breakdown = AnalyticsService._get_business_area_breakdown(records, year, 'expense')

        # Growth analysis
        growth_metrics = AnalyticsService._calculate_expense_growth(year, business_area_id)

        # Cost efficiency analysis
        efficiency_metrics = AnalyticsService._analyze_cost_efficiency(year, business_area_id)

        # Calculate statistics
        total_expense = sum(record.amount for record in records)
        avg_monthly = total_expense / 12 if total_expense > 0 else Decimal('0')

        # Expense pattern analysis
        patterns = AnalyticsService._analyze_expense_patterns(records, year)

        return {
            'year': year,
            'business_area_id': business_area_id,
            'total_expense': float(total_expense),
            'average_monthly_expense': float(avg_monthly),
            'monthly_breakdown': monthly_data,
            'business_area_breakdown': area_breakdown,
            'growth_metrics': growth_metrics,
            'efficiency_metrics': efficiency_metrics,
            'expense_patterns': patterns,
            'analysis_date': datetime.now().isoformat()
        }

    @staticmethod
    def get_profitability_analysis(year: int, business_area_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Get comprehensive profitability analysis.

        Args:
            year: Target year
            business_area_id: Optional filter by business area

        Returns:
            Profitability analysis with margins and efficiency metrics
        """
        # Get revenue and expense data
        revenue_query = FinancialRecord.query.join(FinancialPeriod).filter(
            and_(
                FinancialPeriod.year == year,
                FinancialRecord.record_type == 'revenue'
            )
        )

        expense_query = FinancialRecord.query.join(FinancialPeriod).filter(
            and_(
                FinancialPeriod.year == year,
                FinancialRecord.record_type == 'expense'
            )
        )

        if business_area_id:
            revenue_query = revenue_query.filter(FinancialRecord.business_area_id == business_area_id)
            expense_query = expense_query.filter(FinancialRecord.business_area_id == business_area_id)

        revenue_records = revenue_query.all()
        expense_records = expense_query.all()

        # Calculate totals
        total_revenue = sum(record.amount for record in revenue_records)
        total_expense = sum(record.amount for record in expense_records)
        net_profit = total_revenue - total_expense

        # Calculate margins
        gross_margin = (total_revenue - total_expense) / total_revenue * 100 if total_revenue > 0 else Decimal('0')

        # Monthly profitability trend
        monthly_profitability = AnalyticsService._get_monthly_profitability(year, business_area_id)

        # Business area comparison (if not filtering by specific area)
        area_comparison = []
        if not business_area_id:
            area_comparison = AnalyticsService._get_area_profitability_comparison(year)

        # Profitability ratios
        ratios = AnalyticsService._calculate_profitability_ratios(
            total_revenue, total_expense, year, business_area_id
        )

        return {
            'year': year,
            'business_area_id': business_area_id,
            'total_revenue': float(total_revenue),
            'total_expense': float(total_expense),
            'net_profit': float(net_profit),
            'gross_margin': float(gross_margin),
            'monthly_profitability': monthly_profitability,
            'business_area_comparison': area_comparison,
            'profitability_ratios': ratios,
            'analysis_date': datetime.now().isoformat()
        }

    @staticmethod
    def get_trend_analysis(start_year: int, end_year: int, business_area_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Get multi-year trend analysis.

        Args:
            start_year: Starting year for analysis
            end_year: Ending year for analysis
            business_area_id: Optional filter by business area

        Returns:
            Multi-year trend analysis data
        """
        years = list(range(start_year, end_year + 1))
        yearly_data = []

        for year in years:
            # Get yearly totals
            revenue_total = AnalyticsService._get_yearly_total(year, 'revenue', business_area_id)
            expense_total = AnalyticsService._get_yearly_total(year, 'expense', business_area_id)
            net_profit = revenue_total - expense_total
            profit_margin = (net_profit / revenue_total * 100) if revenue_total > 0 else Decimal('0')

            yearly_data.append({
                'year': year,
                'revenue': float(revenue_total),
                'expense': float(expense_total),
                'net_profit': float(net_profit),
                'profit_margin': float(profit_margin)
            })

        # Calculate year-over-year growth rates
        for i in range(1, len(yearly_data)):
            current = yearly_data[i]
            previous = yearly_data[i-1]

            current['revenue_growth'] = AnalyticsService._calculate_growth_rate(
                previous['revenue'], current['revenue']
            )
            current['expense_growth'] = AnalyticsService._calculate_growth_rate(
                previous['expense'], current['expense']
            )
            current['profit_growth'] = AnalyticsService._calculate_growth_rate(
                previous['net_profit'], current['net_profit']
            )

        # Trend statistics
        trend_stats = AnalyticsService._calculate_trend_statistics(yearly_data)

        return {
            'period': f'{start_year}-{end_year}',
            'business_area_id': business_area_id,
            'yearly_data': yearly_data,
            'trend_statistics': trend_stats,
            'analysis_date': datetime.now().isoformat()
        }

    @staticmethod
    def get_comparative_analysis(year1: int, year2: int, business_area_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Compare financial performance between two years.

        Args:
            year1: First year for comparison
            year2: Second year for comparison
            business_area_id: Optional filter by business area

        Returns:
            Comparative analysis data
        """
        # Get data for both years
        year1_data = {
            'revenue': AnalyticsService._get_yearly_total(year1, 'revenue', business_area_id),
            'expense': AnalyticsService._get_yearly_total(year1, 'expense', business_area_id)
        }
        year1_data['net_profit'] = year1_data['revenue'] - year1_data['expense']

        year2_data = {
            'revenue': AnalyticsService._get_yearly_total(year2, 'revenue', business_area_id),
            'expense': AnalyticsService._get_yearly_total(year2, 'expense', business_area_id)
        }
        year2_data['net_profit'] = year2_data['revenue'] - year2_data['expense']

        # Calculate differences and growth rates
        differences = {
            'revenue': year2_data['revenue'] - year1_data['revenue'],
            'expense': year2_data['expense'] - year1_data['expense'],
            'net_profit': year2_data['net_profit'] - year1_data['net_profit']
        }

        growth_rates = {
            'revenue': AnalyticsService._calculate_growth_rate(year1_data['revenue'], year2_data['revenue']),
            'expense': AnalyticsService._calculate_growth_rate(year1_data['expense'], year2_data['expense']),
            'net_profit': AnalyticsService._calculate_growth_rate(year1_data['net_profit'], year2_data['net_profit'])
        }

        # Monthly comparison
        monthly_comparison = AnalyticsService._get_monthly_comparison(year1, year2, business_area_id)

        return {
            'year1': year1,
            'year2': year2,
            'business_area_id': business_area_id,
            'year1_data': {k: float(v) for k, v in year1_data.items()},
            'year2_data': {k: float(v) for k, v in year2_data.items()},
            'differences': {k: float(v) for k, v in differences.items()},
            'growth_rates': growth_rates,
            'monthly_comparison': monthly_comparison,
            'analysis_date': datetime.now().isoformat()
        }

    # Helper methods

    @staticmethod
    def _get_monthly_breakdown(records: List, year: int, record_type: str) -> List[Dict[str, Any]]:
        """Get monthly breakdown of financial records"""
        monthly_data = {}

        for record in records:
            month = record.period.month
            if month not in monthly_data:
                monthly_data[month] = {
                    'month': month,
                    'month_name': record.period.month_name,
                    'amount': Decimal('0'),
                    'record_count': 0
                }
            monthly_data[month]['amount'] += record.amount
            monthly_data[month]['record_count'] += 1

        # Fill missing months with zero
        for month in range(1, 13):
            if month not in monthly_data:
                period = FinancialPeriod.query.filter_by(year=year, month=month).first()
                month_name = period.month_name if period else f"Month {month}"
                monthly_data[month] = {
                    'month': month,
                    'month_name': month_name,
                    'amount': Decimal('0'),
                    'record_count': 0
                }

        # Convert to list and sort by month
        result = list(monthly_data.values())
        result.sort(key=lambda x: x['month'])

        # Convert Decimal to float
        for item in result:
            item['amount'] = float(item['amount'])

        return result

    @staticmethod
    def _get_business_area_breakdown(records: List, year: int, record_type: str) -> List[Dict[str, Any]]:
        """Get business area breakdown of financial records"""
        area_data = {}

        for record in records:
            area_id = record.business_area_id
            if area_id not in area_data:
                area_data[area_id] = {
                    'business_area_id': area_id,
                    'business_area_name': record.business_area.name,
                    'display_name': record.business_area.display_name,
                    'color_code': record.business_area.color_code,
                    'amount': Decimal('0'),
                    'record_count': 0
                }
            area_data[area_id]['amount'] += record.amount
            area_data[area_id]['record_count'] += 1

        # Convert to list and sort by amount
        result = list(area_data.values())
        result.sort(key=lambda x: x['amount'], reverse=True)

        # Convert Decimal to float
        for item in result:
            item['amount'] = float(item['amount'])

        return result

    @staticmethod
    def _calculate_revenue_growth(year: int, business_area_id: Optional[int]) -> Dict[str, float]:
        """Calculate revenue growth metrics"""
        current_revenue = AnalyticsService._get_yearly_total(year, 'revenue', business_area_id)
        previous_revenue = AnalyticsService._get_yearly_total(year - 1, 'revenue', business_area_id)

        growth_rate = AnalyticsService._calculate_growth_rate(previous_revenue, current_revenue)

        return {
            'current_year_revenue': float(current_revenue),
            'previous_year_revenue': float(previous_revenue),
            'growth_rate': growth_rate,
            'growth_amount': float(current_revenue - previous_revenue)
        }

    @staticmethod
    def _calculate_expense_growth(year: int, business_area_id: Optional[int]) -> Dict[str, float]:
        """Calculate expense growth metrics"""
        current_expense = AnalyticsService._get_yearly_total(year, 'expense', business_area_id)
        previous_expense = AnalyticsService._get_yearly_total(year - 1, 'expense', business_area_id)

        growth_rate = AnalyticsService._calculate_growth_rate(previous_expense, current_expense)

        return {
            'current_year_expense': float(current_expense),
            'previous_year_expense': float(previous_expense),
            'growth_rate': growth_rate,
            'growth_amount': float(current_expense - previous_expense)
        }

    @staticmethod
    def _get_yearly_total(year: int, record_type: str, business_area_id: Optional[int]) -> Decimal:
        """Get yearly total for specified record type"""
        query = db.session.query(func.sum(FinancialRecord.amount)).join(FinancialPeriod).filter(
            and_(
                FinancialPeriod.year == year,
                FinancialRecord.record_type == record_type
            )
        )

        if business_area_id:
            query = query.filter(FinancialRecord.business_area_id == business_area_id)

        result = query.scalar()
        return result or Decimal('0')

    @staticmethod
    def _calculate_growth_rate(previous: Decimal, current: Decimal) -> float:
        """Calculate growth rate percentage"""
        if previous == 0:
            return 0.0 if current == 0 else 100.0

        growth_rate = (current - previous) / previous * 100
        return float(growth_rate)

    @staticmethod
    def _get_top_performing_periods(year: int, record_type: str, business_area_id: Optional[int]) -> List[Dict[str, Any]]:
        """Get top performing periods for the year"""
        query = db.session.query(
            FinancialPeriod.month,
            FinancialPeriod.month_name,
            func.sum(FinancialRecord.amount).label('total_amount')
        ).join(FinancialRecord).filter(
            and_(
                FinancialPeriod.year == year,
                FinancialRecord.record_type == record_type
            )
        )

        if business_area_id:
            query = query.filter(FinancialRecord.business_area_id == business_area_id)

        query = query.group_by(FinancialPeriod.month, FinancialPeriod.month_name).order_by(desc('total_amount')).limit(5)

        results = query.all()
        return [
            {
                'month': result.month,
                'month_name': result.month_name,
                'amount': float(result.total_amount)
            }
            for result in results
        ]

    @staticmethod
    def _analyze_revenue_distribution(records: List) -> Dict[str, Any]:
        """Analyze revenue distribution patterns"""
        if not records:
            return {'message': 'No revenue data available'}

        amounts = [float(record.amount) for record in records]

        return {
            'min_amount': min(amounts),
            'max_amount': max(amounts),
            'average_amount': sum(amounts) / len(amounts),
            'median_amount': sorted(amounts)[len(amounts) // 2],
            'total_records': len(records)
        }

    @staticmethod
    def _analyze_cost_efficiency(year: int, business_area_id: Optional[int]) -> Dict[str, Any]:
        """Analyze cost efficiency metrics"""
        revenue = AnalyticsService._get_yearly_total(year, 'revenue', business_area_id)
        expense = AnalyticsService._get_yearly_total(year, 'expense', business_area_id)

        efficiency_ratio = (revenue / expense) if expense > 0 else Decimal('0')
        cost_per_revenue = (expense / revenue) if revenue > 0 else Decimal('0')

        return {
            'efficiency_ratio': float(efficiency_ratio),
            'cost_per_revenue': float(cost_per_revenue),
            'expense_ratio': float((expense / (revenue + expense)) * 100) if (revenue + expense) > 0 else 0.0
        }

    @staticmethod
    def _analyze_expense_patterns(records: List, year: int) -> Dict[str, Any]:
        """Analyze expense patterns and trends"""
        if not records:
            return {'message': 'No expense data available'}

        # Monthly expense variance
        monthly_amounts = {}
        for record in records:
            month = record.period.month
            if month not in monthly_amounts:
                monthly_amounts[month] = []
            monthly_amounts[month].append(float(record.amount))

        variance_data = []
        for month, amounts in monthly_amounts.items():
            if amounts:
                variance_data.append({
                    'month': month,
                    'average': sum(amounts) / len(amounts),
                    'variance': sum((x - sum(amounts) / len(amounts)) ** 2 for x in amounts) / len(amounts)
                })

        return {
            'monthly_variance': variance_data,
            'total_expense_records': len(records)
        }

    @staticmethod
    def _get_monthly_profitability(year: int, business_area_id: Optional[int]) -> List[Dict[str, Any]]:
        """Get monthly profitability breakdown"""
        periods = FinancialPeriod.query.filter_by(year=year).order_by(FinancialPeriod.month).all()

        monthly_data = []
        for period in periods:
            revenue_query = db.session.query(func.sum(FinancialRecord.amount)).filter(
                and_(
                    FinancialRecord.period_id == period.id,
                    FinancialRecord.record_type == 'revenue'
                )
            )

            expense_query = db.session.query(func.sum(FinancialRecord.amount)).filter(
                and_(
                    FinancialRecord.period_id == period.id,
                    FinancialRecord.record_type == 'expense'
                )
            )

            if business_area_id:
                revenue_query = revenue_query.filter(FinancialRecord.business_area_id == business_area_id)
                expense_query = expense_query.filter(FinancialRecord.business_area_id == business_area_id)

            revenue = revenue_query.scalar() or Decimal('0')
            expense = expense_query.scalar() or Decimal('0')
            profit = revenue - expense
            margin = (profit / revenue * 100) if revenue > 0 else Decimal('0')

            monthly_data.append({
                'month': period.month,
                'month_name': period.month_name,
                'revenue': float(revenue),
                'expense': float(expense),
                'profit': float(profit),
                'profit_margin': float(margin)
            })

        return monthly_data

    @staticmethod
    def _get_area_profitability_comparison(year: int) -> List[Dict[str, Any]]:
        """Get profitability comparison across business areas"""
        business_areas = BusinessArea.query.all()

        comparison_data = []
        for area in business_areas:
            revenue = AnalyticsService._get_yearly_total(year, 'revenue', area.id)
            expense = AnalyticsService._get_yearly_total(year, 'expense', area.id)
            profit = revenue - expense
            margin = (profit / revenue * 100) if revenue > 0 else Decimal('0')

            comparison_data.append({
                'business_area_id': area.id,
                'name': area.name,
                'display_name': area.display_name,
                'revenue': float(revenue),
                'expense': float(expense),
                'profit': float(profit),
                'profit_margin': float(margin)
            })

        # Sort by profit margin
        comparison_data.sort(key=lambda x: x['profit_margin'], reverse=True)
        return comparison_data

    @staticmethod
    def _calculate_profitability_ratios(revenue: Decimal, expense: Decimal, year: int, business_area_id: Optional[int]) -> Dict[str, float]:
        """Calculate various profitability ratios"""
        gross_profit = revenue - expense

        return {
            'gross_margin': float((gross_profit / revenue * 100) if revenue > 0 else Decimal('0')),
            'expense_ratio': float((expense / revenue * 100) if revenue > 0 else Decimal('0')),
            'profit_ratio': float((gross_profit / (revenue + expense) * 100) if (revenue + expense) > 0 else Decimal('0')),
            'cost_efficiency': float((revenue / expense) if expense > 0 else Decimal('0'))
        }

    @staticmethod
    def _calculate_trend_statistics(yearly_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate trend statistics from yearly data"""
        if len(yearly_data) < 2:
            return {'message': 'Insufficient data for trend analysis'}

        # Calculate average growth rates
        revenue_growths = [data.get('revenue_growth', 0) for data in yearly_data[1:]]
        expense_growths = [data.get('expense_growth', 0) for data in yearly_data[1:]]
        profit_growths = [data.get('profit_growth', 0) for data in yearly_data[1:]]

        return {
            'average_revenue_growth': sum(revenue_growths) / len(revenue_growths) if revenue_growths else 0,
            'average_expense_growth': sum(expense_growths) / len(expense_growths) if expense_growths else 0,
            'average_profit_growth': sum(profit_growths) / len(profit_growths) if profit_growths else 0,
            'total_years_analyzed': len(yearly_data)
        }

    @staticmethod
    def _get_monthly_comparison(year1: int, year2: int, business_area_id: Optional[int]) -> List[Dict[str, Any]]:
        """Get month-by-month comparison between two years"""
        comparison_data = []

        for month in range(1, 13):
            # Get data for year1
            year1_revenue = AnalyticsService._get_monthly_total(year1, month, 'revenue', business_area_id)
            year1_expense = AnalyticsService._get_monthly_total(year1, month, 'expense', business_area_id)

            # Get data for year2
            year2_revenue = AnalyticsService._get_monthly_total(year2, month, 'revenue', business_area_id)
            year2_expense = AnalyticsService._get_monthly_total(year2, month, 'expense', business_area_id)

            # Calculate growth
            revenue_growth = AnalyticsService._calculate_growth_rate(year1_revenue, year2_revenue)
            expense_growth = AnalyticsService._calculate_growth_rate(year1_expense, year2_expense)

            period = FinancialPeriod.query.filter_by(year=year2, month=month).first()
            month_name = period.month_name if period else f"Month {month}"

            comparison_data.append({
                'month': month,
                'month_name': month_name,
                f'{year1}_revenue': float(year1_revenue),
                f'{year1}_expense': float(year1_expense),
                f'{year2}_revenue': float(year2_revenue),
                f'{year2}_expense': float(year2_expense),
                'revenue_growth': revenue_growth,
                'expense_growth': expense_growth
            })

        return comparison_data

    @staticmethod
    def _get_monthly_total(year: int, month: int, record_type: str, business_area_id: Optional[int]) -> Decimal:
        """Get monthly total for specified parameters"""
        period = FinancialPeriod.query.filter_by(year=year, month=month).first()
        if not period:
            return Decimal('0')

        query = db.session.query(func.sum(FinancialRecord.amount)).filter(
            and_(
                FinancialRecord.period_id == period.id,
                FinancialRecord.record_type == record_type
            )
        )

        if business_area_id:
            query = query.filter(FinancialRecord.business_area_id == business_area_id)

        result = query.scalar()
        return result or Decimal('0')