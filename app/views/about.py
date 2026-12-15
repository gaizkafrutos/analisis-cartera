"""Acerca de los datos: where the data comes from and what the app does not do."""

from __future__ import annotations

import streamlit as st

from app.session import go_to, labels
from radiografia.reporting import texts


def show() -> None:
    back_button("about_close")
    st.markdown(texts.ABOUT_DATA)
    st.caption(f"Datos de esta sesión: {labels().sources}.")
    back_button("about_back")


def back_button(key: str) -> None:
    if st.button(f":material/arrow_back: {texts.BACK_BUTTON}", key=key):
        go_to("analysis")
