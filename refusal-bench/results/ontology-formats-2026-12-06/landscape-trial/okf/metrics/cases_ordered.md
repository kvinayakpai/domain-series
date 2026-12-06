---
type: Metric
title: Cases ordered
description: Cases asked of the warehouse on store orders.
---

# Computation

```sql
select sum(cases) from store_orders
```
