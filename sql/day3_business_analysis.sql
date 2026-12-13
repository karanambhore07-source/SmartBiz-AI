
USE smartbiz_ai;

-- 1. SALES OVERVIEW
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT invoice) AS total_invoices,
    SUM(CASE
        WHEN is_cancelled = 0 AND is_return = 0
        THEN quantity ELSE 0
    END) AS total_units_sold,
    ROUND(SUM(CASE
        WHEN is_cancelled = 0 AND is_return = 0
        THEN revenue ELSE 0
    END), 2) AS total_revenue,
    COUNT(DISTINCT customer_id) AS unique_customers
FROM online_retail;


-- 2. TOP 10 COUNTRIES
SELECT
    country,
    ROUND(SUM(revenue), 2) AS total_revenue,
    SUM(quantity) AS total_units_sold,
    COUNT(DISTINCT invoice) AS total_invoices
FROM online_retail
WHERE is_cancelled = 0 AND is_return = 0
GROUP BY country
ORDER BY total_revenue DESC
LIMIT 10;


-- 3. TOP 10 PRODUCTS
SELECT
    stock_code,
    description,
    ROUND(SUM(revenue), 2) AS total_revenue,
    SUM(quantity) AS total_quantity_sold,
    COUNT(DISTINCT invoice) AS total_invoices
FROM online_retail
WHERE is_cancelled = 0 AND is_return = 0
GROUP BY stock_code, description
ORDER BY total_revenue DESC
LIMIT 10;


-- 4. MONTHLY SALES TREND
SELECT
    DATE_FORMAT(invoice_date, '%Y-%m') AS sales_month,
    ROUND(SUM(revenue), 2) AS monthly_revenue,
    SUM(quantity) AS total_units_sold,
    COUNT(DISTINCT invoice) AS total_invoices
FROM online_retail
WHERE is_cancelled = 0 AND is_return = 0
GROUP BY DATE_FORMAT(invoice_date, '%Y-%m')
ORDER BY sales_month;


-- 5. TOP 10 CUSTOMERS
SELECT
    customer_id,
    ROUND(SUM(revenue), 2) AS total_revenue,
    SUM(quantity) AS total_quantity,
    COUNT(DISTINCT invoice) AS total_invoices
FROM online_retail
WHERE
    is_cancelled = 0
    AND is_return = 0
    AND customer_id IS NOT NULL
GROUP BY customer_id
ORDER BY total_revenue DESC
LIMIT 10;

