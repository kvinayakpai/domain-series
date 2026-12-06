---
type: Metric
title: Average count variance
description: Average size of the correction as a share of the books before the count.
---

# Computation

```sql
select round(100.0*avg(abs(adjustment)*1.0/book_before),1) from stock_counts where book_before>0
```
