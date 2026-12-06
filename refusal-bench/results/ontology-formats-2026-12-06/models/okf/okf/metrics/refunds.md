---
type: Metric
title: Refunds
description: UPI refunds sent back, with rupees.
---

# Computation

```sql
select count(*) n, round(sum(amount_inr),2) rupees, sum(completed_ts is not null) completed from upi_refunds
```
