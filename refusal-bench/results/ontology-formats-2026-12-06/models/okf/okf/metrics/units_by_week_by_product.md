---
type: Metric
title: Units sold by week, per product
description: Units of each chosen product sold in each 7-day week, counted from the first day asked about, from the till lines.
---

# Computation

```sql
select sku_scanned sku, cast((julianday(substr(bill_ts, 1, 10)) - julianday(:w_from)) / 7 as int) + 1 week, min(substr(bill_ts, 1, 10)) from_day, max(substr(bill_ts, 1, 10)) to_day, sum(qty) units
from pos_lines where {product:sku_scanned} and {window:bill_ts} group by 1, 2 order by 1, 2
```
