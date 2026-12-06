---
type: Metric
title: Provider's final status of the UPI timeouts
description: 'The till''s ''failed: no response'' attempts matched to the provider''s rows on the same initiated time and amount (the till has no rrn for them), counted by provider status.'
---

# Computation

```sql
select s.status provider_status, count(*) timeouts from pos_payments p join psp_upi_report s on s.initiated_ts=p.ts and s.amount_inr=p.amount_inr where p.till_status='failed: no response' group by 1 order by 2 desc, 1
```
