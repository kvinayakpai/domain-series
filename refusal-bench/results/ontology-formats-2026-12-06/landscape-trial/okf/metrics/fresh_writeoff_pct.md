---
type: Metric
title: Share of delivered fresh units written off as expired
description: 'For each fresh SKU: units delivered, units written off as expired, units written off as damaged, and the expired share of delivered units.'
---

# Computation

```sql
select f.sku, f.delivered, coalesce(w.expired,0) written_off_expired, coalesce(w.damaged,0) written_off_damaged, round(100.0*coalesce(w.expired,0)/f.delivered,2) pct_expired from (select sku, sum(units) delivered from fresh_deliveries group by sku) f left join (select sku, sum(case when reason='expired' then units else 0 end) expired, sum(case when reason='damaged' then units else 0 end) damaged from write_offs group by sku) w on w.sku=f.sku order by f.sku
```
