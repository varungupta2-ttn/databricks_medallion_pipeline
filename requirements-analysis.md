# Requirements Analysis

## 1. Problem statement

Build a Databricks pipeline using the **Medallion Architecture** for an
e-commerce business with three source tables (`customers`, `orders`,
`products`). The pipeline must ingest raw data, apply data-quality controls,
and produce business-ready analytics with a dashboard.

## 2. Functional requirements

| # | Requirement | Layer |
|---|-------------|-------|
| F1 | Generate realistic sample data with intentional DQ issues | Data gen |
| F2 | Ingest all 3 sources as-is into Delta tables with audit metadata | Bronze |
| F3 | Enforce **completeness** (no NULL keys / required fields) | Silver |
| F4 | Enforce **uniqueness** (dedupe on primary keys) | Silver |
| F5 | Enforce **type validation** (casts, ranges, formats) | Silver |
| F6 | Enforce **referential integrity** (valid FKs) | Silver |
| F7 | Enforce **business-logic** rules (totals, dates, non-negatives) | Silver |
| F8 | Quarantine rejected rows instead of silently dropping | Silver |
| F9 | Produce sales-by-product aggregate | Gold |
| F10 | Produce revenue-by-customer aggregate | Gold |
| F11 | Produce daily/weekly sales trends | Gold |
| F12 | Produce customer segmentation | Gold |
| F13 | Provide dashboard queries + build guide | Dashboard |

## 3. Non-functional requirements

- **Idempotency:** re-running any layer must not duplicate data.
- **Traceability:** every Bronze row carries source + ingest metadata.
- **Auditability:** DQ decisions are recorded (row counts, quarantine tables).
- **Portability:** data generator uses only the Python standard library.
- **Readability:** clear naming (`<layer>.<entity>`) and layer separation.

## 4. Data volumes

| Table | Rows | Approx size |
|-------|------|-------------|
| products | 500 | ~50 KB |
| customers | 10,000 (+10 dup) | ~500 KB |
| orders | 100,000 (+20 dup) | ~2–3 MB |

## 5. Data-quality issues to detect (acceptance criteria)

| Source | Issue | Expected count | Dimension |
|--------|-------|----------------|-----------|
| customers | NULL email | 50 | Completeness |
| customers | Duplicate `customer_id` | 10 | Uniqueness |
| orders | NULL `customer_id` | 100 | Completeness |
| orders | NULL `product_id` | 200 | Completeness |
| orders | Orphan `customer_id` | 50 | Referential integrity |
| orders | Orphan `product_id` | 30 | Referential integrity |
| orders | Duplicate `order_id` | 20 | Uniqueness |

Total ≈ **700 rows / 0.7%** — a realistic defect rate.

## 6. Out of scope

- Streaming / real-time ingestion (batch only).
- CI/CD & orchestration tooling (Databricks Workflows) — noted as future work.
- PII masking beyond basic handling of missing emails.

## 7. Success criteria

1. All three layers materialize Delta tables.
2. Silver removes/quarantines exactly the injected issues.
3. Gold tables answer the four required business questions.
4. Dashboard renders from Gold tables.
