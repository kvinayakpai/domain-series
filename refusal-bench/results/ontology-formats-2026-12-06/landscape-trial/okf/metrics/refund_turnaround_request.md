---
type: Metric
title: Refund time from request to completion
description: Hours from a refund's requested_ts to its completed_ts, median and maximum.
---

# Computation

```sql
select (julianday(completed_ts)-julianday(requested_ts))*24 from upi_refunds where completed_ts is not null
```
