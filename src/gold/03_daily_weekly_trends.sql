-- =====================================================================
-- Gold 03 — Daily / weekly sales trends
-- Time-series aggregation for trend charts.
-- Source: silver.orders
-- =====================================================================
CREATE OR REPLACE TABLE gold.daily_weekly_trends AS
SELECT
    o.order_date,
    YEAR(o.order_date)                  AS year,
    WEEKOFYEAR(o.order_date)            AS week_of_year,
    DATE_FORMAT(o.order_date, 'EEEE')   AS day_of_week,
    COUNT(DISTINCT o.order_id)          AS order_count,
    ROUND(SUM(o.total_amount), 2)       AS total_revenue,
    SUM(o.quantity)                     AS total_units
FROM silver.orders o
WHERE o.order_status = 'Completed'
GROUP BY o.order_date
ORDER BY o.order_date;
