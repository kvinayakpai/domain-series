---
type: Metric
title: Average bill value
description: What one checkout cost on average.
---

# Computation

```sql
select round(sum(amount_inr)*1.0/count(distinct bill_id),2) from pos_payments where till_status='approved'
```
