# Databricks notebook source
# MAGIC %md
# MAGIC # Silver 01 — Completeness
# MAGIC First data-quality gate. Ensures required fields / keys are present.
# MAGIC Reads **Bronze** tables and writes cleaned rows to the `silver_stage`
# MAGIC schema, quarantining incomplete rows.
# MAGIC
# MAGIC | Table | Rule | Expected rejects |
# MAGIC |-------|------|------------------|
# MAGIC | customers | `email` present | 50 |
# MAGIC | customers | `customer_id` present | 0 |
# MAGIC | orders | `order_id` present | 0 |
# MAGIC | orders | `customer_id` present | 100 |
# MAGIC | orders | `product_id` present | 200 |
# MAGIC | products | `product_id` present | 0 |

# COMMAND ----------

from pyspark.sql import functions as F

spark.sql("CREATE SCHEMA IF NOT EXISTS silver_stage")
spark.sql("CREATE SCHEMA IF NOT EXISTS silver")  # quarantine tables live here

# COMMAND ----------

def is_blank(col):
    """True when a string column is NULL or empty/whitespace."""
    return col.isNull() | (F.trim(col) == "")

def split_and_write(df, condition, clean_tbl, quarantine_tbl, reason):
    """Split df on `condition` (True = clean). Append rejects to quarantine."""
    clean = df.filter(condition)
    rejects = df.filter(~condition).withColumn("_reject_reason", F.lit(reason))

    (clean.write.format("delta").mode("overwrite")
        .option("overwriteSchema", "true").saveAsTable(clean_tbl))
    (rejects.write.format("delta").mode("append")
        .option("mergeSchema", "true").saveAsTable(quarantine_tbl))

    print(f"{clean_tbl}: kept {clean.count():,} | quarantined {rejects.count():,} ({reason})")

# COMMAND ----------

# MAGIC %md ### customers — email + customer_id must be present

# COMMAND ----------

customers = spark.table("bronze.customers")
cond = ~is_blank(F.col("customer_id")) & ~is_blank(F.col("email"))
split_and_write(
    customers, cond,
    "silver_stage.customers_c", "silver.customers_quarantine",
    "completeness: missing customer_id or email",
)

# COMMAND ----------

# MAGIC %md ### orders — order_id, customer_id, product_id must be present

# COMMAND ----------

orders = spark.table("bronze.orders")
cond = (
    ~is_blank(F.col("order_id"))
    & ~is_blank(F.col("customer_id"))
    & ~is_blank(F.col("product_id"))
)
split_and_write(
    orders, cond,
    "silver_stage.orders_c", "silver.orders_quarantine",
    "completeness: missing order_id / customer_id / product_id",
)

# COMMAND ----------

# MAGIC %md ### products — product_id must be present

# COMMAND ----------

products = spark.table("bronze.products")
cond = ~is_blank(F.col("product_id"))
split_and_write(
    products, cond,
    "silver_stage.products_c", "silver.products_quarantine",
    "completeness: missing product_id",
)

# COMMAND ----------

print("Completeness stage complete.")
