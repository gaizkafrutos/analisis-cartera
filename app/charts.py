"""Plotly figures, each with its text alternative for screen readers.

They only draw numbers already computed by the engine."""

from __future__ import annotations

from collections.abc import Callable

import plotly.graph_objects as go

from app.theme import (
    INK,
    INK_2,
    MARGIN,
    PORTFOLIO,
    PORTFOLIO_LABEL,
    REFERENCE,
    REFERENCE_LABEL,
    RULE,
)
from radiografia.analytics.risk import EpisodeDrawdown, ProfilePoint
from radiografia.domain.metrics import BreakdownResult, MetricStatus
from radiografia.reporting.formatting import format_date, format_percent
from radiografia.reporting.presentation import REST_NAME, with_reference


def chart_layout(figure: go.Figure, height: int, **layout) -> go.Figure:
    figure.update_layout(
        height=height,
        font={"family": "Barlow, sans-serif", "color": INK, "size": 14},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel={"bgcolor": "#FFFFFF", "bordercolor": INK, "font": {"family": "Barlow"}},
        legend={"orientation": "h", "y": 1.02, "yanchor": "bottom", "x": 0, "title": None},
        **layout,
    )
    return figure


def bar_figure(
    breakdown: BreakdownResult,
    reference: BreakdownResult | None,
    name: Callable[[str], str],
    n: int = 8,
    title: str = "",
) -> tuple[go.Figure, str]:
    """Your share per row as a bar; the world market's share as a blue tick on the same scale."""
    ref_items = (
        reference.items
        if reference and reference.status is not MetricStatus.NOT_AVAILABLE
        else None
    )
    rows = with_reference(breakdown.items, ref_items, n)[::-1]  # plotly draws bottom-up
    labels = [name(label) if label != REST_NAME else label for label, _, _ in rows]
    labels = [label[:1].upper() + label[1:] for label in labels]  # 'dólar' -> 'Dólar'
    values = [weight * 100 for _, weight, _ in rows]
    refs = [ref * 100 if ref is not None else None for _, _, ref in rows]
    hover = [
        f"{PORTFOLIO_LABEL}: {format_percent(v / 100, 1)}"
        + (f"<br>{REFERENCE_LABEL}: {format_percent(r / 100, 1)}" if r is not None else "")
        for v, r in zip(values, refs, strict=True)
    ]
    figure = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            name=PORTFOLIO_LABEL,
            marker={"color": PORTFOLIO},
            customdata=hover,
            hovertemplate="%{customdata}<extra></extra>",
        )
    )
    if ref_items is not None:
        figure.add_scatter(
            x=refs,
            y=labels,
            mode="markers",
            name=REFERENCE_LABEL,
            marker={"symbol": "line-ns", "size": 22, "line": {"width": 3, "color": REFERENCE}},
            hoverinfo="skip",
        )
    # value labels after whichever is longer, the bar or the tick, so they never overlap it
    ends = [max(v, r if r is not None else 0) for v, r in zip(values, refs, strict=True)]
    figure.add_scatter(
        x=ends,
        y=labels,
        mode="text",
        text=["\u2002" + format_percent(v / 100, 1) for v in values],  # en space: clear of the tick
        textposition="middle right",
        # sienna: the number is yours, even when it sits next to the blue tick
        textfont={"family": "Barlow Semi Condensed", "size": 14, "color": PORTFOLIO},
        showlegend=False,
        hoverinfo="skip",
        cliponaxis=False,
    )
    top = max(ends)
    said = [f"{y}, {h.replace('<br>', '; ')}" for y, h in zip(labels, hover, strict=True)]
    alt = f"{title}. Gráfico de barras. " + ". ".join(reversed(said)) + "."
    chart_layout(
        figure,
        height=70 + 34 * len(rows),
        margin={"l": 0, "r": 48, "t": 30, "b": 0},
        xaxis={"visible": False, "range": [0, top * 1.22], "fixedrange": True},
        yaxis={"automargin": True, "fixedrange": True, "tickfont": {"size": 14, "color": INK}},
        bargap=0.38,
        showlegend=ref_items is not None,
    )
    return figure, alt


