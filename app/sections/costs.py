"""3. En detalle, Costes."""

from __future__ import annotations

import streamlit as st

from app.blocks import coverage_note, explain, metric_card, not_available
from radiografia import service
from radiografia.analytics.costs import CostLine
from radiografia.reporting import texts
from radiografia.reporting.formatting import format_eur, format_percent, short_fund_name


def show_costs(report: service.AnalysisReport) -> None:
    costs = report.costs
    if not_available(costs.weighted_ter):
        return
    left, middle, right = st.columns(3, gap="large")
    metric_card(left, costs.weighted_ter, format_percent(costs.weighted_ter.value, decimals=3))
    metric_card(middle, costs.annual_cost, f"{format_eur(costs.annual_cost.value)} / año")
    if costs.tracking_difference.value is not None:
        metric_card(
            right,
            costs.tracking_difference,
            f"{format_percent(costs.tracking_difference.value, 2)} / año",
        )
    coverage_note(costs.weighted_ter)
    st.markdown("**Por posición** (de mayor a menor coste)")
    st.markdown("\n".join(cost_line_text(line) for line in costs.lines))
    explain([costs.weighted_ter, costs.annual_cost, costs.tracking_difference])


def cost_line_text(line: CostLine) -> str:
    """One markdown bullet per position: a list wraps on a phone, a wide table does not."""
    name = short_fund_name(line.label)
    if line.currency_hedged:
        name += f" · {texts.HEDGED_LABEL}"
    weight = format_percent(line.weight, decimals=0)
    if line.ter is None:
        return f"- **{name}** · {weight} de la cartera · sin dato de TER"
    text = (
        f"- **{name}** · {weight} de la cartera · TER {format_percent(line.ter)} → "
        f"**{format_eur(line.annual_cost_eur)}/año** "
        f"({format_percent(line.share_of_cost, decimals=0)} del coste)"
    )
    if line.tracking_difference is not None:
        text += f" · diferencia con su índice {format_percent(line.tracking_difference, 2)}/año"
    return text
