---
type: Metric
title: Till line totals against approved payments
description: How many bills have till lines; of them how many have a line total equal to the approved payment amount and how many differ; and how many bills have an approved payment but no till lines.
---

# Computation

```sql
with l as (select bill_id, sum(line_amount) lt from pos_lines group by bill_id), a as (select bill_id, sum(amount_inr) at from pos_payments where till_status='approved' group by bill_id)
select (select count(*) from l) bills_with_lines, (select count(*) from l join a using(bill_id) where abs(l.lt-a.at)<0.01) line_total_equals_approved, (select count(*) from l join a using(bill_id) where abs(l.lt-a.at)>=0.01) line_total_differs, (select count(*) from a where bill_id not in (select bill_id from l)) approved_bills_without_lines
```
