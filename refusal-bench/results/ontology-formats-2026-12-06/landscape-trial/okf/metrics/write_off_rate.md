---
type: Metric
title: Write-off rate
description: Units written off per unit sold, for the same products and days.
---

# Computation

```sql
select round(100.0*(select sum(units) from write_offs)/(select sum(units_sold) from daily_sales where sku in (select sku from write_offs) and date<=(select max(date) from daily_sales)),2)
```
