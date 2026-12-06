---
type: Metric
title: OTIF per delivery
description: A shipment is OTIF when it arrived in its slot and every pick line of it has cases_confirmed = cases_ordered.
---

# Computation

```sql
select sum(ontime and infull) otif, count(*) shipments, round(100.0*avg(ontime and infull),1) pct from (select s.shipment_id, (s.arrived_ts>=s.slot_start and s.arrived_ts<=s.slot_end) ontime, (select min(p.cases_confirmed=p.cases_ordered) from pick_confirmations p where p.shipment_id=s.shipment_id) infull from shipments s)
```
