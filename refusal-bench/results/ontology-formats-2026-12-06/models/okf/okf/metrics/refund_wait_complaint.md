---
type: Metric
title: Refund wait (from the complaint)
description: 'Days from the complaint to the refund''s completion: the support view.'
---

# Computation

```sql
select (julianday(r.completed_ts)-julianday(c.complaint_ts)) from upi_refunds r join customer_complaints c on c.rrn=r.rrn where r.completed_ts is not null
```
