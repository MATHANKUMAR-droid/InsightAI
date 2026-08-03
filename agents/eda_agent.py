"""
Exploratory Data Analysis (EDA) Agent
--------------------------------------
Produces descriptive statistics, correlation analysis, and
top-category breakdowns so the rest of the pipeline (and the user)
gets a quick understanding of the dataset's shape and structure.
"""

from __future__ import annotations

import pandas as pd
import numpy as np


def run_eda(df: pd.DataFrame, col_types: dict) -> dict:
    numeric_cols = [c for c, t in col_types.items() if t == "numeric"]
    categorical_cols = [c for c, t in col_types.items() if t == "categorical"]
    datetime_cols = [c for c, t in col_types.items() if t == "datetime"]

    summary_stats = df[numeric_cols].describe().T if numeric_cols else pd.DataFrame()

    correlation = pd.DataFrame()
    if len(numeric_cols) >= 2:
        correlation = df[numeric_cols].corr()

    top_categories = {}
    for col in categorical_cols:
        vc = df[col].value_counts().head(5)
        top_categories[col] = vc.to_dict()

    date_range = {}
    for col in datetime_cols:
        valid = df[col].dropna()
        if not valid.empty:
            date_range[col] = {"min": str(valid.min()), "max": str(valid.max())}

    strongest_correlations = []
    if not correlation.empty:
        corr_pairs = (
            correlation.where(np.triu(np.ones(correlation.shape), k=1).astype(bool))
            .stack()
            .sort_values(key=lambda s: s.abs(), ascending=False)
        )
        for (a, b), val in corr_pairs.head(5).items():
            strongest_correlations.append({"pair": f"{a} vs {b}", "correlation": round(float(val), 3)})

    return {
        "numeric_cols": numeric_cols,
        "categorical_cols": categorical_cols,
        "datetime_cols": datetime_cols,
        "summary_stats": summary_stats,
        "correlation": correlation,
        "strongest_correlations": strongest_correlations,
        "top_categories": top_categories,
        "date_range": date_range,
        "row_count": len(df),
        "column_count": df.shape[1],
    }
