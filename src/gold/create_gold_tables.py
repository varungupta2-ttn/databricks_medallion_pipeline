# Databricks notebook source
# MAGIC %md
# MAGIC # Gold — Orchestrator (create_gold_tables)
# MAGIC Creates the `gold` schema and executes the four SQL aggregation models
# MAGIC that build the business-ready analytics tables from the Silver layer.
# MAGIC
# MAGIC Each `.sql` file contains a single `CREATE OR REPLACE TABLE` statement,
# MAGIC so the layer is fully idempotent.

# COMMAND ----------

import os

spark.sql("CREATE SCHEMA IF NOT EXISTS gold")

# COMMAND ----------

# Resolve the folder that holds this notebook's .sql files.
# In Databricks Repos the working dir is the repo path; adjust if needed.
SQL_DIR = os.path.dirname(os.path.abspath(__file__)) \
    if "__file__" in dir() else "."

SQL_FILES = [
    "01_sales_by_product.sql",
    "02_revenue_by_customer.sql",
    "03_daily_weekly_trends.sql",
    "04_customer_segmentation.sql",
]

# COMMAND ----------

def run_sql_file(path):
    with open(path, "r", encoding="utf-8") as fh:
        script = fh.read()
    # Execute each statement (files hold a single statement, but be safe).
    for stmt in [s.strip() for s in script.split(";") if s.strip()]:
        spark.sql(stmt)

for f in SQL_FILES:
    path = os.path.join(SQL_DIR, f)
    print(f"--> executing {f}")
    run_sql_file(path)

# COMMAND ----------

for t in ["gold.sales_by_product", "gold.revenue_by_customer",
          "gold.daily_weekly_trends", "gold.customer_segmentation"]:
    print(f"{t}: {spark.table(t).count():,} rows")

print("Gold layer complete.")
