# 🏗️ Sprint 1: Data Foundation — Complete Summary

> **Think of Sprint 1 as building the foundation of a skyscraper. Before we can build the beautiful glass windows (the dashboard) or the smart elevators (the financial ratios), we need a solid, unbreakable concrete base.**

Over the last 7 days, we took 12 messy, unorganised Excel files and turned them into a single, clean, and highly structured database. Here is exactly what we did, explained in simple terms.

---

## 🔄 Sprint 1 Flowchart: How It All Works

```mermaid
flowchart TD
    subgraph RAW["📥 Messy Excel Data"]
        direction LR
        E1[7 Core Files<br>P&L, Balance Sheet, etc.]
        E2[5 Supporting Files<br>Prices, Sectors, etc.]
    end

    subgraph ETL["⚙️ The ETL Pipeline (sprint1_loader.py)"]
        direction TB
        
        S1["🧹 The Data Janitors<br>(sprint1_normaliser.py)"]
        note1["Fixes names: ' tcs ' → 'TCS'<br>Fixes dates: 'Mar-23' → '2023-03'"]
        
        S2["🛂 The Security Guard<br>(sprint1_validator.py)"]
        note2["Checks 16 Rules:<br>Do assets = liabilities?<br>Are there duplicates?"]
        
        S1 --- note1
        S2 --- note2
        S1 --> S2
    end
    
    subgraph DB["💾 The Clean Database"]
        SQL[("nifty100.db<br>(SQLite Database)")]
        note3["Created using<br>sprint1_schema.sql<br>(10 Tables)"]
        SQL --- note3
    end
    
    subgraph OUT["📄 The Output Reports"]
        direction LR
        O1["load_audit.csv<br>(How many rows loaded?)"]
        O2["validation_failures.csv<br>(What data was broken?)"]
    end

    RAW -->|Read by| ETL
    ETL -->|Saves Clean Data| DB
    ETL -->|Writes Logs| OUT
```

---

## 📅 Day-by-Day Journey (What We Actually Did)

### 🟢 Day 1: Setting up the Workshop
**The Goal:** Get our tools ready.
**What we did:** 
- We created all the folders (`src/`, `db/`, `tests/`) to keep our code organised.
- We installed all the Python tools we needed (like `pandas` for reading Excel and `pytest` for testing code).
- We created a `Makefile` — a remote control that lets us run complex code with simple commands like `make load`.

### 🟢 Day 2: The Data Janitors
**The Goal:** Write code to clean up messy text.
**What we did:**
- We wrote `sprint1_normaliser.py`.
- **The Problem:** The Excel files had messy dates (like "Mar-23", "March 2023", "FY23") and messy company names (like "  TCS  " instead of "TCS").
- **The Solution:** We wrote functions that act like "Data Janitors". They scrub every single date into a perfect `YYYY-MM` format (like "2023-03") and make all company names uppercase with no spaces.
- We also wrote **35+ automated tests** to try and "break" our janitors to prove they work perfectly.

### 🟢 Day 3: The Security Guard
**The Goal:** Make sure bad data doesn't sneak in.
**What we did:**
- We wrote `sprint1_validator.py`.
- We programmed 16 strict "Data Quality (DQ) Rules".
- For example: *Does the Balance Sheet actually balance? (Assets = Liabilities)*. *Are there duplicate companies?*
- If data fails a rule, the Security Guard flags it and writes it down in a log book called `validation_failures.csv`.

### 🟢 Day 4: The Database Blueprint
**The Goal:** Create a permanent, structured home for our data.
**What we did:**
- We wrote `db/sprint1_schema.sql`.
- We designed 10 "tables" (think of them as highly structured Excel sheets inside a secure vault).
- We added strict rules called **Foreign Keys**. This means the database will physically reject a "Profit and Loss" record if the company doesn't exist in the master "Companies" table.

### 🟢 Day 5: The Engine Room (Full Data Load)
**The Goal:** Connect everything together and turn it on!
**What we did:**
- We wrote `sprint1_loader.py`.
- This is the master script. When we run it, it reads all 12 Excel files, hands them to the Janitors to clean, passes them through the Security Guard for checks, and finally locks them safely into the `nifty100.db` database.
- We successfully loaded over **11,000+ rows** of financial data!

### 🟢 Day 6 & 7: Checking our Work
**The Goal:** Make sure nothing exploded.
**What we did:**
- We ran all 35 of our automated tests. (They all passed! 🟢)
- We wrote `sprint1_exploratory_queries.sql` — a set of 10 questions we asked the database to make sure it was healthy. 
- *Question:* "How many companies do you have?" *Database:* "Exactly 92."
- We generated our final audit logs to prove the data foundation is solid.

---

## 🏆 Final Result

We are completely finished with Sprint 1. We now have a clean, bulletproof database (`nifty100.db`) containing 10+ years of financial data for 92 companies. 

We are now ready for **Sprint 2**, where we will use this clean data to start calculating 50+ financial health scores (like ROE, Debt ratios, etc.)!
