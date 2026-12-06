---
type: Metric
title: Average units per day, selling days and all days
description: 'For the chosen items on the till lines (first to last day they cover): units, days with a sale, days the till lines cover, the average per selling day and the average per calendar day, and the days with no sale.'
---

# Computation

```sql
with t as (select substr(bill_ts,1,10) day, sku_scanned sku, sum(qty) q from pos_lines where {product:sku_scanned} group by 1,2), span as (select min(substr(bill_ts,1,10)) first_day, max(substr(bill_ts,1,10)) last_day from pos_lines)
select sku, sum(q) units, count(*) selling_days, cast(julianday((select last_day from span))-julianday((select first_day from span))+1 as int) days_covered, round(1.0*sum(q)/count(*),2) avg_per_selling_day, round(1.0*sum(q)/(julianday((select last_day from span))-julianday((select first_day from span))+1),2) avg_per_calendar_day, (select first_day from span) from_day, (select last_day from span) to_day from t group by sku order by sku
```
