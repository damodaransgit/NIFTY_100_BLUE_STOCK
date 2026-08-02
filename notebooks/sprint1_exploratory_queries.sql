-- =============================================================================
-- EXPLORATORY QUERIES — Checking our Work
-- =============================================================================
-- We run these 10 queries directly in SQLite to make sure our data
-- loaded correctly and to answer some basic questions about the dataset.
-- =============================================================================

-- 1. How many companies did we load? (Must be exactly 92)
SELECT COUNT(*) AS total_companies FROM companies;

-- 2. Are there any orphan rows in P&L? (Should be 0)
-- A Foreign Key check to see if any P&L rows belong to a company not in our master list.
SELECT COUNT(*) AS orphan_pl_rows 
FROM profitandloss p 
LEFT JOIN companies c ON p.company_id = c.id 
WHERE c.id IS NULL;

-- 3. How many years of data do we have for each company?
-- Helps us find companies with missing history.
SELECT company_id, COUNT(*) AS years_of_data 
FROM profitandloss 
GROUP BY company_id 
ORDER BY years_of_data ASC 
LIMIT 10;

-- 4. Which companies have less than 5 years of data? (Coverage Check)
SELECT company_id, COUNT(*) AS years_of_data 
FROM profitandloss 
GROUP BY company_id 
HAVING years_of_data < 5;

-- 5. What is the total row count across all time-series tables?
SELECT 
    (SELECT COUNT(*) FROM profitandloss) AS pl_rows,
    (SELECT COUNT(*) FROM balancesheet) AS bs_rows,
    (SELECT COUNT(*) FROM cashflow) AS cf_rows,
    (SELECT COUNT(*) FROM stock_prices) AS price_rows;

-- 6. Show 5 random companies to spot-check the data (Manual Review)
SELECT id, company_name, face_value 
FROM companies 
ORDER BY RANDOM() 
LIMIT 5;

-- 7. Do we have any companies with zero or negative sales in the latest year? (DQ Check)
SELECT company_id, year, sales 
FROM profitandloss 
WHERE sales <= 0;

-- 8. How many companies are in each broad sector?
SELECT broad_sector, COUNT(*) as num_companies 
FROM sectors 
GROUP BY broad_sector 
ORDER BY num_companies DESC;

-- 9. Check if Balance Sheet actually balances (Assets = Liabilities)
-- Shows top 5 worst offenders for rounding errors.
SELECT company_id, year, total_assets, total_liabilities, 
       ABS(total_assets - total_liabilities) AS difference 
FROM balancesheet 
WHERE difference > 0 
ORDER BY difference DESC 
LIMIT 5;

-- 10. List companies that have missing Annual Report links for 2024
SELECT c.id, c.company_name 
FROM companies c 
LEFT JOIN documents d ON c.id = d.company_id AND d.year = 2024 
WHERE d.company_id IS NULL;
