"""Shared chart builders for the Streamlit dashboard."""

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

NAVY = "#C7240F"
BLUE = "#eb0fbb"
PALETTE = [BLUE, "#3978d4", "#5b9bd5", "#8bb8e8", "#b7d3f2"]


def bar_chart(
    data: pd.DataFrame,
    x: str,
    y: str,
    *,
    title: str,
    color: str | None = None,
    horizontal: bool = False,
) -> go.Figure:
    """Create a consistently styled interactive bar chart."""
    figure = px.bar(
        data,
        x=y if horizontal else x,
        y=x if horizontal else y,
        color=color,
        orientation="h" if horizontal else "v",
        title=title,
        color_discrete_sequence=PALETTE,
        labels={
            y: y.replace("_", " ").title(),
            x: x.replace("_", " ").title(),
        },
    )
    figure.update_traces(
        texttemplate="%{x:,.3s}" if horizontal else "%{y:,.3s}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "%{y}<br>%{x:,.2f}<extra></extra>"
            if horizontal
            else "%{x}<br>%{y:,.2f}<extra></extra>"
        ),
    )
    figure.update_layout(
        template="plotly_white",
        title=dict(font=dict(size=18, color=NAVY)),
        font=dict(family="Arial, sans-serif", color="#334e68", size=12),
        margin=dict(l=20, r=26, t=60, b=32),
        legend_title_text="",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color="#334e68"),
        ),
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
    )
    figure.update_xaxes(
        title_font=dict(color=NAVY, size=12),
        tickfont=dict(color="#486581"),
        gridcolor="#e8eff7",
        zerolinecolor="#ccd8e5",
    )
    figure.update_yaxes(
        title_font=dict(color=NAVY, size=12),
        tickfont=dict(color="#486581"),
        gridcolor="#e8eff7",
        zerolinecolor="#ccd8e5",
    )
    if horizontal:
        figure.update_xaxes(title_text=y.replace("_", " ").title())
        figure.update_yaxes(title_text=x.replace("_", " ").title())
    return figure


def revenue_histogram(data: pd.DataFrame) -> plt.Figure:
    """Create a Matplotlib distribution plot for order-line revenue."""
    figure, axis = plt.subplots(
        figsize=(8, 3.2), constrained_layout=True, facecolor="#ffffff"
    )
    axis.set_facecolor("#ffffff")
    axis.hist(
        data["revenue"],
        bins=min(12, max(4, len(data) // 2)),
        color=BLUE,
        edgecolor="#ffffff",
        linewidth=0.8,
    )
    axis.set_title("Revenue distribution", color=NAVY, fontsize=13, weight="bold")
    axis.set_xlabel("Revenue")
    axis.set_ylabel("Sales lines")
    axis.tick_params(colors="#486581")
    axis.grid(axis="y", color="#e8eff7", linewidth=0.8)
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color("#ccd8e5")
    return figure


def monthly_trend_chart(monthly: pd.DataFrame, forecast: pd.DataFrame | None) -> go.Figure:
    """Plot monthly historical revenue and an optional labeled estimate."""
    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=monthly["month"],
            y=monthly["revenue"],
            name="Historical",
            mode="lines+markers",
            line=dict(color=BLUE, width=3),
            marker=dict(size=7),
            hovertemplate="%{x|%b %Y}<br>Revenue: %{y:,.2f}<extra>Historical</extra>",
        )
    )
    if forecast is not None:
        last_actual = monthly.iloc[-1]
        figure.add_trace(
            go.Scatter(
                x=[last_actual["month"], forecast.iloc[0]["month"]],
                y=[last_actual["revenue"], forecast.iloc[0]["revenue"]],
                name="Estimated",
                mode="lines+markers",
                line=dict(color="#8a5a00", dash="dash", width=2),
                marker=dict(size=7),
                hovertemplate="%{x|%b %Y}<br>Estimated: %{y:,.2f}<extra>Estimate</extra>",
            )
        )
    figure.update_layout(
        title=dict(text="Monthly revenue", font=dict(size=18, color=NAVY)),
        template="plotly_white",
        xaxis_title="Order month",
        yaxis_title="Revenue (source units)",
        font=dict(family="Arial, sans-serif", color="#334e68", size=12),
        margin=dict(l=20, r=20, t=62, b=38),
        legend_title_text="",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color="#334e68"),
        ),
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
    )
    figure.update_xaxes(
        tickformat="%b %Y",
        tickfont=dict(color="#486581"),
        title_font=dict(color=NAVY),
        gridcolor="#e8eff7",
    )
    figure.update_yaxes(
        tickfont=dict(color="#486581"),
        title_font=dict(color=NAVY),
        gridcolor="#e8eff7",
        rangemode="tozero",
    )
    return figure
