"""2. Lo esencial: what was analysed and the findings in plain language."""

from __future__ import annotations

import streamlit as st

from app.sheet import survey_bar
from radiografia import service
from radiografia.reporting import texts
from radiografia.reporting.formatting import format_date, format_eur, format_percent
from radiografia.reporting.presentation import composition_weight
from radiografia.reporting.summary import Topic

TOPIC_ICONS = {
    Topic.COVERAGE: "hide_source",
    Topic.ASSET_MIX: "donut_large",
    Topic.COSTS: "euro",
    Topic.GEOGRAPHY: "public",
    Topic.CURRENCY: "currency_exchange",
    Topic.CONCENTRATION: "filter_center_focus",
    Topic.OVERLAP: "join_inner",
    Topic.RISK: "south_east",
    Topic.MARKET: "swap_vert",
}


def show_summary(report: service.AnalysisReport) -> None:
    st.header("2. Lo esencial")
    cartouche(report)
    stale_warning(report)
    with st.container(key="legend"):
        for point in report.summary.points:
            st.markdown(f":material/{TOPIC_ICONS.get(point.topic, 'info')}: {point.text}")
    st.caption(report.summary.disclaimer)


def cartouche(report: service.AnalysisReport) -> None:
    """Title block of the analysed sheet: what, how much, from which data, how much is covered."""
    portfolio = report.portfolio
    n = len(portfolio.positions)
    covered = portfolio.covered_weight
    holdings_date = report.lookthrough.geography.data_as_of
    prices_end = report.risk.volatility.window_end or report.returns.annualised_return.window_end
    coverage = f"{format_percent(covered, 1)} de la cartera"
    if covered < 1 - 1e-12:
        coverage += f"; {format_eur(portfolio.not_covered_weight * portfolio.total_eur)} sin datos"
    composition = composition_weight(portfolio, report.lookthrough)
    label = "Analizado" if composition is None else "Costes"
    rows = [(label, survey_bar(covered) + f'<span class="survey-note">{coverage}</span>')]
    if composition is not None:  # some fund has no holdings file: never say "100 %" for both
        note = texts.COMPOSITION_PARTIAL.format(covered=format_percent(composition, 1))
        rows.append(
            ("Composición", survey_bar(composition) + f'<span class="survey-note">{note}</span>')
        )
    if holdings_date:
        age = (
            f' <span class="survey-note">({texts.DATA_AGE.format(days=report.freshness.age_days)})'
            "</span>"
            if report.freshness is not None
            else ""
        )
        rows.append(("Posiciones a", format_date(holdings_date) + age))
    if prices_end:
        rows.append(("Precios hasta", format_date(prices_end)))
    rows += [
        ("Referencia", texts.DATASET_TEXTS[report.dataset].reference),
        ("Fuentes", texts.DATASET_TEXTS[report.dataset].sources),
    ]
    items = "".join(f"<dt>{label}</dt><dd>{value}</dd>" for label, value in rows)
    st.html(
        f"""<section class="cartouche" aria-label="Datos de la cartera analizada">
        <div class="inner"><div class="scale"><strong>{format_eur(portfolio.total_eur, 0)}</strong>
        <span>en {n} {"posición" if n == 1 else "posiciones"}</span></div>
        <dl>{items}</dl></div></section>"""
    )


def stale_warning(report: service.AnalysisReport) -> None:
    freshness = report.freshness
    if freshness is not None and freshness.stale:
        st.warning(
            texts.STALE_DATA.format(
                date=format_date(freshness.holdings_as_of),
                days=freshness.age_days,
                hint=texts.DATASET_TEXTS[report.dataset].stale_hint,
            ),
            icon=":material/history:",
        )
