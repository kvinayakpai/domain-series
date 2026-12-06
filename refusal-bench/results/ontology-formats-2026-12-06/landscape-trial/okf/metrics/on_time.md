---
type: Metric
title: On-time arrival rate
description: Shipments arriving between slot start and slot end.
---

# Computation

```sql
select sum(arrived_ts>=slot_start and arrived_ts<=slot_end) on_time, count(*) shipments, round(100.0*avg(arrived_ts>=slot_start and arrived_ts<=slot_end),1) pct from shipments
```
