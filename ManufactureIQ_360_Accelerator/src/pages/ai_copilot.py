
import streamlit as st
from src.ui_helpers import page_header, section_header

def render_ai_copilot():
    page_header(
        "AI Copilot",
        "Manufacturing AI assistant powered by Databricks AI capabilities"
    )

    section_header("Manufacturing Assistant")

    st.info("AI Copilot module is ready for Mosaic AI / Genie integration.")

    prompt = st.text_area(
        "Ask manufacturing questions",
        placeholder="Why is Machine_A vibration increasing?"
    )

    if st.button("Analyze"):
        if prompt:
            st.success("AI analysis generated successfully (demo mode).")
            st.write(
                "Potential root cause identified from sensor trend anomalies. "
                "Recommend predictive maintenance inspection within 24 hours."
            )
