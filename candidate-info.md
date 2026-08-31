# Candidate Information

| Field | Value |
|-------|-------|
| **Candidate name** | _<your name>_ |
| **Email** | _<your email>_ |
| **Assignment** | Databricks Medallion Architecture Pipeline (E-commerce) |
| **Submission date** | _<YYYY-MM-DD>_ |
| **Role / Track** | Data Engineering |

## Submission overview

This submission implements a complete **Medallion (Bronze / Silver / Gold)**
data pipeline on Databricks for an e-commerce dataset, including:

- Synthetic data generation with realistic, intentionally injected data-quality
  issues.
- **Bronze** raw ingestion of `customers`, `orders`, `products` into Delta.
- **Silver** cleansing covering five data-quality dimensions (completeness,
  uniqueness, type validation, referential integrity, business logic), with a
  quarantine pattern for rejected rows.
- **Gold** business aggregates (sales by product, revenue by customer,
  daily/weekly trends, customer segmentation).
- A **dashboard** query set + build guide.
- Full documentation of design, data model, DQ strategy, debugging, and AI usage.

## How to review

Start with [README.md](README.md) for the architecture overview and run steps,
then read [design-notes.md](design-notes.md) and
[data-quality-strategy.md](data-quality-strategy.md).

## Environment

- Databricks Runtime 13.x+ (Delta Lake enabled)
- Python 3.9+ for local data generation (standard library only)
