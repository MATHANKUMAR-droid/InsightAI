"""
InsightAI — AI-Powered Business Intelligence & Automated Data Analytics Platform vvvv
==================================================================================
Main Streamlit application. Orchestrates the multi-agent pipeline:

    Data Cleaning Agent -> EDA Agent -> KPI Agent -> Forecasting Agent
        -> Anomaly Detection Agent -> Chatbot Agent -> Report Agent

Run with:  streamlit run app.py
"""

import streamlit as st
import pandas as pd

# Load OPENAI_API_KEY (and any other secrets) from a local .env file if present.
# This keeps API keys out of the source code entirely — copy .env.example to
# .env and fill in your own key; .env should never be committed or shared.
from dotenv import load_dotenv
load_dotenv()

from agents.data_cleaning_agent import clean_dataset
from agents.eda_agent import run_eda
from agents.kpi_agent import compute_kpis
from agents.forecasting_agent import forecast_metric
from agents.anomaly_agent import run_anomaly_detection
from agents.chatbot_agent import answer_question
from agents.report_agent import build_markdown_report, markdown_to_pdf_bytes

from utils.helpers import (
    load_uploaded_file,
    correlation_heatmap,
    kpi_bar_chart,
    growth_line_chart,
    forecast_chart,
    anomaly_scatter,
)

st.set_page_config(page_title="InsightAI — AI Business Intelligence", layout="wide", page_icon="📊")


