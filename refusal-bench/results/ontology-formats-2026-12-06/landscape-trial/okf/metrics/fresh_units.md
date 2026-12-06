---
type: Metric
title: Fresh units delivered
description: Units and crates delivered on the fresh routes.
---

# Computation

```sql
select sum(units) units, sum(crates) crates from fresh_deliveries
```
