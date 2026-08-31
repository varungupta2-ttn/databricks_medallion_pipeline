# Databricks notebook source
# MAGIC %md
# MAGIC # Silver 04 — Referential integrity
# MAGIC Foreign keys in `orders` must exist in the cleaned dimensions.
# MAGIC Orphan rows are quarantined. Uses a **left anti join** to find orphans
# MAGIC and a **left semi join** to keep valid rows.
# MAGIC Reads typed output (`silver_stage.*_t`); writes `orders_r`.
# MAGIC
# MAGIC | FK | References | Expected orphans |
# MAGIC |----|-----------|------------------|
# MAGIC | orders.customer_id | customers | 50 |
# MAGIC | orders.product_id | products | 30 |

# COMMAND ----------

from pyspark.sql import functions as F

# COMMAND ----------

orders = spark.table("silver_stage.orders_t")
customers = spark.table("silver_stage.customers_t").select("customer_id")
products = spark.table("silver_stage.products_t").select("product_id")

# COMMAND ----------

# Orphan customer_id
orphan_cust = (orders.join(customers, "customer_id", "left_anti")
               .withColumn("_reject_reason",
                           F.lit("referential: customer_id not in customers")))

# Orphan product_id (among rows that had a valid customer)
valid_cust = orders.join(customers, "customer_id", "left_semi")
orphan_prod = (valid_cust.join(products, "product_id", "left_anti")
               .withColumn("_reject_reason",
                           F.lit("referential: product_id not in products")))

# Rows valid on both FKs
clean = (valid_cust.join(products, "product_id", "left_semi"))

# COMMAND ----------

(clean.write.format("delta").mode("overwrite")
    .option("overwriteSchema", "true").saveAsTable("silver_stage.orders_r"))

for rejects in (orphan_cust, orphan_prod):
    (rejects.write.format("delta").mode("append")
        .option("mergeSchema", "true").saveAsTable("silver.orders_quarantine"))

# COMMAND ----------

print(f"orders_r: kept {clean.count():,}")
print(f"  orphan customer_id: {orphan_cust.count():,}")
print(f"  orphan product_id : {orphan_prod.count():,}")
print("Referential integrity stage complete.")
