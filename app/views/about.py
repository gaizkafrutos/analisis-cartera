"""Acerca de los datos: where the data comes from and what the app does not do."""

from __future__ import annotations

import streamlit as st

from app.session import close_about, labels
from radiografia.reporting import texts


def show() -> None:
    st.button(f":material/arrow_back: {texts.BACK_BUTTON}", key="about_close", on_click=close_about)
    st.markdown(texts.ABOUT_DATA)
    st.caption(f"Datos de esta sesión: {labels().sources}.")
    st.button(f":material/arrow_back: {texts.BACK_BUTTON}", key="about_back", on_click=close_about)
