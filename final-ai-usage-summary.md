# Final AI Usage Summary

A consolidated account of how AI assistance was used across the project.
Per-stage prompt logs live in the [ai-prompts/](ai-prompts/) folder.

## Where AI helped

| Stage | AI contribution | Human oversight |
|-------|-----------------|-----------------|
| Requirements | Decomposed the prompt into testable requirements + DQ matrix | Verified counts against the brief |
| Design | Proposed medallion layout, naming, quarantine pattern | Chose overwrite strategy, finalized contracts |
| Data generation | Wrote the stdlib generator + injected defects | Validated reproducibility (seed) and counts |
| Bronze | Drafted idempotent PySpark ingestion + audit columns | Confirmed schema-on-read, path widgets |
| Silver | Authored 5 DQ modules + orchestrator (split/quarantine) | Fixed check ordering, blank-vs-NULL handling |
| Gold | Wrote Spark SQL aggregates + Python runner | Reviewed join grain + profit math |
| Dashboard | Generated queries + build guide | Chose visual layout |
| Docs | Drafted README + all supporting markdown | Edited for accuracy |

## How AI was directed

- **Constraint-first prompting**: each request stated the target schema, the
  medallion contract for that layer, and the exact expected DQ counts.
- **Iterative refinement**: broad draft → targeted follow-ups (idempotency,
  audit columns, edge cases).
- **Verification loop**: generated code reviewed and reconciled against the
  ~700-row expected defect total before acceptance.

## What was NOT delegated to AI

- Final architectural decisions (refresh strategy, quarantine vs. drop).
- Acceptance criteria and the reconciliation check.
- Review of business logic (revenue grain, profit calculation).

## Net assessment

AI accelerated scaffolding, boilerplate, and documentation substantially, while
architectural judgment, data-quality thresholds, and correctness verification
remained human-owned. The combination produced a complete, runnable, and
well-documented medallion pipeline efficiently.
