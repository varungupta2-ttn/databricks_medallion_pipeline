# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze — Ingest orders
# MAGIC Raw ingestion of `orders.csv` into `bronze.orders`.
# MAGIC
# MAGIC **Contract:** no cleaning, no filtering. Keep every source row exactly as
# MAGIC it arrived, add audit columns, write a Delta table (idempotent overwrite).

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType

# COMMAND ----------

dbutils.widgets.text("landing_path", "/Volumes/main/ecom/landing")
dbutils.widgets.text("batch_id", "manual")

LANDING_PATH = dbutils.widgets.get("landing_path")
BATCH_ID = dbutils.widgets.get("batch_id")
SOURCE_FILE = f"{LANDING_PATH}/orders.csv"
TARGET_TABLE = "bronze.orders"

# COMMAND ----------

orders_schema = StructType([
    StructField("order_id", StringType(), True),
    StructField("customer_id", StringType(), True),
    StructField("order_date", StringType(), True),
    StructField("product_id", StringType(), True),
    StructField("quantity", StringType(), True),
    StructField("unit_price", StringType(), True),
    StructField("total_amount", StringType(), True),
    StructField("order_status", StringType(), True),
    StructField("payment_date", StringType(), True),
])

# COMMAND ----------

raw_df = (
    spark.read
    .option("header", "true")
    .schema(orders_schema)
    .csv(SOURCE_FILE)
)

# COMMAND ----------

bronze_df = (
    raw_df
    .withColumn("_ingest_ts", F.current_timestamp())
    .withColumn("_source_file", F.input_file_name())
    .withColumn("_batch_id", F.lit(BATCH_ID))
)

# COMMAND ----------

spark.sql("CREATE SCHEMA IF NOT EXISTS bronze")

(
    bronze_df.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable(TARGET_TABLE)
)

# COMMAND ----------

count = spark.table(TARGET_TABLE).count()
print(f"[bronze] {TARGET_TABLE}: {count:,} rows ingested (batch={BATCH_ID})")
