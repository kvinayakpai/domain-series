---
type: Metric
title: Longest run of days with no write-off
description: The longest run of consecutive days, among the days the records cover, with no write-off row.
---

# Computation

```sql
with days as (select distinct date d from daily_sales), z as (select d, row_number() over (order by d) rn from days where d not in (select date from write_offs)) select count(*) longest_run_days, min(d) from_day, max(d) to_day from z group by julianday(d)-rn order by 1 desc, 2 limit 1
```
