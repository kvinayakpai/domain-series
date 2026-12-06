---
type: Metric
title: Fresh deliveries by route and item
description: 'For each route and fresh item: how many deliveries and the units in June.'
---

# Computation

```sql
select route, sku, count(*) deliveries, sum(units) units from fresh_deliveries where {product:sku} group by route, sku order by route, sku
```
