import streamlit as st

st.set_page_config(
    page_title="ManufactureIQ 360",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject global CSS
st.markdown("""
<style>
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    }
    [data-testid="stSidebar"] * { color: #e2e8f0 !important; }
    [data-testid="stSidebar"] .stRadio label { font-size: 0.9rem; }

    /* KPI cards */
    .kpi-card {
        background: linear-gradient(135deg, #1e293b, #0f172a);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 20px 24px;
        margin: 4px 0;
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #94a3b8;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 2rem;
        font-weight: 700;
        color: #f1f5f9;
        line-height: 1.1;
    }
    .kpi-delta-up   { font-size: 0.8rem; color: #34d399; margin-top: 4px; }
    .kpi-delta-down { font-size: 0.8rem; color: #f87171; margin-top: 4px; }
    .kpi-delta-flat { font-size: 0.8rem; color: #94a3b8; margin-top: 4px; }

    /* Section headers */
    .section-header {
        font-size: 1rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: #64748b;
        margin: 28px 0 12px 0;
        border-bottom: 1px solid #1e293b;
        padding-bottom: 6px;
    }

    /* Status badges */
    .badge-green  { background:#064e3b; color:#34d399; border-radius:6px; padding:3px 10px; font-size:0.78rem; font-weight:600; }
    .badge-yellow { background:#713f12; color:#fbbf24; border-radius:6px; padding:3px 10px; font-size:0.78rem; font-weight:600; }
    .badge-red    { background:#450a0a; color:#f87171; border-radius:6px; padding:3px 10px; font-size:0.78rem; font-weight:600; }

    /* Page title */
    .page-title { font-size: 1.6rem; font-weight: 700; color: #f1f5f9; margin-bottom: 4px; }
    .page-subtitle { font-size: 0.9rem; color: #64748b; margin-bottom: 24px; }

    /* Hide default Streamlit metric arrow clutter */
    [data-testid="stMetric"] { display: none; }
</style>
""", unsafe_allow_html=True)

from src.pages.executive_dashboard import render_dashboard
from src.pages.predictive_maintenance import render_predictive_maintenance
from src.pages.quality_analytics import render_quality_analytics
from src.pages.oee_monitoring import render_oee_monitoring
from src.pages.ai_copilot import render_ai_copilot
from src.pages.monitoring import render_monitoring

st.sidebar.markdown("## ManufactureIQ 360")
st.sidebar.markdown("<hr style='border-color:#334155;margin:8px 0 16px'>", unsafe_allow_html=True)

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Dashboard",
        "Predictive Maintenance",
        "Quality Analytics",
        "OEE Monitoring",
        "AI Copilot",
        "System Monitoring",
    ],
    label_visibility="collapsed"
)

st.sidebar.markdown("<hr style='border-color:#334155;margin:16px 0 8px'>", unsafe_allow_html=True)
st.sidebar.caption("v2.0.0 — Databricks Ready")

if page == "Executive Dashboard":
    render_dashboard()
elif page == "Predictive Maintenance":
    render_predictive_maintenance()
elif page == "Quality Analytics":
    render_quality_analytics()
elif page == "OEE Monitoring":
    render_oee_monitoring()
elif page == "AI Copilot":
    render_ai_copilot()
elif page == "System Monitoring":
    render_monitoring()
