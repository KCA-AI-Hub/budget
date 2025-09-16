"""
ML forecasting pipeline for Budget Management System.

Provides machine learning-based financial forecasting using time series analysis,
regression models, and trend detection for budget predictions.
"""

import logging
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import warnings
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
import pickle
import os

# Suppress sklearn warnings for cleaner logs
warnings.filterwarnings('ignore', category=UserWarning)

logger = logging.getLogger(__name__)


class ForecastMethod(Enum):
    """Available forecasting methods."""
    LINEAR_TREND = "linear_trend"
    MOVING_AVERAGE = "moving_average"
    SEASONAL_DECOMPOSE = "seasonal_decompose"
    RANDOM_FOREST = "random_forest"
    ENSEMBLE = "ensemble"


class ForecastPeriod(Enum):
    """Available forecast periods."""
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"


@dataclass
class ForecastInput:
    """Input data for forecasting."""
    historical_data: pd.DataFrame
    target_column: str
    date_column: str
    period: ForecastPeriod
    periods_ahead: int
    method: ForecastMethod = ForecastMethod.ENSEMBLE
    confidence_level: float = 0.95


@dataclass
class ForecastResult:
    """Result of forecasting operation."""
    predictions: List[float]
    dates: List[str]
    confidence_intervals: List[Tuple[float, float]]
    method_used: str
    accuracy_metrics: Dict[str, float]
    model_info: Dict[str, Any]
    insights: List[str]


