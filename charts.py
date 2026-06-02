import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

# ─── Stockify Brand Colors ───────────────────
TEAL       = "#0EA5A0"
TEAL_LIGHT = "#5DD9D4"
CORAL      = "#F97316"
AMBER      = "#F59E0B"
PURPLE     = "#8B5CF6"
BG         = "#0F1117"
SURFACE    = "#1A1D2E"
TEXT       = "#E2E8F0"
MUTED      = "#64748B"
GREEN      = "#22C55E"
RED        = "#EF4444"

TEMPLATE = dict(
    layout=dict(
        plot_bgcolor=SURFACE,
        paper_bgcolor=SURFACE,
        font=dict(color=TEXT, family="Inter, sans-serif"),
        xaxis=dict(gridcolor="#2D3748", linecolor="#2D3748"),
        yaxis=dict(gridcolor="#2D3748", linecolor="#2D3748"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXT)),
        margin=dict(l=10, r=10, t=40, b=10),
    )
)


def apply_template(fig):
    fig.update_layout(**TEMPLATE["layout"])
    return fig


def chart_top_products(product_metrics: pd.DataFrame, n: int = 10):
    top = product_metrics.head(n).copy()
    top = top.sort_values("Total Revenue")

    colors = []
    for cls in top["ABC Class"]:
        if "A" in cls:
            colors.append(TEAL)
        elif "B" in cls:
            colors.append(AMBER)
        else:
            colors.append(MUTED)

    fig = go.Figure(go.Bar(
        y=top["Product"],
        x=top["Total Revenue"],
        orientation="h",
        marker_color=colors,
        text=top["Total Revenue"].apply(lambda v: f"₹{v:,.0f}"),
        textposition="outside",
        textfont=dict(color=TEXT, size=11),
    ))
    fig.update_layout(
        title=dict(text=f"Top {n} Products by Revenue", font=dict(size=16, color=TEXT)),
        xaxis_title="Revenue (₹)",
        height=max(300, n * 40),
        **TEMPLATE["layout"]
    )
    return fig


def chart_abc_pie(product_metrics: pd.DataFrame):
    abc = product_metrics.groupby("ABC Class")["Total Revenue"].sum().reset_index()
    fig = px.pie(
        abc,
        names="ABC Class",
        values="Total Revenue",
        color="ABC Class",
        color_discrete_map={
            "A – High Value": TEAL,
            "B – Medium Value": AMBER,
            "C – Low Value": MUTED,
        },
        hole=0.55,
    )
    fig.update_traces(textfont_size=13, pull=[0.04, 0, 0])
    fig.update_layout(
        title=dict(text="ABC Inventory Classification", font=dict(size=16, color=TEXT)),
        height=340,
        **TEMPLATE["layout"]
    )
    return fig


def chart_monthly_trend(monthly_trend: pd.DataFrame):
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(
            x=monthly_trend["Month"],
            y=monthly_trend["Revenue"],
            name="Monthly Revenue",
            marker_color=TEAL,
            opacity=0.7,
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=monthly_trend["Month"],
            y=monthly_trend["Revenue 3M MA"],
            name="3-Month Moving Avg",
            line=dict(color=CORAL, width=2.5, dash="dash"),
            mode="lines",
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=monthly_trend["Month"],
            y=monthly_trend["Units"],
            name="Units Sold",
            line=dict(color=AMBER, width=1.5),
            mode="lines+markers",
            marker=dict(size=4),
        ),
        secondary_y=True,
    )

    fig.update_layout(
        title=dict(text="Monthly Revenue & Units Trend", font=dict(size=16, color=TEXT)),
        height=380,
        **TEMPLATE["layout"]
    )
    fig.update_yaxes(title_text="Revenue (₹)", secondary_y=False, title_font=dict(color=TEAL))
    fig.update_yaxes(title_text="Units Sold", secondary_y=True, title_font=dict(color=AMBER))
    return fig


