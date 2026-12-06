---
type: Metric
title: Complaints about payments
description: Customer complaints, split by kind, with rupees disputed.
---

# Computation

```sql
select kind, count(*) n, round(sum(amount_inr),2) rupees from customer_complaints group by kind order by kind
```
