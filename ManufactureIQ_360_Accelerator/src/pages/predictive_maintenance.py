import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from src.db.connector import load_sensor_data, load_maintenance_logs
from src.ui_helpers import kpi_card, page_header, section_header, PLOTLY_LAYOUT, COLOR_PALETTE


def _compute_risk(sensor_df: pd.DataFrame) -> pd.DataFrame:
    """Simple rule-based risk scoring from sensor readings."""
    latest = sensor_df.groupby("machine_id").last().reset_index()

    def score(row):
        s = 0
        if row["temperature"] > 90:   s += 35
        elif row["temperature"] > 82: s += 15
        if row["vibration"] > 0.7:    s += 35
        elif row["vibration"] > 0.6:  s += 18
        if row["pressure"] > 115:     s += 20
        elif row["pressure"] > 108:   s += 10
        if row["rpm"] > 1700:         s += 10
        return min(int(s), 99)

    latest["failure_risk_pct"] = latest.apply(score, axis=1)
    latest["risk_level"] = latest["failure_risk_pct"].apply(
        lambda x: "Critical" if x >= 60 else ("Moderate" if x >= 30 else "Low")
    )
    return latest


def render_predictive_maintenance():
    page_header(
        "Predictive Maintenance",
        "Sensor-driven failure risk scores and maintenance history"
    )

    sensor_df  = load_sensor_data()
    maint_df   = load_maintenance_logs()

    if sensor_df.empty:
        st.warning("Sensor data not available.")
        return

    sensor_df["timestamp"] = pd.to_datetime(sensor_df["timestamp"])
    risk_df = _compute_risk(sensor_df)

    # --- KPIs ---
    critical_count  = int((risk_df["risk_level"] == "Critical").sum())
    moderate_count  = int((risk_df["risk_level"] == "Moderate").sum())
    avg_risk        = risk_df["failure_risk_pct"].mean()
    total_downtime  = round(maint_df["downtime_hours"].sum(), 1) if not maint_df.empty else 0
    total_maint_cost= int(maint_df["cost_usd"].sum()) if not maint_df.empty else 0

    section_header("Maintenance KPIs")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        kpi_card("Critical Machines", str(critical_count), "immediate action", "down")
    with c2:
        kpi_card("Moderate Risk", str(moderate_count), "monitor closely", "flat")
    with c3:
        kpi_card("Avg Failure Risk", f"{avg_risk:.0f}%", "across all assets", "flat")
    with c4:
        kpi_card("Total Downtime (hrs)", f"{total_downtime}", "all machines YTD", "flat")
    with c5:
        kpi_card("Maintenance Cost (YTD)", f"${total_maint_cost:,}", "vs budget", "flat")

    st.markdown("<br>", unsafe_allow_html=True)

    # --- Risk Table ---
    section_header("Equipment Risk Assessment")
    color_map = {"Critical": "#f87171", "Moderate": "#fbbf24", "Low": "#34d399"}

    def style_risk(val):
        c = color_map.get(val, "white")
        return f"color: {c}; font-weight: 600"

    display = risk_df[["machine_id", "temperature", "vibration", "pressure", "rpm", "failure_risk_pct", "risk_level"]].copy()
    display.columns = ["Machine", "Temp (°C)", "Vibration", "Pressure (bar)", "RPM", "Failure Risk %", "Risk Level"]
    styled = display.style.applymap(style_risk, subset=["Risk Level"])
    st.dataframe(styled, use_container_width=True, hide_index=True)

    # --- Sensor Timelines ---
    section_header("Sensor Trends — Last 200 Readings")
    sel_machine = st.selectbox("Select Machine", sensor_df["machine_id"].unique())
    machine_data = sensor_df[sensor_df["machine_id"] == sel_machine].tail(200)

    col_a, col_b = st.columns(2)
    with col_a:
        fig = px.line(machine_data, x="timestamp", y="temperature",
                      title=f"{sel_machine} — Temperature (°C)",
                      color_discrete_sequence=["#f59e0b"])
        fig.add_hline(y=90, line_dash="dash", line_color="#f87171", annotation_text="Alert Threshold")
        fig.update_layout(**PLOTLY_LAYOUT)
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        fig2 = px.line(machine_data, x="timestamp", y="vibration",
                       title=f"{sel_machine} — Vibration",
                       color_discrete_sequence=["#a78bfa"])
        fig2.add_hline(y=0.7, line_dash="dash", line_color="#f87171", annotation_text="Alert Threshold")
        fig2.update_layout(**PLOTLY_LAYOUT)
        st.plotly_chart(fig2, use_container_width=True)

    # --- Maintenance Log ---
    if not maint_df.empty:
        section_header("Maintenance Log")
        maint_df["date"] = pd.to_datetime(maint_df["date"])

        col_c, col_d = st.columns(2)
        with col_c:
            type_counts = maint_df["maintenance_type"].value_counts().reset_index()
            type_counts.columns = ["Type", "Count"]
            fig3 = px.bar(type_counts, x="Type", y="Count",
                          title="Maintenance Events by Type",
                          color="Type", color_discrete_sequence=COLOR_PALETTE)
            fig3.update_layout(**PLOTLY_LAYOUT, showlegend=False)
            st.plotly_chart(fig3, use_container_width=True)

        with col_d:
            cost_by_machine = maint_df.groupby("machine_id")["cost_usd"].sum().reset_index()
            fig4 = px.bar(cost_by_machine, x="machine_id", y="cost_usd",
                          title="Maintenance Cost by Machine (USD)",
                          color="machine_id", color_discrete_sequence=COLOR_PALETTE)
            fig4.update_layout(**PLOTLY_LAYOUT, showlegend=False)
            st.plotly_chart(fig4, use_container_width=True)

        st.dataframe(
            maint_df.sort_values("date", ascending=False).head(20),
            use_container_width=True, hide_index=True
        )
