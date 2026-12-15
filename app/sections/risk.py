"""3. En detalle, Riesgo: past falls, volatility and the technical measures."""

from __future__ import annotations

from functools import partial

import streamlit as st

from app.analysis_cache import Analysis, draw
from app.blocks import coverage_note, explain, metric_card, not_available, technical_line
from app.charts import episode_figure, profile_figure
from radiografia.analytics.risk import EPISODE_DRAWDOWNS
from radiografia.reporting import texts
from radiografia.reporting.formatting import format_date, format_eur, format_number, format_percent


def show_risk(analysis: Analysis) -> None:
    report = analysis.report
    risk = report.risk
    if not_available(risk.volatility):
        return

    title = texts.METRIC_TEXTS[EPISODE_DRAWDOWNS]
    episodes = [e for e in risk.episodes if e.portfolio is not None]
    with st.container(key="pair_falls"):
        left, right = st.columns(2, gap="large")
    with left:
        st.subheader(title.title)
        st.caption(title.one_liner)
        if episodes:
            draw(analysis, "chart_episodes", partial(episode_figure, episodes))
        else:
            st.info(
                "Alguno de tus ETFs no existía en 2020 ni en 2022: no hay ningún episodio "
                "completo que comparar."
            )
    with right:
        if risk.profile:
            st.subheader("Todo el periodo")
            st.caption(texts.PROFILE_HELP)
            draw(analysis, "chart_profile", partial(profile_figure, risk.profile, episodes))
    coverage_note(risk.volatility)
    explain([], keys=(EPISODE_DRAWDOWNS,))

    with st.container(key="pair_moves"):
        left, right = st.columns([2, 1], gap="large")
    with left:
        st.subheader("Cuánto se mueve")
        first, second = st.columns(2, gap="large")
        metric_card(first, risk.volatility, format_percent(risk.volatility.value, 1))
        if risk.beta.value is not None:
            metric_card(second, risk.beta, format_number(risk.beta.value, 2))
        extra = f"Índice de referencia: {risk.benchmark_name}." if risk.benchmark_name else None
        if risk.r_squared is not None:
            extra = (extra or "") + f" R²: {format_number(risk.r_squared, 2)}."
        explain([risk.volatility, risk.beta], extra)
    annualised = report.returns.annualised_return
    if annualised.value is not None:
        with right:
            st.subheader("Contexto: rentabilidad pasada")
            metric_card(st, annualised, format_percent(annualised.value, 1))
            explain([annualised])

    with st.expander("Otras medidas técnicas", icon=":material/functions:"):
        st.caption(
            "Se calculan, pero no forman parte del resumen: o repiten lo que ya dice la "
            "volatilidad, o su incertidumbre es tan grande que se leen mal."
        )
        if risk.drawdown and risk.max_drawdown.value is not None:
            dd = risk.drawdown
            recovered = (
                f"recuperada el {format_date(dd.recovered)}"
                if dd.recovered
                else "aún no recuperada en la fecha de los datos"
            )
            technical_line(
                risk.max_drawdown,
                format_percent(risk.max_drawdown.value, 1),
                f"Desde el {format_date(risk.max_drawdown.window_start)}: del "
                f"{format_date(dd.peak)} al {format_date(dd.trough)}; {recovered}.",
            )
        if risk.var_95_1d.value is not None:
            technical_line(
                risk.var_95_1d,
                f"{format_eur(risk.var_95_1d_eur, 0)} ({format_percent(risk.var_95_1d.value, 2)})",
            )
            technical_line(
                risk.expected_shortfall_95_1d,
                format_percent(risk.expected_shortfall_95_1d.value, 2),
            )
        if risk.alpha.value is not None and risk.alpha.interval is not None:
            interval = risk.alpha.interval
            technical_line(
                risk.alpha,
                format_percent(risk.alpha.value, 2),
                f"Rango probable (95 %): de {format_percent(interval.low, 2)} a "
                f"{format_percent(interval.high, 2)} al año.",
            )
        elif risk.alpha.warnings:
            st.markdown(f"**Alpha.** {texts.WARNING_TEXTS[risk.alpha.warnings[0]]}")
