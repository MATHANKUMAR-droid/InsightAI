"""
Anomaly Detection Agent
-----------------------
Flags unusual data points in numeric columns using both a simple
z-score/IQR statistical method and, when scikit-learn is available,
an Isolation Forest for multivariate anomaly detection across all
numeric columns simultaneously.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def detect_univariate_anomalies(df: pd.DataFrame, numeric_cols: list[str], z_thresh: float = 3.0) -> dict:
    results = {}
    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) < 5 or series.std() == 0:
            continue
        z_scores = (series - series.mean()) / series.std()
        anomaly_idx = series.index[np.abs(z_scores) > z_thresh]
        if len(anomaly_idx) > 0:
            results[col] = {
                "count": int(len(anomaly_idx)),
                "indices": anomaly_idx.tolist()[:20],
                "values": df.loc[anomaly_idx, col].tolist()[:20],
            }
    return results


def detect_multivariate_anomalies(df: pd.DataFrame, numeric_cols: list[str], contamination: float = 0.03) -> dict:
    if len(numeric_cols) < 2:
        return {"available": False, "reason": "Need at least 2 numeric columns for multivariate detection."}

    data = df[numeric_cols].dropna()
    if len(data) < 10:
        return {"available": False, "reason": "Not enough complete rows for multivariate detection."}

    try:
        from sklearn.ensemble import IsolationForest

        model = IsolationForest(contamination=contamination, random_state=42)
        preds = model.fit_predict(data)
        anomaly_rows = data.index[preds == -1]
        return {
            "available": True,
            "count": int(len(anomaly_rows)),
            "row_indices": anomaly_rows.tolist()[:30],
        }
    except Exception as e:
        return {"available": False, "reason": f"scikit-learn not available or failed: {e}"}


def run_anomaly_detection(df: pd.DataFrame, numeric_cols: list[str]) -> dict:
    return {
        "univariate": detect_univariate_anomalies(df, numeric_cols),
        "multivariate": detect_multivariate_anomalies(df, numeric_cols),
    }
