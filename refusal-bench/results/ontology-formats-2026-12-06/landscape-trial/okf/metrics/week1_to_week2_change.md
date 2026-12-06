---
type: Metric
title: Weekly units, week 1 to week 2
description: 'For each followed item: units sold in the first 7 days of June (1 to 7 June) and in the next 7 (8 to 14 June), and the change in percent, largest fall first.'
---

# Computation

```sql
with w as (select sku, sum(case when date between (select min(date) from daily_sales) and date((select min(date) from daily_sales),'+6 day') then units_sold end) week_1, sum(case when date between date((select min(date) from daily_sales),'+7 day') and date((select min(date) from daily_sales),'+13 day') then units_sold end) week_2 from daily_sales where {product:sku} group by sku)
select sku, week_1, week_2, round(100.0*(week_2-week_1)/week_1,1) change_pct, case when week_2 < week_1/2.0 then 'fell by more than half' else '' end flag from w order by 4
```
