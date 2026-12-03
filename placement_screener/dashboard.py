"""
dashboard.py
------------
Analytics/dashboard layer for the Placement Eligibility Screener.

Kept separate from app.py so the "what to render" (Streamlit calls) stays
readable and the "how to compute it" (aggregation logic below) is testable
without spinning up Streamlit. Each function takes plain data (a list of
EligibilityResult, or the run history) and returns either a pandas
DataFrame or a plotly Figure -- app.py just calls these and st.plotly_chart()s
the result.
"""

from __future__ import annotations

from datetime import datetime
from typing import TypedDict

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from models import EligibilityResult

BRAND_COLORS = {"Eligible": "#16a765", "Not Eligible": "#fb4c2f"}


class ScreeningRun(TypedDict):
    """One completed screening run, kept in session history for trend charts."""

    company: str
    timestamp: str
    results: list[EligibilityResult]


def make_run(company: str, results: list[EligibilityResult]) -> ScreeningRun:
    return {
        "company": company,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "results": results,
    }


# ---------------------------------------------------------------------------
# Single-run analytics
# ---------------------------------------------------------------------------
def kpis(results: list[EligibilityResult]) -> dict[str, float | int]:
    total = len(results)
    eligible = sum(1 for r in results if r.eligible)
    rejected = total - eligible
    rate = round((eligible / total) * 100, 1) if total else 0.0
    avg_cgpa = round(sum(r.student.cgpa for r in results) / total, 2) if total else 0.0
    return {
        "total": total,
        "eligible": eligible,
        "rejected": rejected,
        "eligibility_rate": rate,
        "avg_cgpa": avg_cgpa,
    }


def eligibility_pie(results: list[EligibilityResult]) -> go.Figure:
    k = kpis(results)
    fig = go.Figure(
        data=[
            go.Pie(
                labels=["Eligible", "Not Eligible"],
                values=[k["eligible"], k["rejected"]],
                hole=0.55,
                marker=dict(colors=[BRAND_COLORS["Eligible"], BRAND_COLORS["Not Eligible"]]),
                textinfo="label+percent",
            )
        ]
    )
    fig.update_layout(
        showlegend=False,
        margin=dict(t=10, b=10, l=10, r=10),
        height=300,
    )
    return fig


def cgpa_distribution(results: list[EligibilityResult]) -> go.Figure:
    df = pd.DataFrame(
        {
            "CGPA": [r.student.cgpa for r in results],
            "Status": ["Eligible" if r.eligible else "Not Eligible" for r in results],
        }
    )
    fig = px.histogram(
        df,
        x="CGPA",
        color="Status",
        nbins=10,
        color_discrete_map=BRAND_COLORS,
        barmode="overlay",
        opacity=0.75,
    )
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=300, legend_title=None)
    return fig


def rejection_reasons_chart(results: list[EligibilityResult]) -> go.Figure | None:
    counts: dict[str, int] = {}
    for r in results:
        for check in r.checks:
            if not check.passed:
                counts[check.rule_name] = counts.get(check.rule_name, 0) + 1
    if not counts:
        return None
    df = pd.DataFrame(
        {"Rule": list(counts.keys()), "Rejections": list(counts.values())}
    ).sort_values("Rejections", ascending=True)
    fig = px.bar(df, x="Rejections", y="Rule", orientation="h", color_discrete_sequence=["#fb4c2f"])
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=300)
    return fig


def branch_breakdown(results: list[EligibilityResult]) -> pd.DataFrame:
    rows = [
        {"Branch": r.student.branch.value, "Eligible": r.eligible} for r in results
    ]
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    summary = df.groupby("Branch")["Eligible"].agg(Total="count", Eligible="sum").reset_index()
    summary["Not Eligible"] = summary["Total"] - summary["Eligible"]
    summary["Pass Rate %"] = (summary["Eligible"] / summary["Total"] * 100).round(1)
    return summary.sort_values("Pass Rate %", ascending=False)


def branch_pass_rate_chart(branch_df: pd.DataFrame) -> go.Figure | None:
    if branch_df.empty:
        return None
    fig = px.bar(
        branch_df,
        x="Branch",
        y="Pass Rate %",
        color="Pass Rate %",
        color_continuous_scale=["#fb4c2f", "#fad165", "#16a765"],
        range_color=[0, 100],
        text="Pass Rate %",
    )
    fig.update_traces(texttemplate="%{text}%", textposition="outside")
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=320, coloraxis_showscale=False)
    return fig


def backlog_distribution(results: list[EligibilityResult]) -> go.Figure:
    df = pd.DataFrame(
        {
            "Backlogs": [r.student.active_backlogs for r in results],
            "Status": ["Eligible" if r.eligible else "Not Eligible" for r in results],
        }
    )
    fig = px.histogram(
        df,
        x="Backlogs",
        color="Status",
        color_discrete_map=BRAND_COLORS,
        barmode="stack",
    )
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=300, legend_title=None)
    return fig


# ---------------------------------------------------------------------------
# Cross-run (history) analytics — compares multiple company drives
# ---------------------------------------------------------------------------
def history_summary(history: list[ScreeningRun]) -> pd.DataFrame:
    rows = []
    for run in history:
        k = kpis(run["results"])
        rows.append(
            {
                "Company": run["company"],
                "Screened at": run["timestamp"],
                "Total": k["total"],
                "Eligible": k["eligible"],
                "Not Eligible": k["rejected"],
                "Eligibility Rate %": k["eligibility_rate"],
            }
        )
    return pd.DataFrame(rows)


def history_comparison_chart(history: list[ScreeningRun]) -> go.Figure | None:
    if len(history) < 2:
        return None
    df = history_summary(history)
    fig = px.bar(
        df,
        x="Company",
        y="Eligibility Rate %",
        color="Eligibility Rate %",
        color_continuous_scale=["#fb4c2f", "#fad165", "#16a765"],
        range_color=[0, 100],
        text="Eligibility Rate %",
    )
    fig.update_traces(texttemplate="%{text}%", textposition="outside")
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=320, coloraxis_showscale=False)
    return fig
