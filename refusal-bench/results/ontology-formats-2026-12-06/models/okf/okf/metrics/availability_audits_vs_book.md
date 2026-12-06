---
type: Metric
title: 'Availability: shelf audits against book stock'
description: 'For the chosen items: how many shelf audits found the item on shelf out of all audits, and on how many days the book showed stock at the close out of all days, each in percent.'
---

# Computation

```sql
select 'shelf audits (on shelf)' source, sum(status='on shelf') on_shelf, count(*) total, round(100.0*avg(status='on shelf'),1) pct from shelf_audits where {product:sku}
union all select 'book stock above zero at close', sum(book_on_hand_close>0), count(*), round(100.0*avg(book_on_hand_close>0),1) from inventory_book where {product:sku}
```
