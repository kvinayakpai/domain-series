---
type: Metric
title: Write-offs by reason
description: Units written off, split by reason, for the chosen products (all products if none is named).
---

# Computation

```sql
select reason, sum(units) units from write_offs where {product:sku} group by reason order by reason
```
