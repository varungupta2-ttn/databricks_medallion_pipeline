# AI Prompts — Gold Layer

Prompts for the gold aggregation tables. I set an analytics-engineer persona so
the SQL stayed clean and business-focused.

---

you are an analytics engineer who is an expert in Spark SQL and dimensional modelling. write spark sql for a table gold.sales_by_product that shows total qty sold, revenue, cost, profit and order count per product. only count completed orders. use create or replace table

as that analytics engineer, give me another one - revenue by customer. one row per customer with order count, total revenue, avg order value, first and last order date. include their segment and country

---

daily and weekly trends table - date, year, week number, day of week, order count, revenue, units. completed orders only

customer segmentation - group by segment and show customer count, total revenue, avg lifetime value, avg order value and avg orders per customer. use a left join so customers with zero orders still count

---

write a create_gold_tables notebook that makes the gold schema and runs all 4 sql files in order then prints row counts

open() is failing because __file__ isnt defined in databricks notebooks. can you handle that

---

## check
double checked the joins arent duplicating rows. verified profit = revenue - (qty * cost).
