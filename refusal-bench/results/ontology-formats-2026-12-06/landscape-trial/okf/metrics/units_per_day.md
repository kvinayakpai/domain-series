---
type: Metric
title: Units sold per day
description: Units of the chosen products on the till lines, divided by the days with a sale and by all the days asked about (cut to the days the till lines cover).
---

# Computation

```sql
select sum(qty) units, count(distinct substr(bill_ts,1,10)) selling_days, cast(julianday(:w_to)-julianday(:w_from)+1 as int) calendar_days, round(1.0*sum(qty)/count(distinct substr(bill_ts,1,10)),2) per_selling_day, round(1.0*sum(qty)/(julianday(:w_to)-julianday(:w_from)+1),2) per_calendar_day from pos_lines where {product:sku_scanned} and {window:bill_ts}
```
