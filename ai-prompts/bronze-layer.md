# AI Prompts — Bronze Layer

Prompts I used building the bronze ingestion notebooks. I framed the assistant
as a Databricks specialist so it stuck to lakehouse best practices.

---

act as a Databricks data engineer who is an expert in Delta Lake ingestion. write me a databricks pyspark notebook that reads customers.csv and saves it as a delta table called bronze.customers. dont clean anything, bronze is just the raw copy. read everything as string so nothing breaks

staying in that role, add some tracking columns - when it was ingested, which file it came from, and a batch id. and make it so re-running doesnt duplicate data (overwrite is fine)

print the row count at the end so i can confirm

---

make the file path and batch id into widgets so i can change them without editing code

now do the same thing for orders and products, same pattern

---

i dont want to run 3 notebooks manually every time. as the same engineer, write an ingest_all notebook that makes one batch id and runs all three in order, then prints the counts

---

## check
row counts matched the source files (dupes included). audit columns showed up and the batch id was the same across all 3 tables.
