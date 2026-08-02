import streamlit as st
import plotly.express as px
from src.dashboard.utils.sprint4_db import get_pl, get_bs, get_companies

st.set_page_config(page_title="Trend Analysis", page_icon="📊", layout="wide")
st.title("📊 Trend Analysis")

companies = get_companies()
search_term = st.selectbox("Search Company by Name or Ticker", options=companies['nse_ticker'] + " - " + companies['company_name'])

if not search_term:
    st.stop()

ticker = search_term.split(" - ")[0]
pl = get_pl(ticker=ticker).sort_values('year')

st.subheader(f"10-Year Trends for {ticker}")

metrics = st.multiselect("Select Metrics to Overlay", options=['sales', 'net_profit', 'operating_profit', 'eps'], default=['sales', 'net_profit'])

if not metrics or pl.empty:
    st.stop()

fig = px.line(pl, x='year', y=metrics, markers=True)

# Add YoY percentage change annotations for the first selected metric
m1 = metrics[0]
pl[f'{m1}_pct'] = pl[m1].pct_change() * 100

for i, row in pl.iterrows():
    if pd.notna(row[f'{m1}_pct']):
        fig.add_annotation(x=row['year'], y=row[m1], text=f"{row[f'{m1}_pct']:.1f}%", showarrow=True, arrowhead=1, ax=0, ay=-30)

st.plotly_chart(fig, use_container_width=True)
