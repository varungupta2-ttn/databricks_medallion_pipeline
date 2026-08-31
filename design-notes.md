# Design Notes

## 1. Architecture: why Medallion?

The Medallion Architecture cleanly separates **concerns by data quality**:

- **Bronze** = *what arrived* (immutable, replayable raw history).
- **Silver** = *what is trustworthy* (validated, conformed, deduped).
- **Gold** = *what the business consumes* (aggregated, modeled KPIs).

This separation gives us replayability (reprocess Silver/Gold from Bronze),
isolation of failures, and clear ownership per layer.

## 2. Storage & format

- All tables are **Delta Lake** tables (ACID, schema enforcement, time travel).
- Three schemas/databases: `bronze`, `silver`, `gold`.
- Naming convention: `<layer>.<entity>` (e.g. `silver.orders`) and
  `<layer>.<entity>_quarantine` for rejects.

## 3. Layer contracts

### Bronze contract
- **No transformation.** Read source as string-friendly schema, keep every row.
- Add audit columns:
  - `_ingest_ts` — ingestion timestamp
  - `_source_file` — source file name
  - `_batch_id` — run identifier
- **Idempotent** via `overwrite` (full refresh) — simple + deterministic for a
  batch of fixed-size sample files.

### Silver contract
- Reads Bronze. Applies DQ rules in a fixed order:
  1. Completeness → 2. Uniqueness → 3. Type validation →
  4. Referential integrity → 5. Business logic.
- Pattern per rule: **validate → split** rows into `clean` vs `quarantine` →
  keep clean flowing, persist quarantine for audit.
- Enforce proper typed schema (INT/DECIMAL/DATE) here, not in Bronze.

### Gold contract
- Reads Silver only. Pure aggregation / modeling. No cleansing.
- Built with Spark SQL for readability and dashboard reuse.

## 4. Key design decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Refresh strategy | Full overwrite per layer | Fixed-size sample; deterministic & simple |
| Bad-row handling | **Quarantine tables** | Auditability > silent drop |
| Typing location | Bronze = permissive, Silver = strict | Preserve raw fidelity, enforce later |
| DQ order | Completeness first | Can't dedupe/join on NULL keys |
| Gold language | Spark SQL | Reusable in Databricks SQL dashboard |
| Dependencies | stdlib for generator | Runs anywhere, no install |

## 5. Idempotency & re-runs

Every write uses `mode("overwrite")` (Bronze/Silver) or `CREATE OR REPLACE
TABLE` (Gold). Re-running the whole pipeline yields identical tables — no
duplicates, no drift.

## 6. Error handling & observability

- Each Silver module prints **before/after row counts** and quarantine counts.
- Quarantine tables include a `_reject_reason` column for triage.
- Bronze audit columns make it possible to trace any Silver/Gold row back to
  its source file and batch.

## 7. Future improvements

- Orchestrate with **Databricks Workflows** (task dependencies + retries).
- Incremental ingestion via **Auto Loader** + `MERGE` (SCD-style upserts).
- Add **Great Expectations / DLT expectations** for declarative DQ.
- Partition large tables (e.g. `orders` by `order_date` month).
