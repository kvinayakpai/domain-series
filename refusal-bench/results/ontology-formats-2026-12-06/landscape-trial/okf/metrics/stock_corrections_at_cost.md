---
type: Metric
title: 'Stock corrections at cost: warehouse and store'
description: 'Stock corrections of the chosen products valued at cost: warehouse adjustments, and store count adjustments times each product''s single cost; net and gross (ignoring the sign), for each side and for both together.'
---

# Computation

```sql
with t as (select 'warehouse' side, round(sum(value_at_cost_inr),2) net_inr, round(sum(abs(value_at_cost_inr)),2) gross_inr from dc_stock_adjustments where {product:sku} union all select 'store', round(sum(c.adjustment*p.cost_inr),2), round(sum(abs(c.adjustment*p.cost_inr)),2) from stock_counts c join products p on p.sku=c.sku where {product:c.sku}) select side, net_inr, gross_inr from t union all select 'both together', round(sum(net_inr),2), round(sum(gross_inr),2) from t order by 1 desc
```
