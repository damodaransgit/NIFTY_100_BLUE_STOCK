# 🖥️ Sprint 4: Dashboard & Valuation Module — Complete Summary

> **Think of Sprint 4 as the beautiful showroom where we display all the hard work from Sprints 1, 2, and 3.** Instead of staring at databases and Excel files, users can now click, search, and visually explore the financial health of all 92 companies through a web application.

Over the last 7 days, we built a fully interactive 8-page Dashboard using Streamlit, and a brand-new Valuation engine to spot undervalued stocks!

---

## 🔄 Sprint 4 Architecture: The Web Dashboard

```mermaid
flowchart TD
    subgraph DATA["🗄️ Our Data Vault"]
        direction TB
        DB[("nifty100.db")]
        CFG["screener_config.yaml"]
    end

    subgraph BACKEND["⚙️ The Dashboard Backend"]
        DB_LOADER["💾 Cached Data Loader<br>(utils/sprint4_db.py)"]
        note1["Memorizes queries for<br>lightning-fast load times"]
        DB_LOADER --- note1
    end
    
    subgraph UI["💻 The Streamlit Interface"]
        direction TB
        APP["app.py (Main Menu)"]
        P1["🏠 Home"]
        P2["🏢 Profile"]
        P3["🔍 Screener"]
        P4["🥇 Peers"]
        P5["📊 Trends"]
        P6["🏭 Sectors"]
        P7["🗺️ Capital Map"]
        P8["📄 Reports"]
        
        APP --> P1 & P2 & P3 & P4
        APP --> P5 & P6 & P7 & P8
    end

    DATA --> DB_LOADER
    DB_LOADER --> UI
```

---

## 📅 Day-by-Day Journey (What We Actually Did)

### 🔴 Day 22: Building the Scaffold
**The Goal:** Set up the structure for our web app.
**What we did:**
- We created the main `sprint4_app.py` file and the `pages/` directory. Streamlit automatically turns any file in the `pages/` directory into a clickable menu item on the sidebar.
- We wrote `sprint4_db.py`, which is a "smart" database loader. It uses `@st.cache_data` so that it doesn't have to query the database every time you click a button, making the app incredibly fast (sub-second load times!).

### 🔴 Day 23: Home & Company Profile Screens
**The Goal:** Give users a 30,000-foot view and a deep dive into individual companies.
**What we did:**
- **Home (`01_home.py`)**: Built a dashboard with high-level NIFTY 100 KPIs (like average ROE), a Sector Donut Chart, and a Top-5 leaderboard.
- **Profile (`02_profile.py`)**: Added a search box with autocomplete. When you search for a company (like "TCS"), it pulls their exact data, plots 10-year Revenue and Profit bar charts, and dynamically displays Analyst "Pros & Cons".

### 🔴 Day 24: Screener & Peers Screens
**The Goal:** Move our Sprint 3 Excel logic into an interactive web UI.
**What we did:**
- **Screener (`03_screener.py`)**: Added 4 interactive sliders (for ROE, Debt, FCF, Growth). As you drag the sliders, the results table updates live! We also added a "Download CSV" button.
- **Peers (`04_peers.py`)**: Built an interactive version of our Radar Charts using Plotly, allowing users to select any company and see how it visually compares to its peers.

### 🔴 Day 25: Advanced Visualisations
**The Goal:** Build the remaining 4 screens for deep analysis.
**What we did:**
- **Trends (`05_trends.py`)**: Multi-metric 10-year line charts with automatic YoY (Year-over-Year) percentage annotations.
- **Sectors (`06_sectors.py`)**: A massive bubble chart mapping Revenue against ROE, where the size of the bubble is the Market Cap.
- **Capital (`07_capital.py`)**: A Treemap visualising the 8 cash flow patterns (e.g. who is a "Cash Accumulator").
- **Reports (`08_reports.py`)**: A directory of links directly to the BSE Annual Report PDFs.

### 🔴 Day 26: The Valuation Module
**The Goal:** Tell the user if a stock is cheap or expensive.
**What we did:**
- We wrote a completely new script (`sprint4_valuation.py`) that calculates the **Free Cash Flow Yield**.
- It calculates the median P/E ratio for every sector. If a company's P/E is 50% higher than its sector median, it is flagged as **"Caution"** (too expensive). If it is 30% lower, it is flagged as **"Discount"** (cheap!).
- We exported these findings to `valuation_summary.xlsx` and `valuation_flags.csv` (which found 44 interesting companies!).

### 🔴 Day 27 & 28: QA, Testing, & Launch
**The Goal:** Make sure it doesn't crash!
**What we did:**
- We thoroughly tested the app with companies that had missing data and extreme slider values.
- We updated the `README.md` with instructions on how to run the app.

---

## 🏆 Final Result

**The NIFTY 100 Financial Intelligence Platform is officially complete!** 🎉

Over the course of 4 Sprints, we went from 12 messy Excel files to a production-grade SQLite database, a massive financial ratio engine, a peer ranking system, and finally a stunning 8-page interactive web application.
