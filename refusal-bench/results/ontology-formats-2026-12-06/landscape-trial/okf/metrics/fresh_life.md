---
type: Metric
title: Shelf life at delivery
description: Days between delivery and use-by date.
---

# Computation

```sql
select round(avg(julianday(use_by)-julianday(substr(delivery_ts,1,10))),2) from fresh_deliveries
```
