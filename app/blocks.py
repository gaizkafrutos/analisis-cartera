"""Small pieces every section uses: metric cards, 'how is it computed' and missing data."""

from __future__ import annotations

import streamlit as st

from app.session import labels
from app.sheet import survey_bar
from radiografia.domain.metrics import BreakdownResult, MetricResult, MetricStatus
from radiografia.reporting import texts
from radiografia.reporting.formatting import format_date, format_eur, format_percent


def method_texts(keys: list[str], warnings: list[str]) -> None:
    """Method, limitations and warnings of the given metric keys (Markdown, no container)."""
    for key in keys:
        text = texts.METRIC_TEXTS.get(key)
        if text is not None:
            st.markdown(f"**{text.title}.** {text.how_it_is_computed}")
            st.markdown("\n".join(f"- {limitation}" for limitation in text.limitations))
    if warnings:
        st.markdown("**Ten en cuenta:**")
        st.markdown("\n".join(f"- {texts.WARNING_TEXTS[w]}" for w in warnings))


def explain(
    metrics: list[MetricResult | BreakdownResult],
    extra: str | None = None,
    keys: tuple[str, ...] = (),
) -> None:
    """'How is it computed' expander: method, limitations, warnings, window and data date.

    `keys`: texts of results that are not a MetricResult (e.g. the crisis episodes), shown first.
    """
    with st.expander("¿Cómo se calcula y qué limitaciones tiene?", icon=":material/straighten:"):
        warnings: list[str] = []
        for metric in metrics:
            warnings += [w for w in metric.warnings if w not in warnings]
        method_texts([*keys, *(metric.key for metric in metrics)], warnings)
        details = []
        first = metrics[0] if metrics else None
        start = getattr(first, "window_start", None)
        end = getattr(first, "window_end", None)
        if start and end:
            details.append(f"Periodo: {format_date(start)} a {format_date(end)}.")
        if first is not None and first.data_as_of:
            details.append(labels().data_date_note.format(date=format_date(first.data_as_of)))
        if extra:
            details.append(extra)
        if details:
            st.caption(" ".join(details))


def coverage_note(metric: MetricResult | BreakdownResult) -> None:
    if metric.status is MetricStatus.PARTIAL:
        st.html(survey_bar(metric.coverage.covered_weight))
        st.caption(
            texts.PARTIAL_COVERAGE_NOTE.format(
                covered=format_percent(metric.coverage.covered_weight, 1),
                missing=format_eur(metric.coverage.not_covered_amount_eur),
            )
        )


def metric_card(column, metric: MetricResult, value_text: str) -> None:
    text = texts.METRIC_TEXTS[metric.key]
    column.metric(text.title, value_text)
    column.caption(text.one_liner)


def technical_line(metric: MetricResult, value_text: str, note: str | None = None) -> None:
    text = texts.METRIC_TEXTS[metric.key]
    st.markdown(f"**{text.title}: {value_text}.** {text.one_liner}")
    if note:
        st.caption(note)


def not_available(metric: MetricResult | BreakdownResult) -> bool:
    if metric.status is MetricStatus.NOT_AVAILABLE:
        with st.container(key=f"unsurveyed_{metric.key}"):
            st.info("No disponible con los datos actuales.", icon=":material/texture:")
        return True
    return False
