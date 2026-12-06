---
type: Metric
title: Shelf audits
description: 'Each recorded shelf audit of the chosen items on the chosen days: when, which item, on shelf or empty.'
---

# Computation

```sql
select audit_ts, sku, status from shelf_audits where {product:sku} and {window:audit_ts} order by sku, audit_ts
```
