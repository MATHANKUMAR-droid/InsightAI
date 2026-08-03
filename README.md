# 📊 InsightAI — AI-Powered Business Intelligence & Automated Data Analytics Platform

InsightAI is a web-based, multi-agent business intelligence tool. Upload a CSV/Excel
dataset and a pipeline of specialized AI agents automatically cleans it, explores it,
computes KPIs, forecasts future performance, flags anomalies, answers natural-language
questions about it, and produces a downloadable business report — no analytics
background required.

## ✨ Features

| Agent | What it does |
|---|---|
| 🧹 **Data Cleaning Agent** | Standardizes column names, infers types (numeric/date/categorical), fills or drops missing values, removes duplicates |
| 🔍 **EDA Agent** | Summary statistics, correlation analysis, top categories, date range detection |
| 📈 **KPI Agent** | Auto-detects business metrics (revenue, sales, cost, profit, customers, etc.) and computes totals, averages, and period-over-period growth |
| 🔮 **Forecasting Agent** | Projects future values using Holt exponential smoothing (fallback: linear regression) |
| 🚨 **Anomaly Detection Agent** | Flags outliers with z-scores per column, plus multivariate Isolation Forest detection |
| 💬 **Chatbot Agent** | Ask questions about your data in plain English — optionally powered by ChatGPT (OpenAI), with an offline rule-based fallback that always works |
| 📄 **Report Agent** | Generates a full Markdown/PDF business report with strategic recommendations |

## 🗂 Project Structure

```
InsightAI/
├── app.py                      # Streamlit UI — orchestrates all agents
├── agents/
│   ├── data_cleaning_agent.py
│   ├── eda_agent.py
│   ├── kpi_agent.py
│   ├── forecasting_agent.py
│   ├── anomaly_agent.py
│   ├── chatbot_agent.py
│   └── report_agent.py
├── utils/
│   └── helpers.py               # file loading + chart builders
├── sample_data/
│   └── sample_sales.csv         # synthetic 2-year daily sales dataset to try immediately
├── .streamlit/config.toml       # theme
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

1. **Install Python 3.10+** if you don't already have it.

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **(Optional) Enable the full LLM chatbot**
   The chatbot works out of the box in offline mode. To get richer, fully
   conversational answers powered by ChatGPT, set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY="sk-..."      # Windows: set OPENAI_API_KEY=sk-...
   ```
   Get a key at https://platform.openai.com/api-keys

5. **Run the app**
   ```bash
   streamlit run app.py
   ```
   Your browser will open at `http://localhost:8501`.

6. **Try it immediately** with the included sample dataset:
   `sample_data/sample_sales.csv` — a synthetic 2-year daily sales dataset
   with revenue, cost, quantity, customers, region, and product columns
   (already includes some missing values, duplicates, and outliers so you
   can see every agent in action).

## 🧠 How It Works (Architecture)

```
Upload (CSV/Excel)
      │
      ▼
┌─────────────────────┐
│ Data Cleaning Agent  │  → standardized, typed, de-duplicated DataFrame
└─────────────────────┘
      │
      ▼
┌─────────────────────┐
│      EDA Agent        │  → stats, correlations, category breakdowns
└─────────────────────┘
      │
      ▼
┌─────────────────────┐
│      KPI Agent        │  → totals, averages, growth %
└─────────────────────┘
      │
      ├──────────────┐
      ▼              ▼
┌───────────┐  ┌───────────────┐
│ Forecast   │  │ Anomaly Agent  │
│  Agent     │  │                │
└───────────┘  └───────────────┘
      │              │
      └──────┬───────┘
             ▼
     ┌───────────────┐
     │  Report Agent   │  → Markdown + PDF business report
     └───────────────┘

     ┌───────────────┐
     │ Chatbot Agent   │  ← runs on-demand, any time, over the cleaned data
     └───────────────┘
```

Each agent is a self-contained Python module with a plain function interface
(e.g. `clean_dataset(df)`, `run_eda(df, col_types)`), so you can reuse them
outside of Streamlit — in a Jupyter notebook, a scheduled script, or a
different UI entirely.

## 🔧 Customization Ideas

- **Add more data sources**: extend `utils/helpers.py::load_uploaded_file` to
  pull from a SQL database or an API instead of just file uploads.
- **Swap the forecasting model**: `agents/forecasting_agent.py` is isolated —
  drop in Prophet, ARIMA, or an LSTM without touching the rest of the app.
- **Persist reports**: hook `agents/report_agent.py` output into email
  delivery or a scheduled job (e.g. `cron` + `streamlit` in headless mode)
  for automated weekly reports.
- **Multi-user / auth**: deploy behind Streamlit's built-in auth or a reverse
  proxy (e.g. with OAuth) if you need per-user datasets.

## 📦 Deployment

- **Streamlit Community Cloud**: push this folder to a GitHub repo and deploy
  directly at https://share.streamlit.io
- **Docker**: wrap with a simple Dockerfile (`FROM python:3.11-slim`, copy
  files, `pip install -r requirements.txt`, `CMD ["streamlit", "run", "app.py"]`)
- **Any VM/cloud instance**: `pip install -r requirements.txt && streamlit run app.py --server.port 80`

## ⚠️ Notes & Limitations

- The chatbot's offline mode uses keyword/column matching, not a full LLM — it
  covers common questions (totals, averages, min/max, trend) reliably but
  won't handle arbitrarily complex multi-step questions unless
  `OPENAI_API_KEY` is configured.
- Forecasting is a statistical trend projection (Holt exponential smoothing /
  linear regression), not a guarantee of future performance — treat it as a
  planning aid, not a certainty.
- Designed for datasets that fit comfortably in memory (typical BI use case:
  up to a few hundred thousand rows works fine on a laptop).

## 📄 License

Free to use, modify, and extend for personal, academic, or commercial projects.
