-- All 5 KPI queries, run directly against pharma_dw.db
-- Each is a standalone query you can also paste into any SQLite viewer.

-- ============================================================
-- KPI 1: Regional sales trends by month
-- ============================================================
-- name: kpi_regional_sales_trends
SELECT
    r.region,
    d.year,
    d.month,
    ROUND(SUM(f.total_sale_amount), 2) AS total_revenue,
    SUM(f.units_sold) AS total_units,
    COUNT(DISTINCT f.transaction_id) AS num_transactions
FROM fact_sales f
JOIN dim_region r ON f.region_key = r.region_key
JOIN dim_date d ON f.date_key = d.date_key
GROUP BY r.region, d.year, d.month
ORDER BY r.region, d.year, d.month;

-- ============================================================
-- KPI 2: Prescription vs OTC volume split by category
-- ============================================================
-- name: kpi_prescription_volumes
SELECT
    p.category,
    f.prescription_flag,
    SUM(f.units_sold) AS total_units,
    ROUND(SUM(f.total_sale_amount), 2) AS total_revenue
FROM fact_sales f
JOIN dim_product p ON f.product_key = p.product_key
GROUP BY p.category, f.prescription_flag
ORDER BY p.category, f.prescription_flag;

-- ============================================================
-- KPI 3: Quarter-over-quarter revenue growth by region
-- ============================================================
-- name: kpi_qoq_growth_rates
WITH quarterly AS (
    SELECT
        r.region,
        d.year,
        d.quarter,
        ROUND(SUM(f.total_sale_amount), 2) AS revenue
    FROM fact_sales f
    JOIN dim_region r ON f.region_key = r.region_key
    JOIN dim_date d ON f.date_key = d.date_key
    GROUP BY r.region, d.year, d.quarter
),
with_lag AS (
    SELECT
        *,
        LAG(revenue) OVER (PARTITION BY region ORDER BY year, quarter) AS prev_revenue
    FROM quarterly
)
SELECT
    region,
    year,
    quarter,
    revenue,
    prev_revenue,
    CASE
        WHEN prev_revenue IS NULL OR prev_revenue = 0 THEN NULL
        ELSE ROUND(100.0 * (revenue - prev_revenue) / prev_revenue, 2)
    END AS qoq_growth_pct
FROM with_lag
ORDER BY region, year, quarter;

-- ============================================================
-- KPI 4: Top-selling products by revenue
-- ============================================================
-- name: kpi_top_products
SELECT
    p.product_name,
    p.category,
    ROUND(SUM(f.total_sale_amount), 2) AS total_revenue,
    SUM(f.units_sold) AS total_units,
    ROUND(AVG(f.unit_price), 2) AS avg_unit_price
FROM fact_sales f
JOIN dim_product p ON f.product_key = p.product_key
GROUP BY p.product_name, p.category
ORDER BY total_revenue DESC;

-- ============================================================
-- KPI 5: Pharmacy-level performance ranking
-- ============================================================
-- name: kpi_pharmacy_performance
SELECT
    ph.pharmacy_id,
    r.region,
    ROUND(SUM(f.total_sale_amount), 2) AS total_revenue,
    COUNT(DISTINCT f.transaction_id) AS num_transactions,
    ROUND(SUM(f.total_sale_amount) * 1.0 / COUNT(DISTINCT f.transaction_id), 2) AS avg_transaction_value,
    RANK() OVER (ORDER BY SUM(f.total_sale_amount) DESC) AS revenue_rank
FROM fact_sales f
JOIN dim_pharmacy ph ON f.pharmacy_key = ph.pharmacy_key
JOIN dim_region r ON f.region_key = r.region_key
GROUP BY ph.pharmacy_id, r.region
ORDER BY revenue_rank;
