---
type: Metric
title: 'Deliveries on a date: on time and in full'
description: 'For shipments that arrived in the dates asked: arrival against the slot, pick lines, and lines whose confirmed cases differ from the order.'
---

# Computation

```sql
select s.shipment_id, s.arrived_ts, s.slot_start, s.slot_end, (s.arrived_ts>=s.slot_start and s.arrived_ts<=s.slot_end) on_time, count(p.shipment_id) lines, sum(p.cases_confirmed<>p.cases_ordered) lines_not_in_full
from shipments s join pick_confirmations p on p.shipment_id=s.shipment_id where {window:s.arrived_ts} group by 1,2,3,4 order by 2
```
