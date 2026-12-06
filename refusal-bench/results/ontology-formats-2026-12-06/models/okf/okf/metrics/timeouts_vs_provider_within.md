---
type: Metric
title: UPI timeouts matched to provider rows within a number of seconds
description: 'For each till timeout: how many provider success rows with the same amount started within the given number of seconds.'
---

# Computation

```sql
select n success_candidates, count(*) timeouts from (select (select count(*) from psp_upi_report s where s.status='success' and s.amount_inr=p.amount_inr and abs(julianday(s.initiated_ts)-julianday(p.ts))*86400 <= :seconds) n from pos_payments p where p.till_status='failed: no response') group by n order by n
```
