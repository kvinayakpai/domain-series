---
type: Metric
title: Days with no shipment arriving
description: Each day of June on which no shipment arrived, and the shipments that did arrive late (after the end of their slot) with how many hours late.
---

# Computation

```sql
with d(day) as (select (select min(date) from daily_sales) union all select date(day,'+1 day') from d where day<(select max(date) from daily_sales))
select 0 _order, day what, 'no shipment arrived' note, null hours_late from d where day not in (select substr(arrived_ts,1,10) from shipments)
union all select 1, shipment_id, 'arrived '||substr(arrived_ts,1,16)||', slot '||substr(slot_start,12,5)||'-'||substr(slot_end,12,5), round((julianday(arrived_ts)-julianday(slot_end))*24,2) from shipments where arrived_ts>slot_end order by 1,2
```
