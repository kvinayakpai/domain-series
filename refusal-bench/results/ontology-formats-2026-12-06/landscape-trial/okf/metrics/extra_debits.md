---
type: Metric
title: Extra debits
description: 'A provider success whose rrn has no approved till payment: the customer was charged and the till does not know.'
---

# Computation

```sql
select count(*) n, round(sum(amount_inr),2) rupees from psp_upi_report where status='success' and rrn not in (select rrn from pos_payments where till_status='approved' and rrn is not null)
```
