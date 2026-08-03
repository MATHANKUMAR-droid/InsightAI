"""
Report Generation Agent
------------------------
Assembles the outputs of every other agent into a single, readable
Markdown business report, and can render that Markdown into a PDF
for download using reportlab (no external system dependencies like
wkhtmltopdf required).
"""

from __future__ import annotations

import io
import datetime
import pandas as pd


def build_markdown_report(
    cleaning_report: dict,
    eda_results: dict,
    kpi_results: dict,
    forecast_results: dict | None,
    anomaly_results: dict,
) -> str:
    lines = []
    lines.append("# InsightAI Business Intelligence Report")
    lines.append(f"_Generated on {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}_\n")

    lines.append("## 1. Data Overview & Cleaning")
    lines.append(f"- Original shape: {cleaning_report['original_shape']}")
    lines.append(f"- Final shape after cleaning: {cleaning_report['final_shape']}")
    lines.append(f"- Duplicate rows removed: {cleaning_report['duplicate_rows_removed']}")
    lines.append(f"- Missing values before cleaning: {cleaning_report['missing_values_before']}")
    lines.append(f"- Missing values after cleaning: {cleaning_report['missing_values_after']}")
    lines.append("- Actions taken:")
    for action in cleaning_report["actions"]:
        lines.append(f"  - {action}")
    lines.append("")

    lines.append("## 2. Exploratory Data Analysis")
    lines.append(f"- Rows analyzed: {eda_results['row_count']}, Columns: {eda_results['column_count']}")
    lines.append(f"- Numeric columns: {', '.join(eda_results['numeric_cols']) or 'None'}")
    lines.append(f"- Categorical columns: {', '.join(eda_results['categorical_cols']) or 'None'}")
    lines.append(f"- Date columns: {', '.join(eda_results['datetime_cols']) or 'None'}")
    if eda_results["strongest_correlations"]:
        lines.append("- Strongest correlations found:")
        for item in eda_results["strongest_correlations"]:
            lines.append(f"  - {item['pair']}: {item['correlation']}")
    lines.append("")

    lines.append("## 3. Key Performance Indicators")
    for metric, stats in kpi_results["kpis"].items():
        lines.append(f"**{metric}**")
        lines.append(
            f"- Total: {stats['total']:,.2f} | Average: {stats['average']:,.2f} | "
            f"Median: {stats['median']:,.2f} | Min: {stats['min']:,.2f} | Max: {stats['max']:,.2f}"
        )
    if kpi_results["growth"]:
        lines.append("\n**Growth Analysis**")
        for metric, g in kpi_results["growth"].items():
            growth_str = f"{g['growth_pct']}%" if g["growth_pct"] is not None else "N/A"
            lines.append(
                f"- {metric}: {g['start_value']:,.2f} ({g['period_start']}) → "
                f"{g['end_value']:,.2f} ({g['period_end']}), growth = {growth_str}"
            )
    lines.append("")

    lines.append("## 4. Forecast")
    if forecast_results and "error" not in forecast_results:
        lines.append(f"- Metric forecasted: {forecast_results['metric_col']}")
        lines.append(f"- Method used: {forecast_results['method']}")
        lines.append(f"- Historical trend: {forecast_results['historical_trend']}")
        lines.append("- Forecasted values:")
        for label, val in zip(forecast_results["future_labels"], forecast_results["forecast_values"]):
            lines.append(f"  - {label}: {val:,.2f}")
    else:
        reason = forecast_results.get("error") if forecast_results else "No time-series metric available."
        lines.append(f"- Forecast not generated: {reason}")
    lines.append("")

    lines.append("## 5. Anomaly Detection")
    uni = anomaly_results.get("univariate", {})
    if uni:
        for col, info in uni.items():
            lines.append(f"- {col}: {info['count']} anomalous value(s) detected (z-score method).")
    else:
        lines.append("- No significant univariate anomalies detected.")
    multi = anomaly_results.get("multivariate", {})
    if multi.get("available"):
        lines.append(f"- Multivariate (Isolation Forest): {multi['count']} anomalous row(s) detected.")
    else:
        lines.append(f"- Multivariate detection skipped: {multi.get('reason', 'N/A')}")
    lines.append("")

    lines.append("## 6. Strategic Recommendations")
    recs = generate_recommendations(kpi_results, forecast_results, anomaly_results, eda_results)
    for r in recs:
        lines.append(f"- {r}")

    return "\n".join(lines)


def generate_recommendations(kpi_results, forecast_results, anomaly_results, eda_results) -> list[str]:
    recs = []

    for metric, g in kpi_results.get("growth", {}).items():
        pct = g.get("growth_pct")
        if pct is None:
            continue
        if pct < 0:
            recs.append(
                f"**{metric}** declined by {abs(pct):.1f}% over the observed period — "
                f"investigate root causes (seasonality, churn, pricing, market conditions) and consider corrective action."
            )
        elif pct > 15:
            recs.append(
                f"**{metric}** grew strongly by {pct:.1f}% — consider doubling down on whatever is driving this "
                f"(campaign, channel, product line) while the trend is favorable."
            )

    if forecast_results and "error" not in forecast_results:
        trend = forecast_results["historical_trend"]
        metric = forecast_results["metric_col"]
        if trend == "decreasing":
            recs.append(f"Forecast shows a continued downward trend in **{metric}** — proactive planning is advised to offset this before it compounds.")
        elif trend == "increasing":
            recs.append(f"Forecast shows continued growth in **{metric}** — ensure operations/inventory/staffing can scale to meet expected demand.")

    uni = anomaly_results.get("univariate", {})
    if uni:
        cols = ", ".join(uni.keys())
        recs.append(f"Unusual data points were detected in: {cols}. Review these records for data entry errors or genuine one-off business events.")

    if eda_results.get("strongest_correlations"):
        top = eda_results["strongest_correlations"][0]
        recs.append(f"Strong relationship found between **{top['pair']}** (correlation = {top['correlation']}) — this may be useful for driver-based planning.")

    if not recs:
        recs.append("No major red flags detected. Continue monitoring KPIs on a regular cadence to catch emerging trends early.")

    return recs


def markdown_to_pdf_bytes(markdown_text: str) -> bytes:
    """Render a simple, readable PDF from the markdown report using reportlab."""
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.enums import TA_LEFT

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="H1Custom", fontSize=18, spaceAfter=14, leading=22))
    styles.add(ParagraphStyle(name="H2Custom", fontSize=14, spaceAfter=10, spaceBefore=12, leading=18))
    styles.add(ParagraphStyle(name="BodyCustom", fontSize=10, leading=14, alignment=TA_LEFT))

    story = []
    for raw_line in markdown_text.split("\n"):
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 6))
            continue
        text = line.replace("**", "<b>", 1)
        if "**" in text:
            text = text.replace("**", "</b>", 1)
        text = text.replace("**", "")

        if line.startswith("# "):
            story.append(Paragraph(line[2:], styles["H1Custom"]))
        elif line.startswith("## "):
            story.append(Paragraph(line[3:], styles["H2Custom"]))
        elif line.startswith("- "):
            story.append(Paragraph(f"&bull; {text[2:]}", styles["BodyCustom"]))
        else:
            story.append(Paragraph(text, styles["BodyCustom"]))

    doc.build(story)
    return buffer.getvalue()
