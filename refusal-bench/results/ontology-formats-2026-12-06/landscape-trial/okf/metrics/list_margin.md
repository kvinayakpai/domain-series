---
type: Metric
title: List margin per unit
description: Selling price minus the single cost per product. A list margin, not a real margin.
---

# Computation

```sql
select sku, price_inr, cost_inr, round(price_inr-cost_inr,2) as margin, round((price_inr-cost_inr)*100.0/price_inr,1) as margin_pct from products order by sku
```
