---
type: Metric
title: Units sold by week
description: Units of the chosen products sold in each 7-day week, counted from the first day asked about, and the total.
---

# Computation

```sql
select 0 _order, cast((julianday(date)-julianday(:w_from))/7 as int)+1 week, min(date) from_day, max(date) to_day, sum(units_sold) units from daily_sales where {product:sku} and {window:date} group by 2 union all select 1, null, min(date), max(date), sum(units_sold) from daily_sales where {product:sku} and {window:date} order by 1, 2
```
