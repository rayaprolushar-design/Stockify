"""
Stockify v2 — AI-Powered Retail Inventory Intelligence
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import timedelta
import os

from analytics import (
    load_and_clean,
    compute_summary_kpis,
    compute_product_metrics,
    compute_monthly_trend,
    compute_weekly_pattern,
    compute_category_breakdown,
    detect_slow_movers,
    forecast_product,
    compute_reorder_alerts,
    build_ai_context,
    get_ai_insights,
)
from charts import (
    chart_top_products,
    chart_abc_pie,
    chart_monthly_trend,
    chart_weekly_pattern,
    chart_category_breakdown,
    chart_forecast,
    chart_slow_movers,
    TEAL, CORAL, AMBER, GREEN, RED, SURFACE, TEXT, MUTED,
)
from sample_data import generate_sample_data

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="Stockify — Retail AI",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  GLOBAL CSS
# ─────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0F1117;
    color: #E2E8F0;
}

/* Hero header */
.hero {
    background: linear-gradient(135deg, #0EA5A0 0%, #065F5B 60%, #0F1117 100%);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.hero::after {
    content: '';
    position: absolute;
    top: -40%;
    right: -5%;
    width: 350px;
    height: 350px;
    background: rgba(255,255,255,0.04);
    border-radius: 50%;
}
.hero h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.2rem;
    font-weight: 700;
    margin: 0 0 0.3rem 0;
    color: #fff;
}
.hero p {
    color: rgba(255,255,255,0.75);
    font-size: 1rem;
    margin: 0;
}

/* KPI Cards */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin: 1.5rem 0;
}
.kpi-card {
    background: #1A1D2E;
    border: 1px solid rgba(14,165,160,0.2);
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    position: relative;
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: 12px 12px 0 0;
    background: linear-gradient(90deg, #0EA5A0, #5DD9D4);
}
.kpi-label { font-size: 0.75rem; color: #64748B; text-transform: uppercase; letter-spacing: 0.08em; }
.kpi-value { font-family: 'Space Grotesk', sans-serif; font-size: 1.7rem; font-weight: 700; color: #E2E8F0; margin: 0.2rem 0; }
.kpi-sub { font-size: 0.78rem; color: #64748B; }
.kpi-badge-up { color: #22C55E; font-weight: 600; }
.kpi-badge-down { color: #EF4444; font-weight: 600; }

/* Section headers */
.section-header {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.15rem;
    font-weight: 600;
    color: #E2E8F0;
    border-left: 3px solid #0EA5A0;
    padding-left: 0.75rem;
    margin: 1.5rem 0 0.75rem 0;
}

/* AI Insight box */
.ai-box {
    background: linear-gradient(135deg, #1A1D2E 0%, #111827 100%);
    border: 1px solid rgba(14,165,160,0.35);
    border-radius: 14px;
    padding: 1.5rem 1.8rem;
    position: relative;
}
.ai-box::before {
    content: '✦ STOCKIFY AI';
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    color: #0EA5A0;
    position: absolute;
    top: -10px;
    left: 20px;
    background: #0F1117;
    padding: 0 8px;
}

/* Alert rows */
.alert-row {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    background: #1A1D2E;
    border-radius: 8px;
    padding: 0.6rem 1rem;
    margin-bottom: 0.4rem;
    border-left: 4px solid #0EA5A0;
}

/* Tab styling */
[data-testid="stTabs"] button {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;
    font-size: 0.9rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid rgba(14,165,160,0.15);
}

/* Divider */
hr { border-color: rgba(14,165,160,0.15); }

/* Metric delta override */
[data-testid="stMetric"] label { color: #64748B !important; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  SESSION STATE
# ─────────────────────────────────────────────

for key in ["df", "col_map", "kpis", "product_metrics", "monthly_trend",
            "weekly_pattern", "category_df", "slow_movers",
            "ai_insights", "data_loaded"]:
    if key not in st.session_state:
        st.session_state[key] = None

if "data_loaded" not in st.session_state:
    st.session_state.data_loaded = False


# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 1rem 0 1.5rem 0;'>
        <div style='font-family:Space Grotesk; font-size:1.6rem; font-weight:700; color:#0EA5A0;'>📦 Stockify</div>
        <div style='font-size:0.75rem; color:#64748B; margin-top:0.2rem;'>AI Inventory Intelligence</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 📂 Data Source")
    data_mode = st.radio(
        "",
        ["📁 Upload My Data", "🎯 Try Sample Data"],
        label_visibility="collapsed"
    )

    st.markdown("---")

    if data_mode == "📁 Upload My Data":
        uploaded = st.file_uploader(
            "Upload Sales File",
            type=["csv", "xlsx", "xls"],
            help="CSV or Excel with Date, Product, Quantity, Revenue columns"
        )
        st.markdown("""
        <div style='font-size:0.75rem; color:#64748B; margin-top:0.5rem;'>
        ✅ Required columns: <b>Date, Product, Quantity, Revenue</b><br>
        ✅ Optional: Category, Unit Price<br>
        ✅ Supports: Vyapar, Tally, custom exports
        </div>
        """, unsafe_allow_html=True)
    else:
        uploaded = None

    st.markdown("---")
    st.markdown("### 🤖 AI Insights")
    api_key = st.text_input(
        "Anthropic API Key",
        type="password",
        placeholder="sk-ant-...",
        help="Get your key at console.anthropic.com",
    )
    enable_ai = bool(api_key.strip()) if api_key else False

    if enable_ai:
        st.success("✅ AI Insights enabled")
    else:
        st.info("💡 Add API key to unlock AI-generated plain-English insights")

    st.markdown("---")
    st.markdown("### ⚙️ Forecast Settings")
    forecast_days = st.slider("Forecast horizon (days)", 7, 60, 30)
    top_n_products = st.slider("Products to forecast", 1, 5, 3)

    st.markdown("---")
    st.markdown("""
    <div style='font-size:0.72rem; color:#475569; text-align:center;'>
    Stockify v2.0 · Built for Indian Retailers<br>
    <span style='color:#0EA5A0;'>stockify.in</span>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  HERO HEADER
