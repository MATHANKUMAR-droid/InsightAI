"""
Forecasting Agent
-----------------
Generates a short-term forecast for a chosen numeric metric over time.
Uses Holt's linear exponential smoothing when statsmodels is available
and enough data points exist, falling back to simple linear regression
extrapolation otherwise. This keeps the agent lightweight and dependency
-tolerant while still producing a genuine trend-based forecast rather
than a placeholder.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _linear_forecast(y: np.ndarray, periods: int) -> np.ndarray:
    x = np.arange(len(y))
    coeffs = np.polyfit(x, y, deg=1)
    future_x = np.arange(len(y), len(y) + periods)
    return np.polyval(coeffs, future_x)


def forecast_metric(df: pd.DataFrame, time_col: str, metric_col: str, periods: int = 6) -> dict:
    ts = df[[time_col, metric_col]].dropna().sort_values(time_col)
    if ts.empty or len(ts) < 3:
        return {"error": "Not enough data points to build a reliable forecast (need at least 3)."}

    series = ts.set_index(time_col)[metric_col]
    try:
        series = series.resample("ME").sum()
        series = series[series != 0] if (series == 0).sum() < len(series) else series
    except Exception:
        pass

    values = series.values.astype(float)
    if len(values) < 3:
        values = ts[metric_col].values.astype(float)

    method_used = "linear_regression"
    forecast_values = None

    try:
        from statsmodels.tsa.holtwinters import Holt

        if len(values) >= 4:
            model = Holt(values, initialization_method="estimated").fit()
            forecast_values = model.forecast(periods)
            method_used = "holt_linear_exponential_smoothing"
    except Exception:
        forecast_values = None

    if forecast_values is None:
        forecast_values = _linear_forecast(values, periods)

    historical_trend = "increasing" if values[-1] > values[0] else "decreasing" if values[-1] < values[0] else "flat"

    if isinstance(series.index, pd.DatetimeIndex) and len(series.index) > 1:
        freq = series.index[1] - series.index[0]
        future_index = [series.index[-1] + freq * (i + 1) for i in range(periods)]
        future_labels = [str(d.date()) if hasattr(d, "date") else str(d) for d in future_index]
    else:
        future_labels = [f"Period +{i+1}" for i in range(periods)]

    return {
        "method": method_used,
        "historical_values": [float(v) for v in values],
        "forecast_values": [float(v) for v in forecast_values],
        "future_labels": future_labels,
        "historical_trend": historical_trend,
        "metric_col": metric_col,
        "time_col": time_col,
    }
