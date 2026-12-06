---
type: Metric
title: Till lines priced below the list price
description: 'For the chosen products: till lines and units, the list price, the lowest and highest unit price on a line, and the lines and units rung below the list price.'
---

# Computation

```sql
select l.sku_scanned sku, p.price_inr list_price, min(l.unit_price) lowest_unit_price, max(l.unit_price) highest_unit_price, count(*) lines, sum(l.qty) units, sum(l.unit_price < p.price_inr) lines_below_list, coalesce(sum(case when l.unit_price < p.price_inr then l.qty end), 0) units_below_list
from pos_lines l join products p on p.sku = l.sku_scanned where {product:l.sku_scanned} and {window:l.bill_ts} group by 1, 2 order by 1
```
