# 🧮 Sprint 2: Financial Ratio Engine — Complete Summary

> **Think of Sprint 2 as giving a thorough medical check-up to all 92 companies. We took the raw data from Sprint 1 and ran it through formulas to calculate their "blood pressure" (Debt), "cholesterol" (Cash Flow), and "overall fitness" (Profitability).**

Over the last 7 days, we wrote the code to compute 50+ financial health scores (KPIs) for every company, handling tricky edge cases like negative equity and debt-free businesses. 

---

## 🔄 Sprint 2 Flowchart: The Calculation Engine

```mermaid
flowchart TD
    subgraph DB["💾 Clean Database (from Sprint 1)"]
        direction LR
        T1[(P&L)]
        T2[(Balance Sheet)]
        T3[(Cash Flow)]
    end

    subgraph ENGINE["⚙️ The Financial Engines (Python)"]
        direction TB
        
        R1["💰 Profitability Engine<br>(sprint2_ratios.py)"]
        note1["Calculates ROE, Margins.<br>Handles 'Negative Equity' = None"]
        
        R2["⚖️ Leverage Engine<br>(sprint2_ratios.py)"]
        note2["Calculates Debt & ICR.<br>Flags 'Debt-Free' companies"]
        
        R3["📈 Growth (CAGR) Engine<br>(sprint2_cagr.py)"]
        note3["Calculates 5-yr growth.<br>Handles 'Decline to loss' edge cases"]
        
        R4["💵 Cash Flow Engine<br>(sprint2_cashflow_kpis.py)"]
        note4["Groups companies into 8<br>'Capital Allocation Patterns'"]
        
        R1 --- note1
        R2 --- note2
        R3 --- note3
        R4 --- note4
    end
    
    subgraph OUT["📦 Final Results"]
        O1[("financial_ratios table<br>in nifty100.db<br>(1,200+ rows)")]
        O2["capital_allocation.csv<br>(Who is burning cash?)"]
        O3["ratio_edge_cases.log<br>(Anomalies like Bank ROCE)"]
    end

    DB -->|Read Data| ENGINE
    ENGINE -->|Save Computed KPIs| OUT
```

---

## 📅 Day-by-Day Journey (What We Actually Did)

### 🟡 Day 8: Profitability Ratios
**The Goal:** Calculate how much profit companies make.
**What we did:**
- We wrote `sprint2_ratios.py` to calculate margins (NPM, OPM) and returns (ROE, ROCE, ROA).
- **The Edge Case:** If a company has lost so much money that its Equity is negative, the ROE math breaks. We wrote code to catch this and return `None` instead of a broken number.

### 🟡 Day 9: Leverage & Efficiency Ratios
**The Goal:** See how much debt (loans) companies have.
**What we did:**
- We added calculations for Debt-to-Equity (D/E) and Interest Coverage (ICR).
- **The Edge Case:** Some great companies (like TCS) have absolutely zero debt. If you try to divide by zero interest, a computer crashes. We caught this and explicitly labelled them as `"Debt Free"`.

### 🟡 Day 10: The Growth (CAGR) Engine
**The Goal:** Calculate average growth over 3, 5, and 10 years.
**What we did:**
- We wrote `sprint2_cagr.py`.
- **The Edge Case:** CAGR math is notoriously fragile. If a company made a loss 5 years ago, but a profit today, the formula crashes. We handled all **6 edge cases** (e.g., flagging them as `"TURNAROUND"` or `"DECLINE_TO_LOSS"`).

### 🟡 Day 11: Cash Flow KPIs
**The Goal:** Answer the question: *Are they actually making cash, or just paper profits?*
**What we did:**
- We wrote `sprint2_cashflow_kpis.py`.
- We created a really cool **Capital Allocation Classifier**. By looking at whether their operating, investing, and financing cash flows are positive or negative, we labelled every company into one of 8 groups (e.g., `"Cash Accumulator"`, `"Distress Signal"`, `"Liquidating Assets"`). 

### 🟡 Day 12 & 13: Database Population & Bank Rules
**The Goal:** Calculate all this for all 92 companies and save it.
**What we did:**
- We wrote the master script `sprint2_populate_ratios.py`.
- **The Bank Rule:** Banks naturally have massive debt (that's their business model). We wrote a "carve-out" rule so banks don't get unfairly flagged as "High Risk" for having high debt.
- We ran the script and populated the new `financial_ratios` table with over **1,250 rows** of calculated data!

### 🟡 Day 14: Testing & Review
**The Goal:** Prove our math is perfect.
**What we did:**
- We wrote `sprint2_test_ratios.py` and `sprint2_test_cagr.py` with 17 rigorous unit tests targeting every edge case (zero sales, negative equity, etc.).
- **Result:** All 17 tests passed! 🟢

---

## 🏆 Final Result

We are completely finished with Sprint 2! 

Our SQLite database now contains a massive `financial_ratios` table with all the KPIs (ROE, ROCE, 5-Year Growth, etc.) for every single company, accurately handling all financial edge cases.

We are ready for **Sprint 3**, where we will use these numbers to build the **Investment Screener** (a search engine to find the best stocks)!
