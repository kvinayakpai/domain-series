---
type: Metric
title: Transit time
description: Hours from dispatch to arrival of a truck.
---

# Computation

```sql
select round(avg((julianday(arrived_ts)-julianday(dispatched_ts))*24),2) from shipments
```
