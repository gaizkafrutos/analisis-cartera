"""Radiografía de cartera: entry point. Prepares the imports, draws the header and one page.

Presentation only (CLAUDE.md): every number comes from `radiografia.service`; every text from
`radiografia.reporting`. Nothing is stored: the portfolio lives in this session's memory.

Where things are: `views/` full pages, `sections/` the pieces of the analysis page, `charts.py`
and `theme.py` what is drawn and in which colours (DESIGN.md), `style.css` the rest of the sheet.

Run: .venv\\Scripts\\streamlit run app\\streamlit_app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))  # to import this folder as the package `app`
try:
    import radiografia  # noqa: F401  (installed with pip install -e . when run locally)
except ModuleNotFoundError:
    # the deployment installs only requirements.txt: use the package from the repository
    sys.path.insert(0, str(ROOT / "src"))

# After a deployment, load the new code (radiografia/reload.py). Until this line runs, memory may
# hold the previous version of the package: import nothing else from it above.
from radiografia.reload import refresh_if_changed

refresh_if_changed()

from app.session import keep_choices
from app.sheet import masthead, page_setup
from app.views import about, analysis

VIEWS = {"analysis": analysis, "about": about}

st.set_page_config(page_title="Radiografía de cartera", page_icon="🩻", layout="centered")

keep_choices()
page = st.session_state.get("page")
page = page if page in VIEWS else "analysis"
page_setup(page)
masthead()
VIEWS[page].show()
