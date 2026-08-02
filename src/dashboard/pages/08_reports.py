import streamlit as st
import pandas as pd
import requests
from src.dashboard.utils.sprint4_db import get_annual_reports, get_companies

st.set_page_config(page_title="Annual Reports", page_icon="📄", layout="wide")
st.title("📄 Annual Reports Directory")

companies = get_companies()
search_term = st.selectbox("Search Company by Name or Ticker", options=companies['nse_ticker'] + " - " + companies['company_name'])

if not search_term:
    st.stop()

ticker = search_term.split(" - ")[0]
reports = get_annual_reports()
company_reports = reports[reports['nse_ticker'] == ticker].sort_values('year', ascending=False)

st.subheader(f"Available Reports for {ticker}")

if company_reports.empty:
    st.warning("No annual reports found for this company.")
    st.stop()

# Display list of reports
for idx, row in company_reports.iterrows():
    year = row['year']
    link = row['bse_link']
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.write(f"**FY {year} Annual Report**")
        st.markdown(f"[View on BSE]({link})")
        
    with col2:
        # Check if URL works (Basic HEAD request to avoid downloading)
        # For performance, we might just show the link, but let's do a quick try/except
        try:
            # Short timeout to avoid hanging the UI
            response = requests.head(link, timeout=1.5)
            if response.status_code == 404:
                st.error("Report unavailable")
            else:
                st.success("Available")
        except Exception:
            st.warning("Could not verify link")
            
    st.markdown("---")
