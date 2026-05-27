import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from src.db.connector import load_demo_data, load_sensor_data
from src.ui_helpers import kpi_card, page_header, section_header, PLOTLY_LAYOUT, COLOR_PALETTE


def render_dashboard():
    page_header(
        "ManufactureIQ 360 — Executive Dashboard",
        "Real-time manufacturing operations overview"
    )

    prod_df = load_demo_data()
    sensor_df = load_sensor_data()

    if prod_df.empty:
        st.warning("No manufacturing data available. Ensure demo data is present under data/demo/.")
        return

    prod_df["date"] = pd.to_datetime(prod_df["date"])
    prod_df = prod_df.sort_values("date")

    # --- KPIs ---
    total_units     = int(prod_df["production_units"].sum())
    avg_efficiency  = prod_df["efficiency"].mean()
    avg_defect_rate = prod_df["defect_rate"].mean()
    planned         = int(prod_df["planned_production"].mean())
    attainment_pct  = round((prod_df["production_units"].mean() / planned) * 100, 1)
    cost_avoidance  = int(total_units * 0.012)  # illustrative

    section_header("Key Performance Indicators")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        kpi_card("Total Units Produced", f"{total_units:,}", "vs last period", "up")
    with c2:
        kpi_card("Avg Line Efficiency", f"{avg_efficiency:.1f}%", "+1.4 pp MoM", "up")
    with c3:
        kpi_card("Avg Defect Rate", f"{avg_defect_rate:.2f}%", "-0.3 pp MoM", "down")
    with c4:
        kpi_card("Plan Attainment", f"{attainment_pct}%", "vs 95% target", "flat")
    with c5:
        kpi_card("Est. Cost Avoidance", f"${cost_avoidance:,}", "YTD savings", "up")

    st.markdown("<br>", unsafe_allow_html=True)

    # --- Production Trend ---
    section_header("Production Trend")
    col_left, col_right = st.columns([2, 1])

    with col_left:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=prod_df["date"], y=prod_df["production_units"],
            name="Actual Units", mode="lines",
            line=dict(color="#3b82f6", width=2),
            fill="tozeroy", fillcolor="rgba(59,130,246,0.08)"
        ))
        fig.add_trace(go.Scatter(
            x=prod_df["date"], y=[planned] * len(prod_df),
            name="Planned Target", mode="lines",
            line=dict(color="#f59e0b", width=1.5, dash="dash")
        ))
        fig.update_layout(title="Daily Production — Actual vs Plan", **PLOTLY_LAYOUT)
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        by_line = prod_df.groupby("line")["production_units"].sum().reset_index()
        fig2 = go.Figure(go.Pie(
            labels=by_line["line"], values=by_line["production_units"],
            hole=0.55, marker_colors=COLOR_PALETTE[:len(by_line)]
        ))
        fig2.update_layout(title="Output by Line", **PLOTLY_LAYOUT)
        st.plotly_chart(fig2, use_container_width=True)

    # --- Efficiency & Defect Rate Trends ---
    section_header("Efficiency and Quality Trends")
    c_eff, c_def = st.columns(2)

    with c_eff:
        fig3 = px.area(
            prod_df, x="date", y="efficiency",
            title="Line Efficiency Over Time (%)",
            color_discrete_sequence=["#34d399"]
        )
        fig3.update_layout(**PLOTLY_LAYOUT)
        st.plotly_chart(fig3, use_container_width=True)

    with c_def:
        fig4 = px.bar(
            prod_df.tail(30), x="date", y="defect_rate",
            title="Defect Rate — Last 30 Days (%)",
            color="defect_rate",
            color_continuous_scale=[[0, "#34d399"], [0.5, "#f59e0b"], [1, "#f87171"]]
        )
        fig4.update_layout(**PLOTLY_LAYOUT, coloraxis_showscale=False)
        st.plotly_chart(fig4, use_container_width=True)

    # --- Sensor Snapshot ---
    if not sensor_df.empty:
        section_header("Live Sensor Snapshot (Latest Reading per Machine)")
        latest = sensor_df.groupby("machine_id").last().reset_index()
        st.dataframe(
            latest[["machine_id", "temperature", "vibration", "pressure", "rpm", "power_consumption_kw"]],
            use_container_width=True,
            hide_index=True
        )
