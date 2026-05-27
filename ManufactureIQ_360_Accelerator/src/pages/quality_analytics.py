import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from src.db.connector import load_quality_data
from src.ui_helpers import kpi_card, page_header, section_header, PLOTLY_LAYOUT, COLOR_PALETTE


def render_quality_analytics():
    page_header(
        "Quality Analytics",
        "Batch-level defect tracking, yield analysis, and SPC control charts"
    )

    df = load_quality_data()
    if df.empty:
        st.warning("Quality data not available.")
        return

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")

    # --- KPIs ---
    avg_defect_rate   = df["defect_rate_pct"].mean()
    avg_fpy           = df["first_pass_yield_pct"].mean()
    total_scrap       = int(df["scrap_units"].sum())
    total_rework      = int(df["rework_units"].sum())
    total_batches     = len(df)
    high_defect_batches = int((df["defect_rate_pct"] > 5).sum())

    section_header("Quality KPIs")
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        kpi_card("Avg Defect Rate", f"{avg_defect_rate:.2f}%", "-0.3 pp MoM", "down")
    with c2:
        kpi_card("First Pass Yield", f"{avg_fpy:.1f}%", "+0.8 pp MoM", "up")
    with c3:
        kpi_card("Total Scrap Units", f"{total_scrap:,}", "YTD", "flat")
    with c4:
        kpi_card("Total Rework Units", f"{total_rework:,}", "YTD", "flat")
    with c5:
        kpi_card("Batches Analyzed", f"{total_batches:,}", "in date range", "flat")
    with c6:
        kpi_card("High-Defect Batches", str(high_defect_batches), ">5% threshold", "down")

    st.markdown("<br>", unsafe_allow_html=True)

    # --- Trend & Distribution ---
    section_header("Defect Rate Trends and Distribution")
    col_a, col_b = st.columns(2)

    with col_a:
        daily = df.groupby("date")["defect_rate_pct"].mean().reset_index()
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily["date"], y=daily["defect_rate_pct"],
            name="Avg Defect Rate", mode="lines",
            line=dict(color="#f87171", width=2),
            fill="tozeroy", fillcolor="rgba(248,113,113,0.08)"
        ))
        fig.add_hline(y=5.0, line_dash="dash", line_color="#f59e0b", annotation_text="Target ≤5%")
        fig.update_layout(title="Daily Avg Defect Rate (%)", **PLOTLY_LAYOUT)
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        fig2 = px.histogram(
            df, x="defect_rate_pct", nbins=30,
            title="Defect Rate Distribution",
            color_discrete_sequence=["#3b82f6"]
        )
        fig2.add_vline(x=avg_defect_rate, line_dash="dash", line_color="#f59e0b",
                       annotation_text=f"Mean {avg_defect_rate:.2f}%")
        fig2.update_layout(**PLOTLY_LAYOUT)
        st.plotly_chart(fig2, use_container_width=True)

    # --- By Product Line ---
    section_header("Performance by Product Line")
    col_c, col_d = st.columns(2)

    with col_c:
        line_summary = df.groupby("product_line").agg(
            avg_defect=("defect_rate_pct", "mean"),
            avg_fpy=("first_pass_yield_pct", "mean"),
            total_scrap=("scrap_units", "sum"),
        ).reset_index()
        fig3 = px.bar(line_summary, x="product_line", y="avg_defect",
                      title="Avg Defect Rate by Product Line (%)",
                      color="product_line", color_discrete_sequence=COLOR_PALETTE)
        fig3.update_layout(**PLOTLY_LAYOUT, showlegend=False)
        st.plotly_chart(fig3, use_container_width=True)

    with col_d:
        fig4 = px.box(df, x="product_line", y="first_pass_yield_pct",
                      title="First Pass Yield Distribution by Line (%)",
                      color="product_line", color_discrete_sequence=COLOR_PALETTE)
        fig4.update_layout(**PLOTLY_LAYOUT, showlegend=False)
        st.plotly_chart(fig4, use_container_width=True)

    # --- SPC-style Control Chart ---
    section_header("SPC Control Chart — Defect Rate")
    ucl = avg_defect_rate + 3 * df["defect_rate_pct"].std()
    lcl = max(0, avg_defect_rate - 3 * df["defect_rate_pct"].std())

    fig5 = go.Figure()
    fig5.add_trace(go.Scatter(
        x=df["batch_id"], y=df["defect_rate_pct"],
        mode="markers+lines", name="Batch Defect Rate",
        marker=dict(color=["#f87171" if v > ucl else "#3b82f6" for v in df["defect_rate_pct"]], size=5),
        line=dict(color="#334155", width=0.8)
    ))
    fig5.add_hline(y=avg_defect_rate, line_color="#34d399", line_dash="dash", annotation_text="CL")
    fig5.add_hline(y=ucl, line_color="#f87171", line_dash="dot", annotation_text="UCL")
    fig5.add_hline(y=lcl, line_color="#f87171", line_dash="dot", annotation_text="LCL")
    fig5.update_layout(
        title="SPC Chart — Defect Rate per Batch (red = out-of-control)",
        xaxis_title="Batch ID", yaxis_title="Defect Rate %",
        **PLOTLY_LAYOUT
    )
    st.plotly_chart(fig5, use_container_width=True)

    # --- Raw Batch Table ---
    section_header("Batch Detail Table")
    line_filter = st.multiselect("Filter by Product Line", df["product_line"].unique(), default=list(df["product_line"].unique()))
    filtered = df[df["product_line"].isin(line_filter)].sort_values("date", ascending=False)
    st.dataframe(filtered.head(50), use_container_width=True, hide_index=True)
