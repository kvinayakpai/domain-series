---
type: Metric
title: UPI payment attempts
description: Attempts to pay by UPI at the till.
---

# Computation

```sql
select count(*) from pos_payments where tender='UPI'
```
