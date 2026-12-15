"""Pages of the app. A new page is a module in `views/` with a `show()` and one entry here.

The menu is hidden: today there is only the analysis and, from its footer, the page about the
data. The day a second page has to be found from anywhere, `position="top"` shows the menu.
"""

from __future__ import annotations

import streamlit as st

from app.session import PAGES
from app.views import about, analysis
from radiografia.reporting import texts


def current_page() -> st.Page:
    """Register the pages and return the one the address asks for (the analysis by default)."""
    pages = {
        "analysis": st.Page(analysis.show, title=texts.APP_TITLE, default=True),
        "about": st.Page(about.show, title=texts.ABOUT_BUTTON, url_path="acerca-de-los-datos"),
    }
    st.session_state[PAGES] = pages  # for session.go_to: views cannot import this module
    return st.navigation(list(pages.values()), position="hidden")
