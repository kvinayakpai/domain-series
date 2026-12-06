---
type: Metric
title: Units sold
description: Packs sold of the eleven followed items.
---

# Computation

```sql
select sum(units_sold) from daily_sales
```
