# Part A — AI Workflow Foundation (Tool Workflow)

This document describes the **AI-assisted development workflow** used to build
this project, which tools were used, and how AI was integrated at each stage.

## 1. Tools used

| Tool | Purpose |
|------|---------|
| **VS Code + GitHub Copilot (Agent mode)** | Primary IDE + AI pair-programmer for scaffolding, code generation, and docs |
| **Databricks Workspace / SQL** | Execution environment (Delta Lake, PySpark, SQL) |
| **Python 3 (stdlib)** | Local sample-data generation |
| **Git** | Version control |

## 2. Workflow stages

```
 Requirements  ─▶  Design  ─▶  Data gen  ─▶  Bronze  ─▶  Silver  ─▶  Gold  ─▶  Dashboard
      │             │            │            │           │          │           │
      └─ AI helps ──┴────────────┴────────────┴───────────┴──────────┴───────────┘
         break down    draft       generate     write       author     write      design
         the problem   architecture generator   ingestion   DQ rules   SQL        visuals
```

### Stage 1 — Requirements analysis
Used AI to decompose the assignment prompt into concrete, testable
requirements and to enumerate the data-quality dimensions. Output captured in
[requirements-analysis.md](requirements-analysis.md).

### Stage 2 — Design
Used AI to compare medallion layout options and lock down naming conventions,
table layout, and the quarantine pattern. Output in
[design-notes.md](design-notes.md) and [data-model.md](data-model.md).

### Stage 3 — Data generation
Used AI to write a dependency-free Python generator that injects the exact
data-quality issues required. See
[src/data_generation/generate_sample_data.py](src/data_generation/generate_sample_data.py).

### Stage 4 — Bronze
Used AI to write idempotent PySpark ingestion notebooks with audit columns.

### Stage 5 — Silver
Used AI to author one module per DQ dimension plus an orchestrator, using a
"validate → split (clean / quarantine) → write" pattern.

### Stage 6 — Gold
Used AI to write Spark SQL aggregation models and a Python runner.

### Stage 7 — Dashboard & docs
Used AI to generate dashboard queries, a build guide, and all supporting docs.

## 3. Prompting approach

- **Iterative refinement:** start broad ("draft a bronze ingestion notebook"),
  then narrow ("make it idempotent + add audit columns + handle bad records").
- **Constraint-first:** every prompt stated the required schema, DQ counts, and
  the medallion contract for that layer.
- **Verification loop:** generated code was reviewed and validated against the
  expected DQ issue counts (see [data-quality-strategy.md](data-quality-strategy.md)).

The full prompt log per layer is in the [ai-prompts/](ai-prompts/) folder, and
a consolidated summary is in
[final-ai-usage-summary.md](final-ai-usage-summary.md).
