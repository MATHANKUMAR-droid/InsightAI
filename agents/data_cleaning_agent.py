"""
Data Cleaning Agent
--------------------
Responsible for automatically profiling a raw dataset and cleaning it:
 - standardizing column names
 - detecting and casting data types (numeric, datetime, categorical)
 - handling missing values
 - removing exact duplicate rows
 - basic outlier flagging (left to the Anomaly Agent for deep analysis)

Every agent in InsightAI exposes a `run(df)` style function and returns a
plain dictionary so results are easy to render in Streamlit or serialize
to a report.
"""

from __future__ import annotations

import re
import pandas as pd
import numpy as np


def _standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    new_cols = []
    for col in df.columns:
        c = str(col).strip()
        c = re.sub(r"[^\w\s]", "", c)
        c = re.sub(r"\s+", "_", c).lower()
        new_cols.append(c or "unnamed")
    df.columns = new_cols
    return df


def _try_parse_dates(series: pd.Series) -> pd.Series:
    try:
        import warnings

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            parsed = pd.to_datetime(series, errors="coerce")
        # Only accept if a large majority of non-null values parsed correctly
        non_null = series.notna().sum()
        if non_null == 0:
            return series
        success_rate = parsed.notna().sum() / non_null
        if success_rate >= 0.8:
            return parsed
    except Exception:
        pass
    return series


def _coerce_numeric(series: pd.Series) -> pd.Series:
    cleaned = (
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("$", "", regex=False)
        .str.replace("%", "", regex=False)
        .str.strip()
    )
    numeric = pd.to_numeric(cleaned, errors="coerce")
    non_null = series.notna().sum()
    if non_null == 0:
        return series
    success_rate = numeric.notna().sum() / non_null
    if success_rate >= 0.8:
        return numeric
    return series


def infer_column_types(df: pd.DataFrame) -> dict:
    """Classify columns into numeric / datetime / categorical / text."""
    col_types = {}
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            col_types[col] = "numeric"
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            col_types[col] = "datetime"
        else:
            nunique = df[col].nunique(dropna=True)
            total = len(df[col])
            if total > 0 and nunique / total < 0.5 and nunique < 50:
                col_types[col] = "categorical"
            else:
                col_types[col] = "text"
    return col_types


def clean_dataset(df: pd.DataFrame, fill_strategy: str = "auto") -> dict:
    """
    Main entry point for the Data Cleaning Agent.

    fill_strategy:
        "auto"  -> mean for numeric, mode for categorical, forward-fill for datetime-adjacent
        "drop"  -> drop rows with any missing values
        "none"  -> leave missing values as-is (only structural cleanup applied)
    """
    report = {"actions": []}
    original_shape = df.shape

    df = df.copy()
    df = _standardize_columns(df)
    report["actions"].append(f"Standardized {len(df.columns)} column names (lowercase, underscores).")

    # Drop fully empty rows/columns
    before_cols = df.shape[1]
    df = df.dropna(axis=1, how="all")
    if df.shape[1] != before_cols:
        report["actions"].append(f"Dropped {before_cols - df.shape[1]} completely empty column(s).")

    before_rows = df.shape[0]
    df = df.dropna(axis=0, how="all")
    if df.shape[0] != before_rows:
        report["actions"].append(f"Dropped {before_rows - df.shape[0]} completely empty row(s).")

    # Remove exact duplicates
    dup_count = df.duplicated().sum()
    if dup_count > 0:
        df = df.drop_duplicates()
        report["actions"].append(f"Removed {dup_count} duplicate row(s).")

    # Attempt smart type coercion column by column
    for col in df.columns:
        is_stringlike = not pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_datetime64_any_dtype(df[col])
        if is_stringlike:
            df[col] = _try_parse_dates(df[col])
            if not pd.api.types.is_datetime64_any_dtype(df[col]):
                df[col] = _coerce_numeric(df[col])

    col_types = infer_column_types(df)

    # Handle missing values
    missing_before = df.isna().sum().sum()
    if fill_strategy == "drop":
        df = df.dropna()
        report["actions"].append("Dropped all remaining rows containing any missing values.")
    elif fill_strategy == "auto":
        for col, ctype in col_types.items():
            if df[col].isna().sum() == 0:
                continue
            if ctype == "numeric":
                fill_val = df[col].mean()
                df[col] = df[col].fillna(fill_val)
                report["actions"].append(f"Filled missing numeric values in '{col}' with column mean ({fill_val:.2f}).")
            elif ctype == "categorical":
                mode_series = df[col].mode(dropna=True)
                fill_val = mode_series.iloc[0] if not mode_series.empty else "Unknown"
                df[col] = df[col].fillna(fill_val)
                report["actions"].append(f"Filled missing categorical values in '{col}' with mode ('{fill_val}').")
            elif ctype == "datetime":
                df[col] = df[col].ffill().bfill()
                report["actions"].append(f"Forward/backward filled missing dates in '{col}'.")
            else:
                df[col] = df[col].fillna("Unknown")
                report["actions"].append(f"Filled missing text values in '{col}' with 'Unknown'.")
    missing_after = df.isna().sum().sum()

    col_types = infer_column_types(df)

    report.update(
        {
            "original_shape": original_shape,
            "final_shape": df.shape,
            "missing_values_before": int(missing_before),
            "missing_values_after": int(missing_after),
            "duplicate_rows_removed": int(dup_count),
            "column_types": col_types,
        }
    )

    return {"dataframe": df, "report": report}
