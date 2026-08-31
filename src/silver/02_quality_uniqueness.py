# Databricks notebook source
# MAGIC %md
# MAGIC # Silver 02 — Uniqueness
# MAGIC Removes duplicate primary keys. Keeps the first occurrence per key
# MAGIC (ordered by `_ingest_ts`), quarantines the rest.
# MAGIC Reads the *completeness* output (`silver_stage.*_c`) and writes `*_u`.
# MAGIC
# MAGIC | Table | Key | Expected duplicates removed |
# MAGIC |-------|-----|-----------------------------|
# MAGIC | customers | customer_id | 10 |
# MAGIC | orders | order_id | 20 |
# MAGIC | products | product_id | 0 |

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.window import Window

# COMMAND ----------

def dedupe(source_tbl, key, clean_tbl, quarantine_tbl):
    df = spark.table(source_tbl)
    w = Window.partitionBy(key).orderBy(F.col("_ingest_ts").asc())
    ranked = df.withColumn("_rn", F.row_number().over(w))

    clean = ranked.filter(F.col("_rn") == 1).drop("_rn")
    dups = (ranked.filter(F.col("_rn") > 1).drop("_rn")
            .withColumn("_reject_reason", F.lit(f"uniqueness: duplicate {key}")))

    (clean.write.format("delta").mode("overwrite")
        .option("overwriteSchema", "true").saveAsTable(clean_tbl))
    (dups.write.format("delta").mode("append")
        .option("mergeSchema", "true").saveAsTable(quarantine_tbl))

    print(f"{clean_tbl}: kept {clean.count():,} | removed {dups.count():,} duplicate {key}")

# COMMAND ----------

dedupe("silver_stage.customers_c", "customer_id",
       "silver_stage.customers_u", "silver.customers_quarantine")

dedupe("silver_stage.orders_c", "order_id",
       "silver_stage.orders_u", "silver.orders_quarantine")

dedupe("silver_stage.products_c", "product_id",
       "silver_stage.products_u", "silver.products_quarantine")

# COMMAND ----------

print("Uniqueness stage complete.")
