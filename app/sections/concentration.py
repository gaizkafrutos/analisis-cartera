"""3. En detalle, Concentración: top companies and overlap between the ETFs."""

from __future__ import annotations

import streamlit as st

from app.blocks import explain, metric_card, not_available
from radiografia import service
from radiografia.reporting import texts
from radiografia.reporting.formatting import format_number, format_percent, short_fund_name


def show_concentration(report: service.AnalysisReport) -> None:
    if not_available(report.lookthrough.top10_weight):
        return
    with st.container(key="pair_companies"):
        left, right = st.columns(2, gap="large")
    with left:
        show_companies(report)
    with right:
        show_overlap(report)


def show_companies(report: service.AnalysisReport) -> None:
    lt = report.lookthrough
    st.subheader("Tus mayores empresas")
    left, right = st.columns(2)
    metric_card(left, lt.top10_weight, format_percent(lt.top10_weight.value, 0))
    metric_card(right, lt.effective_companies, format_number(lt.effective_companies.value, 0))
    st.caption(f"Número real de empresas: {format_number(lt.companies_count, 0)}.")
    st.markdown("**Las 10 empresas en las que más tienes**")
    st.markdown(
        "\n".join(
            f"{i}. {c.company.title()} · {format_percent(c.weight, 1)}"
            + (f" · en {len(c.fund_isins)} de tus ETFs" if len(c.fund_isins) > 1 else "")
            for i, c in enumerate(lt.top_companies, start=1)
        )
    )
    explain([lt.top10_weight, lt.effective_companies])


def show_overlap(report: service.AnalysisReport) -> None:
    lt = report.lookthrough
    st.subheader("Solapamiento entre tus ETFs")
    if not lt.overlaps:
        st.caption("Solo hay un ETF de renta variable: no hay nada que comparar.")
        return
    names = {line.isin: line.label for line in report.costs.lines if line.isin}
    st.markdown(
        "\n".join(
            f"- {short_fund_name(names.get(p.isin_a, p.isin_a))} y "
            f"{short_fund_name(names.get(p.isin_b, p.isin_b))}: **{format_percent(p.overlap, 0)}** "
            "en común"
            for p in lt.overlaps
        )
    )
    shared = lt.shared_companies_weight
    if shared.value is not None:
        st.caption(
            f"{texts.METRIC_TEXTS[shared.key].title}: {format_percent(shared.value, 0)}. "
            f"{texts.METRIC_TEXTS[shared.key].one_liner}"
        )
    explain([shared])
