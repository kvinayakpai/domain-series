---
type: Metric
title: Units sold each day
description: Packs sold of the chosen items on each of the chosen days (a day with no sale shows 0).
---

# Computation

```sql
select date, sku, units_sold from daily_sales where {product:sku} and {window:date} order by sku, date
```
