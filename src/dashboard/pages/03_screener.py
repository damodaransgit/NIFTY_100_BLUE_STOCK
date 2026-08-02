import streamlit as st
import pandas as pd
from src.dashboard.utils.sprint4_db import get_ratios, get_companies

st.set_page_config(page_title="Screener", page_icon="🔍", layout="wide")
st.title("🔍 Screener")

df = get_ratios()
# Keep only latest year
df = df.sort_values('year').groupby('company_id').tail(1)

st.sidebar.header("Presets")
preset = st.sidebar.radio("Select a Preset", ["Custom", "Quality Compounder", "Value Pick", "Growth Accelerator", "Dividend Champion", "Debt-Free Blue Chip", "Turnaround Watch"])

# Default sliders
roe_min = 0.0
de_max = 5.0
fcf_min = -10000.0
rev_cagr_min = -50.0

if preset == "Quality Compounder":
    roe_min, de_max, fcf_min, rev_cagr_min = 15.0, 1.0, 0.1, 10.0
elif preset == "Value Pick":
    de_max = 2.0
elif preset == "Debt-Free Blue Chip":
    de_max = 0.0
    roe_min = 12.0

st.sidebar.header("Filters")
f_roe = st.sidebar.slider("Min ROE (%)", -50.0, 100.0, float(roe_min))
f_de = st.sidebar.slider("Max D/E", 0.0, 10.0, float(de_max))
f_fcf = st.sidebar.slider("Min FCF (Cr)", -10000.0, 50000.0, float(fcf_min))
f_rev_cagr = st.sidebar.slider("Min Rev CAGR 5Y (%)", -50.0, 100.0, float(rev_cagr_min))

# Apply filters
filtered = df.copy()
filtered = filtered[filtered['return_on_equity_pct'].fillna(-999) >= f_roe]
filtered = filtered[(filtered['debt_to_equity'].fillna(999) <= f_de) | (filtered['broad_sector'] == 'Financials')]
filtered = filtered[filtered['free_cash_flow_cr'].fillna(-99999) >= f_fcf]
filtered = filtered[filtered['revenue_cagr_5yr'].fillna(-999) >= f_rev_cagr]

st.subheader(f"{len(filtered)} companies match your filters")

display_cols = ['company_name', 'broad_sector', 'return_on_equity_pct', 'debt_to_equity', 'free_cash_flow_cr', 'revenue_cagr_5yr']
st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

csv = filtered[display_cols].to_csv(index=False).encode('utf-8')
st.download_button("Download CSV", data=csv, file_name="screener_results.csv", mime="text/csv")
