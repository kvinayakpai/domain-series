---
type: Metric
title: Takings by day with weekday
description: Revenue of the followed items for each day with its weekday, the average for the month, and the top five days.
---

# Computation

```sql
select d.date, case strftime('%w', d.date) when '0' then 'Sun' when '1' then 'Mon' when '2' then 'Tue' when '3' then 'Wed' when '4' then 'Thu' when '5' then 'Fri' else 'Sat' end weekday, round(sum(d.revenue_inr),0) revenue_inr, round((select sum(revenue_inr)/count(distinct date) from daily_sales),0) average_day_inr from daily_sales d group by d.date order by 3 desc limit 5
```
