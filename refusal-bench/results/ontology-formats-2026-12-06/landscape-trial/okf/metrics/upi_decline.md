---
type: Metric
title: UPI business decline rate
description: UPI attempts declined, divided by all UPI attempts.
---

# Computation

```sql
select sum(till_status='declined') declined, round(100.0*avg(till_status='declined'),2) pct from pos_payments where tender='UPI'
```
