---
type: Metric
title: Provider successes with no approved till payment, and what became of them
description: 'UPI payments the provider completed that no approved till payment carries (same rrn): for each day asked about (a day with none shows 0), how many, how many the customer complained about, how many were refunded, how many were not; the total for the dates asked and for all the records; then each one not refunded with its bill and how the bill was paid in the end.'
---

# Computation

```sql
with recursive d(day) as (select :w_from union all select date(day, '+1 day') from d where day < :w_to),
y as materialized (select s.rrn, s.initiated_ts, s.status_ts, s.amount_inr, substr(s.initiated_ts, 1, 10) day,
  (select count(*) from customer_complaints c where c.rrn = s.rrn) complained,
  (select count(*) from upi_refunds r where r.rrn = s.rrn and r.completed_ts is not null) refunded
 from (select * from psp_upi_report where status = 'success' and rrn not in (select rrn from pos_payments where till_status = 'approved' and rrn is not null)) s),
x as materialized (select * from y where day between :w_from and :w_to),
tb as (select ts, amount_inr, min(bill_id) bill_id from pos_payments where till_status = 'failed: no response' group by ts, amount_inr),
ap as (select bill_id, group_concat(tender) t from pos_payments where till_status = 'approved' group by bill_id)
select 0 _order, d.day what, count(x.rrn) extra_debits, round(coalesce(sum(x.amount_inr), 0), 2) amount_inr, coalesce(sum(x.complained > 0), 0) complained, coalesce(sum(x.refunded > 0), 0) refunded, coalesce(sum(x.refunded = 0), 0) not_refunded, round(coalesce(sum(case when x.refunded = 0 then x.amount_inr else 0 end), 0), 2) not_refunded_inr, '' note from d left join x on x.day = d.day group by d.day
union all
select 1, 'all days asked about', count(*), round(coalesce(sum(amount_inr), 0), 2), coalesce(sum(complained > 0), 0), coalesce(sum(refunded > 0), 0), coalesce(sum(refunded = 0), 0), round(coalesce(sum(case when refunded = 0 then amount_inr else 0 end), 0), 2), '' from x
union all
select 2, 'all days in the records', count(*), round(coalesce(sum(amount_inr), 0), 2), coalesce(sum(complained > 0), 0), coalesce(sum(refunded > 0), 0), coalesce(sum(refunded = 0), 0), round(coalesce(sum(case when refunded = 0 then amount_inr else 0 end), 0), 2), '' from y
union all
select 3, 'not refunded: rrn ' || x.rrn, 1, x.amount_inr, x.complained, 0, 1, x.amount_inr,
 'bill ' || coalesce(tb.bill_id, 'not found') || ', paid again by ' || coalesce(ap.t, 'not found')
from x left join tb on tb.ts = x.initiated_ts and tb.amount_inr = x.amount_inr left join ap on ap.bill_id = tb.bill_id where x.refunded = 0
order by 1, 2
```
