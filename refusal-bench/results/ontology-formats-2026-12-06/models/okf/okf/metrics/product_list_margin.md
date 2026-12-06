---
type: Metric
title: Margin at list price and cost
description: 'For the chosen items in June: units sold, revenue, the single cost and list price, and units x (price - cost) as the stand-in margin (product cost only).'
---

# Computation

```sql
select d.sku, sum(d.units_sold) units, round(sum(d.revenue_inr),0) revenue_inr, p.cost_inr, p.price_inr, round(sum(d.units_sold)*(p.price_inr-p.cost_inr),0) margin_at_list_inr from daily_sales d join products p on p.sku=d.sku where {product:d.sku} group by d.sku order by d.sku
```
