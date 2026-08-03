"""
Chatbot Agent
-------------
Lets the user ask natural-language questions about their uploaded data.

Two modes are supported:

1. LLM mode (recommended): if an OPENAI_API_KEY environment variable
   is set, the agent sends a compact statistical summary of the dataset
   (never the raw rows, to keep things fast and privacy-friendly) plus
   the user's question to OpenAI's ChatGPT (gpt-4o-mini by default) and
   returns a natural-language answer.

2. Offline / rule-based fallback mode: if no API key is configured, the
   agent parses simple patterns (total/average/max/min/trend/count of a
   column, optionally grouped by a category) directly with pandas so the
   platform is still fully usable with zero external dependencies.
"""

from __future__ import annotations

import os
import re
import json
import pandas as pd


def _build_data_context(df: pd.DataFrame, col_types: dict, max_cols: int = 25) -> str:
    lines = [f"Dataset shape: {df.shape[0]} rows x {df.shape[1]} columns."]
    lines.append("Columns and types:")
    for col, ctype in list(col_types.items())[:max_cols]:
        lines.append(f"  - {col} ({ctype})")

    numeric_cols = [c for c, t in col_types.items() if t == "numeric"]
    if numeric_cols:
        desc = df[numeric_cols].describe().round(2)
        lines.append("\nNumeric summary:")
        lines.append(desc.to_string())

    cat_cols = [c for c, t in col_types.items() if t == "categorical"]
    if cat_cols:
        lines.append("\nTop categories:")
        for col in cat_cols[:5]:
            top = df[col].value_counts().head(3).to_dict()
            lines.append(f"  - {col}: {top}")

    return "\n".join(lines)


def _call_openai(question: str, context: str) -> str | None:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        system = (
            "You are InsightAI's virtual data analyst. You are given a statistical "
            "summary (not raw rows) of a business dataset. Answer the user's question "
            "clearly and concisely, referencing concrete numbers from the summary where "
            "possible. If the summary doesn't contain enough information to answer "
            "precisely, say so and suggest what additional data or column would help."
        )
        response = client.chat.completions.create(
            model=model,
            max_tokens=600,
            messages=[
                {"role": "system", "content": system},
                {
                    "role": "user",
                    "content": f"Data summary:\n{context}\n\nQuestion: {question}",
                },
            ],
        )
        answer = response.choices[0].message.content
        return answer.strip() if answer else None
    except Exception as e:
        return f"(LLM call failed, falling back to offline mode: {e})"


def _match_column(question: str, columns: list[str]) -> str | None:
    q = question.lower()
    # exact / substring match first, longest column name wins to avoid partial clashes
    candidates = [c for c in columns if c.lower() in q]
    if candidates:
        return max(candidates, key=len)
    return None


def _offline_answer(question: str, df: pd.DataFrame, col_types: dict) -> str:
    q = question.lower().strip()
    numeric_cols = [c for c, t in col_types.items() if t == "numeric"]
    all_cols = list(df.columns)

    col = _match_column(question, all_cols)

    if re.search(r"\brows?\b|\bhow many records\b|\bcount\b", q) and not col:
        return f"The dataset has **{len(df)} rows** and **{df.shape[1]} columns**."

    if col and col in numeric_cols:
        series = df[col].dropna()
        if re.search(r"\btotal\b|\bsum\b", q):
            return f"The total of **{col}** is **{series.sum():,.2f}**."
        if re.search(r"\baverage\b|\bmean\b", q):
            return f"The average **{col}** is **{series.mean():,.2f}**."
        if re.search(r"\bmax(imum)?\b|\bhighest\b", q):
            return f"The maximum **{col}** is **{series.max():,.2f}**."
        if re.search(r"\bmin(imum)?\b|\blowest\b", q):
            return f"The minimum **{col}** is **{series.min():,.2f}**."
        if re.search(r"\bmedian\b", q):
            return f"The median **{col}** is **{series.median():,.2f}**."
        if re.search(r"\btrend\b|\bgrowth\b|\bchange\b", q):
            if len(series) >= 2:
                pct = (series.iloc[-1] - series.iloc[0]) / abs(series.iloc[0]) * 100 if series.iloc[0] != 0 else None
                direction = "increased" if series.iloc[-1] > series.iloc[0] else "decreased"
                pct_str = f" ({pct:.1f}%)" if pct is not None else ""
                return f"**{col}** has {direction} from {series.iloc[0]:,.2f} to {series.iloc[-1]:,.2f}{pct_str} across the dataset."
        # default: give a quick stat block
        return (
            f"Quick stats for **{col}**: total = {series.sum():,.2f}, "
            f"average = {series.mean():,.2f}, min = {series.min():,.2f}, max = {series.max():,.2f}."
        )

    if col and col not in numeric_cols:
        vc = df[col].value_counts().head(5)
        top_str = ", ".join(f"{k} ({v})" for k, v in vc.items())
        return f"Top values in **{col}**: {top_str}."

    return (
        "I couldn't confidently match your question to a specific column. "
        "Try mentioning a column name directly, e.g. 'What is the total revenue?' "
        "or 'What is the average order value?'. "
        f"Available columns: {', '.join(all_cols[:15])}{'...' if len(all_cols) > 15 else ''}."
    )


def answer_question(question: str, df: pd.DataFrame, col_types: dict) -> dict:
    context = _build_data_context(df, col_types)
    llm_answer = _call_openai(question, context)
    if llm_answer:
        return {"answer": llm_answer, "mode": "llm"}
    return {"answer": _offline_answer(question, df, col_types), "mode": "offline"}
