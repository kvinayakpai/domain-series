---
type: Metric
title: Settlement days that tie to the previous day's provider successes
description: 'For each settlement day: the credits and gross in the settlement against the provider''s successes of the day before (count and rupees); then how many days tie exactly. The settlement files hold daily totals with no rrn, so individual payments cannot be matched to them.'
---

# Computation

```sql
with t as (select s.settlement_date d, s.upi_credits c, s.gross_inr g,
 (select count(*) from psp_upi_report p where p.status = 'success' and substr(p.status_ts, 1, 10) = date(s.settlement_date, '-1 day')) pc,
 (select coalesce(sum(amount_inr), 0) from psp_upi_report p where p.status = 'success' and substr(p.status_ts, 1, 10) = date(s.settlement_date, '-1 day')) pg
 from upi_settlements s where {window:s.settlement_date})
select 0 _order, d what, cast(c as int) credits_settled, pc provider_successes_day_before, round(g, 2) gross_settled, round(pg, 2) provider_gross_day_before, case when c = pc and abs(g - pg) < 0.01 then 'ties' else 'differs' end result from t where c <> pc or abs(g - pg) >= 0.01
union all
select 1, 'all settlement days asked about', sum(c), sum(pc), round(sum(g), 2), round(sum(pg), 2), sum(c = pc and abs(g - pg) < 0.01) || ' of ' || count(*) || ' days tie' from t
order by 1, 2
```
