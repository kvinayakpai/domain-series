---
type: Metric
title: Bills paid with two different methods
description: Bills with more than one distinct tender among approved payments, shown beside bills where more than one tender was only attempted.
---

# Computation

```sql
select sum(approved_tenders>1) paid_two_ways, sum(attempted_tenders>1) tried_more_than_one_tender, count(*) bills from
(select bill_id, count(distinct case when till_status='approved' then tender end) approved_tenders, count(distinct tender) attempted_tenders from pos_payments group by bill_id)
```
