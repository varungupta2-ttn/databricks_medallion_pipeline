# Dashboard Guide

This guide explains how to build an e-commerce analytics dashboard in
**Databricks SQL** on top of the Gold layer, using the queries in
[dashboard_queries.sql](dashboard_queries.sql).

## Prerequisites

1. The Gold tables exist (run `src/gold/create_gold_tables.py`).
2. You have access to **Databricks SQL** with a running SQL warehouse.

## Build steps

1. Open **SQL Editor** in Databricks SQL.
2. Paste each query from `dashboard_queries.sql`, run it, and click
   **Save** → give it a clear name (e.g. `V1 - Top products`).
3. For each saved query, open the **Visualization** tab and configure the
   chart type per the table below.
4. Create a new **Dashboard** and add each visualization as a widget.
5. Arrange widgets and optionally add a **date range filter** bound to
   `order_date`.

## Suggested layout

| Query | Widget name | Visualization | Notes |
|-------|-------------|---------------|-------|
| KPI 1 | Total Revenue / Orders / AOV | Counter (x3) | Top row KPIs |
| V1 | Top 10 Products by Revenue | Bar (horizontal) | x=product_name, y=total_revenue |
| V2 | Revenue by Category | Pie / Donut | slice=category, value=revenue |
| V3 | Daily Revenue Trend | Line | x=order_date, y=total_revenue |
| V4 | Weekly Revenue Trend | Area | x=week, y=weekly_revenue |
| V5 | Revenue by Segment | Bar | x=customer_segment, y=total_revenue |
| V6 | Top 10 Customers | Table | sortable |
| V7 | Revenue by Country | Map / Bar | geo=country, value=revenue |

## Recommended arrangement

```
┌───────────────┬───────────────┬───────────────┐
│  Total Rev.   │  Total Orders │   Avg Order   │   (KPI counters)
├───────────────┴───────┬───────┴───────────────┤
│  Daily Revenue Trend  │  Revenue by Category   │
├───────────────────────┼────────────────────────┤
│ Top 10 Products (bar) │ Revenue by Segment(bar)│
├───────────────────────┼────────────────────────┤
│ Top 10 Customers      │ Revenue by Country     │
└───────────────────────┴────────────────────────┘
```

## Refresh & sharing

- Set the dashboard **refresh schedule** to match your pipeline cadence
  (e.g. daily after the Gold job).
- Share with stakeholders via **Share** → grant *Can view*.

## Tips

- All widgets read from Gold tables only — keep dashboard queries thin;
  heavy logic belongs in the Gold layer.
- If a visual is slow, materialize a purpose-built Gold table instead of
  aggregating in the dashboard query.
