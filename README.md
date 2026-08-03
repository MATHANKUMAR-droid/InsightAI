# 📊 InsightAI — AI-Powered Business Intelligence & Automated Data Analytics Platform

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Active-success.svg)

### 🚀 Transform Raw Business Data into Actionable Insights Using AI

*An intelligent multi-agent analytics platform that automatically cleans data, discovers insights, forecasts trends, detects anomalies, answers natural language questions, and generates executive business reports.*

</div>

---

# 📑 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Project Structure](#-project-structure)
- [Technology Stack](#-technology-stack)
- [Installation](#-installation)
- [Running the Application](#-running-the-application)
- [How It Works](#-how-it-works)
- [AI Agents](#-ai-agents)
- [Sample Dataset](#-sample-dataset)
- [Screenshots](#-screenshots)
- [Customization](#-customization)
- [Deployment](#-deployment)
- [Limitations](#-limitations)
- [Future Enhancements](#-future-enhancements)
- [Contributing](#-contributing)
- [License](#-license)

---

# 📖 Overview

**InsightAI** is a modern **AI-powered Business Intelligence platform** built using **Python** and **Streamlit**.

Instead of requiring users to manually clean data, calculate KPIs, build dashboards, and create reports, InsightAI automates the entire analytics workflow through a collection of specialized AI agents.

Simply upload a **CSV** or **Excel** file and let InsightAI:

- 🧹 Clean the data
- 📊 Perform Exploratory Data Analysis
- 📈 Calculate important KPIs
- 🔮 Forecast future trends
- 🚨 Detect anomalies
- 💬 Answer business questions
- 📄 Generate executive reports

No prior experience in data analytics is required.

---

# ✨ Key Features

## 🧹 Data Cleaning Agent

Automatically prepares raw datasets by:

- Standardizing column names
- Detecting data types
- Handling missing values
- Removing duplicates
- Cleaning inconsistent values
- Preparing data for analysis

---

## 🔍 Exploratory Data Analysis (EDA)

Automatically generates:

- Summary statistics
- Data distributions
- Correlation matrix
- Category analysis
- Missing value analysis
- Date range detection
- Numeric insights

---

## 📈 KPI Analysis Agent

Automatically identifies business metrics such as:

- Revenue
- Sales
- Cost
- Profit
- Customers
- Quantity
- Orders

Calculates:

- Total
- Average
- Maximum
- Minimum
- Growth Rate
- Period-over-period comparison

---

## 🔮 Forecasting Agent

Predicts future business performance using:

- Holt Exponential Smoothing
- Linear Regression (Fallback)

Forecasts:

- Revenue
- Sales
- Profit
- Quantity
- Any detected numeric business metric

---

## 🚨 Anomaly Detection Agent

Detects unusual records using:

- Z-Score Detection
- Isolation Forest

Finds:

- Revenue spikes
- Sales drops
- Fraud-like behavior
- Extreme outliers
- Suspicious observations

---

## 💬 AI Chatbot Agent

Ask questions in plain English like:

```
What was the total revenue?
```

```
Which region generated the highest sales?
```

```
Show customer growth.
```

```
What are the top performing products?
```

Supports:

- Offline intelligent rule-based mode
- OpenAI ChatGPT integration
- Dataset-aware responses

---

## 📄 Report Generation Agent

Automatically creates professional business reports containing:

- Executive Summary
- Dataset Overview
- KPI Analysis
- Charts
- Forecast
- Anomalies
- Strategic Recommendations

Export as:

- Markdown
- PDF

---

# 🏗 System Architecture

```
                 Upload CSV / Excel
                        │
                        ▼
        ┌──────────────────────────────┐
        │   Data Cleaning Agent        │
        └──────────────────────────────┘
                        │
                        ▼
        ┌──────────────────────────────┐
        │      EDA Analysis Agent      │
        └──────────────────────────────┘
                        │
                        ▼
        ┌──────────────────────────────┐
        │        KPI Agent             │
        └──────────────────────────────┘
                │                 │
                ▼                 ▼
      ┌────────────────┐   ┌─────────────────┐
      │ Forecast Agent │   │ Anomaly Agent   │
      └────────────────┘   └─────────────────┘
                │                 │
                └─────────┬───────┘
                          ▼
               ┌─────────────────────┐
               │    Report Agent     │
               └─────────────────────┘

                          ▲
                          │
               ┌─────────────────────┐
               │    Chatbot Agent    │
               └─────────────────────┘
```

---

# 📁 Project Structure

```
InsightAI/
│
├── app.py
│
├── agents/
│   ├── data_cleaning_agent.py
│   ├── eda_agent.py
│   ├── kpi_agent.py
│   ├── forecasting_agent.py
│   ├── anomaly_agent.py
│   ├── chatbot_agent.py
│   └── report_agent.py
│
├── utils/
│   └── helpers.py
│
├── sample_data/
│   └── sample_sales.csv
│
├── .streamlit/
│   └── config.toml
│
├── requirements.txt
│
└── README.md
```

---

# 💻 Technology Stack

### Frontend

- Streamlit

### Backend

- Python

### Data Processing

- Pandas
- NumPy

### Visualization

- Plotly
- Matplotlib

### Machine Learning

- Scikit-Learn
- Statsmodels

### Forecasting

- Holt Exponential Smoothing
- Linear Regression

### AI

- OpenAI API (Optional)
- Rule-Based NLP

### Report Generation

- Markdown
- PDF

---

# ⚙ Installation

## 1. Clone Repository

```bash
git clone https://github.com/yourusername/InsightAI.git

cd InsightAI
```

---

## 2. Create Virtual Environment

Windows

```bash
python -m venv venv

venv\Scripts\activate
```

Linux / Mac

```bash
python3 -m venv venv

source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Optional (Enable ChatGPT)

Set your OpenAI API Key

Windows

```bash
set OPENAI_API_KEY=sk-xxxxxxxx
```

Linux / Mac

```bash
export OPENAI_API_KEY=sk-xxxxxxxx
```

---

## 5. Run Application

```bash
streamlit run app.py
```

Application launches at

```
http://localhost:8501
```

---

# 🚀 How It Works

### Step 1

Upload a CSV or Excel dataset.

↓

### Step 2

The Data Cleaning Agent automatically prepares the dataset.

↓

### Step 3

EDA Agent discovers patterns and statistics.

↓

### Step 4

KPI Agent calculates business metrics.

↓

### Step 5

Forecasting Agent predicts future trends.

↓

### Step 6

Anomaly Agent identifies suspicious records.

↓

### Step 7

Ask questions using natural language.

↓

### Step 8

Generate downloadable business reports.

---

# 🤖 AI Agents

| Agent | Responsibility |
|---------|---------------|
| 🧹 Data Cleaning | Cleans and standardizes datasets |
| 🔍 EDA | Statistical analysis and visualization |
| 📈 KPI | Business metric computation |
| 🔮 Forecast | Future trend prediction |
| 🚨 Anomaly | Detect unusual observations |
| 💬 Chatbot | Natural language analytics |
| 📄 Report | Executive report generation |

---

# 📂 Sample Dataset

A ready-to-use sample dataset is included.

```
sample_data/sample_sales.csv
```

Contains:

- Revenue
- Sales
- Cost
- Customers
- Region
- Product
- Quantity
- Missing values
- Duplicates
- Outliers

Perfect for testing every AI agent.

---

# 📷 Screenshots

Replace these placeholders after taking screenshots.

```
Home Dashboard

Analytics Dashboard

Forecasting

Chatbot

Generated Report
```

---

# 🔧 Customization

The modular architecture allows easy extension.

Examples:

### Add SQL Support

Extend

```
utils/helpers.py
```

to read from:

- MySQL
- PostgreSQL
- SQL Server

---

### Replace Forecasting Model

Swap:

- Prophet
- ARIMA
- LSTM
- XGBoost

without modifying the rest of the application.

---

### Add Authentication

Integrate:

- OAuth
- Google Login
- Microsoft Login

---

### Scheduled Reports

Automatically email weekly reports using:

- Cron Jobs
- Streamlit Cloud
- GitHub Actions

---

# ☁ Deployment

## Streamlit Cloud

Push repository to GitHub.

Deploy directly using Streamlit Community Cloud.

---

## Docker

Example

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY . .

RUN pip install -r requirements.txt

CMD ["streamlit","run","app.py"]
```

---

## Cloud VM

```bash
pip install -r requirements.txt

streamlit run app.py --server.port 80
```

---

# ⚠ Limitations

- Offline chatbot uses rule-based NLP.
- Large datasets require sufficient RAM.
- Forecasts are statistical projections.
- Complex reasoning requires an OpenAI API key.

---

# 🚀 Future Enhancements

- Multi-agent collaboration using CrewAI
- Auto dashboard generation
- SQL database connectivity
- Power BI export
- Tableau export
- Google Sheets integration
- Role-based authentication
- Auto insights narration
- Voice-enabled analytics
- Real-time streaming analytics
- Predictive KPI monitoring
- Email scheduling
- Interactive dashboards
- LLM-powered recommendations
- Multi-language chatbot support

---

# 🤝 Contributing

Contributions are welcome!

1. Fork the repository

2. Create a new feature branch

```bash
git checkout -b feature/NewFeature
```

3. Commit your changes

```bash
git commit -m "Added new feature"
```

4. Push

```bash
git push origin feature/NewFeature
```

5. Open a Pull Request

---

# 📜 License

This project is released under the **MIT License**.

You are free to:

- Use
- Modify
- Extend
- Distribute

for personal, academic, or commercial purposes.

---

<div align="center">

## ⭐ If you found this project useful, please consider giving it a Star!

**Made with ❤️ using Python, Streamlit, Machine Learning, and Artificial Intelligence**

</div>
