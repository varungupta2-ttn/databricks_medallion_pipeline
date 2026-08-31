# Data Generation Notes

## Purpose

`generate_sample_data.py` produces the three source CSVs consumed by the Bronze
layer. It is intentionally **dependency-free** (Python standard library only) so
it runs on any machine or in a Databricks notebook without `pip install`.

## Output

Files are written to the project-level `data/` folder:

| File | Rows | Approx size |
|------|------|-------------|
| products.csv | 500 | ~50 KB |
| customers.csv | 10,010 (10 dup ids) | ~500 KB |
| orders.csv | 100,020 (20 dup ids) | ~2–3 MB |

## Determinism

`random.seed(42)` makes generation **reproducible** — every run produces byte
-identical files. This is important so that DQ acceptance counts stay stable.

## Relationships (referential design)

- `orders.customer_id` → `customers.customer_id` (except injected orphans).
- `orders.product_id` → `products.product_id` (except injected orphans).
- `unit_price` in an order is copied from the product's `price`, and
  `total_amount = quantity * unit_price` (except rows we later corrupt for the
  business-logic checks).
- `lifetime_value` correlates with `customer_segment`
  (Premium > Standard > Basic).
- `payment_date` is only populated for `Completed` orders.

## Injected data-quality issues

| Table | Issue | Count | Dimension |
|-------|-------|-------|-----------|
| customers | NULL email | 50 | Completeness |
| customers | Duplicate `customer_id` | 10 | Uniqueness |
| orders | NULL `customer_id` | 100 | Completeness |
| orders | NULL `product_id` | 200 | Completeness |
| orders | Orphan `customer_id` (900001–999999) | 50 | Referential integrity |
| orders | Orphan `product_id` (9001–9999) | 30 | Referential integrity |
| orders | Duplicate `order_id` | 20 | Uniqueness |

Total ≈ **700 rows** (~0.7% of orders) — a realistic defect rate.

## How to run

```bash
# from the project root
python src/data_generation/generate_sample_data.py
```

Then upload the resulting CSVs from `data/` to your Databricks landing path
(see README Step 1).

## Notes / gotchas

- NULLs are represented as **empty strings** in CSV; Bronze reads them as-is and
  Silver treats empty strings as missing.
- Orphan IDs use value ranges far outside the valid key space so they can never
  accidentally match a real key.
- Duplicate rows are appended (not mutated in place) and the whole dataset is
  shuffled, so duplicates are scattered — mirroring real ingestion.
