# Data Quality Strategy

The Silver layer enforces **five data-quality dimensions**. Each is implemented
as a dedicated module in `src/silver/`, run in a fixed order by
`create_silver_tables.py`.

Pattern for every rule: **validate → split into `clean` vs `quarantine` →
persist both**. Nothing is silently dropped; rejects land in `*_quarantine`
tables with a `_reject_reason`.

## Execution order (and why)

```
1. Completeness         → cannot dedupe / join on NULL keys, so drop them first
2. Uniqueness           → collapse duplicate primary keys
3. Type validation      → cast to proper types; reject uncastable values
4. Referential integrity→ drop orphan foreign keys (needs typed keys)
5. Business logic       → cross-field rules on now-clean, typed data
```

---

## 1. Completeness (`01_quality_completeness.py`)

Ensures required fields / keys are present.

| Table | Rule | Expected rejects |
|-------|------|------------------|
| customers | `email` NOT NULL/empty | 50 |
| customers | `customer_id` NOT NULL | 0 (all present) |
| orders | `order_id` NOT NULL | 0 |
| orders | `customer_id` NOT NULL/empty | 100 |
| orders | `product_id` NOT NULL/empty | 200 |

## 2. Uniqueness (`02_quality_uniqueness.py`)

De-duplicates on primary keys. Keeps the first occurrence
(`row_number() over (partition by pk order by _ingest_ts)`), quarantines the rest.

| Table | Key | Expected duplicate rows removed |
|-------|-----|-------------------------------|
| customers | `customer_id` | 10 |
| orders | `order_id` | 20 |
| products | `product_id` | 0 |

## 3. Type validation (`03_quality_type_validation.py`)

Casts raw strings to typed columns and validates ranges/formats.

| Field | Target type | Check |
|-------|-------------|-------|
| *_id | INT | castable, > 0 |
| price, cost, unit_price, total_amount, lifetime_value | DECIMAL(12,2) | castable, >= 0 |
| quantity, stock_quantity, reorder_level | INT | castable, >= 0 |
| *_date | DATE | parseable ISO date |
| customer_segment | STRING | in {Premium,Standard,Basic} |
| order_status | STRING | in {Pending,Completed,Cancelled} |

Rows with uncastable/out-of-range values are quarantined.

## 4. Referential integrity (`04_quality_referential_integrity.py`)

Foreign keys in `orders` must exist in the (already cleaned) dimensions.

| FK | References | Expected orphan rejects |
|----|-----------|-------------------------|
| orders.customer_id | silver.customers.customer_id | 50 |
| orders.product_id | silver.products.product_id | 30 |

Implemented as a **left anti join** to find orphans (quarantine) and a
**left semi join** to keep valid rows.

## 5. Business logic (`05_quality_business_logic.py`)

Cross-field / domain rules on typed, referentially valid data.

| Rule | Table |
|------|-------|
| `quantity > 0` | orders |
| `total_amount ≈ quantity * unit_price` (tolerance ±0.01) | orders |
| `payment_date` only set when `order_status = 'Completed'` | orders |
| `payment_date >= order_date` when present | orders |
| `cost <= price` | products |
| `lifetime_value >= 0` | customers |

Violations are flagged/quarantined (or repaired where the rule is a
recomputation, e.g. recompute `total_amount`).

---

## Reconciliation

After Silver completes, the orchestrator prints a summary reconciling actual
quarantine counts against the expected counts above (≈700 rows / 0.7%). This is
the acceptance check for the pipeline.

| Dimension | Expected total rejects |
|-----------|------------------------|
| Completeness | 350 (50 + 100 + 200) |
| Uniqueness | 30 (10 + 20) |
| Referential integrity | 80 (50 + 30) |
| **Subtotal (injected)** | **~460 direct + overlaps** |

> Note: some injected issues can overlap (e.g. a duplicate row that also has a
> NULL key). The reconciliation report shows per-rule counts so overlaps are
> visible rather than double-counted.
