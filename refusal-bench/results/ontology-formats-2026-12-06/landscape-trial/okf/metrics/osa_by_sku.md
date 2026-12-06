---
type: Metric
title: On-shelf availability by product
description: Same, per product.
---

# Computation

```sql
select sku, count(*) audits, sum(status='on shelf') on_shelf, round(100.0*avg(status='on shelf'),1) pct from shelf_audits group by sku order by pct, sku
```
