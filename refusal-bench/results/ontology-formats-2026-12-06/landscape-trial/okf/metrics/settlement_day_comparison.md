---
type: Metric
title: UPI settlement against the day before, by weekday
description: 'For each settlement day: its weekday, gross, credits, and the change in gross and credits from the day before.'
---

# Computation

```sql
select settlement_date, case strftime('%w', settlement_date) when '0' then 'Sun' when '1' then 'Mon' when '2' then 'Tue' when '3' then 'Wed' when '4' then 'Thu' when '5' then 'Fri' else 'Sat' end weekday, cast(upi_credits as int) credits, round(gross_inr,2) gross_inr, round(gross_inr-lag(gross_inr) over (order by settlement_date),2) gross_change_inr, cast(upi_credits-lag(upi_credits) over (order by settlement_date) as int) credits_change from upi_settlements order by settlement_date
```
