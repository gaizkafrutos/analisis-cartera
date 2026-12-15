"""The analysis and its charts, kept between reruns.

Streamlit runs the whole script again on every click. Two places keep what is already done:
- the example portfolios (public, the same for everyone): st.cache_resource, shared by sessions;
- the user's own portfolio: only the latest one and only in their session (CLAUDE.md,
  "Privacidad"). It must never reach a shared cache.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date

import plotly.graph_objects as go
import streamlit as st

from app.session import MODE_EXAMPLE
from radiografia import service
from radiografia.domain.portfolio import Portfolio
from radiografia.reload import loaded_stamp
from radiografia.reporting import texts

CHART_CONFIG = {"displayModeBar": False, "staticPlot": False}


@dataclass
class Analysis:
    report: service.AnalysisReport
    charts: dict[str, tuple[go.Figure, str]] = field(default_factory=dict)
    """Figures already built from this report, each with its text alternative."""


@st.cache_resource(max_entries=12, show_spinner=False)
def example_analysis(
    example: str, dataset: str, stamp: float | None, snapshot_id: int, today: date
) -> Analysis:
    """Shared between sessions: it takes the example's key, never a portfolio. `stamp`,
    `snapshot_id` and `today` are only part of the key: new code, new data or a new day (the age
    of the data is shown) mean a new analysis."""
    data = service.DATASETS[dataset]
    csv = service.example_portfolio_csv(example, data)
    portfolio = service.read_portfolio_csv(csv, service.get_universe(data)).portfolio
    return Analysis(service.analyze(portfolio, source=data, today=today))


def analysis_of(portfolio: Portfolio, data: service.Dataset, uploaded=None) -> Analysis:
    """The analysis of this portfolio, computed only if something it depends on has changed."""
    snapshot = uploaded.snapshot if uploaded is not None else service.get_snapshot(data)
    stamp, today = loaded_stamp(), date.today()
    if uploaded is None and st.session_state["mode"] == MODE_EXAMPLE:
        title = st.session_state["example"]
        example = next(e.key for e in service.examples(data) if e.title == title)
        return example_analysis(example, data.key.value, stamp, id(snapshot), today)
    key = (portfolio, data.key, stamp, id(snapshot), today)
    kept = st.session_state.get("own_analysis")
    if kept is None or kept["key"] != key:
        with st.spinner(texts.ANALYSING):
            report = service.analyze(portfolio, snapshot=snapshot, source=data, today=today)
        # `snapshot` is kept too: while it is alive no other object can have its id
        kept = {"key": key, "snapshot": snapshot, "analysis": Analysis(report)}
        st.session_state["own_analysis"] = kept
    return kept["analysis"]


def draw(analysis: Analysis, key: str, build: Callable[[], tuple[go.Figure, str]]) -> None:
    if key not in analysis.charts:
        analysis.charts[key] = build()
    figure, alt = analysis.charts[key]
    st.plotly_chart(figure, config=CHART_CONFIG, width="stretch", key=key, alt=alt)
