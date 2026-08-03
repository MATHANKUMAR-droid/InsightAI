"""
KPI Agent
---------
Automatically detects likely business metric columns (revenue, sales,
profit, cost, quantity, customers, etc.) and a time dimension, then
computes headline KPIs: totals, averages, period-over-period growth.
"""

from __future__ import annotations

import pandas as pd
import numpy as np

METRIC_KEYWORDS = [
    "revenue", "sales", "profit", "income", "cost", "expense", "price",
    "amount", "quantity", "qty", "units", "customers", "orders", "visits",
    "conversion", "margin", "growth", "value", "spend", "budget",
]


def _find_metric_columns(numeric_cols: list[str]) -> list[str]:
    matches = [c for c in numeric_cols if any(k in c.lower() for k in METRIC_KEYWORDS)]
    return matches or numeric_cols[:3]


def compute_kpis(df: pd.DataFrame, col_types: dict) -> dict:
    numeric_cols = [c for c, t in col_types.items() if t == "numeric"]
    datetime_cols = [c for c, t in col_types.items() if t == "datetime"]

    metric_cols = _find_metric_columns(numeric_cols)
    kpis = {}

    for col in metric_cols:
        series = df[col].dropna()
        if series.empty:
            continue
        kpis[col] = {
            "total": float(series.sum()),
            "average": float(series.mean()),
            "median": float(series.median()),
            "min": float(series.min()),
            "max": float(series.max()),
            "std_dev": float(series.std()) if len(series) > 1 else 0.0,
        }

    growth = {}
    time_col = datetime_cols[0] if datetime_cols else None
    if time_col:
        df_sorted = df.sort_values(time_col)
        for col in metric_cols:
            ts = df_sorted.set_index(time_col)[col].dropna()
            if len(ts) < 2:
                continue
            # Resample monthly if enough span, else use raw sequential values
            try:
                monthly = ts.resample("ME").sum()
                monthly = monthly[monthly != 0]
            except Exception:
                monthly = ts
            if len(monthly) >= 2:
                first, last = monthly.iloc[0], monthly.iloc[-1]
                pct_change = ((last - first) / abs(first) * 100) if first != 0 else None
                growth[col] = {
                    "period_start": str(monthly.index[0]),
                    "period_end": str(monthly.index[-1]),
                    "start_value": float(first),
                    "end_value": float(last),
                    "growth_pct": round(float(pct_change), 2) if pct_change is not None else None,
                }

    return {
        "metric_columns": metric_cols,
        "kpis": kpis,
        "growth": growth,
        "time_column": time_col,
    }
