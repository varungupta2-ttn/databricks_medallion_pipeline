# AI Prompts — Dashboard

Prompts for the dashboard queries + guide. I used a BI-developer persona to keep
the visuals and layout sensible.

---

you are a BI developer who is an expert in Databricks SQL dashboards. i need dashboard queries reading from the gold tables. i want:
- total revenue, orders and avg order value as counters
- top 10 products by revenue
- revenue by category
- daily and weekly revenue trend
- revenue by segment
- top 10 customers
- revenue by country

keep them simple, just read from gold dont do heavy logic

---

as that same BI developer, write a guide on how to actually build the dashboard in databricks sql - which query goes with which chart type, how to lay it out, add a date filter on order date, and how to refresh/share it

---

## check
made sure every query only touches gold tables. matched each one to a sensible chart.
