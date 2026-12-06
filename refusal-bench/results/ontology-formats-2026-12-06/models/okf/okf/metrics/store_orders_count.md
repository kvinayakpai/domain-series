---
type: Metric
title: Store orders
description: Distinct store orders.
---

# Computation

```sql
select count(distinct order_id) from store_orders
```
