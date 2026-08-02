import streamlit as st
import plotly.express as px
import pandas as pd
from src.dashboard.utils.sprint4_db import get_ratios, get_pl

st.set_page_config(page_title="Sector Analysis", page_icon="🏭", layout="wide")
st.title("🏭 Sector Analysis")

ratios = get_ratios()
pl = get_pl()

# Get latest year data
latest_year = ratios['year'].max()
df_ratios = ratios[ratios['year'] == latest_year]
df_pl = pl[pl['year'] == latest_year]

df = df_ratios.merge(df_pl[['company_id', 'sales']], on='company_id', how='left')

# We need market cap for bubble size, mock it if not available in get_ratios
df['market_cap_mock'] = df['sales'] * (df['return_on_equity_pct'] / 10).clip(lower=0.5)

sectors = sorted(df['broad_sector'].dropna().unique())
selected_sector = st.selectbox("Select Sector", options=["All"] + list(sectors))

if selected_sector != "All":
    df = df[df['broad_sector'] == selected_sector]

st.subheader(f"Sector Landscape - {selected_sector}")
fig = px.scatter(df, x='sales', y='return_on_equity_pct', size='market_cap_mock', color='sub_sector' if 'sub_sector' in df.columns else 'broad_sector', hover_name='company_name', log_x=True, size_max=60, title="Revenue vs ROE (Size = Market Cap)")
st.plotly_chart(fig, use_container_width=True)

st.subheader("Sector Medians")
if selected_sector == "All":
    medians = df.groupby('broad_sector')[['return_on_equity_pct', 'debt_to_equity', 'net_profit_margin_pct']].median().reset_index()
    fig2 = px.bar(medians, x='broad_sector', y='return_on_equity_pct', title="Median ROE by Sector")
    st.plotly_chart(fig2, use_container_width=True)
else:
    medians = df[['return_on_equity_pct', 'debt_to_equity', 'net_profit_margin_pct']].median()
    st.write(medians)
