---
type: Metric
title: Products never written off and never seen empty
description: Products with no write-off row and no shelf-audit row marked empty.
---

# Computation

```sql
select sku, name from products where sku not in (select sku from write_offs) and sku not in (select sku from shelf_audits where status='empty') order by sku
```
