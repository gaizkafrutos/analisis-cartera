"""3. En detalle, Exposición: country, sector and currency next to the world market."""

from __future__ import annotations

import html
from collections.abc import Callable
from functools import partial

import streamlit as st

from app.analysis_cache import Analysis, draw
from app.blocks import coverage_note, explain, not_available
from app.charts import bar_figure
from app.theme import PORTFOLIO_LABEL, REFERENCE_LABEL
from radiografia import service
from radiografia.domain.metrics import BreakdownResult
from radiografia.reporting import texts
from radiografia.reporting.formatting import (
    format_date,
    format_number,
    format_percent,
    short_fund_name,
)
from radiografia.reporting.presentation import (
    country_name,
    currency_name,
    sector_name,
    versus_rows,
)


def show_exposure(analysis: Analysis) -> None:
    report = analysis.report
    lt, ref = report.lookthrough, report.reference
    twin_sources(report)
    with st.container(key="pair_country"):
        left, right = st.columns(2, gap="large")
    with left:
        versus(report)
        uncovered_funds(report)
    with right if ref else left:  # nothing to compare with: do not leave a gap on the left
        show_breakdown(analysis, lt.geography, ref.geography if ref else None, country_name)
    with st.container(key="pair_sector"):
        left, right = st.columns(2, gap="large")
    with left:
        show_breakdown(analysis, lt.sector, ref.sector if ref else None, sector_name)
    with right:
        show_breakdown(analysis, lt.currency, ref.currency if ref else None, currency_name)


def uncovered_funds(report: service.AnalysisReport) -> None:
    lt = report.lookthrough
    if lt.uncovered:
        st.markdown("**No desglosado por empresa, país ni sector**")
        st.markdown(
            "\n".join(
                f"- {short_fund_name(u.label)} ({format_percent(u.weight, 0)}): "
                f"{texts.UNCOVERED_TEXTS[u.reason]}"
                for u in lt.uncovered
            )
        )


def show_breakdown(
    analysis: Analysis,
    breakdown: BreakdownResult,
    reference: BreakdownResult | None,
    name: Callable[[str], str],
) -> None:
    text = texts.METRIC_TEXTS[breakdown.key]
    st.subheader(text.title)
    st.caption(text.one_liner)
    if not_available(breakdown):
        return
    coverage_note(breakdown)
    draw(
        analysis,
        f"chart_{breakdown.key}",
        partial(bar_figure, breakdown, reference, name, title=text.title),
    )
    mark = texts.DATASET_TEXTS[analysis.report.dataset].reference_mark
    explain([breakdown], mark if reference else None)


def twin_sources(report: service.AnalysisReport) -> None:
    """Public dataset: which US ETF lends its SEC holdings to each of the user's ETFs."""
    proxies = report.lookthrough.proxies
    if not proxies:
        return
    with st.expander(texts.TWINS_TITLE, icon=":material/compare_arrows:", expanded=True):
        for proxy in proxies:
            match = texts.TWIN_EXACT if proxy.exact_index else texts.TWIN_SIMILAR
            line = (
                f"**{short_fund_name(proxy.fund_name)}** ({proxy.ucits_index}) → "
                f"{proxy.us_name} ({proxy.us_ticker}, {proxy.us_index}): {match}. "
                f"Datos de la SEC a {format_date(proxy.holdings_as_of)}."
            )
            if proxy.note:
                line += f" {proxy.note}"
            st.markdown(f"- {line}")


def versus(report: service.AnalysisReport) -> None:
    """Key figures of the portfolio next to the world equity market's, already computed."""
    rows = versus_rows(report.lookthrough, report.reference)
    if not rows:
        return

    def show(key: str, value: float | None) -> str:
        if value is None:
            return "—"
        return format_number(value, 0) if key == "effective" else format_percent(value, 0)

    body = "".join(
        f"<tr><th scope='row'>{html.escape(texts.VERSUS_ROWS[key])}</th>"
        f"<td class='mine'>{show(key, mine)}</td><td class='world'>{show(key, world)}</td></tr>"
        for key, mine, world in rows
    )
    st.html(
        f"""<table class="versus" aria-label="{html.escape(texts.VERSUS_TITLE)}">
        <caption>{html.escape(texts.VERSUS_TITLE)}</caption>
        <thead><tr><th></th><th scope="col" class="mine">{PORTFOLIO_LABEL}</th>
        <th scope="col" class="world">{REFERENCE_LABEL}</th></tr></thead>
        <tbody>{body}</tbody></table>"""
    )
    st.caption(texts.VERSUS_NOTE)
