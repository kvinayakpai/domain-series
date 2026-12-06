---
type: Metric
title: Count adjustments (net and gross)
description: Net units added or removed by counts, and the total ignoring the sign.
---

# Computation

```sql
select sum(adjustment) net, sum(abs(adjustment)) gross from stock_counts
```
