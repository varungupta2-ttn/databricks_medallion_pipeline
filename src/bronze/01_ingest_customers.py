# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze — Ingest customers
# MAGIC Raw ingestion of `customers.csv` into `bronze.customers`.
# MAGIC
# MAGIC **Contract:** no cleaning, no filtering. Keep every source row exactly as
# MAGIC it arrived, add audit columns, and write a Delta table (idempotent
# MAGIC overwrite).

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType

# COMMAND ----------

# Parameters (override via widgets in Databricks)
dbutils.widgets.text("landing_path", "/Volumes/main/ecom/landing")
dbutils.widgets.text("batch_id", "manual")

LANDING_PATH = dbutils.widgets.get("landing_path")
BATCH_ID = dbutils.widgets.get("batch_id")
SOURCE_FILE = f"{LANDING_PATH}/customers.csv"
TARGET_TABLE = "bronze.customers"

# COMMAND ----------

# Permissive, string-only schema: preserve raw fidelity. Typing happens in Silver.
customers_schema = StructType([
    StructField("customer_id", StringType(), True),
    StructField("customer_name", StringType(), True),
    StructField("email", StringType(), True),
    StructField("country", StringType(), True),
    StructField("signup_date", StringType(), True),
    StructField("customer_segment", StringType(), True),
    StructField("lifetime_value", StringType(), True),
])

# COMMAND ----------

raw_df = (
    spark.read
    .option("header", "true")
    .schema(customers_schema)
    .csv(SOURCE_FILE)
)

# COMMAND ----------

# Add audit / lineage columns.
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
