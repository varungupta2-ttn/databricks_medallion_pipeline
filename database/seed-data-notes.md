# Seed Data Notes

The "seed" data for this project is the set of synthetic CSVs in the `data/`
folder, produced by
[../src/data_generation/generate_sample_data.py](../src/data_generation/generate_sample_data.py).

## Files

| File | Rows | Purpose |
|------|------|---------|
| `data/products.csv` | 500 | Product dimension (clean reference) |
| `data/customers.csv` | 10,010 | Customer dimension (+10 dup ids, 50 NULL emails) |
| `data/orders.csv` | 100,020 | Orders fact (+ injected FK / NULL / dup issues) |

## Loading the seed data

1. Regenerate locally (optional):
   ```bash
   python src/data_generation/generate_sample_data.py
   ```
2. Upload the three CSVs to your Databricks landing path, e.g.
   `/Volumes/main/ecom/landing/` or `dbfs:/FileStore/ecom/landing/`.
3. Run the Bronze ingestion (`src/bronze/ingest_all.py`) pointing
   `landing_path` at that location.

## Why synthetic seed data?

- **Reproducible**: fixed random seed (42) → identical files every run.
- **Safe**: no real PII.
- **Instructive**: contains the exact DQ defects the Silver layer must catch,
  so the pipeline can be validated end-to-end against known expected counts.

## Injected defects (recap)

See [../data-quality-strategy.md](../data-quality-strategy.md) for the full
matrix. Totals ≈ 700 problematic rows (~0.7%).
