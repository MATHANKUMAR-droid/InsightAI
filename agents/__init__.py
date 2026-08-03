"""InsightAI multi-agent package.

Each module in this package represents one autonomous "agent" in the
pipeline. app.py orchestrates them in sequence:

  data_cleaning_agent -> eda_agent -> kpi_agent -> forecasting_agent
      -> anomaly_agent -> chatbot_agent -> report_agent
"""
