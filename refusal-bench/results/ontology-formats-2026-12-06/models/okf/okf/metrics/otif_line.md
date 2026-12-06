---
type: Metric
title: OTIF per line
description: A pick line counts as OTIF when its shipment arrived in the slot and the line is in full.
---

# Computation

```sql
select sum(ontime and p.cases_confirmed=p.cases_ordered) good, count(*) lines, round(100.0*avg(ontime and p.cases_confirmed=p.cases_ordered),1) pct from pick_confirmations p join (select shipment_id, (arrived_ts>=slot_start and arrived_ts<=slot_end) ontime from shipments) s on s.shipment_id=p.shipment_id
```
