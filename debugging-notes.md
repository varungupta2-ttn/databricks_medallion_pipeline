# Debugging Notes

Issues encountered while building the pipeline and how they were resolved.

## 1. CSV NULLs read as empty strings, not NULL

**Symptom:** Completeness checks on `email` / `customer_id` missed rows.
**Cause:** Spark reads empty CSV fields as `""`, not `NULL`.
**Fix:** Treat blanks as missing with a helper `is_blank(col) = col.isNull() OR
trim(col) = ""` used across all completeness rules.

## 2. Duplicate rows not fully removed

**Symptom:** After dedupe, duplicate `order_id`s remained.
**Cause:** `dropDuplicates()` on all columns kept "duplicate-with-drift" rows
(e.g. duplicates whose `lifetime_value` was slightly changed).
**Fix:** Deduplicate on the **primary key only** using
`row_number() over (partition by pk order by _ingest_ts)` and keep `rn = 1`.

## 3. Decimal casting returned NULL

**Symptom:** `lifetime_value` / `total_amount` became NULL after cast.
**Cause:** Casting a string with stray whitespace or wrong locale to
`DecimalType`.
**Fix:** Values are generated as clean 2-decimal strings; cast to
`DecimalType(12,2)` and treat any resulting NULL as a type-validation reject.

## 4. Referential integrity double-counted

**Symptom:** Orphan counts higher than injected (50 / 30).
**Cause:** Rows with a NULL FK were still present and counted as orphans.
**Fix:** Run **completeness before referential integrity**, so NULL FKs are
already removed; then anti-join only sees genuine orphans.

## 5. `dbutils.notebook.run` relative path errors

**Symptom:** Orchestrator couldn't find child notebooks.
**Cause:** `dbutils.notebook.run("01_...")` resolves relative to the *caller's*
folder; works only when siblings live in the same directory.
**Fix:** Keep orchestrators in the same folder as the notebooks they call
(they are), and use bare notebook names.

## 6. Gold SQL file path in `create_gold_tables.py`

**Symptom:** `open(path)` failed in a Databricks notebook (no `__file__`).
**Cause:** Notebooks don't always define `__file__`.
**Fix:** Guarded with `"__file__" in dir()` and fall back to `.`; when running
in Repos, set `SQL_DIR` to the repo path of `src/gold`.

## 7. `overwriteSchema` needed on re-runs

**Symptom:** Schema-mismatch error when re-running after a column change.
**Cause:** Delta enforces schema on overwrite by default.
**Fix:** Added `.option("overwriteSchema", "true")` on staging writes where the
schema evolves between iterations.

## 8. Quarantine counts were cumulative across runs

**Symptom:** Re-running Silver kept appending to quarantine tables, inflating
counts.
**Cause:** Quarantine writes use `mode("append")`.
**Fix:** `create_silver_tables.py` drops the quarantine tables at the start of
each run so reconciliation reflects a single run.
