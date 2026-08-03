"""Shared utility helpers: file loading and reusable chart builders."""

from __future__ import annotations

import io
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def load_uploaded_file(uploaded_file) -> pd.DataFrame:
    """Load a CSV or Excel file uploaded via Streamlit's file_uploader into a DataFrame."""
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(uploaded_file)
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded_file)
    if name.endswith(".tsv"):
        return pd.read_csv(uploaded_file, sep="\t")
    raise ValueError("Unsupported file type. Please upload a .csv, .tsv, .xlsx, or .xls file.")


def correlation_heatmap(corr: pd.DataFrame):
    fig = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        aspect="auto",
        title="Correlation Heatmap",
    )
    fig.update_layout(margin=dict(l=10, r=10, t=40, b=10))
    return fig


def kpi_bar_chart(kpis: dict):
    metrics = list(kpis.keys())
    totals = [kpis[m]["total"] for m in metrics]
    fig = px.bar(x=metrics, y=totals, labels={"x": "Metric", "y": "Total"}, title="KPI Totals")
    fig.update_layout(margin=dict(l=10, r=10, t=40, b=10))
    return fig


def growth_line_chart(df: pd.DataFrame, time_col: str, metric_col: str):
    ts = df[[time_col, metric_col]].dropna().sort_values(time_col)
    fig = px.line(ts, x=time_col, y=metric_col, title=f"{metric_col} Over Time", markers=True)
    fig.update_layout(margin=dict(l=10, r=10, t=40, b=10))
    return fig


def forecast_chart(forecast_result: dict):
    hist = forecast_result["historical_values"]
    fut = forecast_result["forecast_values"]
    hist_x = list(range(len(hist)))
    fut_x = list(range(len(hist) - 1, len(hist) + len(fut)))
    fut_y = [hist[-1]] + fut

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist_x, y=hist, mode="lines+markers", name="Historical"))
    fig.add_trace(go.Scatter(x=fut_x, y=fut_y, mode="lines+markers", name="Forecast", line=dict(dash="dash")))
    fig.update_layout(
        title=f"Forecast: {forecast_result['metric_col']}",
        xaxis_title="Period",
        yaxis_title=forecast_result["metric_col"],
        margin=dict(l=10, r=10, t=40, b=10),
    )
    return fig


def anomaly_scatter(df: pd.DataFrame, col: str, anomaly_indices: list):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df[col], mode="markers", name="Normal", marker=dict(color="steelblue", size=6)))
    if anomaly_indices:
        fig.add_trace(
            go.Scatter(
                x=anomaly_indices,
                y=df.loc[anomaly_indices, col],
                mode="markers",
                name="Anomaly",
                marker=dict(color="red", size=10, symbol="x"),
            )
        )
    fig.update_layout(title=f"Anomalies in {col}", margin=dict(l=10, r=10, t=40, b=10))
    return fig
