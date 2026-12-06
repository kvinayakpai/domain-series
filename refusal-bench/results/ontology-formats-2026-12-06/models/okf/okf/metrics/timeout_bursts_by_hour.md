---
type: Metric
title: UPI timeouts by hour, against the monthly rate
description: 'Each hour with at least the chosen number of UPI timeouts: timeouts, UPI attempts that hour, the hour''s timeout rate and how many times the month''s overall rate that is.'
---

# Computation

```sql
with m as (select 1.0*sum(till_status='failed: no response')/count(*) r from pos_payments where tender='UPI'), h as (select substr(ts,1,13) hour, sum(till_status='failed: no response') timeouts, count(*) attempts from pos_payments where tender='UPI' group by 1)
select hour, timeouts, attempts, round(100.0*timeouts/attempts,1) hour_rate_pct, round(100.0*(select r from m),2) month_rate_pct, round((1.0*timeouts/attempts)/(select r from m),0) times_the_month_rate from h where timeouts >= :min_timeouts order by hour
```
