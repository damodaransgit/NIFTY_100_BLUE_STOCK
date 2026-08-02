# 🧠 Sprint 5: Intelligence, NLP & PDF Reports — Complete Summary

> **Think of Sprint 5 as the "Robot Analyst".** Instead of us manually reading through years of balance sheets and guessing what they mean, we built an AI logic engine that automatically reads the data, spots trends, flags risks, and writes professional PDF reports for us.

Over the last 7 days, we implemented Natural Language Processing (NLP) to read unstructured text, built a 24-rule expert system to generate pros and cons, ran advanced cash flow forensics, and generated over 100 automated PDF reports!

---

## 🏗️ Sprint 5 Architecture: The Analyst Engine

```mermaid
flowchart TD
    subgraph DATA["🗄️ Raw Data"]
        direction TB
        DB[("nifty100.db")]
        EXCEL["analysis.xlsx"]
    end

    subgraph ENGINE["🤖 The Analyst Engine"]
        NLP["NLP Text Parser<br>(sprint5_parser.py)"]
        RULES["24-Rule AI Engine<br>(sprint5_pros_cons.py)"]
        CASH["Cash Flow Forensics<br>(sprint5_cashflow_kpis.py)"]
        
        NLP --- note1["Extracts numbers<br>using Regex"]
        RULES --- note2["Flags risks (e.g. High Debt)<br>and strengths (e.g. High ROE)"]
        CASH --- note3["Detects Distress &<br>Deleveraging signals"]
    end
    
    subgraph OUTPUT["📄 PDF Report Factory"]
        direction TB
        T["92 Company Tearsheets<br>(2 pages each)"]
        S["11 Sector Summaries"]
        P["1 Massive Portfolio PDF"]
    end

    DATA --> ENGINE
    ENGINE --> OUTPUT
```

---

## 📅 Day-by-Day Journey (What We Actually Did)

### 🔴 Day 29: NLP Text Parser
**The Goal:** Teach our code how to read unstructured English text.
**What we did:**
- We wrote `sprint5_parser.py`.
- It opens `analysis.xlsx`, which contains messy text like `"10 Years: 21%"` or `"Last Year: -2%"`.
- We used **Regex** (Regular Expressions) to automatically scan the text, extract the time period (e.g. 10) and the percentage (e.g. 21.0), and save it cleanly into `analysis_parsed.csv`.

### 🔴 Day 30: AI Pros/Cons Generator
**The Goal:** Write an AI expert system that tells us what is good and bad about a company.
**What we did:**
- We built `sprint5_pros_cons.py`, loaded with **12 Pro Rules and 12 Con Rules**.
- Example Pro Rule: *If ROE > 20% for 3 years, write: "Consistently high return on equity above 20% demonstrates exceptional capital efficiency."*
- Example Con Rule: *If FCF is negative for 3 years, write: "Free cash flow negative for 3 consecutive years raises concern about cash generation quality."*
- It evaluated all 92 companies and generated **157 high-confidence Pro/Con signals**.

### 🔴 Day 31 & 32: Cash Flow Forensics
**The Goal:** Look past the "reported profits" to see if a company is actually generating real cash.
**What we did:**
- We wrote `sprint5_cashflow_kpis.py`.
- We calculated the **CFO Quality Score** (Cash from Operations divided by Net Profit). If it's < 0.5, it flags an "Accrual Risk" (fake profits).
- We scanned for a **Distress Signal** (where a company is burning cash from operations but borrowing money to survive). We found **13 companies in distress!**

### 🔴 Day 33, 34, & 35: The PDF Factory
**The Goal:** Package all this intelligence into beautiful, printable PDFs.
**What we did:**
- We used a library called **ReportLab** to programmatically draw PDFs.
- **Tearsheets:** We generated a 2-page PDF for every single company, complete with Revenue/Profit bar charts, a Cash Flow waterfall chart, and the AI-generated Pros & Cons.
- **Sectors:** We generated 11 PDFs summarising the medians for each sector.
- **Portfolio:** We created a single massive PDF with 1 page per company, showing their 1-year trend arrows (↑ or ↓) for all major metrics.

---

## 🏆 Final Result

Sprint 5 successfully transformed our raw numbers into **Actionable Intelligence**. We didn't just build a database; we built an automated research assistant that can analyze 92 companies and print out a 100-page report in less than 45 seconds!
