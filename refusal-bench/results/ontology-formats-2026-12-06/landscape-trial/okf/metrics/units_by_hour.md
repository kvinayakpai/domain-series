---
type: Metric
title: Units sold by hour of the day
description: Units of the chosen products sold in each hour of the chosen days, with the number of bills and the time of the last sale in the hour.
---

# Computation

```sql
select substr(bill_ts, 12, 2) hour, sum(qty) units, count(distinct bill_id) bills, max(substr(bill_ts, 12, 5)) last_sale_in_hour from pos_lines where {product:sku_scanned} and {window:bill_ts} group by 1 order by 1
```