def episode_figure(episodes: list[EpisodeDrawdown]) -> tuple[go.Figure, str]:
    labels = [e.label.replace(" (", "<br>(") for e in episodes]
    figure = go.Figure()
    for name, color, values in (
        (PORTFOLIO_LABEL, PORTFOLIO, [e.portfolio for e in episodes]),
        (REFERENCE_LABEL, REFERENCE, [e.reference for e in episodes]),
    ):
        figure.add_bar(
            name=name,
            x=labels,
            y=[v * 100 if v is not None else None for v in values],
            marker={"color": color},
            text=[format_percent(v, 1) if v is not None else "" for v in values],
            textposition="outside",
            textfont={"family": "Barlow Semi Condensed", "size": 15, "color": color},
            cliponaxis=False,
            hoverinfo="skip",
        )
    deepest = min(min(e.portfolio, e.reference or 0) for e in episodes) * 100
    chart_layout(
        figure,
        height=310,
        barmode="group",
        bargap=0.3,
        bargroupgap=0.08,
        margin={"l": 0, "r": 0, "t": 30, "b": 10},
        xaxis={"side": "top", "fixedrange": True, "tickfont": {"size": 14, "color": INK}},
        yaxis={"visible": False, "range": [deepest * 1.3, 0], "fixedrange": True},
    )
    figure.update_layout(legend={"y": -0.04, "yanchor": "top"})
    said = [
        f"{e.label}, {PORTFOLIO_LABEL}: {format_percent(e.portfolio, 1)}"
        + (f"; {REFERENCE_LABEL}: {format_percent(e.reference, 1)}" if e.reference else "")
        for e in episodes
    ]
    return figure, "Caída en cada crisis. Gráfico de barras. " + ". ".join(said) + "."


def profile_figure(
    profile: tuple[ProfilePoint, ...], episodes: list[EpisodeDrawdown]
) -> tuple[go.Figure, str]:
    """Elevation-profile style: how far below its previous peak each line was, week by week."""
    days = [p.day for p in profile]
    mine = [p.portfolio * 100 for p in profile]
    world = [p.reference * 100 if p.reference is not None else None for p in profile]
    figure = go.Figure()
    for e in episodes:
        figure.add_vrect(
            x0=e.start, x1=e.end, fillcolor=MARGIN, opacity=1, layer="below", line_width=0
        )
        figure.add_annotation(
            x=e.start, y=0, yanchor="bottom", xanchor="left", text=e.key, showarrow=False,
            font={"family": "Barlow Semi Condensed", "size": 13, "color": INK_2},
        )  # fmt: skip
    if any(w is not None for w in world):
        figure.add_scatter(
            x=days,
            y=world,
            name=REFERENCE_LABEL,
            line={"color": REFERENCE, "width": 1.4},
            customdata=[format_percent(w / 100, 1) if w is not None else "" for w in world],
            hovertemplate=REFERENCE_LABEL + ": %{customdata}<extra></extra>",
        )
    figure.add_scatter(
        x=days,
        y=mine,
        name=PORTFOLIO_LABEL,
        line={"color": PORTFOLIO, "width": 1.8},
        fill="tozeroy",
        fillcolor="rgba(181, 84, 42, 0.13)",
        customdata=[format_percent(m / 100, 1) for m in mine],
        hovertemplate=PORTFOLIO_LABEL + ": %{customdata}<extra></extra>",
    )
    deepest = min([*mine, *(w for w in world if w is not None)])
    chart_layout(
        figure,
        height=310,
        hovermode="x unified",
        margin={"l": 0, "r": 0, "t": 30, "b": 0},
        xaxis={
            "showgrid": False,
            "linecolor": INK,
            "ticks": "outside",
            "tickcolor": INK,
            "tickfont": {"color": INK_2},
        },
        yaxis={
            "range": [deepest * 1.12, 3],
            "ticksuffix": " %",
            "tickfont": {"color": INK_2},
            "gridcolor": RULE,
            "zeroline": True,
            "zerolinecolor": INK,
            "zerolinewidth": 1,
            "fixedrange": True,
        },
    )
    worst = min(profile, key=lambda point: point.portfolio)
    alt = (
        f"Cuánto estaba {PORTFOLIO_LABEL.lower()} por debajo de su máximo, del "
        f"{format_date(days[0])} al {format_date(days[-1])}. Gráfico de líneas. Punto más bajo: "
        f"{format_percent(worst.portfolio, 1)}, el {format_date(worst.day)}."
    )
    return figure, alt
