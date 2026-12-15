"""1. Tu cartera, with the user's own files: holdings files of each ETF, read in memory."""

from __future__ import annotations

import hashlib

import streamlit as st

from app.session import source
from radiografia import service
from radiografia.reload import loaded_stamp
from radiografia.reporting import input_messages as im
from radiografia.reporting import texts
from radiografia.reporting.formatting import format_date, format_number, short_fund_name


def _keep_uploaded_files() -> None:
    """Copy the uploaded files' bytes to the session (memory only), so a rerun keeps them."""
    files = st.session_state.get("holdings_files") or []
    st.session_state["holdings_uploads"] = [(f.name, f.getvalue()) for f in files]


def holdings_files(portfolio) -> service.UploadedData:
    """The user's own holdings files: read each, let the user confirm its ETF, report problems.

    Nothing is written to disk: the files stay in this session's memory."""
    st.subheader(texts.UPLOAD_TITLE)
    st.caption(texts.UPLOAD_HELP)
    st.file_uploader(
        "Ficheros de posiciones (iShares, Xtrackers, Amundi o SPDR)",
        type=["csv", "xls", "xlsx"],
        accept_multiple_files=True,
        key="holdings_files",
        on_change=_keep_uploaded_files,
    )
    universe = service.get_universe(source())
    funds = sorted(universe.funds.values(), key=lambda f: f.name)
    names = {f.isin: f"{short_fund_name(f.name)} · {f.isin}" for f in funds}
    assigned: dict[str, object] = {}
    file_of: dict[str, tuple] = {}
    # each file is read once per session (not on every rerun); only this session's memory
    previous = st.session_state.get("holdings_read", {})
    parsed: dict[tuple[str, int, str], object] = {}
    for i, (filename, content) in enumerate(st.session_state.get("holdings_uploads", [])):
        key = (filename, len(content), hashlib.sha256(content).hexdigest())
        upload = previous.get(key)
        if upload is None:
            with st.spinner(texts.READING_FILE.format(file=filename)):
                upload = service.read_holdings_file(filename, content, universe)
        parsed[key] = upload
        if not upload.ok:
            message = im.format_holdings_file_error(upload.error, upload.detail, upload.issuer)
            st.error(f"**{filename}**: {message}")
            continue
        read = texts.UPLOAD_READ.format(
            lines=format_number(len(upload.holdings), 0), date=format_date(upload.as_of)
        )
        options = list(names)
        isin = st.selectbox(
            f"**{filename}** ({read}). {texts.UPLOAD_FUND_LABEL}",
            options,
            index=options.index(upload.suggested_isin) if upload.suggested_isin else None,
            format_func=names.get,
            placeholder="Elige el ETF",
            key=f"upload_fund_{i}_{filename}",
        )
        if isin is not None:
            if isin in assigned:
                st.warning(texts.UPLOAD_DUPLICATE.format(fund=names[isin]))
            assigned[isin] = upload
            file_of[isin] = key
    st.session_state["holdings_read"] = parsed
    # joined again only if a file or its fund changed, so the analysis can tell nothing did
    kept = st.session_state.get("holdings_joined")
    joined_key = (loaded_stamp(), file_of)
    if kept is None or kept["key"] != joined_key:
        kept = {
            "key": joined_key,
            "uploaded": service.snapshot_from_uploads(assigned, universe),
        }
        st.session_state["holdings_joined"] = kept
    uploaded = kept["uploaded"]
    for isin, problem in uploaded.problems:
        st.warning(f"**{names.get(isin, isin)}**: {im.UPLOAD_PROBLEM_MESSAGES[problem]}")
    if not st.session_state.get("holdings_uploads"):
        st.info(texts.UPLOAD_NO_FILES)
    elif portfolio is not None:
        missing = service.missing_holdings(portfolio, uploaded, universe)
        if missing:
            st.caption(
                texts.UPLOAD_MISSING.format(
                    funds=", ".join(short_fund_name(universe.funds[i].name) for i in missing)
                )
            )
    return uploaded
