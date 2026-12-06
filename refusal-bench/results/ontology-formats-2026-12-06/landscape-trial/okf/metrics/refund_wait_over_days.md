---
type: Metric
title: Refunds slower than a given number of days, counted from the customer's debit
description: Refunds whose completion came more than a given number of days after the provider's debit, and the longest wait.
---

# Computation

```sql
select count(*) refunds, sum(julianday(r.completed_ts)-julianday(s.status_ts) > :days) over_the_limit, round(max(julianday(r.completed_ts)-julianday(s.status_ts)),1) longest_days from upi_refunds r join psp_upi_report s on s.rrn=r.rrn where r.completed_ts is not null
```
