---
type: Metric
title: Bill approved amount vs sum of till lines
description: 'For bills that have till lines and an approved payment: how many have an approved amount equal to the sum of their line amounts.'
---

# Computation

```sql
select count(*) bills_with_lines, sum(abs(a.amt - l.s) < 0.01) equal, sum(abs(a.amt - l.s) >= 0.01) differ from (select bill_id, sum(line_amount) s from pos_lines group by bill_id) l join (select bill_id, sum(amount_inr) amt from pos_payments where till_status='approved' group by bill_id) a on a.bill_id=l.bill_id
```
