---
type: Metric
title: Delivered, sold and written off
description: 'For the chosen items in June: units delivered, units sold at the till and units written off, with the written-off units as a share of delivered.'
---

# Computation

```sql
select d.sku, d.delivered, coalesce(s.sold,0) sold, coalesce(w.written_off,0) written_off, round(100.0*coalesce(w.written_off,0)/d.delivered,1) written_off_pct from (select sku, sum(units) delivered from fresh_deliveries where {product:sku} group by sku) d left join (select sku, sum(units_sold) sold from daily_sales group by sku) s on s.sku=d.sku left join (select sku, sum(units) written_off from write_offs group by sku) w on w.sku=d.sku order by d.sku
```
