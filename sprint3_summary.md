# 📊 Sprint 3: Screener & Peer Comparison Engine — Complete Summary

> **Think of Sprint 3 as building a highly intelligent "search engine" for stocks.** Instead of searching for words, we are searching for financial health. We also built a "grading system" that ranks every company against its closest competitors (peers) to see who is truly the best in class.

Over the last 7 days, we built the Screener, the Peer Engine, and generated 50+ beautiful Radar Charts to visualize company performance!

---

## 🔄 Sprint 3 Flowchart: The Intelligent Search Engine

```mermaid
flowchart TD
    subgraph INPUT["🗄️ Database & Config"]
        direction TB
        DB[("nifty100.db<br>(Computed KPIs)")]
        CFG["sprint3_screener_config.yaml<br>(Screener Rules)"]
    end

    subgraph ENGINE["⚙️ Sprint 3 Engines"]
        direction LR
        
        S1["🔍 Screener Engine<br>(sprint3_engine.py)"]
        note1["Filters companies<br>based on 6 Presets<br>(e.g. 'Value Pick')"]
        
        S2["🥇 Peer Engine<br>(sprint3_peer.py)"]
        note2["Ranks companies 1-100<br>against their peers"]
        
        S3["🕸️ Radar Generator<br>(sprint3_radar.py)"]
        note3["Draws 50+ visual charts"]
        
        S1 --- note1
        S2 --- note2
        S3 --- note3
    end
    
    subgraph OUT["📦 Visual Outputs"]
        direction TB
        O1["screener_output.xlsx<br>(Colour-Coded Excel)"]
        O2["peer_comparison.xlsx<br>(Colour-Coded Excel)"]
        O3["reports/radar_charts/<br>(PNG Images)"]
    end

    INPUT --> ENGINE
    ENGINE -->|Exports| OUT
```

---

## 📅 Day-by-Day Journey (What We Actually Did)

### 🔵 Day 15 & 16: The Screener & 6 Presets
**The Goal:** Build a tool to quickly find specific types of companies.
**What we did:**
- We created `sprint3_screener_config.yaml` which defines 6 "Presets":
  1. **Quality Compounder** (High returns, low debt)
  2. **Value Pick** (Cheap, good dividends)
  3. **Growth Accelerator** (Fast growing)
  4. **Dividend Champion** (Safe, high payouts)
  5. **Debt-Free Blue Chip** (Zero debt, massive size)
  6. **Turnaround Watch** (Recovering from bad years)
- We built the engine (`sprint3_engine.py`) to read these rules and instantly filter all 92 companies.

### 🔵 Day 17: The Composite Score & Excel Magic
**The Goal:** Give every company a single grade from 0 to 100 and export the results.
**What we did:**
- We wrote a massive algorithm to score companies based on **Profitability (35%), Cash Flow (30%), Growth (20%), and Leverage (15%)**.
- We exported the results to `screener_output.xlsx`.
- *The Magic:* We wrote code that automatically fills the Excel cells with a bright **Green** colour if a company passes a specific threshold!

### 🔵 Day 18 & 20: Peer Percentile Rankings
**The Goal:** Rank companies against their competitors (e.g. TCS vs Infosys).
**What we did:**
- We built `sprint3_peer.py`. It looks at all 11 peer groups (like "IT Services" or "Banks").
- It calculates a **Percentile Rank** for 10 different metrics. (If a company is in the 90th percentile for ROE, it means their ROE is better than 90% of their competitors!).
- **The Edge Case:** For Debt, having *more* is *bad*. So we mathematically inverted the ranking (so the company with the lowest debt gets the highest rank).
- We exported `peer_comparison.xlsx` and automatically colour-coded the cells: Green (Top 25%), Yellow (Middle 50%), Red (Bottom 25%).

### 🔵 Day 19: The Radar Charts
**The Goal:** Visualize the data so it's easy to understand at a glance.
**What we did:**
- We built `sprint3_radar.py`.
- It automatically drew **56 beautiful Radar (Spider Web) charts** as PNG images in the `reports/radar_charts/` folder! Each chart shows exactly how a company performs compared to its peer group median across 8 different metrics.

### 🔵 Day 21: Testing & Execution
**The Goal:** Run the whole pipeline and verify the math.
**What we did:**
- We ran our unit tests for the complex filtering and inverted-debt math, and everything passed perfectly.
- We ran our master script `sprint3_run_all.py` which built all the Excel files and all the charts in just 10 seconds!

---

## 🏆 Final Result

Sprint 3 is fully complete! We now have:
1. Two massive, automatically colour-coded Excel files (`screener_output.xlsx` and `peer_comparison.xlsx`).
2. A folder full of visual Radar Charts for the companies.
3. A highly configurable filtering engine that analysts can easily tweak using a simple YAML file.

We are now ready for **Sprint 4**, where we will wrap all of this incredible data into an interactive Python Dashboard (Streamlit)!
