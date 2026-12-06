---
type: Metric
title: Vehicles used by shipments
description: Each vehicle on the June shipments with how many shipments it carried and the most hours after slot end any of them arrived; no driver is recorded.
---

# Computation

```sql
select vehicle, count(*) shipments, round(max((julianday(arrived_ts)-julianday(slot_end))*24),2) max_hours_after_slot_end from shipments group by vehicle order by 2 desc, 1
```
