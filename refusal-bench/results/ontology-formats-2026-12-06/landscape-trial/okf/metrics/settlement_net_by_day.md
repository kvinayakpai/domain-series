---
type: Metric
title: UPI settlement by day
description: 'For each settlement day in the chosen window: day of week, credits, gross, refunds taken off and net, in rupees.'
---

# Computation

```sql
select settlement_date, case strftime('%w', settlement_date) when '0' then 'Sun' when '1' then 'Mon' when '2' then 'Tue' when '3' then 'Wed' when '4' then 'Thu' when '5' then 'Fri' else 'Sat' end weekday, cast(upi_credits as int) credits, round(gross_inr,2) gross_inr, round(refunds_inr,2) refunds_inr, round(net_inr,2) net_inr from upi_settlements where {window:settlement_date} order by settlement_date
```
