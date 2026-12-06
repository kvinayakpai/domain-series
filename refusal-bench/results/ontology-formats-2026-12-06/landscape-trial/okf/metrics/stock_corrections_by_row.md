---
type: Metric
title: 'Stock corrections, one row each: warehouse and store'
description: 'Each correction of the chosen products'' stock, in time order: the warehouse''s adjustments with their reason, and the store''s count corrections (counted minus book) with what triggered the count.'
---

# Computation

```sql
select substr(adjusted_ts, 1, 16) at_time, 'warehouse' side, sku, cast(units as int) units, reason why from dc_stock_adjustments where {product:sku}
union all
select substr(count_ts, 1, 16), 'store', sku, cast(adjustment as int), trigger || ': book ' || cast(book_before as int) || ', counted ' || cast(counted as int) from stock_counts where {product:sku} and cast(adjustment as int) <> 0
order by 1, 2, 3
```
