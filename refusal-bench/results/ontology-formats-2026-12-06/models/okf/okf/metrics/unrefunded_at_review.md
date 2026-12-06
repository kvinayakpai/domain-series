---
type: Metric
title: Extra debits not yet refunded at the 29 June review
description: Provider successes with no approved till payment that had no completed refund by 29 June 2026, 09:00 (the review time the posts use).
---

# Computation

```sql
select count(*) not_refunded, round(sum(s.amount_inr),2) rupees from psp_upi_report s where s.status='success' and not exists (select 1 from pos_payments p where p.rrn=s.rrn and p.till_status='approved')
and not exists (select 1 from upi_refunds r where r.rrn=s.rrn and r.completed_ts<'2026-06-29T09:00')
```
