"""Plotly figures for the app. Each function takes data and returns a figure."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

# A colourblind-safe order. Colour follows the series, so keep this mapping fixed.
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
SERIES_COLOURS = {
    "Policy rate": BLUE,
    "5-year GoC bond yield": ORANGE,
    "Posted 5-year mortgage rate": AQUA,
}
GRID = "rgba(128,128,128,0.2)"
REFERENCE = "rgba(128,128,128,0.9)"  # dotted reference lines
NEUTRAL = "#9c9c9c"  # the "today" bar, so the scenarios stand out


def _base_layout(fig: go.Figure, height: int = 340) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=30, b=10),
        hovermode="x unified",
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


def scenario_bars(table: pd.DataFrame, old_payment: float) -> go.Figure:
    """Today's payment (grey) next to the payment under each renewal rate (blue)."""
    labels = ["Today"] + [f"{rate:.2%}" for rate in table["renewal_rate"]]
    payments = [old_payment] + list(table["new_payment"])
    changes = [0.0] + list(table["change_pct"])
    fig = go.Figure(
        go.Bar(
            x=labels,
            y=payments,
            marker=dict(color=[NEUTRAL] + [BLUE] * len(table), cornerradius=4),
            text=[f"${p:,.0f}" for p in payments],
            textposition="outside",
            textfont=dict(size=12),
            constraintext="none",
            cliponaxis=False,
            customdata=changes,
            hovertemplate="$%{y:,.0f} a month (%{customdata:+.0%})<extra></extra>",
        )
    )
    fig.update_layout(bargap=0.5)
    fig.update_xaxes(title_text="Renewal rate", type="category")
    fig.update_yaxes(
        title_text="Monthly payment",
        tickprefix="$",
        tickformat=",.0f",
        range=[0, max(payments) * 1.15],
    )
    return _base_layout(fig)


def payment_curve(table: pd.DataFrame, old_payment: float, base_rate: float) -> go.Figure:
    """New payment across a continuous range of renewal rates."""
    fig = go.Figure(
        go.Scatter(
            x=table["renewal_rate"],
            y=table["new_payment"],
            mode="lines",
            line=dict(color=BLUE, width=2),
            customdata=table["change_pct"],
            hovertemplate="$%{y:,.0f} a month (%{customdata:+.0%})<extra></extra>",
        )
    )
    fig.add_hline(
        y=old_payment,
        line=dict(color=REFERENCE, dash="dot", width=1.5),
        annotation_text=f"Payment today ${old_payment:,.0f}",
        annotation_position="bottom right",
    )
    fig.add_vline(
        x=base_rate,
        line=dict(color=REFERENCE, dash="dot", width=1.5),
        annotation_text=f"Base case {base_rate:.2%}",
        annotation_position="top left",
    )
    fig.update_xaxes(title_text="Renewal rate", tickformat=".0%")
    fig.update_yaxes(title_text="Monthly payment", tickprefix="$", tickformat=",.0f")
    return _base_layout(fig)


def rate_history(rates: pd.DataFrame) -> go.Figure:
    """Policy rate, 5-year bond yield and posted mortgage rate over time."""
    fig = go.Figure()
    for name, colour in SERIES_COLOURS.items():
        series = rates[rates["series"] == name]
        if series.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=series["date"],
                y=series["value"],
                name=name,
                mode="lines",
                line=dict(color=colour, width=2),
                hovertemplate="%{y:.2f}%",
            )
        )
    fig.update_yaxes(title_text="Rate", ticksuffix="%", rangemode="tozero")
    fig = _base_layout(fig, height=380)
    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig
