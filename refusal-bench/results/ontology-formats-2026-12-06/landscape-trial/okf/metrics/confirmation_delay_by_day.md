---
type: Metric
title: Provider confirmation delay by day
description: 'For each day (by start time) of the provider''s success rows: how many, and the mean, median and longest delay from initiated_ts to status_ts in seconds; the days where the longest delay passes a minute are shown first.'
---

# Computation

```sql
with w as (select substr(initiated_ts,1,10) day, (julianday(status_ts)-julianday(initiated_ts))*86400 s from psp_upi_report where status='success'), o as (select day, s, row_number() over (partition by day order by s) rn, count(*) over (partition by day) n from w)
select day, count(*) rows_, round(avg(s),1) mean_seconds, round((select avg(s) from o o2 where o2.day=o.day and o2.rn in ((o2.n+1)/2,(o2.n+2)/2)),1) median_seconds, round(max(s),0) longest_seconds from o group by day order by max(s) desc, day
```
