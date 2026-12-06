---
type: Metric
title: Write-offs by reason with the total
description: June write-offs of the chosen items by reason, and all reasons together.
---

# Computation

```sql
select 0 _order, reason, sum(units) units from write_offs where {product:sku} group by reason union all select 1, 'all reasons', sum(units) from write_offs where {product:sku} order by 1, 2
```
