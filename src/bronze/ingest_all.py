# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze — Orchestrator (ingest all)
# MAGIC Runs the three Bronze ingestion notebooks in sequence with a shared
# MAGIC `batch_id`. Use this as the single entry point for the Bronze layer.

# COMMAND ----------

from datetime import datetime

dbutils.widgets.text("landing_path", "/Volumes/main/ecom/landing")
LANDING_PATH = dbutils.widgets.get("landing_path")

# One batch id for the whole run -> lets you trace all three tables together.
BATCH_ID = datetime.utcnow().strftime("%Y%m%d%H%M%S")
print(f"Bronze batch_id = {BATCH_ID}")

# COMMAND ----------

notebooks = [
    "01_ingest_customers",
    "02_ingest_orders",
    "03_ingest_products",
]

for nb in notebooks:
    print(f"--> running {nb}")
    dbutils.notebook.run(
        nb,
        timeout_seconds=1800,
        arguments={"landing_path": LANDING_PATH, "batch_id": BATCH_ID},
    )

# COMMAND ----------

for t in ["bronze.customers", "bronze.orders", "bronze.products"]:
    print(f"{t}: {spark.table(t).count():,} rows")

print("Bronze layer complete.")
