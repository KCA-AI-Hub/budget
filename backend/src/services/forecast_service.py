"""
ForecastService

Provides ML-based forecasting and prediction capabilities for financial data.
Implements multiple forecasting models and manages prediction accuracy.
"""
import json
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, List, Optional, Any, Tuple
import numpy as np
from sqlalchemy import and_, func, desc
from models import (
    BusinessArea, FinancialPeriod, FinancialRecord,
    ForecastData, db
)


class ForecastService:
    """Service for ML-based financial forecasting"""

    # Available forecast models
    AVAILABLE_MODELS = ['linear', 'arima', 'prophet', 'auto', 'ensemble']
    DEFAULT_CONFIDENCE_LEVEL = Decimal('0.95')  # 95% confidence interval

    @staticmethod
    def generate_forecast(business_area_id: int,
                         target_period_id: int,
                         forecast_type: str,
                         model_name: str = 'auto',
                         confidence_level: float = 0.95) -> Dict[str, Any]:
        """
        Generate forecast for specified business area and period.

        Args:
            business_area_id: Target business area
            target_period_id: Target financial period
            forecast_type: Type of forecast ('revenue', 'expense', 'net_profit')
            model_name: ML model to use ('linear', 'arima', 'prophet', 'auto', 'ensemble')
            confidence_level: Confidence level for prediction interval

        Returns:
            Forecast result with prediction and confidence intervals
        """
        try:
            # Validate inputs
            validation_result = ForecastService._validate_forecast_inputs(
                business_area_id, target_period_id, forecast_type, model_name, confidence_level
            )
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': validation_result['error']
                }

            # Get historical data for training
            historical_data = ForecastService._get_historical_data(
                business_area_id, target_period_id, forecast_type
            )

            if len(historical_data) < 3:
                return {
                    'success': False,
                    'error': f'Insufficient historical data. Need at least 3 periods, got {len(historical_data)}'
                }

            # Select and apply forecasting model
            if model_name == 'auto':
                model_name = ForecastService._select_best_model(historical_data, forecast_type)

            forecast_result = ForecastService._apply_forecasting_model(
                historical_data, model_name, confidence_level
            )

            if not forecast_result['success']:
                return forecast_result

            # Save forecast to database
            forecast_data = ForecastData(
                business_area_id=business_area_id,
                target_period_id=target_period_id,
                forecast_type=forecast_type,
                predicted_value=Decimal(str(forecast_result['predicted_value'])),
                confidence_lower=Decimal(str(forecast_result['confidence_lower'])),
                confidence_upper=Decimal(str(forecast_result['confidence_upper'])),
                confidence_level=Decimal(str(confidence_level)),
                model_name=model_name,
                model_version='1.0',
                features_used=forecast_result.get('features_used', {})
            )

            # Mark previous forecasts as not current
            ForecastData.query.filter(
                and_(
                    ForecastData.business_area_id == business_area_id,
                    ForecastData.target_period_id == target_period_id,
                    ForecastData.forecast_type == forecast_type,
                    ForecastData.is_current == True
                )
            ).update({'is_current': False})

            db.session.add(forecast_data)
            db.session.commit()

            return {
                'success': True,
                'forecast_id': forecast_data.id,
                'predicted_value': float(forecast_data.predicted_value),
                'confidence_lower': float(forecast_data.confidence_lower),
                'confidence_upper': float(forecast_data.confidence_upper),
                'confidence_level': float(forecast_data.confidence_level),
                'model_used': model_name,
                'historical_periods': len(historical_data),
                'generated_at': forecast_data.generated_at.isoformat()
            }

        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': f'Forecast generation failed: {str(e)}'
            }

    @staticmethod
    def generate_bulk_forecasts(months_ahead: int = 6,
                              business_area_ids: Optional[List[int]] = None) -> Dict[str, Any]:
        """
        Generate forecasts for multiple periods and business areas.

        Args:
            months_ahead: Number of months to forecast
            business_area_ids: List of business area IDs (all if None)

        Returns:
            Bulk forecast generation results
        """
        if business_area_ids is None:
            business_areas = BusinessArea.query.all()
            business_area_ids = [area.id for area in business_areas]

        # Get target periods
        target_periods = ForecastService._get_future_periods(months_ahead)

        if not target_periods:
            return {
                'success': False,
                'error': 'No future periods available for forecasting'
            }

        results = {
            'success': True,
            'total_forecasts': 0,
            'successful_forecasts': 0,
            'failed_forecasts': 0,
            'forecast_details': [],
            'errors': []
        }

        forecast_types = ['revenue', 'expense', 'net_profit']

        for business_area_id in business_area_ids:
            for period in target_periods:
                for forecast_type in forecast_types:
                    forecast_result = ForecastService.generate_forecast(
                        business_area_id=business_area_id,
                        target_period_id=period.id,
                        forecast_type=forecast_type,
                        model_name='auto'
                    )

                    results['total_forecasts'] += 1

                    if forecast_result['success']:
                        results['successful_forecasts'] += 1
                        results['forecast_details'].append({
                            'business_area_id': business_area_id,
                            'period_id': period.id,
                            'forecast_type': forecast_type,
                            'forecast_id': forecast_result['forecast_id'],
                            'predicted_value': forecast_result['predicted_value']
                        })
                    else:
                        results['failed_forecasts'] += 1
                        results['errors'].append({
                            'business_area_id': business_area_id,
                            'period_id': period.id,
                            'forecast_type': forecast_type,
                            'error': forecast_result['error']
                        })

        return results

    @staticmethod
    def get_forecast_accuracy() -> Dict[str, Any]:
        """
        Calculate accuracy metrics for existing forecasts.

        Returns:
            Forecast accuracy analysis
        """
        # Get forecasts that have actual data available for comparison
        forecasts_with_actuals = ForecastService._get_forecasts_with_actuals()

        if not forecasts_with_actuals:
            return {
                'accuracy_metrics': {},
                'model_comparison': {},
                'message': 'No forecasts with actual data available for accuracy calculation'
            }

        # Calculate accuracy metrics
        accuracy_metrics = ForecastService._calculate_accuracy_metrics(forecasts_with_actuals)

        # Model performance comparison
        model_comparison = ForecastService._compare_model_performance(forecasts_with_actuals)

        return {
            'accuracy_metrics': accuracy_metrics,
            'model_comparison': model_comparison,
            'total_forecasts_analyzed': len(forecasts_with_actuals),
            'analysis_date': datetime.now().isoformat()
        }

    @staticmethod
    def get_forecast_summary(months_ahead: int = 6) -> Dict[str, Any]:
        """
        Get summary of all current forecasts.

        Args:
            months_ahead: Number of months to include

        Returns:
            Forecast summary data
        """
        # Get future periods
        target_periods = ForecastService._get_future_periods(months_ahead)
        period_ids = [p.id for p in target_periods]

        if not period_ids:
            return {
                'forecast_period': f'{months_ahead} months',
                'total_forecasts': 0,
                'forecasts_by_type': {},
                'forecasts_by_model': {},
                'business_area_forecasts': []
            }

        # Get current forecasts for target periods
        forecasts = ForecastData.query.filter(
            and_(
                ForecastData.target_period_id.in_(period_ids),
                ForecastData.is_current == True
            )
        ).all()

        # Aggregate by type
        forecasts_by_type = {}
        for forecast in forecasts:
            ftype = forecast.forecast_type
            if ftype not in forecasts_by_type:
                forecasts_by_type[ftype] = {
                    'count': 0,
                    'total_predicted': 0.0,
                    'avg_confidence': 0.0
                }
            forecasts_by_type[ftype]['count'] += 1
            forecasts_by_type[ftype]['total_predicted'] += float(forecast.predicted_value)
            forecasts_by_type[ftype]['avg_confidence'] += float(forecast.confidence_level)

        # Calculate averages
        for ftype in forecasts_by_type:
            count = forecasts_by_type[ftype]['count']
            forecasts_by_type[ftype]['avg_confidence'] /= count

        # Aggregate by model
        forecasts_by_model = {}
        for forecast in forecasts:
            model = forecast.model_name
            if model not in forecasts_by_model:
                forecasts_by_model[model] = 0
            forecasts_by_model[model] += 1

        # Business area breakdown
        business_area_forecasts = ForecastService._get_business_area_forecast_summary(forecasts)

        return {
            'forecast_period': f'{months_ahead} months',
            'total_forecasts': len(forecasts),
            'forecasts_by_type': forecasts_by_type,
            'forecasts_by_model': forecasts_by_model,
            'business_area_forecasts': business_area_forecasts,
            'summary_date': datetime.now().isoformat()
        }

    # Helper methods

    @staticmethod
    def _validate_forecast_inputs(business_area_id: int, target_period_id: int,
                                forecast_type: str, model_name: str,
                                confidence_level: float) -> Dict[str, Any]:
        """Validate forecast input parameters"""
        # Check business area exists
        business_area = BusinessArea.query.get(business_area_id)
        if not business_area:
            return {
                'valid': False,
                'error': f'Business area not found: {business_area_id}'
            }

        # Check target period exists
        target_period = FinancialPeriod.query.get(target_period_id)
        if not target_period:
            return {
                'valid': False,
                'error': f'Target period not found: {target_period_id}'
            }

        # Check forecast type
        if forecast_type not in ['revenue', 'expense', 'net_profit']:
            return {
                'valid': False,
                'error': f'Invalid forecast type: {forecast_type}'
            }

        # Check model name
        if model_name not in ForecastService.AVAILABLE_MODELS:
            return {
                'valid': False,
                'error': f'Invalid model name: {model_name}. Available: {ForecastService.AVAILABLE_MODELS}'
            }

        # Check confidence level
        if not (0.5 <= confidence_level <= 0.99):
            return {
                'valid': False,
                'error': f'Confidence level must be between 0.5 and 0.99, got: {confidence_level}'
            }

        # Check that target period is in the future
        current_date = datetime.now()
        target_date = datetime(target_period.year, target_period.month, 1)
        if target_date <= current_date:
            return {
                'valid': False,
                'error': f'Target period must be in the future: {target_period.year}-{target_period.month:02d}'
            }

        return {'valid': True}

    @staticmethod
    def _get_historical_data(business_area_id: int, target_period_id: int,
                           forecast_type: str) -> List[Dict[str, Any]]:
        """Get historical data for training the forecast model"""
        target_period = FinancialPeriod.query.get(target_period_id)

        # Get all periods before the target period
        historical_periods = FinancialPeriod.query.filter(
            (FinancialPeriod.year < target_period.year) |
            ((FinancialPeriod.year == target_period.year) & (FinancialPeriod.month < target_period.month))
        ).order_by(FinancialPeriod.year, FinancialPeriod.month).all()

        historical_data = []

        for period in historical_periods:
            if forecast_type in ['revenue', 'expense']:
                # Get actual record data
                amount = db.session.query(func.sum(FinancialRecord.amount)).filter(
                    and_(
                        FinancialRecord.business_area_id == business_area_id,
                        FinancialRecord.period_id == period.id,
                        FinancialRecord.record_type == forecast_type
                    )
                ).scalar() or Decimal('0')

                historical_data.append({
                    'period_id': period.id,
                    'year': period.year,
                    'month': period.month,
                    'amount': float(amount)
                })

            elif forecast_type == 'net_profit':
                # Calculate net profit (revenue - expense)
                revenue = db.session.query(func.sum(FinancialRecord.amount)).filter(
                    and_(
                        FinancialRecord.business_area_id == business_area_id,
                        FinancialRecord.period_id == period.id,
                        FinancialRecord.record_type == 'revenue'
                    )
                ).scalar() or Decimal('0')

                expense = db.session.query(func.sum(FinancialRecord.amount)).filter(
                    and_(
                        FinancialRecord.business_area_id == business_area_id,
                        FinancialRecord.period_id == period.id,
                        FinancialRecord.record_type == 'expense'
                    )
                ).scalar() or Decimal('0')

                net_profit = revenue - expense

                historical_data.append({
                    'period_id': period.id,
                    'year': period.year,
                    'month': period.month,
                    'amount': float(net_profit)
                })

        return historical_data

    @staticmethod
    def _select_best_model(historical_data: List[Dict[str, Any]],
                          forecast_type: str) -> str:
        """Select the best forecasting model based on data characteristics"""
        data_points = len(historical_data)

        # Simple heuristics for model selection
        if data_points < 6:
            return 'linear'  # Simple linear regression for small datasets
        elif data_points < 12:
            return 'arima'   # ARIMA for moderate datasets
        else:
            return 'prophet' # Prophet for larger datasets with potential seasonality

    @staticmethod
    def _apply_forecasting_model(historical_data: List[Dict[str, Any]],
                               model_name: str, confidence_level: float) -> Dict[str, Any]:
        """Apply the specified forecasting model"""
        try:
            amounts = [data['amount'] for data in historical_data]

            if model_name == 'linear':
                return ForecastService._linear_forecast(amounts, confidence_level)
            elif model_name == 'arima':
                return ForecastService._arima_forecast(amounts, confidence_level)
            elif model_name == 'prophet':
                return ForecastService._prophet_forecast(historical_data, confidence_level)
            elif model_name == 'ensemble':
                return ForecastService._ensemble_forecast(historical_data, confidence_level)
            else:
                return {
                    'success': False,
                    'error': f'Model not implemented: {model_name}'
                }

        except Exception as e:
            return {
                'success': False,
                'error': f'Model application failed: {str(e)}'
            }

    @staticmethod
    def _linear_forecast(amounts: List[float], confidence_level: float) -> Dict[str, Any]:
        """Simple linear regression forecast"""
        if len(amounts) < 2:
            return {
                'success': False,
                'error': 'Need at least 2 data points for linear forecast'
            }

        # Simple linear trend calculation
        x = list(range(len(amounts)))
        n = len(amounts)

        # Calculate slope and intercept
        sum_x = sum(x)
        sum_y = sum(amounts)
        sum_xy = sum(x[i] * amounts[i] for i in range(n))
        sum_x2 = sum(x[i] ** 2 for i in range(n))

        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
        intercept = (sum_y - slope * sum_x) / n

        # Predict next value
        next_x = len(amounts)
        predicted_value = slope * next_x + intercept

        # Calculate residuals for confidence interval
        residuals = [amounts[i] - (slope * x[i] + intercept) for i in range(n)]
        mse = sum(r ** 2 for r in residuals) / n
        std_error = (mse ** 0.5)

        # Simple confidence interval (assuming normal distribution)
        z_score = 1.96 if confidence_level >= 0.95 else 1.645  # 95% or 90%
        margin = z_score * std_error

        return {
            'success': True,
            'predicted_value': max(0, predicted_value),  # Ensure non-negative
            'confidence_lower': max(0, predicted_value - margin),
            'confidence_upper': predicted_value + margin,
            'features_used': {
                'model_type': 'linear_regression',
                'slope': slope,
                'intercept': intercept,
                'data_points': n
            }
        }

    @staticmethod
    def _arima_forecast(amounts: List[float], confidence_level: float) -> Dict[str, Any]:
        """ARIMA model forecast (simplified implementation)"""
        # Simplified ARIMA - just use moving average with trend
        if len(amounts) < 3:
            return ForecastService._linear_forecast(amounts, confidence_level)

        # Calculate moving average and trend
        window_size = min(3, len(amounts))
        recent_values = amounts[-window_size:]
        moving_avg = sum(recent_values) / len(recent_values)

        # Simple trend calculation
        if len(amounts) >= 2:
            trend = amounts[-1] - amounts[-2]
        else:
            trend = 0

        predicted_value = moving_avg + trend

        # Calculate prediction interval based on historical variance
        variance = sum((x - moving_avg) ** 2 for x in recent_values) / len(recent_values)
        std_dev = variance ** 0.5

        z_score = 1.96 if confidence_level >= 0.95 else 1.645
        margin = z_score * std_dev

        return {
            'success': True,
            'predicted_value': max(0, predicted_value),
            'confidence_lower': max(0, predicted_value - margin),
            'confidence_upper': predicted_value + margin,
            'features_used': {
                'model_type': 'arima_simplified',
                'moving_average': moving_avg,
                'trend': trend,
                'window_size': window_size
            }
        }

    @staticmethod
    def _prophet_forecast(historical_data: List[Dict[str, Any]], confidence_level: float) -> Dict[str, Any]:
        """Prophet model forecast (simplified implementation)"""
        # Simplified Prophet - seasonal decomposition + trend
        amounts = [data['amount'] for data in historical_data]

        if len(amounts) < 6:
            return ForecastService._arima_forecast(amounts, confidence_level)

        # Calculate trend
        n = len(amounts)
        x = list(range(n))
        trend_slope = (amounts[-1] - amounts[0]) / (n - 1)

        # Calculate seasonal pattern (if enough data)
        if len(amounts) >= 12:
            # Annual seasonality
            seasonal_pattern = ForecastService._calculate_seasonal_pattern(historical_data)
            next_month = (historical_data[-1]['month'] % 12) + 1
            seasonal_component = seasonal_pattern.get(next_month, 0)
        else:
            seasonal_component = 0

        # Base prediction
        base_value = amounts[-1] + trend_slope
        predicted_value = base_value + seasonal_component

        # Calculate confidence interval
        residuals = []
        for i in range(1, len(amounts)):
            predicted = amounts[i-1] + trend_slope
            residuals.append(amounts[i] - predicted)

        std_dev = (sum(r ** 2 for r in residuals) / len(residuals)) ** 0.5
        z_score = 1.96 if confidence_level >= 0.95 else 1.645
        margin = z_score * std_dev

        return {
            'success': True,
            'predicted_value': max(0, predicted_value),
            'confidence_lower': max(0, predicted_value - margin),
            'confidence_upper': predicted_value + margin,
            'features_used': {
                'model_type': 'prophet_simplified',
                'trend_slope': trend_slope,
                'seasonal_component': seasonal_component,
                'base_value': base_value
            }
        }

    @staticmethod
    def _ensemble_forecast(historical_data: List[Dict[str, Any]], confidence_level: float) -> Dict[str, Any]:
        """Ensemble forecast combining multiple models"""
        amounts = [data['amount'] for data in historical_data]

        # Get predictions from multiple models
        linear_result = ForecastService._linear_forecast(amounts, confidence_level)
        arima_result = ForecastService._arima_forecast(amounts, confidence_level)
        prophet_result = ForecastService._prophet_forecast(historical_data, confidence_level)

        if not all(result['success'] for result in [linear_result, arima_result, prophet_result]):
            # Fall back to best available model
            for result in [prophet_result, arima_result, linear_result]:
                if result['success']:
                    return result

        # Ensemble prediction (simple average)
        predictions = [
            linear_result['predicted_value'],
            arima_result['predicted_value'],
            prophet_result['predicted_value']
        ]
        predicted_value = sum(predictions) / len(predictions)

        # Ensemble confidence interval (conservative approach)
        lower_bounds = [
            linear_result['confidence_lower'],
            arima_result['confidence_lower'],
            prophet_result['confidence_lower']
        ]
        upper_bounds = [
            linear_result['confidence_upper'],
            arima_result['confidence_upper'],
            prophet_result['confidence_upper']
        ]

        confidence_lower = min(lower_bounds)
        confidence_upper = max(upper_bounds)

        return {
            'success': True,
            'predicted_value': predicted_value,
            'confidence_lower': confidence_lower,
            'confidence_upper': confidence_upper,
            'features_used': {
                'model_type': 'ensemble',
                'component_models': ['linear', 'arima', 'prophet'],
                'individual_predictions': predictions
            }
        }

    @staticmethod
    def _calculate_seasonal_pattern(historical_data: List[Dict[str, Any]]) -> Dict[int, float]:
        """Calculate seasonal pattern from historical data"""
        monthly_totals = {}
        monthly_counts = {}

        for data in historical_data:
            month = data['month']
            amount = data['amount']

            if month not in monthly_totals:
                monthly_totals[month] = 0
                monthly_counts[month] = 0

            monthly_totals[month] += amount
            monthly_counts[month] += 1

        # Calculate average for each month
        monthly_averages = {}
        for month in monthly_totals:
            monthly_averages[month] = monthly_totals[month] / monthly_counts[month]

        # Calculate overall average
        overall_average = sum(monthly_averages.values()) / len(monthly_averages)

        # Calculate seasonal components (deviation from overall average)
        seasonal_pattern = {}
        for month in monthly_averages:
            seasonal_pattern[month] = monthly_averages[month] - overall_average

        return seasonal_pattern

    @staticmethod
    def _get_future_periods(months_ahead: int) -> List:
        """Get future financial periods for forecasting"""
        current_date = datetime.now()
        future_periods = []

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
                future_periods.append(period)

        return future_periods

    @staticmethod
    def _get_forecasts_with_actuals() -> List[Dict[str, Any]]:
        """Get forecasts that have actual data for accuracy comparison"""
        # This would compare forecasts with actual results
        # Simplified implementation - returns empty for now
        return []

    @staticmethod
    def _calculate_accuracy_metrics(forecasts_with_actuals: List) -> Dict[str, Any]:
        """Calculate forecast accuracy metrics"""
        # Placeholder implementation
        return {
            'mean_absolute_error': 0.0,
            'mean_absolute_percentage_error': 0.0,
            'root_mean_square_error': 0.0
        }

    @staticmethod
    def _compare_model_performance(forecasts_with_actuals: List) -> Dict[str, Any]:
        """Compare performance of different forecasting models"""
        # Placeholder implementation
        return {
            'best_model': 'auto',
            'model_rankings': []
        }

    @staticmethod
    def _get_business_area_forecast_summary(forecasts: List) -> List[Dict[str, Any]]:
        """Get forecast summary by business area"""
        area_summary = {}

        for forecast in forecasts:
            area_id = forecast.business_area_id
            if area_id not in area_summary:
                area = BusinessArea.query.get(area_id)
                area_summary[area_id] = {
                    'business_area_id': area_id,
                    'name': area.name if area else f'Unknown Area {area_id}',
                    'display_name': area.display_name if area else f'Unknown Area {area_id}',
                    'forecasts': {
                        'revenue': 0.0,
                        'expense': 0.0,
                        'net_profit': 0.0
                    },
                    'forecast_count': 0
                }

            ftype = forecast.forecast_type
            area_summary[area_id]['forecasts'][ftype] += float(forecast.predicted_value)
            area_summary[area_id]['forecast_count'] += 1

        return list(area_summary.values())