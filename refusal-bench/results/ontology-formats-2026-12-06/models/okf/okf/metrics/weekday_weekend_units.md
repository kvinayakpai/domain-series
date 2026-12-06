---
type: Metric
title: Daily units on weekdays and weekends
description: 'For the chosen item over the chosen dates (till lines): selling days, units and the average per selling day on weekdays (Monday to Friday) and on weekends.'
---

# Computation

```sql
select case when strftime('%w', d) in ('0','6') then 'weekend' else 'weekday' end day_type, count(*) selling_days, sum(u) units, round(1.0*sum(u)/count(*),1) per_selling_day from (select substr(bill_ts,1,10) d, sum(qty) u from pos_lines where {product:sku_scanned} and {window:bill_ts} group by 1) group by 1 order by 1 desc
```
