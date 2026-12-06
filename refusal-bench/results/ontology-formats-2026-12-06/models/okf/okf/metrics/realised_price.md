---
type: Metric
title: Average realised price per unit
description: Revenue per unit sold.
---

# Computation

```sql
select round(sum(revenue_inr)*1.0/sum(units_sold),2) from daily_sales
```
