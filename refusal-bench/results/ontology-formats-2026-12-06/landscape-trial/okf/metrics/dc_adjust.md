---
type: Metric
title: Warehouse stock adjustments
description: Units and value at cost of corrections to warehouse stock.
---

# Computation

```sql
select sum(units) units, sum(value_at_cost_inr) value_at_cost from dc_stock_adjustments
```
