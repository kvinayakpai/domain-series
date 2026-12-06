---
type: Metric
title: Largest single-day drop in units sold
description: Per product, the biggest percentage fall in units sold between two consecutive days; the largest fall overall is listed, ties together.
---

# Computation

```sql
select d.sku, d.date, p.units_sold prev_units, d.units_sold units, round(100.0*(d.units_sold-p.units_sold)/p.units_sold,1) pct_change from daily_sales d join daily_sales p on p.sku=d.sku and p.date=date(d.date,'-1 day') where p.units_sold>0 and 100.0*(d.units_sold-p.units_sold)/p.units_sold = (select min(100.0*(d2.units_sold-p2.units_sold)/p2.units_sold) from daily_sales d2 join daily_sales p2 on p2.sku=d2.sku and p2.date=date(d2.date,'-1 day') where p2.units_sold>0) order by d.date, d.sku
```