class TimeSeriesForecaster:
    """Time series forecasting engine."""

    def __init__(self, model_cache_dir: str = None):
        """
        Initialize forecaster.

        Args:
            model_cache_dir: Directory for caching trained models
        """
        self.model_cache_dir = model_cache_dir or os.path.join(os.getcwd(), 'models')
        os.makedirs(self.model_cache_dir, exist_ok=True)
        self.scalers = {}
        self.models = {}

    def prepare_data(self, df: pd.DataFrame, date_col: str, target_col: str, period: ForecastPeriod) -> pd.DataFrame:
        """
        Prepare time series data for modeling.

        Args:
            df: Input DataFrame
            date_col: Date column name
            target_col: Target variable column name
            period: Aggregation period

        Returns:
            Prepared DataFrame
        """
        # Make a copy to avoid modifying original
        data = df.copy()

        # Convert date column to datetime
        data[date_col] = pd.to_datetime(data[date_col])

        # Set date as index
        data.set_index(date_col, inplace=True)

        # Sort by date
        data.sort_index(inplace=True)

        # Aggregate by period
        if period == ForecastPeriod.MONTHLY:
            freq = 'M'
        elif period == ForecastPeriod.QUARTERLY:
            freq = 'Q'
        else:  # YEARLY
            freq = 'Y'

        # Group and aggregate
        aggregated = data.groupby(pd.Grouper(freq=freq))[target_col].sum().reset_index()
        aggregated.columns = ['date', 'value']

        # Remove rows with zero or missing values
        aggregated = aggregated[aggregated['value'].notna()]
        aggregated = aggregated[aggregated['value'] != 0]

        logger.info(f"Prepared {len(aggregated)} data points for {period.value} forecasting")
        return aggregated

    def create_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Create time-based features for modeling.

        Args:
            data: Input time series data

        Returns:
            DataFrame with features
        """
        features = data.copy()

        # Convert date to datetime if not already
        if not pd.api.types.is_datetime64_any_dtype(features['date']):
            features['date'] = pd.to_datetime(features['date'])

        # Time-based features
        features['year'] = features['date'].dt.year
        features['month'] = features['date'].dt.month
        features['quarter'] = features['date'].dt.quarter
        features['day_of_year'] = features['date'].dt.dayofyear

        # Lag features
        for lag in [1, 2, 3, 6, 12]:
            if len(features) > lag:
                features[f'value_lag_{lag}'] = features['value'].shift(lag)

        # Rolling statistics
        for window in [3, 6, 12]:
            if len(features) > window:
                features[f'rolling_mean_{window}'] = features['value'].rolling(window=window).mean()
                features[f'rolling_std_{window}'] = features['value'].rolling(window=window).std()

        # Trend features
        features['time_index'] = range(len(features))
        features['time_index_squared'] = features['time_index'] ** 2

        # Remove rows with NaN values created by lag/rolling features
        features = features.dropna()

        return features

    def linear_trend_forecast(self, data: pd.DataFrame, periods_ahead: int) -> Tuple[List[float], Dict[str, float]]:
        """
        Simple linear trend forecasting.

        Args:
            data: Prepared time series data
            periods_ahead: Number of periods to forecast

        Returns:
            Tuple of (predictions, metrics)
        """
        if len(data) < 2:
            raise ValueError("Need at least 2 data points for linear trend")

        # Simple linear regression on time index
        X = np.arange(len(data)).reshape(-1, 1)
        y = data['value'].values

        model = LinearRegression()
        model.fit(X, y)

        # Generate predictions
        future_X = np.arange(len(data), len(data) + periods_ahead).reshape(-1, 1)
        predictions = model.predict(future_X)

        # Calculate metrics on historical data
        y_pred_hist = model.predict(X)
        metrics = {
            'mae': mean_absolute_error(y, y_pred_hist),
            'mse': mean_squared_error(y, y_pred_hist),
            'r2': r2_score(y, y_pred_hist)
        }

        return predictions.tolist(), metrics

    def moving_average_forecast(self, data: pd.DataFrame, periods_ahead: int, window: int = 3) -> Tuple[List[float], Dict[str, float]]:
        """
        Moving average forecasting.

        Args:
            data: Prepared time series data
            periods_ahead: Number of periods to forecast
            window: Moving average window

        Returns:
            Tuple of (predictions, metrics)
        """
        if len(data) < window:
            window = len(data)

        values = data['value'].values
        predictions = []

        # Calculate moving average for forecast
        last_values = values[-window:]
        ma_value = np.mean(last_values)

        # Simple approach: use last moving average for all future periods
        predictions = [ma_value] * periods_ahead

        # Calculate historical accuracy
        if len(values) > window:
            historical_predictions = []
            for i in range(window, len(values)):
                historical_predictions.append(np.mean(values[i-window:i]))

            actual_values = values[window:]
            metrics = {
                'mae': mean_absolute_error(actual_values, historical_predictions),
                'mse': mean_squared_error(actual_values, historical_predictions),
                'r2': r2_score(actual_values, historical_predictions) if len(actual_values) > 1 else 0
            }
        else:
            metrics = {'mae': 0, 'mse': 0, 'r2': 0}

        return predictions, metrics

    def random_forest_forecast(self, data: pd.DataFrame, periods_ahead: int) -> Tuple[List[float], Dict[str, float]]:
        """
        Random Forest regression forecasting.

        Args:
            data: Prepared time series data
            periods_ahead: Number of periods to forecast

        Returns:
            Tuple of (predictions, metrics)
        """
        # Create features
        featured_data = self.create_features(data)

        if len(featured_data) < 5:  # Need minimum data for RF
            return self.linear_trend_forecast(data, periods_ahead)

        # Prepare training data
        feature_cols = [col for col in featured_data.columns if col not in ['date', 'value']]
        X = featured_data[feature_cols].values
        y = featured_data['value'].values

        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        # Train Random Forest model
        model = RandomForestRegressor(
            n_estimators=50,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        model.fit(X_scaled, y)

        # Generate future features for prediction
        predictions = []
        last_row = featured_data.iloc[-1].copy()

        for i in range(periods_ahead):
            # Create features for next period
            future_features = []

            # Time-based features
            next_date = last_row['date'] + pd.DateOffset(months=1)  # Assume monthly for now
            future_features.extend([
                next_date.year,
                next_date.month,
                next_date.quarter,
                next_date.dayofyear
            ])

            # Use last known values for lag features (simplified approach)
            for lag in [1, 2, 3, 6, 12]:
                if f'value_lag_{lag}' in feature_cols:
                    if lag == 1:
                        future_features.append(predictions[-1] if predictions else last_row['value'])
                    else:
                        future_features.append(last_row.get(f'value_lag_{lag-1}', last_row['value']))

            # Use last known values for rolling features
            for window in [3, 6, 12]:
                for stat in ['mean', 'std']:
                    col_name = f'rolling_{stat}_{window}'
                    if col_name in feature_cols:
                        future_features.append(last_row.get(col_name, last_row['value']))

            # Time index features
            future_features.extend([
                len(featured_data) + i,
                (len(featured_data) + i) ** 2
            ])

            # Ensure we have the right number of features
            future_features = future_features[:len(feature_cols)]
            if len(future_features) < len(feature_cols):
                future_features.extend([0] * (len(feature_cols) - len(future_features)))

            # Make prediction
            future_X = np.array(future_features).reshape(1, -1)
            future_X_scaled = scaler.transform(future_X)
            pred = model.predict(future_X_scaled)[0]
            predictions.append(pred)

            # Update last_row for next iteration
            last_row['date'] = next_date
            last_row['value'] = pred

        # Calculate metrics on historical data
        y_pred_hist = model.predict(X_scaled)
        metrics = {
            'mae': mean_absolute_error(y, y_pred_hist),
            'mse': mean_squared_error(y, y_pred_hist),
            'r2': r2_score(y, y_pred_hist)
        }

        # Store model and scaler for later use
        self.models['random_forest'] = model
        self.scalers['random_forest'] = scaler

        return predictions, metrics

    def ensemble_forecast(self, data: pd.DataFrame, periods_ahead: int) -> Tuple[List[float], Dict[str, float]]:
        """
        Ensemble forecasting combining multiple methods.

        Args:
            data: Prepared time series data
            periods_ahead: Number of periods to forecast

        Returns:
            Tuple of (predictions, metrics)
        """
        methods = []
        predictions_list = []
        weights = []

        # Try linear trend
        try:
            linear_pred, linear_metrics = self.linear_trend_forecast(data, periods_ahead)
            methods.append('linear_trend')
            predictions_list.append(linear_pred)
            # Weight based on R-squared (higher is better)
            weights.append(max(0.1, linear_metrics.get('r2', 0)))
        except Exception as e:
            logger.warning(f"Linear trend forecast failed: {e}")

        # Try moving average
        try:
            ma_pred, ma_metrics = self.moving_average_forecast(data, periods_ahead)
            methods.append('moving_average')
            predictions_list.append(ma_pred)
            weights.append(max(0.1, ma_metrics.get('r2', 0)))
        except Exception as e:
            logger.warning(f"Moving average forecast failed: {e}")

        # Try Random Forest (if enough data)
        if len(data) >= 10:
            try:
                rf_pred, rf_metrics = self.random_forest_forecast(data, periods_ahead)
                methods.append('random_forest')
                predictions_list.append(rf_pred)
                weights.append(max(0.1, rf_metrics.get('r2', 0)))
            except Exception as e:
                logger.warning(f"Random Forest forecast failed: {e}")

        if not predictions_list:
            raise ValueError("All forecasting methods failed")

        # Normalize weights
        total_weight = sum(weights)
        weights = [w / total_weight for w in weights]

        # Combine predictions using weighted average
        ensemble_predictions = []
        for i in range(periods_ahead):
            weighted_pred = sum(pred[i] * weight for pred, weight in zip(predictions_list, weights))
            ensemble_predictions.append(weighted_pred)

        # Calculate combined metrics (using best individual method's metrics)
        best_method_idx = weights.index(max(weights))
        if best_method_idx < len(predictions_list):
            if methods[best_method_idx] == 'linear_trend':
                _, best_metrics = self.linear_trend_forecast(data, periods_ahead)
            elif methods[best_method_idx] == 'moving_average':
                _, best_metrics = self.moving_average_forecast(data, periods_ahead)
            else:  # random_forest
                _, best_metrics = self.random_forest_forecast(data, periods_ahead)
        else:
            best_metrics = {'mae': 0, 'mse': 0, 'r2': 0}

        logger.info(f"Ensemble forecast using methods: {methods} with weights: {weights}")
        return ensemble_predictions, best_metrics

    def calculate_confidence_intervals(self, predictions: List[float], historical_data: pd.DataFrame, confidence_level: float = 0.95) -> List[Tuple[float, float]]:
        """
        Calculate confidence intervals for predictions.

        Args:
            predictions: Forecast predictions
            historical_data: Historical data for error estimation
            confidence_level: Confidence level (default 0.95)

        Returns:
            List of confidence intervals (lower, upper)
        """
        if len(historical_data) < 2:
            # If insufficient data, use a simple percentage-based interval
            margin = 0.2  # 20% margin
            return [(pred * (1 - margin), pred * (1 + margin)) for pred in predictions]

        # Calculate historical prediction errors (simplified approach)
        values = historical_data['value'].values
        errors = []

        # Calculate errors from trend
        if len(values) >= 3:
            for i in range(2, len(values)):
                # Simple trend-based prediction
                trend = values[i-1] - values[i-2]
                predicted = values[i-1] + trend
                error = abs(values[i] - predicted)
                errors.append(error)

        if not errors:
            # Fallback: use standard deviation of values
            std_error = np.std(values)
        else:
            std_error = np.std(errors)

        # Calculate confidence intervals
        z_score = 1.96 if confidence_level == 0.95 else 2.58  # 95% or 99%
        margin = z_score * std_error

        intervals = []
        for pred in predictions:
            lower = pred - margin
            upper = pred + margin
            intervals.append((lower, upper))

        return intervals

    def generate_insights(self, data: pd.DataFrame, predictions: List[float], method: str, metrics: Dict[str, float]) -> List[str]:
        """
        Generate insights from forecast results.

        Args:
            data: Historical data
            predictions: Forecast predictions
            method: Method used for forecasting
            metrics: Accuracy metrics

        Returns:
            List of insight strings
        """
        insights = []

        # Data quality insights
        if len(data) < 12:
            insights.append("Limited historical data may affect forecast accuracy. Consider collecting more data.")

        # Trend insights
        values = data['value'].values
        if len(values) >= 3:
            recent_trend = np.mean(values[-3:]) - np.mean(values[-6:-3]) if len(values) >= 6 else values[-1] - values[0]
            if recent_trend > 0:
                insights.append("Recent trend shows increasing values.")
            elif recent_trend < 0:
                insights.append("Recent trend shows decreasing values.")
            else:
                insights.append("Recent trend shows stable values.")

        # Prediction insights
        if predictions:
            avg_prediction = np.mean(predictions)
            avg_historical = np.mean(values)

            if avg_prediction > avg_historical * 1.1:
                insights.append("Forecast suggests significant growth compared to historical average.")
            elif avg_prediction < avg_historical * 0.9:
                insights.append("Forecast suggests decline compared to historical average.")
            else:
                insights.append("Forecast suggests stable performance similar to historical average.")

        # Model accuracy insights
        r2 = metrics.get('r2', 0)
        if r2 > 0.8:
            insights.append(f"High model accuracy (R² = {r2:.2f}) - predictions are reliable.")
        elif r2 > 0.5:
            insights.append(f"Moderate model accuracy (R² = {r2:.2f}) - use predictions with caution.")
        else:
            insights.append(f"Low model accuracy (R² = {r2:.2f}) - predictions have high uncertainty.")

        # Method-specific insights
        if method == 'ensemble':
            insights.append("Ensemble method used - combines multiple forecasting approaches for better accuracy.")
        elif method == 'random_forest':
            insights.append("Machine learning method used - captures complex patterns in data.")

        return insights

    def forecast(self, forecast_input: ForecastInput) -> ForecastResult:
        """
        Main forecasting method.

        Args:
            forecast_input: Forecast input parameters

        Returns:
            ForecastResult object
        """
        try:
            # Prepare data
            prepared_data = self.prepare_data(
                forecast_input.historical_data,
                forecast_input.date_column,
                forecast_input.target_column,
                forecast_input.period
            )

            if len(prepared_data) < 2:
                raise ValueError("Insufficient data for forecasting. Need at least 2 data points.")

            # Perform forecasting based on method
            if forecast_input.method == ForecastMethod.LINEAR_TREND:
                predictions, metrics = self.linear_trend_forecast(prepared_data, forecast_input.periods_ahead)
                method_used = "Linear Trend"
            elif forecast_input.method == ForecastMethod.MOVING_AVERAGE:
                predictions, metrics = self.moving_average_forecast(prepared_data, forecast_input.periods_ahead)
                method_used = "Moving Average"
            elif forecast_input.method == ForecastMethod.RANDOM_FOREST:
                predictions, metrics = self.random_forest_forecast(prepared_data, forecast_input.periods_ahead)
                method_used = "Random Forest"
            else:  # ENSEMBLE
                predictions, metrics = self.ensemble_forecast(prepared_data, forecast_input.periods_ahead)
                method_used = "Ensemble"

            # Generate future dates
            last_date = prepared_data['date'].iloc[-1]
            future_dates = []

            for i in range(1, forecast_input.periods_ahead + 1):
                if forecast_input.period == ForecastPeriod.MONTHLY:
                    future_date = last_date + pd.DateOffset(months=i)
                elif forecast_input.period == ForecastPeriod.QUARTERLY:
                    future_date = last_date + pd.DateOffset(months=i*3)
                else:  # YEARLY
                    future_date = last_date + pd.DateOffset(years=i)

                future_dates.append(future_date.strftime('%Y-%m-%d'))

            # Calculate confidence intervals
            confidence_intervals = self.calculate_confidence_intervals(
                predictions, prepared_data, forecast_input.confidence_level
            )

            # Generate insights
            insights = self.generate_insights(prepared_data, predictions, method_used.lower(), metrics)

            # Model information
            model_info = {
                'method': method_used,
                'data_points': len(prepared_data),
                'training_period': f"{prepared_data['date'].iloc[0].strftime('%Y-%m-%d')} to {prepared_data['date'].iloc[-1].strftime('%Y-%m-%d')}",
                'forecast_period': forecast_input.period.value,
                'confidence_level': forecast_input.confidence_level
            }

            return ForecastResult(
                predictions=predictions,
                dates=future_dates,
                confidence_intervals=confidence_intervals,
                method_used=method_used,
                accuracy_metrics=metrics,
                model_info=model_info,
                insights=insights
            )

        except Exception as e:
            logger.error(f"Forecasting failed: {e}")
            raise


# Export main classes and functions
__all__ = [
    'TimeSeriesForecaster',
    'ForecastInput',
    'ForecastResult',
    'ForecastMethod',
    'ForecastPeriod'
]