# ----------------------------- Sidebar ----------------------------------- #
with st.sidebar:
    st.title("📊 InsightAI")
    st.caption("Your virtual data analyst")
    st.markdown("---")
    uploaded_file = st.file_uploader("Upload a dataset", type=["csv", "tsv", "xlsx", "xls"])
    st.markdown("---")
    fill_strategy = st.selectbox(
        "Missing value strategy",
        options=["auto", "drop", "none"],
        help="'auto' fills sensibly by column type, 'drop' removes incomplete rows, 'none' leaves data untouched.",
    )
    forecast_periods = st.slider("Forecast horizon (periods)", min_value=2, max_value=24, value=6)
    st.markdown("---")
    st.caption(
        "💡 Copy `.env.example` to `.env` and add your `OPENAI_API_KEY` there "
        "to enable full LLM-powered chatbot answers. Without it, the chatbot "
        "still works using an offline rule-based analyzer."
    )
    if st.button("🔄 Reset session"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


st.title("InsightAI: AI-Powered Business Intelligence Platform")
st.markdown(
    "Upload sales, marketing, finance, HR, or operations data and let a team of specialized "
    "AI agents clean it, analyze it, forecast it, and explain it back to you in plain language."
)

if uploaded_file is None:
    st.info("👈 Upload a CSV or Excel file in the sidebar to get started. Don't have one handy? "
            "A sample dataset is included at `sample_data/sample_sales.csv` in this project.")
    st.stop()


# ----------------------------- Pipeline execution ----------------------------- #
@st.cache_data(show_spinner=False)
def load_and_clean(file_bytes, filename, strategy):
    import io
    class _F:
        name = filename
    f = io.BytesIO(file_bytes)
    f.name = filename
    raw_df = load_uploaded_file(f)
    return raw_df, clean_dataset(raw_df, fill_strategy=strategy)


file_bytes = uploaded_file.getvalue()
with st.spinner("🧹 Data Cleaning Agent is profiling and cleaning your dataset..."):
    raw_df, cleaning_result = load_and_clean(file_bytes, uploaded_file.name, fill_strategy)

df = cleaning_result["dataframe"]
cleaning_report = cleaning_result["report"]
col_types = cleaning_report["column_types"]

with st.spinner("🔍 EDA Agent is exploring your data..."):
    eda_results = run_eda(df, col_types)

with st.spinner("📈 KPI Agent is computing business metrics..."):
    kpi_results = compute_kpis(df, col_types)

with st.spinner("🚨 Anomaly Detection Agent is scanning for outliers..."):
    anomaly_results = run_anomaly_detection(df, eda_results["numeric_cols"])

forecast_results = None
if kpi_results["time_column"] and kpi_results["metric_columns"]:
    default_metric = kpi_results["metric_columns"][0]
else:
    default_metric = None


# ----------------------------- Tabs ----------------------------- #
tab_overview, tab_cleaning, tab_eda, tab_kpi, tab_forecast, tab_anomaly, tab_chat, tab_report = st.tabs(
    ["🏠 Overview", "🧹 Cleaning", "🔍 EDA", "📈 KPIs", "🔮 Forecast", "🚨 Anomalies", "💬 Chatbot", "📄 Report"]
)

with tab_overview:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows", eda_results["row_count"])
    c2.metric("Columns", eda_results["column_count"])
    c3.metric("Numeric Fields", len(eda_results["numeric_cols"]))
    c4.metric("Duplicates Removed", cleaning_report["duplicate_rows_removed"])
    st.subheader("Data Preview")
    st.dataframe(df.head(50), width='stretch')

with tab_cleaning:
    st.subheader("🧹 Data Cleaning Agent Report")
    colA, colB = st.columns(2)
    colA.metric("Original Shape", f"{cleaning_report['original_shape'][0]} x {cleaning_report['original_shape'][1]}")
    colB.metric("Final Shape", f"{cleaning_report['final_shape'][0]} x {cleaning_report['final_shape'][1]}")
    st.metric("Missing Values Resolved", f"{cleaning_report['missing_values_before']} → {cleaning_report['missing_values_after']}")
    st.markdown("**Actions taken:**")
    for action in cleaning_report["actions"]:
        st.write(f"- {action}")
    st.markdown("**Detected column types:**")
    st.json(col_types)

with tab_eda:
    st.subheader("🔍 Exploratory Data Analysis")
    if not eda_results["summary_stats"].empty:
        st.markdown("**Summary statistics (numeric columns)**")
        st.dataframe(eda_results["summary_stats"], width='stretch')
    if not eda_results["correlation"].empty:
        st.plotly_chart(correlation_heatmap(eda_results["correlation"]), width='stretch')
        if eda_results["strongest_correlations"]:
            st.markdown("**Strongest correlations:**")
            for item in eda_results["strongest_correlations"]:
                st.write(f"- {item['pair']}: `{item['correlation']}`")
    if eda_results["top_categories"]:
        st.markdown("**Top categories**")
        for col, vals in eda_results["top_categories"].items():
            st.write(f"**{col}**")
            st.bar_chart(pd.Series(vals))
    if eda_results["date_range"]:
        st.markdown("**Date ranges detected**")
        st.json(eda_results["date_range"])

with tab_kpi:
    st.subheader("📈 Key Performance Indicators")
    if kpi_results["kpis"]:
        cols = st.columns(min(4, len(kpi_results["kpis"])))
        for i, (metric, stats) in enumerate(kpi_results["kpis"].items()):
            with cols[i % len(cols)]:
                st.metric(f"Total {metric}", f"{stats['total']:,.0f}")
                st.caption(f"Avg: {stats['average']:,.2f} | Min: {stats['min']:,.2f} | Max: {stats['max']:,.2f}")
        st.plotly_chart(kpi_bar_chart(kpi_results["kpis"]), width='stretch')
    else:
        st.warning("No obvious numeric business metrics were detected in this dataset.")

    if kpi_results["growth"]:
        st.markdown("### Growth Over Time")
        for metric, g in kpi_results["growth"].items():
            growth_pct = g["growth_pct"]
            delta_str = f"{growth_pct:+.2f}%" if growth_pct is not None else None
            st.metric(f"{metric} Growth", f"{g['start_value']:,.1f} → {g['end_value']:,.1f}", delta=delta_str)
            st.plotly_chart(growth_line_chart(df, kpi_results["time_column"], metric), width='stretch')

with tab_forecast:
    st.subheader("🔮 Forecasting Agent")
    if kpi_results["time_column"] and kpi_results["metric_columns"]:
        metric_choice = st.selectbox("Metric to forecast", kpi_results["metric_columns"])
        forecast_results = forecast_metric(df, kpi_results["time_column"], metric_choice, periods=forecast_periods)
        if "error" in forecast_results:
            st.warning(forecast_results["error"])
        else:
            st.plotly_chart(forecast_chart(forecast_results), width='stretch')
            st.caption(f"Method: `{forecast_results['method']}` · Historical trend: **{forecast_results['historical_trend']}**")
            forecast_df = pd.DataFrame(
                {"Period": forecast_results["future_labels"], "Forecast": forecast_results["forecast_values"]}
            )
            st.dataframe(forecast_df, width='stretch')
    else:
        st.warning("Forecasting requires at least one date/time column and one numeric metric column.")

with tab_anomaly:
    st.subheader("🚨 Anomaly Detection Agent")
    uni = anomaly_results["univariate"]
    if uni:
        for col, info in uni.items():
            st.markdown(f"**{col}** — {info['count']} anomalies detected")
            st.plotly_chart(anomaly_scatter(df, col, info["indices"]), width='stretch')
    else:
        st.success("No significant univariate (z-score) anomalies detected.")

    multi = anomaly_results["multivariate"]
    st.markdown("**Multivariate anomaly detection (Isolation Forest)**")
    if multi.get("available"):
        st.write(f"{multi['count']} anomalous row(s) detected across numeric columns jointly.")
        st.dataframe(df.loc[multi["row_indices"]], width='stretch')
    else:
        st.info(multi.get("reason", "Not available."))

with tab_chat:
    st.subheader("💬 Ask InsightAI About Your Data")
    st.caption("e.g. 'What is the total revenue?', 'What is the average order value?', 'What is the trend in sales?'")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for role, msg in st.session_state.chat_history:
        with st.chat_message(role):
            st.markdown(msg)

    user_question = st.chat_input("Ask a question about your data...")
    if user_question:
        st.session_state.chat_history.append(("user", user_question))
        with st.chat_message("user"):
            st.markdown(user_question)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = answer_question(user_question, df, col_types)
            st.markdown(result["answer"])
            st.caption(f"mode: {result['mode']}")
        st.session_state.chat_history.append(("assistant", result["answer"]))

with tab_report:
    st.subheader("📄 AI-Generated Business Report")
    markdown_report = build_markdown_report(
        cleaning_report, eda_results, kpi_results, forecast_results, anomaly_results
    )
    st.markdown(markdown_report)

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "⬇️ Download Report (Markdown)",
            data=markdown_report,
            file_name="insightai_report.md",
            mime="text/markdown",
        )
    with col2:
        try:
            pdf_bytes = markdown_to_pdf_bytes(markdown_report)
            st.download_button(
                "⬇️ Download Report (PDF)",
                data=pdf_bytes,
                file_name="insightai_report.pdf",
                mime="application/pdf",
            )
        except Exception as e:
            st.warning(f"PDF export unavailable: {e}")

    st.markdown("---")
    st.download_button(
        "⬇️ Download Cleaned Dataset (CSV)",
        data=df.to_csv(index=False),
        file_name="cleaned_dataset.csv",
        mime="text/csv",
    )
