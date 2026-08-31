# Data Model

## 1. Source / logical ER diagram

```
        ┌──────────────────┐              ┌──────────────────┐
        │    customers     │              │     products     │
        ├──────────────────┤              ├──────────────────┤
        │ customer_id (PK) │              │ product_id (PK)  │
        │ customer_name    │              │ product_name     │
        │ email            │              │ category         │
        │ country          │              │ price            │
        │ signup_date      │              │ cost             │
        │ customer_segment │              │ stock_quantity   │
        │ lifetime_value   │              │ reorder_level    │
        └────────┬─────────┘              └─────────┬────────┘
                 │ 1                              1  │
                 │                                   │
                 │ N            ┌──────────────────┐ │ N
                 └──────────────┤      orders      ├─┘
                                ├──────────────────┤
                                │ order_id (PK)    │
                                │ customer_id (FK) │
                                │ product_id (FK)  │
                                │ order_date       │
                                │ quantity         │
                                │ unit_price       │
                                │ total_amount     │
                                │ order_status     │
                                │ payment_date     │
                                └──────────────────┘
```

`orders` is the fact table; `customers` and `products` are dimensions.

## 2. Bronze schemas (raw + audit)

All business columns are ingested permissively (string-friendly) to preserve
raw fidelity; typing happens in Silver.

### bronze.customers
| Column | Type | Notes |
|--------|------|-------|
| customer_id | STRING | raw |
| customer_name | STRING | |
| email | STRING | may be NULL/empty |
| country | STRING | |
| signup_date | STRING | raw date text |
| customer_segment | STRING | Premium/Standard/Basic |
| lifetime_value | STRING | raw decimal text |
| _ingest_ts | TIMESTAMP | audit |
| _source_file | STRING | audit |
| _batch_id | STRING | audit |

### bronze.orders
| Column | Type | Notes |
|--------|------|-------|
| order_id | STRING | raw |
| customer_id | STRING | may be NULL/orphan |
| order_date | STRING | |
| product_id | STRING | may be NULL/orphan |
| quantity | STRING | |
| unit_price | STRING | |
| total_amount | STRING | |
| order_status | STRING | Pending/Completed/Cancelled |
| payment_date | STRING | nullable |
| _ingest_ts / _source_file / _batch_id | — | audit |

### bronze.products
| Column | Type | Notes |
|--------|------|-------|
| product_id | STRING | raw |
| product_name | STRING | |
| category | STRING | |
| price | STRING | |
| cost | STRING | |
| stock_quantity | STRING | |
| reorder_level | STRING | |
| _ingest_ts / _source_file / _batch_id | — | audit |

## 3. Silver schemas (typed + clean)

### silver.customers
| Column | Type | Constraint |
|--------|------|-----------|
| customer_id | INT | PK, NOT NULL, unique |
| customer_name | STRING | NOT NULL |
| email | STRING | NOT NULL (rows with NULL email quarantined) |
| country | STRING | |
| signup_date | DATE | valid date |
| customer_segment | STRING | in {Premium,Standard,Basic} |
| lifetime_value | DECIMAL(12,2) | >= 0 |

### silver.products
| Column | Type | Constraint |
|--------|------|-----------|
| product_id | INT | PK, NOT NULL, unique |
| product_name | STRING | NOT NULL |
| category | STRING | |
| price | DECIMAL(12,2) | >= 0 |
| cost | DECIMAL(12,2) | >= 0, <= price is checked (business logic) |
| stock_quantity | INT | >= 0 |
| reorder_level | INT | >= 0 |

### silver.orders
| Column | Type | Constraint |
|--------|------|-----------|
| order_id | INT | PK, NOT NULL, unique |
| customer_id | INT | FK → silver.customers, NOT NULL |
| product_id | INT | FK → silver.products, NOT NULL |
| order_date | DATE | valid date |
| quantity | INT | > 0 |
| unit_price | DECIMAL(12,2) | >= 0 |
| total_amount | DECIMAL(12,2) | ≈ quantity * unit_price |
| order_status | STRING | in {Pending,Completed,Cancelled} |
| payment_date | DATE | nullable; NULL unless Completed |

### Quarantine tables
`silver.customers_quarantine`, `silver.orders_quarantine`,
`silver.products_quarantine` mirror their source columns plus a
`_reject_reason` STRING describing the failed rule.

## 4. Gold schemas (analytics)

### gold.sales_by_product
`product_id, product_name, category, total_quantity_sold, total_revenue,
total_cost, gross_profit, order_count`

### gold.revenue_by_customer
`customer_id, customer_name, country, customer_segment, order_count,
total_revenue, avg_order_value, first_order_date, last_order_date`

### gold.daily_weekly_trends
`order_date, year, week_of_year, day_of_week, order_count, total_revenue,
total_units`

### gold.customer_segmentation
`customer_segment, customer_count, total_revenue, avg_lifetime_value,
avg_order_value, avg_orders_per_customer`
