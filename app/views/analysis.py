"""The analysis: 1. Tu cartera -> 2. Lo esencial -> 3. En detalle."""

from __future__ import annotations

import streamlit as st

from app.analysis_cache import Analysis, analysis_of
from app.sections.concentration import show_concentration
from app.sections.costs import show_costs
from app.sections.exposure import show_exposure
from app.sections.holdings_upload import holdings_files
from app.sections.portfolio_input import read_input, show_input_problems
from app.sections.risk import show_risk
from app.sections.summary import show_summary
from app.session import labels, open_about, source
from radiografia import service
from radiografia.reporting import texts


def show() -> None:
    result = read_input()
    ready = result is not None and show_input_problems(result)
    data = source()
    uploaded = None
    if data.key is service.DatasetKey.UPLOAD:
        uploaded = holdings_files(result.portfolio if ready else None)
    if ready:
        analysis = analysis_of(result.portfolio, data, uploaded)
        show_summary(analysis.report)
        show_details(analysis)

    with st.container(key="footer"):
        st.button(f":material/info: {texts.ABOUT_BUTTON}", key="about_open", on_click=open_about)
        st.caption(texts.PRIVACY_NOTE)
        st.caption(labels().credits)


def show_details(analysis: Analysis) -> None:
    report = analysis.report
    st.header("3. En detalle")
    costs, exposure, concentration, risk = st.tabs(
        ["Costes", "Exposición", "Concentración", "Riesgo"]
    )
    with costs:
        show_costs(report)
    with exposure:
        show_exposure(analysis)
    with concentration:
        show_concentration(report)
    with risk:
        show_risk(analysis)
    st.caption(texts.DATASET_TEXTS[report.dataset].disclaimer)
