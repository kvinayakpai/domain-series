---
type: Metric
title: UPI attempts not approved at the till
description: Every UPI attempt the till did not approve, by till status, with the total; and how many bills ended with an approved payment out of all bills with a payment attempt.
---

# Computation

```sql
select 0 _order, till_status what, count(*) n from pos_payments where tender='UPI' and till_status<>'approved' group by 2
union all select 1, 'all not approved', count(*) from pos_payments where tender='UPI' and till_status<>'approved'
union all select 2, 'bills with any attempt', count(distinct bill_id) from pos_payments
union all select 3, 'bills with an approved payment', count(distinct bill_id) from pos_payments where till_status='approved' order by 1, 2
```
