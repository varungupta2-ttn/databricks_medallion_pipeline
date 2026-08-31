-- =====================================================================
-- schema.sql — DDL for the Medallion architecture (Delta Lake).
-- Run in Databricks (Spark SQL). Creates schemas + typed Silver/Gold tables.
--
-- Bronze tables are created by the ingestion notebooks (schema-on-read),
-- so only the schema (database) is declared here for Bronze.
-- =====================================================================

-- ---------------------------------------------------------------------
-- Schemas / databases
-- ---------------------------------------------------------------------
CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS silver_stage;   -- intermediate DQ staging
CREATE SCHEMA IF NOT EXISTS gold;

-- ---------------------------------------------------------------------
-- SILVER — typed, cleansed tables (populated by src/silver/*)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS silver.customers (
    customer_id       INT,
    customer_name     STRING,
    email             STRING,
    country           STRING,
    signup_date       DATE,
    customer_segment  STRING,
    lifetime_value    DECIMAL(12,2)
) USING DELTA;

CREATE TABLE IF NOT EXISTS silver.products (
    product_id        INT,
    product_name      STRING,
    category          STRING,
    price             DECIMAL(12,2),
    cost              DECIMAL(12,2),
    stock_quantity    INT,
    reorder_level     INT
) USING DELTA;

CREATE TABLE IF NOT EXISTS silver.orders (
    order_id          INT,
    customer_id       INT,
    product_id        INT,
    order_date        DATE,
    quantity          INT,
    unit_price        DECIMAL(12,2),
    total_amount      DECIMAL(12,2),
    order_status      STRING,
    payment_date      DATE
) USING DELTA;

-- Quarantine tables (rejected rows + reason). Schema is flexible; created
-- on write by the Silver modules, declared here for documentation.
CREATE TABLE IF NOT EXISTS silver.customers_quarantine (
    customer_id STRING, customer_name STRING, email STRING, country STRING,
    signup_date STRING, customer_segment STRING, lifetime_value STRING,
    _reject_reason STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS silver.orders_quarantine (
    order_id STRING, customer_id STRING, order_date STRING, product_id STRING,
    quantity STRING, unit_price STRING, total_amount STRING,
    order_status STRING, payment_date STRING, _reject_reason STRING
) USING DELTA;

CREATE TABLE IF NOT EXISTS silver.products_quarantine (
    product_id STRING, product_name STRING, category STRING, price STRING,
    cost STRING, stock_quantity STRING, reorder_level STRING,
    _reject_reason STRING
) USING DELTA;

-- ---------------------------------------------------------------------
-- GOLD — analytics tables (populated by src/gold/*)
-- These are CREATE OR REPLACE'd by the Gold SQL models; declared for docs.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS gold.sales_by_product (
    product_id INT, product_name STRING, category STRING,
    total_quantity_sold BIGINT, total_revenue DECIMAL(18,2),
    total_cost DECIMAL(18,2), gross_profit DECIMAL(18,2), order_count BIGINT
) USING DELTA;

CREATE TABLE IF NOT EXISTS gold.revenue_by_customer (
    customer_id INT, customer_name STRING, country STRING,
    customer_segment STRING, order_count BIGINT, total_revenue DECIMAL(18,2),
    avg_order_value DECIMAL(18,2), first_order_date DATE, last_order_date DATE
) USING DELTA;

CREATE TABLE IF NOT EXISTS gold.daily_weekly_trends (
    order_date DATE, year INT, week_of_year INT, day_of_week STRING,
    order_count BIGINT, total_revenue DECIMAL(18,2), total_units BIGINT
) USING DELTA;

CREATE TABLE IF NOT EXISTS gold.customer_segmentation (
    customer_segment STRING, customer_count BIGINT,
    total_revenue DECIMAL(18,2), avg_lifetime_value DECIMAL(18,2),
    avg_order_value DECIMAL(18,2), avg_orders_per_customer DECIMAL(18,2)
) USING DELTA;
