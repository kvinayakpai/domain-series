---
type: Metric
title: Write-off units
description: Units removed from stock as expired or damaged.
---

# Computation

```sql
select sum(units) from write_offs
```
