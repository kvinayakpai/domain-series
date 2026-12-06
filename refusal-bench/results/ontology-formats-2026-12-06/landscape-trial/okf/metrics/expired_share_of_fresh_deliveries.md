---
type: Metric
title: Expired write-offs as a share of fresh deliveries
description: 'For each fresh item: units delivered in June, units written off as expired, and the share in percent (an item with no expired write-off shows 0).'
---

# Computation

```sql
select d.sku, d.delivered, coalesce(w.expired,0) expired, round(100.0*coalesce(w.expired,0)/d.delivered,1) expired_pct from (select sku, sum(units) delivered from fresh_deliveries where {product:sku} group by sku) d left join (select sku, sum(units) expired from write_offs where reason='expired' group by sku) w on w.sku=d.sku order by 4 desc
```
