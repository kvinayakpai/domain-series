---
type: Metric
title: Complaint resolution, median and mean
description: 'For resolved complaints: how many, and the shortest, mean, median and longest time from complaint_ts to resolved_ts, in hours.'
---

# Computation

```sql
with w as (select (julianday(resolved_ts)-julianday(complaint_ts))*24 h from customer_complaints where resolved_ts is not null), o as (select h, row_number() over (order by h) rn, count(*) over () n from w)
select (select count(*) from w) resolved, round((select min(h) from w),1) shortest_hours, round((select avg(h) from w),2) mean_hours, round((select avg(h) from o where rn in ((n+1)/2,(n+2)/2)),1) median_hours, round((select max(h) from w),1) longest_hours
```
