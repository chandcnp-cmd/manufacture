
import streamlit as st
from src.ui_helpers import page_header, section_header, kpi_card

def render_monitoring():
    page_header(
        "System Monitoring",
        "Platform health and pipeline monitoring"
    )

    section_header("System Status")

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi_card("Pipeline Status", "Healthy", "All jobs running", "up")

    with c2:
        kpi_card("Data Freshness", "<5 min", "Real-time ingestion", "up")

    with c3:
        kpi_card("Cluster Utilization", "68%", "Within optimal range", "flat")

    st.success("All manufacturing services operational.")
