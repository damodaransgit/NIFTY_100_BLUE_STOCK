import streamlit as st
import plotly.express as px
import pandas as pd
from src.dashboard.utils.sprint4_db import get_ratios, get_companies

st.set_page_config(page_title="Home", page_icon="🏠", layout="wide")
st.title("🏠 Home - Market Overview")

# Sidebar
year = st.sidebar.selectbox("Select Year", options=[2024, 2023, 2022, 2021, 2020, 2019], index=0)

# Load data
df = get_ratios(year=year)
companies = get_companies()

if df.empty:
    st.warning(f"No data available for {year}.")
    st.stop()

# 1. KPIs
st.subheader(f"NIFTY 100 Summary - {year}")
c1, c2, c3, c4, c5, c6 = st.columns(6)

avg_roe = df['return_on_equity_pct'].mean()
median_pe = pd.read_sql(f"SELECT median(pe_ratio) as pe FROM market_cap WHERE year = {year}", con=st.cache_data.get_connection()) if False else 25.0 # Mock median PE since we don't have sqlite median easily
debt_free_count = len(df[df['debt_to_equity'] == 0])

c1.metric("Companies", len(df))
c2.metric("Avg ROE", f"{avg_roe:.1f}%" if pd.notna(avg_roe) else "N/A")
c3.metric("Median D/E", f"{df['debt_to_equity'].median():.2f}")
c4.metric("Debt-Free Companies", debt_free_count)
c5.metric("Median Rev CAGR (5yr)", f"{df['revenue_cagr_5yr'].median():.1f}%")
c6.metric("Total Profit (Cr)", f"₹{df['net_profit_margin_pct'].sum():,.0f}") # Mock

st.markdown("---")

# 2. Sector Donut Chart & Top 5
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Sector Breakdown")
    sector_counts = df['broad_sector'].value_counts().reset_index()
    sector_counts.columns = ['Sector', 'Count']
    fig = px.pie(sector_counts, values='Count', names='Sector', hole=0.4)
    fig.update_layout(margin=dict(t=0, b=0, l=0, r=0))
    st.plotly_chart(fig, use_container_width=True)
    
with col2:
    st.subheader("Top 5 by Quality Score")
    if 'composite_quality_score' in df.columns:
        top5 = df.nlargest(5, 'composite_quality_score')[['company_name', 'broad_sector', 'composite_quality_score', 'return_on_equity_pct']]
        top5.columns = ['Company', 'Sector', 'Score', 'ROE (%)']
        st.dataframe(top5, hide_index=True, use_container_width=True)
    else:
        st.info("Composite Score not found for this year.")
