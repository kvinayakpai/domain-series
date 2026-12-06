---
type: Metric
title: Bills
description: Count of June bills. Every June bill has exactly one approved payment, so bills are counted from approved payments.
---

# Computation

```sql
select count(distinct bill_id) from pos_payments where till_status='approved'
```
