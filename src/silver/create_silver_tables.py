# Databricks notebook source
# MAGIC %md
# MAGIC # Silver — Orchestrator (create_silver_tables)
# MAGIC Runs the five data-quality modules in order, then publishes the final
# MAGIC `silver.customers`, `silver.orders`, `silver.products` tables from the
# MAGIC last staging output and prints a reconciliation report.
# MAGIC
# MAGIC Order: completeness → uniqueness → type validation →
# MAGIC referential integrity → business logic.

# COMMAND ----------

from pyspark.sql import functions as F

spark.sql("CREATE SCHEMA IF NOT EXISTS silver")

# COMMAND ----------

# Fresh run: clear previous quarantine tables so counts are not cumulative.
for t in ["silver.customers_quarantine",
          "silver.orders_quarantine",
          "silver.products_quarantine"]:
    spark.sql(f"DROP TABLE IF EXISTS {t}")

# COMMAND ----------

modules = [
    "01_quality_completeness",
    "02_quality_uniqueness",
    "03_quality_type_validation",
    "04_quality_referential_integrity",
    "05_quality_business_logic",
]

for m in modules:
    print(f"--> running {m}")
    dbutils.notebook.run(m, timeout_seconds=1800)

# COMMAND ----------

# MAGIC %md ### Publish final Silver tables (select business columns only)

# COMMAND ----------

FINAL_COLS = {
    "customers": ["customer_id", "customer_name", "email", "country",
                  "signup_date", "customer_segment", "lifetime_value"],
    "orders": ["order_id", "customer_id", "product_id", "order_date",
               "quantity", "unit_price", "total_amount", "order_status",
               "payment_date"],
    "products": ["product_id", "product_name", "category", "price", "cost",
                 "stock_quantity", "reorder_level"],
}

STAGE = {
    "customers": "silver_stage.customers_b",
    "orders": "silver_stage.orders_b",
    "products": "silver_stage.products_b",
}

for entity, cols in FINAL_COLS.items():
    df = spark.table(STAGE[entity]).select(*cols)
    (df.write.format("delta").mode("overwrite")
        .option("overwriteSchema", "true").saveAsTable(f"silver.{entity}"))
    print(f"published silver.{entity}: {df.count():,} rows")

# COMMAND ----------

# MAGIC %md ### Reconciliation report

# COMMAND ----------

def q_counts(tbl):
    if not spark.catalog.tableExists(tbl):
        return []
    return (spark.table(tbl)
            .groupBy("_reject_reason").count()
            .orderBy("_reject_reason").collect())

print("=" * 70)
print("SILVER DATA-QUALITY RECONCILIATION")
print("=" * 70)
for entity in ["customers", "orders", "products"]:
    print(f"\n[{entity}]  final rows: {spark.table(f'silver.{entity}').count():,}")
    rows = q_counts(f"silver.{entity}_quarantine")
    total = sum(r["count"] for r in rows)
    for r in rows:
        print(f"    - {r['_reject_reason']:<55} {r['count']:>6,}")
    print(f"    quarantined total: {total:,}")

print("\nExpected injected issues (approx): ~700 across all tables (0.7%).")
print("Silver layer complete.")
