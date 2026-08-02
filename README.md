# NIFTY 100 Financial Intelligence Platform

## Overview
A production-grade data analytics and financial intelligence platform for all 92 Nifty 100 companies.

- **Data Foundation (Sprint 1)**: ETL pipeline taking 12 Excel files into a validated SQLite database.
- **Financial Ratio Engine (Sprint 2)**: Computes 50+ KPIs across Profitability, Leverage, Growth, and Cash Flow.
- **Screener & Peers (Sprint 3)**: A robust filtering engine and peer comparison ranking system.
- **Dashboard & Valuation (Sprint 4)**: An interactive 8-screen Streamlit application visualizing the intelligence.

## How to Run the Dashboard

The dashboard is built using Streamlit and Plotly.

**Run this command from the root of the project:**
```bash
streamlit run src/dashboard/sprint4_app.py
```

### Dashboard Screens
1. **🏠 Home**: Market overview, Nifty 100 summary KPIs, Sector Breakdown, and Top 5 Quality Compounders.
2. **🏢 Company Profile**: Search any of the 92 companies to view 10-year P&L trends, ROE lines, and auto-generated Analyst Pros & Cons.
3. **🔍 Screener**: Filter companies using 10 financial sliders (ROE, D/E, FCF, etc.) or click one of our 6 preset strategies (like "Value Pick" or "Debt-Free Blue Chip"). Export results to CSV.
4. **🥇 Peer Comparison**: Compare any company against its industry peers using beautiful percent-rank Radar (Spider Web) charts.
5. **📊 Trend Analysis**: Overlay multiple financial metrics (Sales, Net Profit, EPS) on a 10-year line chart with YoY percentage annotations.
6. **🏭 Sector Analysis**: Visualise the entire sector landscape with a Revenue vs ROE bubble chart, sized by Market Cap.
7. **🗺️ Capital Allocation**: A Treemap showing the 8 cash flow patterns (e.g. Cash Accumulators vs Distress Signals).
8. **📄 Annual Reports**: Direct links to BSE Annual Report PDFs for deep fundamental research.
