---
type: Metric
title: Reorder point against the day's forecast and its spread
description: 'Per product: the forecast per day, its spread (sigma), the reorder point, and how far the reorder point sits above one day''s forecast, in days of forecast. The last row tests whether one multiple of sigma explains every row: reorder point = the next whole unit up from (forecast + z x sigma).'
---

# Computation

```sql
with f as (select sku, forecast_units_per_day fc, sigma s, reorder_point rp from forecasts where {product:sku} and {window:date}),
z as (select max((rp - 1 - fc) / s) zlo, min((rp - fc) / s) zhi, count(*) n from f where s > 0)
select 0 _order, sku, count(*) rows_, round(avg(fc), 2) avg_forecast_per_day, round(avg(s), 2) avg_sigma, round(avg(rp), 1) avg_reorder_point, round(avg((rp - fc) / fc), 2) avg_days_above_one_day_forecast, null z_above, null z_up_to, null one_z_fits_every_row from f group by sku
union all
select 1, 'all rows', n, null, null, null, null, round(zlo, 3), round(zhi, 3), case when zlo < zhi then 'yes' else 'no' end from z
order by 1, 2
```
