
-- analysis.sql  |  Customer Segmentation Project


-- Q1: Revenue and size profile per segment
SELECT 
    "Segmentation Group" AS segment, 
    COUNT(*) AS Customers,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS share_pct,
    ROUND(AVG("Age"),1) AS avg_age,
    ROUND(AVG("Income Level"), 0) AS avg_income,
    ROUND(AVG("Coverage Amount"), 0) AS avg_coverage,
    ROUND(AVG("Premium Amount"), 0) AS avg_premium,
    ROUND(SUM("Premium Amount"), 0) AS total_premium,
    ROUND(SUM("Premium Amount") * 100.0 / SUM(SUM("Premium Amount")) OVER (), 1) AS revenue_share_pct

FROM customers
GROUP BY 1
ORDER BY 1 

-- Q2: Income bracket breakdown per segment
SELECT
    "Segmentation Group" AS segment,
    CASE
        WHEN "Income Level" < 30000  THEN '1. Low  (<30k)'
        WHEN "Income Level" < 60000  THEN '2. Mid  (30-60k)'
        WHEN "Income Level" < 100000 THEN '3. Upper-Mid (60-100k)'
        ELSE                              '4. High (100k+)'
    END AS income_bracket,
    COUNT(*) AS customers,
    ROUND(COUNT(*)*100.0 / SUM(COUNT(*)) OVER (PARTITION BY "Segmentation Group"),1) AS pct_in_segment
FROM customers
GROUP BY 1,2
ORDER BY 1,2

-- Q3: Top 15 regions by customer count
SELECT 
    "Geographic Information" AS region,
    COUNT(*) AS customers,
    ROUND(AVG("Premium Amount"), 0) AS avg_premium
FROM customers
GROUP BY 1
ORDER BY 2 DESC
LIMIT 15

-- Q4: YoY purchase trend per segment
SELECT 
    EXTRACT(YEAR FROM "Purchase History") AS year,
    "Segmentation Group" AS segment,
    COUNT(*) AS purchases
FROM customers
GROUP BY 1, 2
ORDER BY 1,2 

-- Q5:Premium percentiles per segment
SELECT
    "Segmentation Group" AS segment,
    ROUND(MIN("Premium Amount"),0)                                          AS min,
    ROUND(PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY "Premium Amount"),0) AS p25,
    ROUND(PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY "Premium Amount"),0) AS median,
    ROUND(PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY "Premium Amount"),0) AS p75,
    ROUND(PERCENTILE_CONT(0.90) WITHIN GROUP (ORDER BY "Premium Amount"),0) AS p90,
    ROUND(MAX("Premium Amount"),0)                                          AS max
FROM customers
GROUP BY 1
ORDER BY 1
