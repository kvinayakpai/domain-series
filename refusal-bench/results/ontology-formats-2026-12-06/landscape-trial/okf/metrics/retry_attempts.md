---
type: Metric
title: Retry payment attempts
description: Payment attempts beyond the first on a bill (each bill ends with one approved payment).
---

# Computation

```sql
select count(*) - count(distinct bill_id) from pos_payments
```
