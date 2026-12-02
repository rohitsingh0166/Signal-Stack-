"""
Signal Stack: Company Intelligence & Executive Briefing Engine
=============================================================
Main Streamlit Application
Frontend entrypoint coordinating the modern executive light-themed dashboard.
"""

import streamlit as st
import os
from dotenv import load_dotenv

# Load optional environment variables
load_dotenv()

# Page configuration - Wide layout, light branding
st.set_page_config(
    page_title="Signal Stack | Executive Briefing Engine",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject executive light theme CSS
from styles import EXECUTIVE_CSS
st.markdown(EXECUTIVE_CSS, unsafe_allow_html=True)

# Import backend database & scheduler layers
import database
import scheduler

# Import modular components
from components.sidebar import render_sidebar
from components.tab_interview import render_tab_interview
from components.tab_sources import render_tab_sources
from components.tab_signals import render_tab_signals
from components.tab_brief import render_tab_brief
from components.tab_audit import render_tab_audit

def main():
    # Initialize SQLite database schema and seed data
    database.init_db()

    # Initialize singleton APScheduler BackgroundScheduler (prevents duplicate threads via @st.cache_resource)
    scheduler.get_scheduler()

    # Render modern executive sidebar with company switcher and infrastructure status indicators
    render_sidebar()

    # Five Main Dashboard Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🏢 Company Setup & Adaptive Interview",
        "🌐 Signal Stack Explorer",
        "📡 Live Monitoring & Signal Feed",
        "📑 Monday Morning Executive Brief",
        "⏱️ Scheduler & Health Audit"
    ])

    with tab1:
        render_tab_interview()

    with tab2:
        render_tab_sources()

    with tab3:
        render_tab_signals()

    with tab4:
        render_tab_brief()

    with tab5:
        render_tab_audit()

if __name__ == "__main__":
    main()
