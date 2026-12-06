---
type: Metric
title: 'UPI payments started and not finished: till and provider views'
description: Till attempts that failed or got no response, less the timeouts the provider shows as success; beside the provider's own failed and returned counts.
---

# Computation

```sql
select (select count(*) from pos_payments where tender='UPI' and till_status='failed') till_failed, (select count(*) from pos_payments where till_status='failed: no response') till_timeouts, (select count(*) from pos_payments p join psp_upi_report s on s.initiated_ts=p.ts and s.amount_inr=p.amount_inr where p.till_status='failed: no response' and s.status='success') timeouts_that_succeeded, (select count(*) from psp_upi_report where status='failed') provider_failed, (select count(*) from psp_upi_report where status='returned') provider_returned
```
