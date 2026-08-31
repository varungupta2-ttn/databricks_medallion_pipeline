# Reflection

## What I learned

- **The Medallion pattern is about contracts.** Keeping Bronze immutable and
  string-typed made the whole pipeline replayable — every Silver/Gold table can
  be rebuilt from Bronze without touching the source files.
- **Order of data-quality checks matters.** Completeness must run before
  uniqueness and referential integrity, otherwise NULL keys pollute dedupe and
  join logic.
- **Quarantine beats dropping.** Routing rejects to `*_quarantine` tables with a
  `_reject_reason` turned "data disappeared" into an auditable, explainable
  process — and made it trivial to reconcile against expected defect counts.
- **Idempotency is a feature.** Designing every write as an overwrite /
  CREATE OR REPLACE removed a whole class of "ran it twice" bugs.

## What went well

- Generating data with known, injected defects gave a precise acceptance test
  for the Silver layer (≈700 rows).
- Splitting Silver into one module per DQ dimension kept each piece small,
  testable, and easy to reason about.
- Spark SQL for Gold made the aggregations reusable directly in the dashboard.

## What I would do differently

- Use **Delta Live Tables (DLT)** with declarative `EXPECT` constraints instead
  of hand-rolled split/quarantine logic — less code, built-in metrics.
- Add **Auto Loader + MERGE** for incremental ingestion instead of full
  overwrite, to make Bronze production-grade.
- Partition `orders` by `order_date` month and Z-order on join keys for
  performance at larger scale.
- Add automated **tests** (e.g. `pytest` + a small Spark session, or DLT
  expectations) asserting the reconciliation counts.

## Key takeaways

1. Data quality is a first-class layer, not an afterthought.
2. Metadata (audit columns, reject reasons) is what makes a pipeline
   debuggable in production.
3. Simplicity (overwrite + clear naming) beats cleverness for a batch pipeline
   of this size.
