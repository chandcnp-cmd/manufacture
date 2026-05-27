import streamlit as st


def kpi_card(label: str, value: str, delta: str = "", delta_dir: str = "up"):
    """Render a styled KPI card without Streamlit metric widget."""
    delta_class = {"up": "kpi-delta-up", "down": "kpi-delta-down", "flat": "kpi-delta-flat"}.get(delta_dir, "kpi-delta-flat")
    arrow = {"up": "▲", "down": "▼", "flat": "—"}.get(delta_dir, "")
    delta_html = f'<div class="{delta_class}">{arrow} {delta}</div>' if delta else ""
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


def page_header(title: str, subtitle: str = ""):
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="page-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def section_header(label: str):
    st.markdown(f'<div class="section-header">{label}</div>', unsafe_allow_html=True)


def badge(text: str, color: str = "green"):
    cls = {"green": "badge-green", "yellow": "badge-yellow", "red": "badge-red"}.get(color, "badge-green")
    st.markdown(f'<span class="{cls}">{text}</span>', unsafe_allow_html=True)


PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#94a3b8", size=12),
    title_font=dict(color="#e2e8f0", size=14),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8")),
    xaxis=dict(gridcolor="#1e293b", linecolor="#334155", tickfont=dict(color="#64748b")),
    yaxis=dict(gridcolor="#1e293b", linecolor="#334155", tickfont=dict(color="#64748b")),
    margin=dict(l=40, r=20, t=40, b=40),
)

COLOR_PALETTE = ["#3b82f6", "#34d399", "#f59e0b", "#f87171", "#a78bfa", "#fb923c"]
