---
type: Metric
title: Takings
description: 'Total sales of the store: the sum of approved payments.'
---

# Computation

```sql
select round(sum(amount_inr),2) from pos_payments where till_status='approved'
```