# ─────────────────────────────────────────────

st.markdown("""
<div class='hero'>
    <h1>📦 Stockify — Retail AI</h1>
    <p>Turn your daily sales data into smart inventory decisions. No spreadsheet skills needed.</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  DATA LOADING
# ─────────────────────────────────────────────

load_trigger = False

if data_mode == "🎯 Try Sample Data":
    if not st.session_state.data_loaded or st.session_state.get("_mode") != "sample":
        load_trigger = True
        st.session_state["_mode"] = "sample"

elif data_mode == "📁 Upload My Data" and uploaded is not None:
    if not st.session_state.data_loaded or st.session_state.get("_file") != uploaded.name:
        load_trigger = True
        st.session_state["_file"] = uploaded.name
        st.session_state["_mode"] = "upload"


if load_trigger:
    with st.spinner("🔄 Loading and analysing your data..."):
        try:
            if data_mode == "🎯 Try Sample Data":
                raw_df = generate_sample_data()
                col_map = {
                    "date": "Date",
                    "product": "Product",
                    "quantity": "Quantity Sold",
                    "revenue": "Revenue (₹)",
                    "category": "Category",
                    "unit_price": "Unit Price (₹)",
                }
                warnings_list = []
            else:
                raw_df, col_map, warnings_list = load_and_clean(uploaded)

            for w in warnings_list:
                st.warning(w)

            # Run all analytics
            kpis           = compute_summary_kpis(raw_df, col_map)
            product_metrics = compute_product_metrics(raw_df, col_map)
            monthly_trend   = compute_monthly_trend(raw_df, col_map)
            weekly_pattern  = compute_weekly_pattern(raw_df, col_map)
            category_df     = compute_category_breakdown(raw_df, col_map)
            slow_movers     = detect_slow_movers(product_metrics)

            # Store in session
            st.session_state.df              = raw_df
            st.session_state.col_map         = col_map
            st.session_state.kpis            = kpis
            st.session_state.product_metrics = product_metrics
            st.session_state.monthly_trend   = monthly_trend
            st.session_state.weekly_pattern  = weekly_pattern
            st.session_state.category_df     = category_df
            st.session_state.slow_movers     = slow_movers
            st.session_state.data_loaded     = True
            st.session_state.ai_insights     = None  # reset on new data

        except Exception as e:
            st.error(f"❌ Error loading data: {e}")
            st.stop()


# ─────────────────────────────────────────────
#  LANDING (no data yet)
# ─────────────────────────────────────────────

if not st.session_state.data_loaded:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div style='background:#1A1D2E; border-radius:12px; padding:1.5rem; text-align:center;'>
            <div style='font-size:2rem;'>📊</div>
            <div style='font-family:Space Grotesk; font-weight:600; margin:0.5rem 0;'>Smart Analytics</div>
            <div style='font-size:0.85rem; color:#64748B;'>ABC classification, slow-mover detection, trend analysis</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div style='background:#1A1D2E; border-radius:12px; padding:1.5rem; text-align:center;'>
            <div style='font-size:2rem;'>🔮</div>
            <div style='font-family:Space Grotesk; font-weight:600; margin:0.5rem 0;'>Demand Forecasting</div>
            <div style='font-size:0.85rem; color:#64748B;'>30-day product-level forecasts powered by Prophet AI</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div style='background:#1A1D2E; border-radius:12px; padding:1.5rem; text-align:center;'>
            <div style='font-size:2rem;'>🤖</div>
            <div style='font-family:Space Grotesk; font-weight:600; margin:0.5rem 0;'>AI Insights</div>
            <div style='font-size:0.85rem; color:#64748B;'>Plain-English action plan generated by Claude AI</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.info("👈 **Get started:** Upload your sales CSV/Excel file or click 'Try Sample Data' in the sidebar.")
    st.stop()


# ─────────────────────────────────────────────
#  MAIN DASHBOARD (data loaded)
# ─────────────────────────────────────────────

kpis            = st.session_state.kpis
product_metrics = st.session_state.product_metrics
monthly_trend   = st.session_state.monthly_trend
weekly_pattern  = st.session_state.weekly_pattern
category_df     = st.session_state.category_df
slow_movers     = st.session_state.slow_movers
df              = st.session_state.df
col_map         = st.session_state.col_map

# ── Sample data badge ──
if st.session_state.get("_mode") == "sample":
    st.info("📋 **Sample Data Mode** — Using 17 months of simulated Indian retail data. Upload your own file to analyse your actual store.")

# ── KPI Cards ──
st.markdown("<div class='section-header'>📊 Overview</div>", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric(
        "Total Revenue",
        f"₹{kpis['total_revenue']:,.0f}",
        delta=f"{kpis['mom_growth']:+.1f}% MoM" if kpis["mom_growth"] is not None else None,
    )
with c2:
    st.metric("Total Units Sold", f"{kpis['total_units']:,}")
with c3:
    st.metric("Unique Products", kpis["total_products"])
with c4:
    st.metric("Avg Daily Revenue", f"₹{kpis['avg_daily_rev']:,.0f}")

st.markdown(f"""
<div style='font-size:0.8rem; color:#64748B; margin-bottom:1rem;'>
📅 Data period: <b>{kpis['date_min'].strftime('%d %b %Y')}</b> → <b>{kpis['date_max'].strftime('%d %b %Y')}</b>
&nbsp;({kpis['date_range_days']} days)
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ── AI INSIGHTS SECTION ──
st.markdown("<div class='section-header'>🤖 AI Analyst</div>", unsafe_allow_html=True)

if enable_ai:
    if st.session_state.ai_insights is None:
        if st.button("✨ Generate AI Insights", type="primary", use_container_width=False):
            with st.spinner("🤖 AI Analyst is reading your data..."):
                try:
                    context = build_ai_context(kpis, product_metrics, monthly_trend,
                                               slow_movers, category_df)
                    insights = get_ai_insights(context, api_key.strip())
                    st.session_state.ai_insights = insights
                    st.rerun()
                except Exception as e:
                    st.error(f"AI error: {e}")
    else:
        st.markdown("<div class='ai-box'>", unsafe_allow_html=True)
        st.markdown(st.session_state.ai_insights)
        st.markdown("</div>", unsafe_allow_html=True)
        if st.button("🔄 Regenerate Insights"):
            st.session_state.ai_insights = None
            st.rerun()
else:
    st.markdown("""
    <div style='background:#1A1D2E; border:1px dashed #334155; border-radius:12px;
         padding:1.2rem 1.5rem; color:#64748B; font-size:0.9rem;'>
    🤖 <b>AI Insights locked</b> — Add your Anthropic API key in the sidebar to unlock plain-English
    inventory recommendations, action plans, and trend explanations generated by Claude AI.
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ── TABS ──
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📦 Products", "📈 Trends", "🔮 Forecasting", "⚠️ Alerts", "🗂️ Raw Data"
])


# ────────────────────────────
#  TAB 1: PRODUCTS
# ────────────────────────────

with tab1:
    col_a, col_b = st.columns([2, 1])

    with col_a:
        n_show = st.slider("Show top N products", 5, min(20, len(product_metrics)), 10, key="topn")
        st.plotly_chart(chart_top_products(product_metrics, n=n_show), use_container_width=True)

    with col_b:
        st.plotly_chart(chart_abc_pie(product_metrics), use_container_width=True)

        st.markdown("<div class='section-header' style='font-size:0.9rem;'>ABC Legend</div>",
                    unsafe_allow_html=True)
        st.markdown("""
        <div style='font-size:0.82rem; color:#94A3B8; line-height:1.8;'>
        🟢 <b>A – High Value:</b> Top 70% of revenue. Always in stock.<br>
        🟡 <b>B – Medium Value:</b> Next 20%. Monitor regularly.<br>
        ⚫ <b>C – Low Value:</b> Bottom 10%. Review stocking.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("<div class='section-header'>All Products Table</div>", unsafe_allow_html=True)

    display_cols = ["Product", "Total Units", "Total Revenue", "Revenue Share %",
                    "Avg Daily Units", "ABC Class"]
    if "Category" in product_metrics.columns:
        display_cols.insert(1, "Category")

    st.dataframe(
        product_metrics[display_cols].style.format({
            "Total Revenue": "₹{:,.0f}",
            "Revenue Share %": "{:.1f}%",
            "Avg Daily Units": "{:.1f}",
        }).background_gradient(subset=["Total Revenue"], cmap="YlGn"),
        use_container_width=True,
        height=400,
    )


# ────────────────────────────
#  TAB 2: TRENDS
# ────────────────────────────

with tab2:
    st.plotly_chart(chart_monthly_trend(monthly_trend), use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.plotly_chart(chart_weekly_pattern(weekly_pattern), use_container_width=True)
    with col_b:
        if category_df is not None:
            st.plotly_chart(chart_category_breakdown(category_df), use_container_width=True)
        else:
            st.info("No 'Category' column detected in your data. Add a Category column to see this chart.")

    # Top product monthly trend
    st.markdown("<div class='section-header'>Product-Level Monthly Trend</div>",
                unsafe_allow_html=True)
    all_products = product_metrics["Product"].tolist()
    selected_products = st.multiselect(
        "Select products to compare",
        all_products,
        default=all_products[:4],
        max_selections=6,
    )

    if selected_products:
        date_col = col_map["date"]
        qty_col  = col_map["quantity"]
        prod_col = col_map["product"]

        filtered = df[df[prod_col].isin(selected_products)].copy()
        filtered["_month"] = filtered[date_col].dt.to_period("M")
        pivot = filtered.groupby(["_month", prod_col])[qty_col].sum().reset_index()
        pivot["Month"] = pivot["_month"].dt.to_timestamp()

        import plotly.express as px
        fig_line = px.line(
            pivot, x="Month", y=qty_col, color=prod_col,
            title="Monthly Units — Product Comparison",
            labels={qty_col: "Units Sold", prod_col: "Product"},
            template="plotly_dark",
        )
        fig_line.update_layout(
            plot_bgcolor="#1A1D2E", paper_bgcolor="#1A1D2E",
            font=dict(color="#E2E8F0"),
            legend=dict(bgcolor="rgba(0,0,0,0)"),
        )
        st.plotly_chart(fig_line, use_container_width=True)


# ────────────────────────────
#  TAB 3: FORECASTING
# ────────────────────────────

with tab3:
    st.markdown("""
    <div style='background:#1A1D2E; border-radius:10px; padding:1rem 1.3rem; margin-bottom:1rem;
         border-left:4px solid #0EA5A0; font-size:0.88rem; color:#94A3B8;'>
    🔮 <b>How it works:</b> Uses Facebook Prophet for time-series forecasting when 14+ days of data exist.
    Falls back to moving-average if data is sparse. Confidence bands show ±1σ range.
    </div>
    """, unsafe_allow_html=True)

    all_products  = product_metrics["Product"].tolist()
    default_prods = all_products[:min(top_n_products, len(all_products))]
    forecast_products = st.multiselect(
        "Select products to forecast",
        all_products,
        default=default_prods,
        max_selections=5,
    )

    if forecast_products:
        if st.button("🔮 Run Forecasts", type="primary"):
            date_col = col_map["date"]
            qty_col  = col_map["quantity"]
            prod_col = col_map["product"]

            forecast_results = {}
            progress = st.progress(0)

            for i, prod in enumerate(forecast_products):
                with st.spinner(f"Forecasting {prod}..."):
                    fc_df, method = forecast_product(df, col_map, prod, periods=forecast_days)
                    forecast_results[prod] = (fc_df, method)
                    progress.progress((i + 1) / len(forecast_products))

            progress.empty()
            st.session_state["forecast_results"] = forecast_results

        if "forecast_results" in st.session_state and st.session_state["forecast_results"]:
            forecast_results = st.session_state["forecast_results"]

            for prod, (fc_df, method) in forecast_results.items():
                if fc_df is None:
                    st.warning(f"⚠️ {prod}: insufficient historical data for forecasting (need 14+ days).")
                    continue

                # Historical daily
                prod_hist = df[df[col_map["product"]] == prod].groupby(col_map["date"])[col_map["quantity"]].sum().reset_index()
                prod_hist.columns = ["ds", "y"]

                # Future only
                future_fc = fc_df[fc_df["ds"] > prod_hist["ds"].max()]

                col_l, col_r = st.columns([3, 1])
                with col_l:
                    st.plotly_chart(chart_forecast(prod_hist, future_fc, prod, method),
                                    use_container_width=True)
                with col_r:
                    avg_forecast = future_fc["yhat"].mean()
                    total_forecast = future_fc["yhat"].sum()
                    hist_avg = prod_hist["y"].tail(30).mean()
                    change = ((avg_forecast - hist_avg) / max(hist_avg, 0.01)) * 100

                    st.markdown(f"""
                    <div style='background:#1A1D2E; border-radius:10px; padding:1.2rem; margin-top:1rem;'>
                        <div style='font-family:Space Grotesk; font-weight:600; margin-bottom:0.8rem;'>{prod}</div>
                        <div style='font-size:0.78rem; color:#64748B;'>Method</div>
                        <div style='font-size:0.95rem; margin-bottom:0.8rem;'>{method.replace("_", " ").title()}</div>
                        <div style='font-size:0.78rem; color:#64748B;'>Avg Daily Forecast</div>
                        <div style='font-family:Space Grotesk; font-size:1.4rem; font-weight:700;
                             color:#0EA5A0; margin-bottom:0.8rem;'>{avg_forecast:.1f} units</div>
                        <div style='font-size:0.78rem; color:#64748B;'>Total {forecast_days}-Day Est.</div>
                        <div style='font-size:1.1rem; font-weight:600; margin-bottom:0.8rem;'>{int(total_forecast)} units</div>
                        <div style='font-size:0.78rem; color:#64748B;'>vs Last 30 Days</div>
                        <div style='font-size:1rem; font-weight:600;
                             color:{"#22C55E" if change >= 0 else "#EF4444"};'>{change:+.1f}%</div>
                    </div>
                    """, unsafe_allow_html=True)
    else:
        st.info("Select products above and click 'Run Forecasts' to see demand predictions.")


# ────────────────────────────
#  TAB 4: ALERTS
# ────────────────────────────

with tab4:
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("<div class='section-header'>⚠️ Slow-Moving Products</div>",
                    unsafe_allow_html=True)

        if len(slow_movers) > 0:
            fig_slow = chart_slow_movers(slow_movers)
            if fig_slow:
                st.plotly_chart(fig_slow, use_container_width=True)

            st.markdown("**Recommended Actions:**")
            for _, row in slow_movers.head(5).iterrows():
                risk_color = {"🔴 Critical": "#EF4444",
                              "🟡 Watch": "#F59E0B",
                              "🟠 Slow": "#F97316"}.get(row["Risk"], "#64748B")
                st.markdown(f"""
                <div style='background:#1A1D2E; border-left:4px solid {risk_color};
                     border-radius:8px; padding:0.7rem 1rem; margin-bottom:0.4rem;'>
                    <b>{row['Product']}</b> &nbsp;
                    <span style='color:{risk_color}; font-size:0.85rem;'>{row['Risk']}</span><br>
                    <span style='font-size:0.8rem; color:#94A3B8;'>
                    {int(row['Total Units'])} units sold · 
                    Consider: discount, bundle, or reduce reorder qty
                    </span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("🎉 No critically slow-moving products detected!")

    with col_b:
        st.markdown("<div class='section-header'>📋 Reorder Recommendations</div>",
                    unsafe_allow_html=True)

        # Build forecast map if available
        fc_map = None
        if "forecast_results" in st.session_state and st.session_state["forecast_results"]:
            fc_map = {}
            for prod, (fc_df, _) in st.session_state["forecast_results"].items():
                if fc_df is not None:
                    fc_map[prod] = fc_df["yhat"].mean()

        reorder_df = compute_reorder_alerts(product_metrics, fc_map)

        for _, row in reorder_df.head(12).iterrows():
            status_color = {"🔴 Order Now": "#EF4444",
                            "🟡 Order Soon": "#F59E0B",
                            "🟢 OK": "#22C55E"}.get(row["Status"], "#64748B")
            st.markdown(f"""
            <div style='background:#1A1D2E; border-radius:8px; padding:0.6rem 1rem;
                 margin-bottom:0.4rem; display:flex; justify-content:space-between;'>
                <div>
                    <b style='font-size:0.9rem;'>{row['Product']}</b>
                    <span style='font-size:0.75rem; color:#64748B; margin-left:0.5rem;'>{row['ABC Class'][:1]}-class</span><br>
                    <span style='font-size:0.78rem; color:#94A3B8;'>
                        Reorder at: <b>{row['Reorder Point (units)']} units</b> ·
                        Suggest: <b>{row['Suggested Order (units)']} units</b>
                    </span>
                </div>
                <div style='color:{status_color}; font-weight:600; font-size:0.85rem;
                     align-self:center; white-space:nowrap;'>{row['Status']}</div>
            </div>
            """, unsafe_allow_html=True)


# ────────────────────────────
#  TAB 5: RAW DATA
# ────────────────────────────

with tab5:
    st.markdown(f"**{len(df):,} rows** · Columns: {list(df.columns)}")

    col_filter, col_date = st.columns(2)
    with col_filter:
        prod_filter = st.multiselect(
            "Filter by product",
            df[col_map["product"]].unique().tolist(),
            default=[],
            key="raw_filter"
        )
    with col_date:
        if kpis:
            date_range = st.date_input(
                "Date range",
                value=(kpis["date_min"].date(), kpis["date_max"].date()),
                key="raw_dates"
            )

    filtered_df = df.copy()
    if prod_filter:
        filtered_df = filtered_df[filtered_df[col_map["product"]].isin(prod_filter)]
    if len(date_range) == 2:
        filtered_df = filtered_df[
            (filtered_df[col_map["date"]].dt.date >= date_range[0]) &
            (filtered_df[col_map["date"]].dt.date <= date_range[1])
        ]

    st.dataframe(filtered_df, use_container_width=True, height=450)

    csv_data = filtered_df.to_csv(index=False).encode()
    st.download_button(
        "⬇️ Download Filtered Data as CSV",
        csv_data,
        "stockify_export.csv",
        "text/csv",
        type="secondary",
    )
