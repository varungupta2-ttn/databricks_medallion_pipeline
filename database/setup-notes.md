# Setup Notes

Steps to stand up the pipeline in a Databricks workspace.

## 1. Prerequisites

- A Databricks workspace (Community Edition is fine) with a running cluster
  (DBR 13.x+ recommended) and, for the dashboard, a SQL warehouse.
- The project imported into **Databricks Repos** (or notebooks uploaded).

## 2. Create schemas + typed tables

Run the DDL once:

```sql
-- In a SQL cell / editor
%run ./database/schema.sql      -- or paste schema.sql contents
```

This creates the `bronze`, `silver`, `silver_stage`, and `gold` schemas plus
the typed Silver and Gold table definitions.

## 3. Upload source data

Upload `data/customers.csv`, `data/orders.csv`, `data/products.csv` to a
landing location, e.g.:

```
/Volumes/main/ecom/landing/customers.csv
/Volumes/main/ecom/landing/orders.csv
/Volumes/main/ecom/landing/products.csv
```

## 4. Run the layers in order

| Order | Notebook | Result |
|-------|----------|--------|
| 1 | `src/bronze/ingest_all.py` | `bronze.*` raw Delta tables |
| 2 | `src/silver/create_silver_tables.py` | `silver.*` cleaned + `*_quarantine` |
| 3 | `src/gold/create_gold_tables.py` | `gold.*` analytics tables |

## 5. Configure widgets

Each Bronze notebook exposes two widgets:

- `landing_path` — where the CSVs live (default `/Volumes/main/ecom/landing`).
- `batch_id` — set automatically by `ingest_all.py`.

Update `landing_path` if your upload location differs.

## 6. Build the dashboard

Follow [../src/dashboard/DASHBOARD_GUIDE.md](../src/dashboard/DASHBOARD_GUIDE.md).

## 7. Re-running

The whole pipeline is **idempotent** — every layer overwrites its output, so
you can safely re-run from any layer without producing duplicates.

## Troubleshooting

See [../debugging-notes.md](../debugging-notes.md) for common issues (path
errors, `_rescued_data`, decimal casting, notebook-run paths).
