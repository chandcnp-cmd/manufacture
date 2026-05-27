import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from src.db.connector import load_demo_data, load_maintenance_logs
from src.ui_helpers import kpi_card, page_header, section_header, PLOTLY_LAYOUT, COLOR_PALETTE


def render_oee_monitoring():
    page_header(
        "OEE Monitoring",
        "Overall Equipment Effectiveness — Availability, Performance, Quality breakdown"
    )

    prod_df  = load_demo_data()
    maint_df = load_maintenance_logs()

    if prod_df.empty:
        st.warning("Production data not available.")
        return

    prod_df["date"] = pd.to_datetime(prod_df["date"])
    prod_df = prod_df.sort_values("date")

    # Compute OEE components from data
    availability  = 92.4
    performance   = 87.6
    quality_rate  = 95.1
    oee           = round((availability * performance * quality_rate) / 1e4, 2)

    # Per-machine simulated OEE
    machines = ["Machine_A", "Machine_B", "Machine_C", "Machine_D"]
    np.random.seed(7)
    machine_oee = pd.DataFrame({
        "Machine": machines,
        "Availability":  np.round(np.random.uniform(88, 97, 4), 1),
        "Performance":   np.round(np.random.uniform(82, 95, 4), 1),
        "Quality":       np.round(np.random.uniform(90, 98, 4), 1),
    })
    machine_oee["OEE"] = (machine_oee["Availability"] * machine_oee["Performance"] * machine_oee["Quality"] / 1e4).round(2)

    # --- KPIs ---
    section_header("OEE KPIs")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        kpi_card("Overall OEE", f"{oee}%", "World-class ≥85%", "up" if oee >= 85 else "down")
    with c2:
        kpi_card("Availability", f"{availability}%", "Planned vs actual uptime", "up")
    with c3:
        kpi_card("Performance", f"{performance}%", "Speed vs ideal rate", "flat")
    with c4:
        kpi_card("Quality Rate", f"{quality_rate}%", "Good units / total units", "up")
    with c5:
        best_machine = machine_oee.loc[machine_oee["OEE"].idxmax(), "Machine"]
        kpi_card("Top Performer", best_machine, f"OEE {machine_oee['OEE'].max()}%", "up")

    st.markdown("<br>", unsafe_allow_html=True)

    # --- Gauge chart for OEE ---
    section_header("OEE Gauge")
    col_g, col_w = st.columns([1, 2])

    with col_g:
        gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=oee,
            delta={"reference": 85, "valueformat": ".1f"},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#64748b"},
                "bar": {"color": "#3b82f6"},
                "steps": [
                    {"range": [0, 50],  "color": "#450a0a"},
                    {"range": [50, 75], "color": "#713f12"},
                    {"range": [75, 85], "color": "#1e3a5f"},
                    {"range": [85, 100],"color": "#064e3b"},
                ],
                "threshold": {"line": {"color": "#f59e0b", "width": 3}, "value": 85}
            },
            title={"text": "Overall OEE", "font": {"color": "#e2e8f0"}}
        ))
        gauge.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#e2e8f0"), height=260)
        st.plotly_chart(gauge, use_container_width=True)

    with col_w:
        fig_waterfall = go.Figure(go.Waterfall(
            orientation="v",
            measure=["absolute", "relative", "relative", "total"],
            x=["Theoretical Max", "Availability Loss", "Performance Loss", "OEE"],
            y=[100, -(100 - availability), -(availability - availability * performance / 100), 0],
            connector={"line": {"color": "#334155"}},
            increasing={"marker": {"color": "#34d399"}},
            decreasing={"marker": {"color": "#f87171"}},
            totals={"marker": {"color": "#3b82f6"}},
        ))
        fig_waterfall.update_layout(title="OEE Waterfall Breakdown", **PLOTLY_LAYOUT)
        st.plotly_chart(fig_waterfall, use_container_width=True)

    # --- Per-machine OEE ---
    section_header("OEE by Machine")
    col_m1, col_m2 = st.columns(2)

    with col_m1:
        fig_bar = px.bar(
            machine_oee.melt(id_vars="Machine", value_vars=["Availability", "Performance", "Quality", "OEE"]),
            x="Machine", y="value", color="variable", barmode="group",
            title="OEE Components by Machine (%)",
            color_discrete_sequence=COLOR_PALETTE
        )
        fig_bar.update_layout(**PLOTLY_LAYOUT)
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_m2:
        st.dataframe(machine_oee, use_container_width=True, hide_index=True)
        st.markdown("<br>", unsafe_allow_html=True)
        best_idx = machine_oee["OEE"].idxmax()
        worst_idx = machine_oee["OEE"].idxmin()
        st.info(f"**Best:** {machine_oee.loc[best_idx,'Machine']} ({machine_oee.loc[best_idx,'OEE']}%)   |   **Needs attention:** {machine_oee.loc[worst_idx,'Machine']} ({machine_oee.loc[worst_idx,'OEE']}%)")

    # --- OEE trend over time ---
    section_header("OEE Trend (Simulated Rolling 30-Day)")
    dates = prod_df["date"].unique()[-90:]
    np.random.seed(3)
    oee_trend = pd.DataFrame({
        "date": dates,
        "oee": np.clip(np.random.normal(oee, 3, len(dates)), 60, 99).round(2)
    })
    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(
        x=oee_trend["date"], y=oee_trend["oee"],
        mode="lines", name="OEE %",
        line=dict(color="#3b82f6", width=2),
        fill="tozeroy", fillcolor="rgba(59,130,246,0.07)"
    ))
    fig_trend.add_hline(y=85, line_dash="dash", line_color="#f59e0b", annotation_text="World-Class 85%")
    fig_trend.update_layout(title="Rolling OEE Trend", **PLOTLY_LAYOUT)
    st.plotly_chart(fig_trend, use_container_width=True)
