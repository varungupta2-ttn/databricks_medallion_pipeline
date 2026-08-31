-- =====================================================================
-- Gold 01 — Sales by product
-- Aggregates completed/valid orders per product with revenue & profit.
-- Source: silver.orders (fact) + silver.products (dim)
-- =====================================================================
CREATE OR REPLACE TABLE gold.sales_by_product AS
SELECT
    p.product_id,
    p.product_name,
    p.category,
    SUM(o.quantity)                              AS total_quantity_sold,
    ROUND(SUM(o.total_amount), 2)                AS total_revenue,
    ROUND(SUM(o.quantity * p.cost), 2)           AS total_cost,
    ROUND(SUM(o.total_amount) - SUM(o.quantity * p.cost), 2) AS gross_profit,
    COUNT(DISTINCT o.order_id)                   AS order_count
FROM silver.orders o
JOIN silver.products p
    ON o.product_id = p.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.product_id, p.product_name, p.category;
