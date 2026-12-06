---
type: Metric
title: Stock corrections at cost, day by day
description: Net value at cost of the chosen products' corrections for each day that has any, by side (warehouse adjustment, store count), with the running net of both sides together.
---

# Computation

```sql
with e as (select substr(adjusted_ts,1,10) day, 'warehouse' side, value_at_cost_inr v from dc_stock_adjustments where {product:sku} union all select substr(c.count_ts,1,10), 'store count', c.adjustment*p.cost_inr from stock_counts c join products p on p.sku=c.sku where {product:c.sku}), d as (select day, side, round(sum(v),2) net_inr from e group by day, side having sum(v)<>0)
select day, side, net_inr, round(sum(net_inr) over (order by day, side),2) running_net_inr from d order by day, side
```
