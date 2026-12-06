---
type: Metric
title: Shelf life on arrival by item
description: 'For each fresh item: deliveries, and the fewest and most days of shelf life (use-by date minus delivery date) on arrival.'
---

# Computation

```sql
select sku, count(*) deliveries, min(cast(julianday(use_by)-julianday(substr(delivery_ts,1,10)) as int)) fewest_days, max(cast(julianday(use_by)-julianday(substr(delivery_ts,1,10)) as int)) most_days from fresh_deliveries group by sku order by sku
```
