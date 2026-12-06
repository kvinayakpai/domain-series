---
type: Metric
title: Fill rate (in full, by cases)
description: For store orders created in the period, cases on the shipping-notice lines for those orders divided by cases ordered.
---

# Computation

```sql
select round(100.0*sum(n.cases)/sum(o.cases),2) from store_orders o join shipping_notice_lines n on n.order_id=o.order_id and n.sku=o.sku
```
