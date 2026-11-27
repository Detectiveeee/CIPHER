"""CIPHER: Cyber Intelligence, Protection, and Human-readable Event Response."""

import streamlit as st

from modules import database
from modules.analyst_page import render as render_analyst
from modules.dashboard import render as render_dashboard
from modules.incidents import render as render_incidents
from modules.log_analyzer_page import render as render_log_analyzer
from modules.network_page import render as render_network
from modules.phishing_page import render as render_phishing
from modules.reports import render as render_reports
from modules.styles import apply_styles, brand_mark


st.set_page_config(
    page_title="CIPHER | Security Operations Center",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_styles()
database.initialize_database()

PAGES = {
    "Command Center": render_dashboard,
    "Phishing Detector": render_phishing,
    "Log Analyzer": render_log_analyzer,
    "Network Monitor": render_network,
    "AI Security Analyst": render_analyst,
    "Incident Center": render_incidents,
    "Reports": render_reports,
}

with st.sidebar:
    st.image(brand_mark(), width=48)
    st.markdown("## CIPHER")
    st.caption("Cyber Intelligence · Protection · Response")
    st.markdown("---")
    current_page = st.radio(
        "Workspace",
        tuple(PAGES),
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown('<div class="eyebrow">Environment</div>', unsafe_allow_html=True)
    st.caption("LOCAL DEMONSTRATION")
    st.caption("Simulated telemetry · no live monitoring")

PAGES[current_page]()
