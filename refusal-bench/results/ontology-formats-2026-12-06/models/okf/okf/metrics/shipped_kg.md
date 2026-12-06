---
type: Metric
title: Shipped weight (case weight)
description: Cases shipped times the case weight of the product.
---

# Computation

```sql
select round(sum(n.cases*p.case_kg),1) from shipping_notice_lines n join products p on p.sku=n.sku
```
