---
type: Metric
title: UPI technical failure rate
description: 'UPI attempts with till status ''failed'' or ''failed: no response'' divided by all UPI attempts.'
---

# Computation

```sql
select sum(till_status in ('failed','failed: no response')) tech_failures_incl_timeouts, sum(till_status='failed') excl_timeouts, count(*) attempts, round(100.0*avg(till_status in ('failed','failed: no response')),2) pct_incl, round(100.0*avg(till_status='failed'),2) pct_excl from pos_payments where tender='UPI'
```
