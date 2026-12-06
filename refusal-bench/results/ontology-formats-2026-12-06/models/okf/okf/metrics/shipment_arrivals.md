---
type: Metric
title: Shipment arrivals against their slots
description: 'Every shipment: vehicle, slot, arrival, and hours late after the slot end (0 when inside the slot); then how many shipments and the worst lateness.'
---

# Computation

```sql
select 0 _order, shipment_id what, vehicle, slot_start, slot_end, arrived_ts, round(max(0,(julianday(arrived_ts)-julianday(slot_end))*24),2) hours_late from shipments
union all select 1, 'all shipments', count(distinct vehicle) || ' vehicle(s)', '', '', count(*), round(max(0,max((julianday(arrived_ts)-julianday(slot_end))*24)),2) from shipments order by 1, 2
```
