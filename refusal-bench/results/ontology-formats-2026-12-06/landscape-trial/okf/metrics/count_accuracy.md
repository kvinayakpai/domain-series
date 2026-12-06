---
type: Metric
title: Count accuracy
description: Share of hand counts where the count agreed with the books (adjustment of zero).
---

# Computation

```sql
select round(100.0*avg(adjustment=0),1) from stock_counts
```
