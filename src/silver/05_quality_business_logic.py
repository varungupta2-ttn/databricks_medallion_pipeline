# Databricks notebook source
# MAGIC %md
# MAGIC # Silver 05 — Business logic
# MAGIC Cross-field / domain rules on typed, referentially valid data.
# MAGIC Reads `silver_stage.orders_r` (+ typed dims) and writes the final
# MAGIC staging tables consumed by `create_silver_tables.py`.
# MAGIC
# MAGIC Rules:
# MAGIC * orders: `quantity > 0`
# MAGIC * orders: `total_amount ≈ quantity * unit_price` (±0.01) — else **repaired**
# MAGIC * orders: `payment_date` only when status = Completed; must be >= order_date
# MAGIC * products: `cost <= price`
# MAGIC * customers: `lifetime_value >= 0`

# COMMAND ----------

from pyspark.sql import functions as F

# COMMAND ----------

# MAGIC %md ### orders

# COMMAND ----------

o = spark.table("silver_stage.orders_r")

# Hard rule: quantity must be positive.
valid_qty = F.col("quantity") > 0

# Payment-date rules: present only for Completed, and not before order_date.
bad_payment = (
    ((F.col("order_status") != "Completed") & F.col("payment_date").isNotNull())
    | (F.col("payment_date").isNotNull() & (F.col("payment_date") < F.col("order_date")))
)

hard_valid = valid_qty & ~bad_payment

clean_orders = o.filter(hard_valid)
bad_orders = (o.filter(~hard_valid | hard_valid.isNull())
              .withColumn("_reject_reason",
                          F.lit("business: bad quantity or payment_date")))

# Soft rule (repair, don't reject): recompute total_amount from qty * unit_price.
clean_orders = clean_orders.withColumn(
    "total_amount", F.round(F.col("quantity") * F.col("unit_price"), 2).cast("decimal(12,2)")
)

(clean_orders.write.format("delta").mode("overwrite")
    .option("overwriteSchema", "true").saveAsTable("silver_stage.orders_b"))
(bad_orders.write.format("delta").mode("append")
    .option("mergeSchema", "true").saveAsTable("silver.orders_quarantine"))

print(f"orders_b: kept {clean_orders.count():,} | quarantined {bad_orders.count():,}")

# COMMAND ----------

# MAGIC %md ### products — cost must not exceed price

# COMMAND ----------

p = spark.table("silver_stage.products_t")
valid = F.col("cost") <= F.col("price")
clean_p = p.filter(valid)
bad_p = (p.filter(~valid | valid.isNull())
         .withColumn("_reject_reason", F.lit("business: cost > price")))

(clean_p.write.format("delta").mode("overwrite")
    .option("overwriteSchema", "true").saveAsTable("silver_stage.products_b"))
(bad_p.write.format("delta").mode("append")
    .option("mergeSchema", "true").saveAsTable("silver.products_quarantine"))

print(f"products_b: kept {clean_p.count():,} | quarantined {bad_p.count():,}")

# COMMAND ----------

# MAGIC %md ### customers — lifetime_value must be non-negative

# COMMAND ----------

c = spark.table("silver_stage.customers_t")
valid = F.col("lifetime_value") >= 0
clean_c = c.filter(valid)
bad_c = (c.filter(~valid | valid.isNull())
         .withColumn("_reject_reason", F.lit("business: negative lifetime_value")))

(clean_c.write.format("delta").mode("overwrite")
    .option("overwriteSchema", "true").saveAsTable("silver_stage.customers_b"))
(bad_c.write.format("delta").mode("append")
    .option("mergeSchema", "true").saveAsTable("silver.customers_quarantine"))

print(f"customers_b: kept {clean_c.count():,} | quarantined {bad_c.count():,}")

# COMMAND ----------

print("Business logic stage complete.")
