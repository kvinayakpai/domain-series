---
type: Metric
title: Times a bill was charged (extra debits counted)
description: 'For each bill with extra debits: its approved payment plus the provider successes with no till payment that the refunds table links to the bill by rrn, or, with no refund, that match a till timeout on start time and amount.'
---

# Computation

```sql
with e as (select s.rrn, coalesce((select r.bill_id from upi_refunds r where r.rrn = s.rrn), (select p.bill_id from pos_payments p where p.ts = s.initiated_ts and p.amount_inr = s.amount_inr and p.till_status = 'failed: no response')) bill_id from psp_upi_report s where s.status = 'success' and s.rrn not in (select rrn from pos_payments where till_status = 'approved' and rrn is not null)) select bill_id, 1 + count(*) times_charged from e where bill_id is not null group by bill_id order by 2 desc, 1
```