def chart_weekly_pattern(weekly_df: pd.DataFrame):
    fig = go.Figure(go.Bar(
        x=weekly_df["Day"],
        y=weekly_df["Avg Revenue"],
        marker=dict(
            color=weekly_df["Avg Revenue"],
            colorscale=[[0, SURFACE], [0.5, TEAL_LIGHT], [1, TEAL]],
            showscale=False,
        ),
        text=weekly_df["Avg Revenue"].apply(lambda v: f"₹{v:,.0f}"),
        textposition="outside",
        textfont=dict(color=TEXT, size=11),
    ))
    fig.update_layout(
        title=dict(text="Average Daily Revenue by Day of Week", font=dict(size=16, color=TEXT)),
        yaxis_title="Avg Revenue (₹)",
        height=320,
        **TEMPLATE["layout"]
    )
    return fig


def chart_category_breakdown(category_df: pd.DataFrame):
    fig = px.treemap(
        category_df,
        path=["Category"],
        values="Revenue",
        color="Revenue %",
        color_continuous_scale=[[0, SURFACE], [0.5, TEAL_LIGHT], [1, TEAL]],
        custom_data=["Revenue %", "Units"],
    )
    fig.update_traces(
        texttemplate="<b>%{label}</b><br>%{customdata[0]:.1f}%",
        textfont=dict(size=14),
    )
    fig.update_layout(
        title=dict(text="Revenue by Category", font=dict(size=16, color=TEXT)),
        height=340,
        **TEMPLATE["layout"]
    )
    return fig


def chart_forecast(historical_daily: pd.DataFrame, forecast_df: pd.DataFrame,
                   product_name: str, method: str):
    fig = go.Figure()

    # Historical
    fig.add_trace(go.Scatter(
        x=historical_daily["ds"],
        y=historical_daily["y"],
        mode="lines",
        name="Historical Sales",
        line=dict(color=TEAL, width=1.5),
    ))

    # Confidence interval
    fig.add_trace(go.Scatter(
        x=pd.concat([forecast_df["ds"], forecast_df["ds"][::-1]]),
        y=pd.concat([forecast_df["yhat_upper"], forecast_df["yhat_lower"][::-1]]),
        fill="toself",
        fillcolor=f"rgba(14,165,160,0.15)",
        line=dict(color="rgba(255,255,255,0)"),
        name="Confidence Range",
        showlegend=True,
    ))

    # Forecast line
    fig.add_trace(go.Scatter(
        x=forecast_df["ds"],
        y=forecast_df["yhat"],
        mode="lines",
        name=f"Forecast ({method.replace('_', ' ').title()})",
        line=dict(color=CORAL, width=2, dash="dot"),
    ))

    # Vertical divider
    if len(historical_daily) > 0:
        split_date = str(historical_daily["ds"].max())
        fig.add_shape(
            type="line", x0=split_date, x1=split_date,
            y0=0, y1=1, xref="x", yref="paper",
            line=dict(color=MUTED, dash="dash", width=1.5),
        )
        fig.add_annotation(
            x=split_date, y=0.98, xref="x", yref="paper",
            text="◀ Actual | Forecast ▶",
            showarrow=False, font=dict(color=MUTED, size=10),
            xanchor="center",
        )

    fig.update_layout(
        title=dict(text=f"30-Day Demand Forecast: {product_name}", font=dict(size=16, color=TEXT)),
        xaxis_title="Date",
        yaxis_title="Units Sold",
        height=380,
        **TEMPLATE["layout"]
    )
    return fig


def chart_slow_movers(slow_df: pd.DataFrame):
    if len(slow_df) == 0:
        return None

    color_map = {"🔴 Critical": RED, "🟡 Watch": AMBER, "🟠 Slow": CORAL}
    slow_sorted = slow_df.sort_values("Total Units", ascending=True).head(12)

    fig = go.Figure(go.Bar(
        y=slow_sorted["Product"],
        x=slow_sorted["Total Units"],
        orientation="h",
        marker_color=[color_map.get(r, MUTED) for r in slow_sorted["Risk"]],
        text=slow_sorted["Total Units"].apply(lambda v: f"{int(v)} units"),
        textposition="outside",
        textfont=dict(color=TEXT, size=11),
    ))
    fig.update_layout(
        title=dict(text="⚠️ Slow-Moving Products", font=dict(size=16, color=TEXT)),
        xaxis_title="Total Units Sold",
        height=max(300, len(slow_sorted) * 38),
        **TEMPLATE["layout"]
    )
    return fig
