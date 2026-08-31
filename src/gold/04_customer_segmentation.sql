-- =====================================================================
-- Gold 04 — Customer segmentation
-- Segment-level KPIs combining customer master data with order activity.
-- Source: silver.customers (dim) + silver.orders (fact)
-- =====================================================================
CREATE OR REPLACE TABLE gold.customer_segmentation AS
WITH customer_orders AS (
    SELECT
        c.customer_id,
        c.customer_segment,
        c.lifetime_value,
        COUNT(DISTINCT o.order_id)      AS order_count,
        COALESCE(SUM(o.total_amount),0) AS customer_revenue
    FROM silver.customers c
    LEFT JOIN silver.orders o
        ON c.customer_id = o.customer_id
       AND o.order_status = 'Completed'
    GROUP BY c.customer_id, c.customer_segment, c.lifetime_value
)
SELECT
    customer_segment,
    COUNT(*)                                        AS customer_count,
    ROUND(SUM(customer_revenue), 2)                 AS total_revenue,
    ROUND(AVG(lifetime_value), 2)                   AS avg_lifetime_value,
    ROUND(
        SUM(customer_revenue) / NULLIF(SUM(order_count), 0), 2
    )                                               AS avg_order_value,
    ROUND(AVG(order_count), 2)                      AS avg_orders_per_customer
FROM customer_orders
GROUP BY customer_segment
ORDER BY total_revenue DESC;
