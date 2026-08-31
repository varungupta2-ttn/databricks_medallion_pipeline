-- =====================================================================
-- Gold 02 — Revenue by customer
-- One row per customer with order counts and revenue metrics.
-- Source: silver.orders (fact) + silver.customers (dim)
-- =====================================================================
CREATE OR REPLACE TABLE gold.revenue_by_customer AS
SELECT
    c.customer_id,
    c.customer_name,
    c.country,
    c.customer_segment,
    COUNT(DISTINCT o.order_id)          AS order_count,
    ROUND(SUM(o.total_amount), 2)       AS total_revenue,
    ROUND(AVG(o.total_amount), 2)       AS avg_order_value,
    MIN(o.order_date)                   AS first_order_date,
    MAX(o.order_date)                   AS last_order_date
FROM silver.customers c
JOIN silver.orders o
    ON c.customer_id = o.customer_id
WHERE o.order_status = 'Completed'
GROUP BY c.customer_id, c.customer_name, c.country, c.customer_segment;
