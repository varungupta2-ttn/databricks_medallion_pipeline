# Databricks Medallion Architecture Pipeline — E-commerce

An end-to-end **Bronze → Silver → Gold** data pipeline built on Databricks
(Delta Lake + PySpark + Spark SQL) for an e-commerce dataset (customers,
orders, products).

This project demonstrates the **Medallion Architecture** pattern: raw data is
ingested as-is (Bronze), progressively cleaned and validated (Silver), and
finally aggregated into business-ready analytics tables (Gold) that power a
dashboard.

---

## 1. What is the Medallion Architecture?

The Medallion Architecture organizes data into three logical quality tiers.
Each layer *reads from the layer below it* and improves data quality/structure.

```
 ┌─────────────────────────────────────────────────────────────────────┐
 │                        SOURCE (raw CSV files)                        │
 │              customers.csv · orders.csv · products.csv               │
 └─────────────────────────────────────────────────────────────────────┘
                                   │  ingest (schema-on-read, no cleaning)
                                   ▼
 ┌─────────────────────────────────────────────────────────────────────┐
 │  🥉 BRONZE  — Raw / Landing                                          │
 │  • Exact copy of source data stored as Delta tables                 │
 │  • Adds audit columns (_ingest_ts, _source_file, _batch_id)         │
 │  • No transformations, no filtering — full history preserved        │
 │  Tables: bronze.customers, bronze.orders, bronze.products           │
 └─────────────────────────────────────────────────────────────────────┘
                                   │  cleanse + validate (data quality gates)
                                   ▼
 ┌─────────────────────────────────────────────────────────────────────┐
 │  🥈 SILVER  — Cleansed / Conformed                                  │
 │  • Completeness  (drop/flag NULL keys & required fields)            │
 │  • Uniqueness    (de-duplicate on primary keys)                    │
 │  • Type validation (cast, range & format checks)                   │
 │  • Referential integrity (orphan FK detection)                    │
 │  • Business-logic rules (totals, dates, non-negative values)      │
 │  • Rejected rows quarantined into *_quarantine tables             │
 │  Tables: silver.customers, silver.orders, silver.products          │
 └─────────────────────────────────────────────────────────────────────┘
                                   │  aggregate + model for analytics
                                   ▼
 ┌─────────────────────────────────────────────────────────────────────┐
 │  🥇 GOLD  — Curated / Business                                       │
 │  • Star-schema style aggregates & KPIs                              │
 │  • sales_by_product · revenue_by_customer · daily/weekly trends     │
 │  • customer_segmentation                                            │
 │  Tables: gold.*                                                     │
 └─────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
                          📊  Databricks SQL Dashboard
```

---

## 2. Project structure

```
databricks-medallion-pipeline/
├── README.md                     # <- you are here
├── candidate-info.md             # candidate / submission details
├── tool-workflow.md              # Part A: AI workflow foundation
├── requirements-analysis.md      # problem breakdown & requirements
├── design-notes.md               # architecture & design decisions
├── data-model.md                 # schemas + ER diagram for all layers
├── data-quality-strategy.md      # the 5 DQ dimensions & rules
│
├── src/
│   ├── data_generation/          # generates the raw source CSVs
│   ├── bronze/                   # raw ingestion notebooks
│   ├── silver/                   # data-quality / cleansing notebooks
│   ├── gold/                     # business aggregation notebooks + SQL
│   └── dashboard/                # dashboard SQL + guide
│
├── data/                         # sample source CSVs (customers/orders/products)
├── database/                     # DDL schema + setup notes
│
├── debugging-notes.md            # issues hit & fixes
├── reflection.md                 # learnings
├── final-ai-usage-summary.md     # summary of AI assistance
└── ai-prompts/                   # prompts used per layer
```

---

## 3. How to run (step by step)

The pipeline is designed to run inside a **Databricks Workspace** (Community
Edition works). Each `src/**` `.py` file is a Databricks notebook script
(cell-separated with `# COMMAND ----------`).

### Step 0 — Generate sample data (local, optional)
The `data/` folder already contains generated CSVs. To regenerate:

```bash
python src/data_generation/generate_sample_data.py
```

### Step 1 — Upload source data to Databricks
Upload the three CSVs to a volume or DBFS path, e.g.:

```
/Volumes/main/ecom/landing/customers.csv
/Volumes/main/ecom/landing/orders.csv
/Volumes/main/ecom/landing/products.csv
```

(or the classic `dbfs:/FileStore/ecom/landing/`). Update the `LANDING_PATH`
widget/variable at the top of each Bronze notebook if your path differs.

### Step 2 — Create the schemas (databases)
Run `database/schema.sql` (or the DDL cells inside the create-tables notebooks)
to create the `bronze`, `silver`, and `gold` schemas.

### Step 3 — Bronze layer (raw ingestion)
Run, in order:
1. `src/bronze/01_ingest_customers.py`
2. `src/bronze/02_ingest_orders.py`
3. `src/bronze/03_ingest_products.py`

Or run `src/bronze/ingest_all.py` to orchestrate all three.

### Step 4 — Silver layer (data quality)
Run `src/silver/create_silver_tables.py`, which orchestrates the five
quality modules in order:
1. `01_quality_completeness.py`
2. `02_quality_uniqueness.py`
3. `03_quality_type_validation.py`
4. `04_quality_referential_integrity.py`
5. `05_quality_business_logic.py`

### Step 5 — Gold layer (business aggregates)
Run `src/gold/create_gold_tables.py`, which executes the four SQL models:
1. `01_sales_by_product.sql`
2. `02_revenue_by_customer.sql`
3. `03_daily_weekly_trends.sql`
4. `04_customer_segmentation.sql`

### Step 6 — Dashboard
Import `src/dashboard/dashboard_queries.sql` into Databricks SQL and follow
`src/dashboard/DASHBOARD_GUIDE.md` to build the visuals.

---

## 4. Data quality issues handled (intentionally injected)

| Layer source | Issue | Count | DQ dimension |
|--------------|-------|-------|--------------|
| customers | NULL email | 50 | Completeness |
| customers | Duplicate `customer_id` | 10 | Uniqueness |
| orders | NULL `customer_id` | 100 | Completeness |
| orders | NULL `product_id` | 200 | Completeness |
| orders | Orphan `customer_id` (not in customers) | 50 | Referential integrity |
| orders | Orphan `product_id` (not in products) | 30 | Referential integrity |
| orders | Duplicate `order_id` | 20 | Uniqueness |

≈ **700 problematic rows out of ~100,000 (~0.7%)** — realistic data quality.

---

## 5. Tech stack

- **Databricks** (Workspace / SQL)
- **Delta Lake** (ACID tables, time travel, schema enforcement)
- **PySpark** (ingestion + transformations)
- **Spark SQL** (Gold aggregates + dashboard)
- **Python stdlib** (data generation — zero external deps)

See [design-notes.md](design-notes.md) and [data-model.md](data-model.md)
for deeper detail.
