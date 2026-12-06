---
type: Metric
title: UPI success rate (till view)
description: Share of UPI attempts the till marked approved.
---

# Computation

```sql
select round(100.0*avg(till_status='approved'),2) from pos_payments where tender='UPI'
```
