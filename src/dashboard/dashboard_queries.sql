-- =====================================================================
-- Dashboard queries — run against the GOLD layer in Databricks SQL.
-- Each query below powers one dashboard visual (see DASHBOARD_GUIDE.md).
-- =====================================================================

-- ---------------------------------------------------------------------
-- KPI 1: Total revenue, orders, and average order value (counters)
-- ---------------------------------------------------------------------
SELECT
    ROUND(SUM(total_revenue), 2)          AS total_revenue,
    SUM(order_count)                      AS total_orders,
    ROUND(SUM(total_revenue) / NULLIF(SUM(order_count), 0), 2) AS avg_order_value
FROM gold.sales_by_product;

-- ---------------------------------------------------------------------
-- V1: Top 10 products by revenue (bar chart)
-- ---------------------------------------------------------------------
SELECT product_name, category, total_revenue, gross_profit
FROM gold.sales_by_product
ORDER BY total_revenue DESC
LIMIT 10;

-- ---------------------------------------------------------------------
-- V2: Revenue by category (pie / donut)
-- ---------------------------------------------------------------------
SELECT category, ROUND(SUM(total_revenue), 2) AS revenue
FROM gold.sales_by_product
GROUP BY category
ORDER BY revenue DESC;

-- ---------------------------------------------------------------------
-- V3: Daily revenue trend (line chart)
-- ---------------------------------------------------------------------
SELECT order_date, total_revenue, order_count
FROM gold.daily_weekly_trends
ORDER BY order_date;

-- ---------------------------------------------------------------------
-- V4: Weekly revenue trend (line/area chart)
-- ---------------------------------------------------------------------
SELECT year, week_of_year,
       ROUND(SUM(total_revenue), 2) AS weekly_revenue,
       SUM(order_count)             AS weekly_orders
FROM gold.daily_weekly_trends
GROUP BY year, week_of_year
ORDER BY year, week_of_year;

-- ---------------------------------------------------------------------
-- V5: Revenue by customer segment (bar chart)
-- ---------------------------------------------------------------------
SELECT customer_segment, customer_count, total_revenue,
       avg_lifetime_value, avg_order_value
FROM gold.customer_segmentation
ORDER BY total_revenue DESC;

-- ---------------------------------------------------------------------
-- V6: Top 10 customers by revenue (table)
-- ---------------------------------------------------------------------
SELECT customer_name, country, customer_segment,
       order_count, total_revenue, avg_order_value
FROM gold.revenue_by_customer
ORDER BY total_revenue DESC
LIMIT 10;

-- ---------------------------------------------------------------------
-- V7: Revenue by country (map / bar)
-- ---------------------------------------------------------------------
SELECT country, ROUND(SUM(total_revenue), 2) AS revenue,
       SUM(order_count) AS orders
FROM gold.revenue_by_customer
GROUP BY country
ORDER BY revenue DESC;
