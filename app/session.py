"""Choices of this session: which data, how the portfolio is entered and which page to open."""

from __future__ import annotations

import streamlit as st

from radiografia import service
from radiografia.reporting import texts

MODE_EXAMPLE = "Ejemplo"
MODE_CSV = "Subir CSV"
MODE_FORM = "Escribir a mano"
PAGES = "pages"


def source() -> service.Dataset:
    """Data of this session: the one picked in the selector, else the app's default."""
    options = service.selectable_datasets()
    chosen = st.session_state.get("data_source")
    return next((d for d in options if d.key == chosen), options[0])


def labels() -> texts.DatasetTexts:
    """Texts about the data in use (local, the user's files, SEC or the synthetic demo)."""
    return texts.DATASET_TEXTS[source().key]


def keep_choices() -> None:
    """Widgets that are not drawn lose their value; keep the user's choices across pages."""
    for key in ("data_source", "mode", "example"):
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]


def go_to(page: str) -> None:
    """Open another page of `navigation.py` (a new run starts there at once)."""
    st.switch_page(st.session_state[PAGES][page])
