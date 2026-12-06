---
type: Metric
title: How bills with an extra debit finally paid
description: 'Bills that were charged by UPI without an approved till payment (an extra debit): how many bills, over how many days, and how the bill was finally paid at the till (cash, card, or UPI again).'
---

# Computation

```sql
with e as (select s.rrn, substr(s.initiated_ts,1,10) day, coalesce((select r.bill_id from upi_refunds r where r.rrn = s.rrn), (select p.bill_id from pos_payments p where p.ts = s.initiated_ts and p.amount_inr = s.amount_inr and p.till_status = 'failed: no response')) bill_id from psp_upi_report s where s.status = 'success' and s.rrn not in (select rrn from pos_payments where till_status = 'approved' and rrn is not null)), b as (select distinct bill_id, day from e where bill_id is not null)
select 0 _order, 'bills with an extra debit' what, count(*) n from b
union all select 1, 'days they fall on', count(distinct day) from b
union all select 2, 'finally paid by '||p.tender, count(*) from b join pos_payments p on p.bill_id=b.bill_id and p.till_status='approved' group by p.tender order by 1, 2
```
