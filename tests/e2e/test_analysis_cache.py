"""What the app keeps between reruns: the same results, without recomputing, and never the
user's portfolio in the cache shared by every session (CLAUDE.md, "Privacidad")."""

from pathlib import Path
from types import SimpleNamespace

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from app.views import analysis
from radiografia import service
from radiografia.domain.portfolio import RawPosition

APP = str(Path(__file__).resolve().parents[2] / "app" / "streamlit_app.py")


@pytest.fixture
def analysed(monkeypatch):
    """Portfolios the engine really analyses, on the demo data and from an empty cache."""
    monkeypatch.setenv("RADIOGRAFIA_DATA", "demo")
    st.cache_resource.clear()
    calls, engine = [], service.analyze

    def spy(portfolio, *args, **kwargs):
        calls.append(portfolio)
        return engine(portfolio, *args, **kwargs)

    monkeypatch.setattr(service, "analyze", spy)
    yield calls
    st.cache_resource.clear()


def _new_session():
    return AppTest.from_file(APP, default_timeout=60).run()


def _with_own_portfolio(app, amount):
    app.radio(key="mode").set_value("Escribir a mano").run()
    isins = list(service.get_universe().funds)[:2]
    app.session_state["form_rows"] = [
        RawPosition(identifier=isin, amount_eur=amount, row=i)
        for i, isin in enumerate(isins, start=1)
    ]
    return app.run()


def _shown(app):
    return [(m.label, m.value) for m in app.metric], [b.value for b in app.markdown]


def test_examples_are_analysed_once_and_shared(analysed):
    app = _new_session()
    first = _shown(app)
    app.run()
    assert len(analysed) == 1
    app.selectbox(key="example").set_value("Muy concentrada").run()
    assert len(analysed) == 2 and _shown(app) != first
    app.selectbox(key="example").set_value("Global diversificada").run()
    assert _shown(app) == first  # kept, and the same as when it was computed
    assert _shown(_new_session()) == first  # another visitor
    assert len(analysed) == 2


def test_own_portfolio_is_kept_only_in_its_session(analysed):
    app = _with_own_portfolio(_new_session(), 1000)
    assert not app.exception and len(analysed) == 2  # the example and the user's
    app.run()
    assert len(analysed) == 2  # nothing changed: not computed again
    _with_own_portfolio(app, 2000)
    assert len(analysed) == 3  # another amount is another portfolio
    # the same portfolio in another session is computed again: it was not shared
    _with_own_portfolio(_new_session(), 2000)
    assert len(analysed) == 4


def test_a_cached_report_equals_a_fresh_one(analysed):
    app = _with_own_portfolio(_new_session(), 1000)
    app.run()
    kept = app.session_state["own_analysis"]["analysis"].report
    assert kept == service.analyze(analysed[-1], today=app.session_state["own_analysis"]["key"][-1])


def test_charts_wait_only_on_the_first_visit(analysed, monkeypatch):
    """The pause that lets the browser style the page first must not slow down later clicks."""
    pauses = []
    monkeypatch.setattr(analysis, "time", SimpleNamespace(sleep=pauses.append))
    at = _new_session()
    assert not at.exception
    assert pauses == [analysis.HEAD_START]
    at.selectbox(key="example").set_value("Muy concentrada").run()
    assert not at.exception
    assert pauses == [analysis.HEAD_START]
