---
type: Metric
title: Revenue (followed items)
description: Rupees sold of the eleven followed items.
---

# Computation

```sql
select round(sum(revenue_inr),2) from daily_sales
```
