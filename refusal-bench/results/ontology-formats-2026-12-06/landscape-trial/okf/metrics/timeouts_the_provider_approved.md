---
type: Metric
title: UPI timeouts the provider approved, and the bills paid again
description: 'Till attempts marked ''failed: no response'' that the provider''s report shows as a success (same start time and amount): by day, the bills they were on, how many of those bills then got an approved payment, and how long the provider took to confirm.'
---

# Computation

```sql
with t as (select p.bill_id, p.ts, (julianday(s.status_ts) - julianday(s.initiated_ts)) * 86400 delay from pos_payments p join psp_upi_report s on s.initiated_ts = p.ts and s.amount_inr = p.amount_inr
 where p.till_status = 'failed: no response' and s.status = 'success' and {window:p.ts}),
paid as (select t.bill_id, substr(t.ts, 1, 10) d from t where exists (select 1 from pos_payments a where a.bill_id = t.bill_id and a.till_status = 'approved' and a.ts > t.ts))
select 0 _order, substr(t.ts, 1, 10) day, count(*) approved_by_provider, count(distinct t.bill_id) bills, (select count(distinct bill_id) from paid where paid.d = substr(t.ts, 1, 10)) bills_paid_again, round(min(delay)) min_seconds_to_confirm, round(max(delay)) max_seconds_to_confirm from t group by 2
union all
select 1, 'all days', count(*), count(distinct bill_id), (select count(distinct bill_id) from paid), round(min(delay)), round(max(delay)) from t
order by 1, 2
```
