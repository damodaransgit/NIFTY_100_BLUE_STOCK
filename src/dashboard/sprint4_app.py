"""
=============================================================================
STREAMLIT DASHBOARD (Sprint 4)
=============================================================================
Main entry point for the multi-page Streamlit application.
Run with: streamlit run src/dashboard/sprint4_app.py
=============================================================================
"""

import streamlit as st

st.set_page_config(
    page_title="Nifty 100 Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📈 NIFTY 100 Financial Intelligence Platform")

st.markdown("""
### Welcome to the NIFTY 100 Analytics Platform!
Please select a module from the **Sidebar Navigation** on the left to begin exploring.

#### Available Modules:
1. **🏠 Home:** High-level market overview and top companies.
2. **🏢 Company Profile:** Deep dive into individual company financials and pros/cons.
3. **🔍 Screener:** Interactive search engine with preset filters.
4. **🥇 Peer Comparison:** See how companies rank against their direct competitors.
5. **📊 Trend Analysis:** Visualise 10-year growth trends.
6. **🏭 Sector Analysis:** Compare sectors and market cap bubbles.
7. **🗺️ Capital Allocation:** Treemap of how companies use their cash.
8. **📄 Annual Reports:** Links to BSE PDFs.
""")

st.info("👈 Open the sidebar to navigate.")
