---
type: Metric
title: Refund wait, request to completion
description: 'For the completed refunds: how many, and the shortest, mean, median and longest time from the store''s request (requested_ts) to completion (completed_ts), in hours.'
---

# Computation

```sql
with w as (select (julianday(completed_ts)-julianday(requested_ts))*24 h from upi_refunds where completed_ts is not null), o as (select h, row_number() over (order by h) rn, count(*) over () n from w)
select (select count(*) from w) refunds, round((select min(h) from w),1) shortest_hours, round((select avg(h) from w),1) mean_hours, round((select avg(h) from o where rn in ((n+1)/2,(n+2)/2)),1) median_hours, round((select max(h) from w),1) longest_hours
```
