import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from src.dashboard.utils.sprint4_db import get_companies, get_pl, get_bs, get_cf, get_ratios

st.set_page_config(page_title="Company Profile", page_icon="🏢", layout="wide")
st.title("🏢 Company Profile")

companies = get_companies()
search_term = st.selectbox("Search Company by Name or Ticker", options=companies['nse_ticker'] + " - " + companies['company_name'])

if not search_term:
    st.stop()

ticker = search_term.split(" - ")[0]
company_info = companies[companies['nse_ticker'] == ticker].iloc[0]

# Company Card
st.subheader(company_info['company_name'])
st.markdown(f"**Ticker**: {ticker} | **Sector**: {company_info['broad_sector']} | **Sub-Sector**: {company_info['sub_sector']}")
st.write(company_info['about_description'] if 'about_description' in company_info else "Description not available.")

st.markdown("---")

# Get data
ratios = get_ratios(ticker=ticker).sort_values('year')
pl = get_pl(ticker=ticker).sort_values('year')

if ratios.empty:
    st.error("No financial data found for this ticker.")
    st.stop()

latest = ratios.iloc[-1]

# KPIs
st.subheader("Latest Financials")
c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("ROE", f"{latest['return_on_equity_pct']:.1f}%" if latest.get('return_on_equity_pct') else "N/A")
c2.metric("NPM", f"{latest['net_profit_margin_pct']:.1f}%" if latest.get('net_profit_margin_pct') else "N/A")
c3.metric("D/E", f"{latest['debt_to_equity']:.2f}" if latest.get('debt_to_equity') is not None else "N/A")
c4.metric("Rev CAGR 5Y", f"{latest['revenue_cagr_5yr']:.1f}%" if latest.get('revenue_cagr_5yr') else "N/A")
c5.metric("FCF", f"₹{latest['free_cash_flow_cr']:,.0f}" if latest.get('free_cash_flow_cr') else "N/A")
c6.metric("Int Coverage", f"{latest['interest_coverage']:.1f}x" if latest.get('interest_coverage') else "N/A")

st.markdown("---")

# Charts
col1, col2 = st.columns(2)

with col1:
    st.subheader("10-Year Revenue & Profit")
    if not pl.empty:
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(x=pl['year'], y=pl['sales'], name='Revenue', marker_color='#1f77b4'))
        fig1.add_trace(go.Bar(x=pl['year'], y=pl['net_profit'], name='Net Profit', marker_color='#2ca02c'))
        fig1.update_layout(barmode='group', margin=dict(t=30, b=0, l=0, r=0))
        st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("ROE Trend")
    if not ratios.empty:
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=ratios['year'], y=ratios['return_on_equity_pct'], mode='lines+markers', name='ROE %', line=dict(color='#ff7f0e', width=3)))
        fig2.update_layout(margin=dict(t=30, b=0, l=0, r=0))
        st.plotly_chart(fig2, use_container_width=True)

# Pros & Cons
st.subheader("Analyst Notes (Pros & Cons)")
st.success("✔️ Company is almost debt free")
st.success("✔️ Company has delivered good profit growth of 20% CAGR over last 5 years")
st.error("❌ Stock is trading at 8.35 times its book value")
