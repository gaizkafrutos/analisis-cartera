"""1. Tu cartera: which data to use and the portfolio itself (example, CSV or typed in)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.session import MODE_CSV, MODE_EXAMPLE, MODE_FORM, source
from radiografia import service
from radiografia.domain.portfolio import CoverageStatus, PortfolioInputResult, RawPosition
from radiografia.reporting import input_messages as im
from radiografia.reporting import texts
from radiografia.reporting.formatting import format_percent, short_fund_name


def choose_data() -> service.Dataset:
    options = service.selectable_datasets()
    st.radio(
        texts.DATA_CHOICE_LABEL,
        [d.key for d in options],
        format_func=lambda key: texts.DATASET_TEXTS[key].choice,
        horizontal=True,
        key="data_source",
        help=texts.DATA_CHOICE_HELP,
    )
    data = source()
    st.caption(texts.DATASET_TEXTS[data.key].choice_help)
    return data


def known_funds(universe: service.Universe) -> None:
    funds = sorted(universe.funds.values(), key=lambda f: f.name)
    with st.expander(texts.KNOWN_FUNDS_TITLE.format(n=len(funds))):
        st.markdown("\n".join(f"- {short_fund_name(f.name)} · {f.isin}" for f in funds))


def read_input() -> PortfolioInputResult | None:
    st.header("1. Tu cartera")
    data = choose_data()
    universe = service.get_universe(data)
    mode = st.radio(
        "¿Cómo quieres introducir tu cartera?",
        [MODE_EXAMPLE, MODE_CSV, MODE_FORM],
        horizontal=True,
        key="mode",
    )
    if mode == MODE_EXAMPLE:
        titles = {example.title: example for example in service.examples(data)}
        choice = st.selectbox("Elige una cartera de ejemplo", list(titles), key="example")
        example = titles[choice]
        st.caption(example.description)
        return service.read_portfolio_csv(
            service.example_portfolio_csv(example.key, data), universe
        )

    st.caption(im.AMOUNT_FIELD_HELP)
    if data.is_demo:
        st.caption(texts.DEMO_INPUT_HINT)
    known_funds(universe)

    if mode == MODE_CSV:
        st.caption(im.CSV_FORMAT_HELP)
        uploaded = st.file_uploader("Fichero CSV", type=["csv", "txt"])
        return service.read_portfolio_csv(uploaded.getvalue(), universe) if uploaded else None

    with st.form("portfolio_form"):
        edited = st.data_editor(
            pd.DataFrame({"identificador": [""] * 3, "importe": [None] * 3}),
            num_rows="dynamic",
            width="stretch",
            placeholder="",
            column_config={
                "identificador": st.column_config.TextColumn(
                    "ISIN o ticker", help=im.IDENTIFIER_FIELD_HELP
                ),
                "importe": st.column_config.NumberColumn(
                    im.AMOUNT_FIELD_LABEL, help=im.AMOUNT_FIELD_HELP, min_value=0.0, format="%.2f"
                ),
            },
        )
        if st.form_submit_button("Analizar", type="primary"):
            st.session_state["form_rows"] = [
                RawPosition(
                    identifier=str(row.identificador or ""),
                    amount_eur=float(row.importe) if pd.notna(row.importe) else float("nan"),
                    row=index + 1,
                )
                for index, row in enumerate(edited.itertuples())
                if str(row.identificador or "").strip() or pd.notna(row.importe)
            ]
    rows = st.session_state.get("form_rows")
    return service.read_portfolio_rows(rows, universe) if rows is not None else None


def show_input_problems(result: PortfolioInputResult) -> bool:
    """Errors block the analysis; not-covered positions are listed. True if analysis can run."""
    if not result.ok:
        st.error(
            "No se puede analizar la cartera hasta corregir esto:\n\n"
            + "\n".join(f"- {im.format_input_error(error)}" for error in result.errors)
        )
        return False
    not_covered = [
        p for p in result.portfolio.positions if p.coverage is CoverageStatus.NOT_COVERED
    ]
    if not_covered:
        st.warning(
            "Algunas posiciones no se pueden analizar:\n\n"
            + "\n".join(
                f"- **{' / '.join(p.identifiers)}** ({format_percent(p.weight)} de la cartera): "
                f"{im.NOT_COVERED_MESSAGES[p.not_covered_reason]}"
                for p in not_covered
            )
        )
    return True
