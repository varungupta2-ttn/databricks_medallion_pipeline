# Databricks notebook source
# MAGIC %md
# MAGIC # Silver 03 — Type validation
# MAGIC Casts raw string columns to their proper types and validates
# MAGIC ranges/formats/domains. Uncastable or out-of-range rows are quarantined.
# MAGIC Reads the *uniqueness* output (`silver_stage.*_u`) and writes typed `*_t`.

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType, DecimalType, DateType

# COMMAND ----------

DEC = DecimalType(12, 2)

def cast_int(col):
    return F.col(col).cast(IntegerType())

def cast_dec(col):
    return F.col(col).cast(DEC)

def cast_date(col):
    # Source dates are ISO (yyyy-MM-dd); to_date returns NULL if unparseable.
    return F.to_date(F.col(col), "yyyy-MM-dd")

def write_split(typed_df, valid_cond, clean_tbl, quarantine_tbl, reason):
    clean = typed_df.filter(valid_cond)
    rejects = (typed_df.filter(~valid_cond | valid_cond.isNull())
               .withColumn("_reject_reason", F.lit(reason)))
    (clean.write.format("delta").mode("overwrite")
        .option("overwriteSchema", "true").saveAsTable(clean_tbl))
    (rejects.write.format("delta").mode("append")
        .option("mergeSchema", "true").saveAsTable(quarantine_tbl))
    print(f"{clean_tbl}: kept {clean.count():,} | quarantined {rejects.count():,} ({reason})")

# COMMAND ----------

# MAGIC %md ### customers

# COMMAND ----------

c = spark.table("silver_stage.customers_u")
c_typed = (c
    .withColumn("customer_id", cast_int("customer_id"))
    .withColumn("signup_date", cast_date("signup_date"))
    .withColumn("lifetime_value", cast_dec("lifetime_value"))
)
valid = (
    c_typed.customer_id.isNotNull()
    & (F.col("customer_id") > 0)
    & c_typed.signup_date.isNotNull()
    & c_typed.lifetime_value.isNotNull()
    & (F.col("lifetime_value") >= 0)
    & F.col("customer_segment").isin("Premium", "Standard", "Basic")
)
write_split(c_typed, valid, "silver_stage.customers_t",
            "silver.customers_quarantine", "type: cast/range/domain failure")

# COMMAND ----------

# MAGIC %md ### products

# COMMAND ----------

p = spark.table("silver_stage.products_u")
p_typed = (p
    .withColumn("product_id", cast_int("product_id"))
    .withColumn("price", cast_dec("price"))
    .withColumn("cost", cast_dec("cost"))
    .withColumn("stock_quantity", cast_int("stock_quantity"))
    .withColumn("reorder_level", cast_int("reorder_level"))
)
valid = (
    p_typed.product_id.isNotNull() & (F.col("product_id") > 0)
    & p_typed.price.isNotNull() & (F.col("price") >= 0)
    & p_typed.cost.isNotNull() & (F.col("cost") >= 0)
    & p_typed.stock_quantity.isNotNull() & (F.col("stock_quantity") >= 0)
    & p_typed.reorder_level.isNotNull() & (F.col("reorder_level") >= 0)
)
write_split(p_typed, valid, "silver_stage.products_t",
            "silver.products_quarantine", "type: cast/range failure")

# COMMAND ----------

# MAGIC %md ### orders

# COMMAND ----------

o = spark.table("silver_stage.orders_u")
o_typed = (o
    .withColumn("order_id", cast_int("order_id"))
    .withColumn("customer_id", cast_int("customer_id"))
    .withColumn("product_id", cast_int("product_id"))
    .withColumn("order_date", cast_date("order_date"))
    .withColumn("quantity", cast_int("quantity"))
    .withColumn("unit_price", cast_dec("unit_price"))
    .withColumn("total_amount", cast_dec("total_amount"))
    # payment_date is nullable by design; empty string -> NULL date
    .withColumn("payment_date",
                F.when(F.trim(F.col("payment_date")) == "", None)
                 .otherwise(cast_date("payment_date")))
)
valid = (
    o_typed.order_id.isNotNull() & (F.col("order_id") > 0)
    & o_typed.customer_id.isNotNull() & (F.col("customer_id") > 0)
    & o_typed.product_id.isNotNull() & (F.col("product_id") > 0)
    & o_typed.order_date.isNotNull()
    & o_typed.quantity.isNotNull() & (F.col("quantity") >= 0)
    & o_typed.unit_price.isNotNull() & (F.col("unit_price") >= 0)
    & o_typed.total_amount.isNotNull() & (F.col("total_amount") >= 0)
    & F.col("order_status").isin("Pending", "Completed", "Cancelled")
)
write_split(o_typed, valid, "silver_stage.orders_t",
            "silver.orders_quarantine", "type: cast/range/domain failure")

# COMMAND ----------

print("Type validation stage complete.")
