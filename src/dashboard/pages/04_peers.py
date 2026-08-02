import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.dashboard.utils.sprint4_db import get_peers, get_companies

st.set_page_config(page_title="Peer Comparison", page_icon="🥇", layout="wide")
st.title("🥇 Peer Comparison")

peers_df = get_peers()
if peers_df.empty:
    st.error("No peer data available. Please run Sprint 3 peer engine first.")
    st.stop()

groups = sorted(peers_df['peer_group_name'].unique())
selected_group = st.selectbox("Select Peer Group", options=groups)

group_data = get_peers(selected_group)
companies_in_group = group_data['company_name'].unique()

selected_company = st.selectbox("Select Company for Radar Chart", options=companies_in_group)

# Radar Chart
st.subheader("Percentile Radar Chart (Higher is better)")
company_data = group_data[group_data['company_name'] == selected_company]

metrics = ['return_on_equity_pct', 'net_profit_margin_pct', 'debt_to_equity', 'free_cash_flow_cr', 'revenue_cagr_5yr']

fig = go.Figure()

# Plot company
r_values = []
for m in metrics:
    val = company_data[company_data['metric'] == m]['percentile_rank'].values
    r_values.append(val[0] if len(val)>0 else 0)
r_values.append(r_values[0])
theta = [m.replace('_', ' ').upper() for m in metrics] + [metrics[0].replace('_', ' ').upper()]

fig.add_trace(go.Scatterpolar(r=r_values, theta=theta, fill='toself', name=selected_company))

# Plot median (50th percentile)
median_r = [50] * len(theta)
fig.add_trace(go.Scatterpolar(r=median_r, theta=theta, mode='lines', line=dict(dash='dash'), name='Peer Median'))

fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])))
st.plotly_chart(fig, use_container_width=True)

# Data Table
st.subheader("Peer Group Data")
pivot = group_data.pivot_table(index='company_name', columns='metric', values='value').reset_index()
st.dataframe(pivot, use_container_width=True, hide_index=True)
