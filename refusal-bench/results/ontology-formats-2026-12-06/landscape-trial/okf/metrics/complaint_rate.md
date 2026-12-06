---
type: Metric
title: Complaints per 10,000 bills
description: Complaints relative to bills.
---

# Computation

```sql
select round(10000.0*(select count(*) from customer_complaints)/(select count(distinct bill_id) from pos_payments where till_status='approved'),1)
```
