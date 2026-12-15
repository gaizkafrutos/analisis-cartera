"""The Streamlit app, run headless with AppTest (no browser, no network).

The costs part only needs the committed universe, so it is checked everywhere (also in CI). The
look-through, returns and risk sections need the local snapshot; without it they must say
"not available" instead of failing.
"""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from radiografia import service
from radiografia.domain.portfolio import RawPosition
from radiografia.reporting.texts import EMPTY_ANALYSIS

APP = str(Path(__file__).resolve().parents[2] / "app" / "streamlit_app.py")


@pytest.fixture
def app():
    return AppTest.from_file(APP, default_timeout=60).run()


def _metrics(app):
    return {metric.label: metric.value for metric in app.metric}


def _markdown(app):
    # the summary uses no-break spaces before % and €
    return "\n".join(block.value for block in app.markdown).replace("\u00a0", " ")


def test_default_global_example_shows_summary_and_sections(app):
    assert not app.exception
    # 6000 x 0.20 % + 1000 x 0.18 % + 2000 x 0.10 % + 1000 x 0.07 % = 16.50 EUR
    assert _metrics(app)["Coste anual estimado"] == "16,50 € / año"
    headers = [h.value for h in app.header]
    assert headers == ["1. Tu cartera", "2. Lo esencial", "3. En detalle"]
    assert "Tus ETFs te cuestan unos 16,50 € al año" in _markdown(app)
    assert [tab.label for tab in app.tabs] == ["Costes", "Exposición", "Concentración", "Riesgo"]


@pytest.mark.parametrize(
    ("example", "annual_cost"),
    [("Muy concentrada", "24,00 € / año"), ("Con fondos solapados", "18,10 € / año")],
)
def test_other_examples(app, example, annual_cost):
    app.selectbox(key="example").set_value(example).run()
    assert not app.exception
    assert _metrics(app)["Coste anual estimado"] == annual_cost


def test_disclaimer_and_privacy_note_are_visible(app):
    assert any("No es asesoramiento" in info.value for info in app.info)
    captions = " ".join(caption.value for caption in app.caption)
    assert "no se guarda" in captions
    assert captions.count("No es asesoramiento") >= 2  # summary and details


def test_before_there_is_a_portfolio_the_page_says_what_will_appear(app):
    assert EMPTY_ANALYSIS not in _markdown(app)
    app.radio(key="mode").set_value("Subir CSV").run()
    assert not app.exception and not app.metric
    assert EMPTY_ANALYSIS in _markdown(app)
    # and which funds can be entered
    assert all(isin in _markdown(app) for isin in service.get_universe().funds)


def test_form_with_an_isin_typo_blocks_the_analysis(app):
    app.radio(key="mode").set_value("Escribir a mano").run()
    assert not app.metric  # nothing analysed before submitting
    # Simulates pressing "Analizar" with these rows (AppTest cannot type into data_editor)
    app.session_state["form_rows"] = [
        RawPosition(identifier="IE00B4L5Y984", amount_eur=1000, row=1)
    ]
    app.run()
    assert app.error and "dígito de control" in app.error[0].value
    assert not app.metric
    assert "2. Lo esencial" not in [h.value for h in app.header]


def test_form_with_a_fund_outside_the_universe_is_partial(app):
    app.radio(key="mode").set_value("Escribir a mano").run()
    app.session_state["form_rows"] = [
        RawPosition(identifier="IWDA", amount_eur=9000, row=1),
        RawPosition(identifier="IE00BK5BQT80", amount_eur=1000, row=2),
    ]
    app.run()
    assert not app.exception
    assert _metrics(app)["Coste anual estimado"] == "18,00 € / año"
    assert "aún no está en el universo" in " ".join(w.value for w in app.warning)
    assert "Se ha analizado el 90,0 %" in _markdown(app)


def test_without_snapshot_the_app_degrades_gracefully(app, monkeypatch):
    monkeypatch.setattr(service, "get_snapshot", lambda source=None: None)
    app.run()
    assert not app.exception
    assert _metrics(app)["Coste anual estimado"] == "16,50 € / año"
    assert any("No disponible" in info.value for info in app.info)


def test_page_is_declared_in_spanish_and_each_page_starts_at_the_top(app):
    def setup_script():
        return next(b.body for b in app.get("html") if "documentElement.lang" in b.body)

    analysis = setup_script()
    assert 'lang = "es"' in analysis and "scrollTo(0, 0)" in analysis
    app.button(key="about_open").click().run()
    # a different script per page: the browser only runs it again when the page changes
    assert setup_script() != analysis


def test_about_page_explains_the_data_and_keeps_the_choices(app):
    from radiografia.reporting.texts import ABOUT_BUTTON, BACK_BUTTON

    app.selectbox(key="example").set_value("Muy concentrada").run()
    app.button(key="about_open").click().run()
    assert not app.exception
    text = " ".join(block.value for block in app.markdown)
    assert "Por qué no hay una web pública con datos reales" in text
    assert "no asesoramiento jurídico" in text
    assert "deberías" not in text.lower()
    assert not app.metric  # no analysis on this page
    app.button(key="about_close").click().run()
    assert app.selectbox(key="example").value == "Muy concentrada"
    assert _metrics(app)["Coste anual estimado"] == "24,00 € / año"
    assert ABOUT_BUTTON and BACK_BUTTON
