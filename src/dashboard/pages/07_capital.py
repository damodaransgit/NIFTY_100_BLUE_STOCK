import streamlit as st
import plotly.express as px
from src.dashboard.utils.sprint4_db import get_capital_allocation, get_companies

st.set_page_config(page_title="Capital Allocation", page_icon="🗺️", layout="wide")
st.title("🗺️ Capital Allocation Map")

df = get_capital_allocation()
if df.empty:
    st.error("Capital allocation data not found. Run Sprint 2 engine first.")
    st.stop()

# Get latest year
latest_year = df['year'].max()
df = df[df['year'] == latest_year]

# Join with companies to get names
companies = get_companies()
df = df.merge(companies[['id', 'company_name', 'broad_sector']], left_on='company_id', right_on='id')

st.subheader(f"8-Pattern Categorisation ({latest_year})")
st.markdown("This treemap categorises all 92 companies based on the signs of their Operating (CFO), Investing (CFI), and Financing (CFF) cash flows.")

# We need a dummy root for plotly treemap
df['Root'] = 'All NIFTY 100 Companies'

fig = px.treemap(df, path=['Root', 'pattern_label', 'broad_sector', 'company_name'], color='pattern_label', height=700)
fig.update_traces(root_color="lightgrey")
st.plotly_chart(fig, use_container_width=True)

# Detail view
st.subheader("Companies by Pattern")
pattern = st.selectbox("Select a Pattern", options=sorted(df['pattern_label'].unique()))
filtered = df[df['pattern_label'] == pattern][['company_name', 'broad_sector', 'cfo_sign', 'cfi_sign', 'cff_sign']]
st.dataframe(filtered, hide_index=True, use_container_width=True)
