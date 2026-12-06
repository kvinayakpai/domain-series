---
type: Metric
title: Bills retried by UPI after a decline
description: Bills with a declined attempt; of them, the bills where a declined UPI attempt was followed by another UPI attempt on the same bill (and how many declined attempts that was), and the bills where a declined attempt was followed by an attempt with another tender.
---

# Computation

```sql
select (select count(distinct bill_id) from pos_payments where tender='UPI' and till_status='declined') declined_bills, count(distinct a.bill_id) bills_retried_by_upi, count(*) declined_attempts_retried, (select count(distinct d.bill_id) from pos_payments d where d.tender='UPI' and d.till_status='declined' and exists (select 1 from pos_payments b where b.bill_id=d.bill_id and b.attempt>d.attempt and b.tender<>'UPI')) bills_that_then_used_another_tender from pos_payments a where a.tender='UPI' and a.till_status='declined' and exists (select 1 from pos_payments b where b.bill_id=a.bill_id and b.tender='UPI' and b.attempt>a.attempt)
```
